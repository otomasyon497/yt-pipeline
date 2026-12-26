"""A film drawn in pieces (user, 2026-12-26: "a fault comes near the end and the whole render starts again").

    python pipeline/pieces.py plan <slug> [--jobs 8] [--have parts]   -> build/<slug>/pieces.json, prints the job list for GitHub
    python pipeline/pieces.py join <slug> [--parts parts]             -> build/<slug>/video.mp4 from the pieces, checked frame by frame
    python pipeline/pieces.py keys <slug>                             -> the pieces and their keys (compare two timelines)
    python pipeline/pieces.py prune <slug> [--parts parts]            -> old pieces leave the store once it is over STORE_GB

A piece is a run of whole shots of about PIECE_SEC seconds inside one chapter. Its key is a hash of everything its frames depend on:
the drawing code, the frame settings, its own shots, their neighbours (cross-fades, words that leave in time) and the CONTENT of every media
file they name, looked up through the map files. A piece whose key is already in the store is not drawn again, so after a repair only the
changed piece costs time, and a job that breaks costs only its own pieces. Frames are counted from the piece's own start: a cut that
moves by a second leaves the pieces after it as they are.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REMOTION = ROOT / "remotion"
MEDIA = REMOTION / "public" / "media"
PIECE_SEC = 45.0
STORE_GB = 1.6  # a film is about 0.7 GB: the one being worked on and most of the version before it
OPTIONS = {"codec": "h264", "crf": 20, "x264Preset": "veryfast", "imageFormat": "jpeg", "jpegQuality": 88, "muted": True, "gl": "swangle"}
CARDS = {"document", "stat", "quote", "chart", "title_card", "signs", "clock"}  # Episode.tsx: a chapter title moves off these to a later picture
_FILE = re.compile(r"^[\w.-]+\.(json|jpg|jpeg|png|webp|mp4|webm|gif|svg|bin|f32)$", re.I)


@lru_cache(maxsize=None)
def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:24]


@lru_cache(maxsize=1)
def code_hash() -> str:
    """Everything outside the media folder that can change a frame: components, fonts, brand pictures, the versions of Remotion and Chrome."""
    h = hashlib.sha256()
    files = [p for p in (REMOTION / "src").rglob("*") if p.is_file()]
    files += [p for p in (REMOTION / "public").rglob("*") if p.is_file() and MEDIA not in p.parents]
    files += [REMOTION / n for n in ("package-lock.json", "remotion.config.ts", "pieces.mjs")]
    for p in sorted(files, key=lambda p: p.relative_to(REMOTION).as_posix()):
        data = p.read_bytes()
        if p.suffix in (".ts", ".tsx", ".json", ".mjs", ".css", ".txt"):
            data = data.replace(b"\r\n", b"\n")  # the same code on Windows and on the runner
        h.update(p.relative_to(REMOTION).as_posix().encode() + b"\0" + data + b"\0")
    return h.hexdigest()[:24]


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


@lru_cache(maxsize=None)
def tree_hash(name: str) -> str:
    """The content of a media file, of the files its JSON names, and of the siblings the code derives from its name (x.jpg -> x_bg.jpg)."""
    seen, todo = {}, [name]
    while todo:
        n = todo.pop()
        p = MEDIA / n
        if n in seen or not p.is_file():
            continue
        seen[n] = file_hash(p)
        todo += [q.name for q in MEDIA.glob(p.stem + "_*") if q.is_file()]
        if p.suffix == ".json":
            todo += [s for s in strings(json.loads(p.read_text(encoding="utf-8"))) if _FILE.match(s)]
    return hashlib.sha256(json.dumps(sorted(seen.items())).encode()).hexdigest()[:24]


def shot_key(s: dict, base: int) -> dict:
    """The shot as its frames see it: its start counted from the piece's own start, media names together with what is in the files."""
    d = {k: v for k, v in s.items() if k != "startFrame"}
    return {"start": s["startFrame"] - base, "shot": d, "files": sorted({n: tree_hash(n) for n in strings(d) if _FILE.match(n)}.items())}


def split(tl: dict) -> list[tuple[int, int]]:
    """Runs of shots [i, j): a new piece at every chapter start and, inside a chapter, once PIECE_SEC is full."""
    shots, fps = tl["shots"], tl["fps"]
    starts = {c["startFrame"] for c in tl["chapters"]}
    out, i = [], 0
    for j in range(1, len(shots)):
        here = shots[j]["startFrame"]
        if any(shots[j - 1]["startFrame"] < c <= here for c in starts) or here - shots[i]["startFrame"] >= PIECE_SEC * fps:
            out.append((i, j))
            i = j
    return out + [(i, len(shots))]


def pieces(tl: dict) -> list[dict]:
    shots, out = tl["shots"], []
    settings = {k: tl.get(k) for k in ("fps", "width", "height", "uiScale", "showCaptions", "mapStyle", "look")}
    chapter_shots = [k for k, s in enumerate(shots) if any(t.get("kind") == "chapter" for t in s["texts"])]
    for i, j in split(tl):
        first = 0 if i == 0 else shots[i]["startFrame"]
        last = (shots[j]["startFrame"] if j < len(shots) else tl["totalFrames"]) - 1
        near = shots[max(0, i - 2):min(len(shots), j + 2)]
        key = {"code": code_hash(), "options": OPTIONS, "settings": settings, "first": i == 0, "frames": last - first + 1, "shots": [shot_key(s, first) for s in near]}
        # A chapter title on a card is drawn on a later picture (moveChapters): then the shots from there on count too.
        moved = [k for k in chapter_shots if k < j and shots[k]["visual"] in CARDS]
        if moved:
            key["moved"] = [[s["visual"], s["durationFrames"], s["transitionIn"], bool(s.get("born")), bool(s.get("now")), [t for t in s["texts"] if t.get("kind") == "chapter"]] for s in shots[moved[-1]:j]]
        card = tl.get("endCard")
        if card and card["from"] <= last:
            key["endCard"] = {**card, "from": card["from"] - first}
        if tl.get("showCaptions"):
            key["words"] = [{**w, "start": w["start"] - first, "end": w["end"] - first} for w in tl["words"] if w["end"] >= first - 48 and w["start"] <= last + 48]
        out.append({"key": hashlib.sha256(json.dumps(key, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:20], "from": first, "to": last, "shots": f"{shots[i]['id']}..{shots[j - 1]['id']}"})
    assert out[0]["from"] == 0 and out[-1]["to"] == tl["totalFrames"] - 1 and all(a["to"] + 1 == b["from"] for a, b in zip(out, out[1:]))
    return out


def load(slug: str) -> dict:
    return json.loads((ROOT / "build" / slug / "timeline.json").read_text(encoding="utf-8"))


def frames_of(path: Path) -> int:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return int(r.stdout.strip().strip(",") or 0) if r.returncode == 0 else 0


def good(store: Path, p: dict) -> bool:
    f = store / f"{p['key']}.mp4"
    return f.is_file() and frames_of(f) == p["to"] - p["from"] + 1


def plan(slug: str, jobs: int, store: Path) -> None:
    ps = pieces(load(slug))
    todo = [p for p in ps if not good(store, p)]
    work: list[list[dict]] = [[] for _ in range(min(jobs, len(todo)))]
    for p in sorted(todo, key=lambda p: p["from"] - p["to"]):  # the longest first, each to the job with the least to do
        min(work, key=lambda w: sum(q["to"] - q["from"] + 1 for q in w)).append(p)
    (ROOT / "build" / slug / "pieces.json").write_text(json.dumps({"pieces": ps, "jobs": work}, indent=1) + "\n", encoding="utf-8")
    n = sum(p["to"] - p["from"] + 1 for p in todo)
    print(f"pieces: {len(ps)}, already drawn: {len(ps) - len(todo)}, to draw: {len(todo)} ({n} of {ps[-1]['to'] + 1} frames) in {len(work)} job(s)", file=sys.stderr)
    print(json.dumps(list(range(len(work)))))


def join(slug: str, store: Path) -> None:
    ps, out = pieces(load(slug)), ROOT / "build" / slug / "video.mp4"
    missing = [p for p in ps if not good(store, p)]
    if missing:
        sys.exit("join: missing or broken pieces: " + ", ".join(f"{p['key']} ({p['shots']})" for p in missing))
    lst = out.with_name("pieces.txt")
    lst.write_text("".join(f"file '{(store / (p['key'] + '.mp4')).resolve().as_posix()}'\n" for p in ps), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(out)], check=True)
    want, got = ps[-1]["to"] + 1, frames_of(out)
    if got != want:
        sys.exit(f"join: {got} frames instead of {want}")
    print(f"joined {len(ps)} pieces: {got} frames, {out.stat().st_size / 1e6:.0f} MB")


def prune(slug: str, store: Path) -> None:
    """The pieces of this film always stay; of the others the oldest go first, until the store is under STORE_GB."""
    mine = {p["key"] for p in pieces(load(slug))}
    for f in store.glob("*.part.mp4"):
        f.unlink()  # a piece whose drawing was cut off
    files = sorted(store.glob("*.mp4"), key=lambda f: f.stat().st_mtime)
    total = sum(f.stat().st_size for f in files)
    gone = 0
    for f in files:
        if total <= STORE_GB * 1e9:
            break
        if f.stem not in mine:
            total -= f.stat().st_size
            f.unlink()
            gone += 1
    print(f"store: {len(files) - gone} pieces, {total / 1e9:.2f} GB ({gone} old ones removed)")


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("what", choices=("plan", "join", "keys", "prune"))
    a.add_argument("slug")
    a.add_argument("--jobs", type=int, default=8)
    a.add_argument("--parts", default=str(ROOT / "parts"))
    o = a.parse_args()
    if o.what == "plan":
        plan(o.slug, o.jobs, Path(o.parts))
    elif o.what == "join":
        join(o.slug, Path(o.parts))
    elif o.what == "prune":
        prune(o.slug, Path(o.parts))
    else:
        for p in pieces(load(o.slug)):
            print(p["key"], p["from"], p["to"], p["shots"])


if __name__ == "__main__":
    main()
