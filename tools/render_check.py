"""Measure a finished render before the user watches it (about 20 s for 17 minutes of video).

    python tools/render_check.py <slug> [--maps]
    python tools/render_check.py --video x.mp4 --timeline timeline.json [--maps]

Salton Sea, 2026-12-22: the user saw pictures standing still at 1:34 and 2:22 and heard one swallowed phrase at 15:00.
Each of these can be measured:
  still    4 s or more without movement (ffmpeg freezedetect)
  holes    the sound under HOLE dB for a moment inside the narration (music gone while the voice pauses)
  quiet    the loudest of three words more than QUIET dB under the words within 4 s around them (a swallowed phrase)
  loudness integrated level and true peak
  --maps   the last clear frame of every map on contact sheets: names lost, cut by the edge, or lying across a line
Exit code 1 when something needs a look.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

FPS, RATE = 24, 16000
STILL, HOLE, QUIET = 4.0, -50.0, -6.5  # "and it might" of Salton Sea (15:00, heard by the user) measured -8.3, the next phrase -2.2
SOUNDING = -42.0  # dB: under it a word's time holds only the music and the pause
LOUD = {"lufs": r"I:\s+(-?[\d.]+) LUFS", "peak": r"Peak:\s+(-?[\d.]+) dBFS"}
VIDEOS = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Videos" / "yt-pipeline"


def clock(t: float) -> str:
    return f"{int(t) // 60}:{t % 60:04.1f}"


def ff(args: list) -> str:
    """ffmpeg's own report (its filters write there)."""
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args, "-f", "null", "-"], capture_output=True, text=True,
                          errors="replace").stderr


def still(video: str, dur: float) -> list:
    n = 4
    step = dur / n

    def part(k: int) -> list:
        a = max(0.0, k * step - 5)
        e = ff(["-ss", str(a), "-t", str(step + 10), "-i", video, "-an", "-vf",
                f"scale=960:-2,freezedetect=n=0.0008:d={STILL:g}"])
        start = [a + float(x) for x in re.findall(r"freeze_start: ([\d.]+)", e)]
        length = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", e)]
        return [(round(s, 1), length[i] if i < len(length) else None) for i, s in enumerate(start)]

    with ThreadPoolExecutor(n) as ex:
        return sorted({x for p in ex.map(part, range(n)) for x in p}, key=lambda x: x[0])


def sound(video: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", video, "-vn", "-ac", "1", "-ar", str(RATE),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def holes(x: np.ndarray, first: float, last: float) -> list:
    """(time, dB, seconds) of every dip under HOLE between the first and the last word, 0.25-s windows."""
    hop, win = RATE // 20, RATE // 4
    c = np.concatenate([[0.0], np.cumsum(x ** 2)])
    n = (len(x) - win) // hop
    k = np.arange(n) * hop
    db = 10 * np.log10((c[k + win] - c[k]) / win + 1e-12)
    t = (k + win / 2) / RATE
    low = np.where((db < HOLE) & (t > first) & (t < last))[0]
    out = []
    for run in np.split(low, np.where(np.diff(low) > 1)[0] + 1) if len(low) else []:
        if len(run) * hop / RATE >= 0.2:  # shorter ones are the plain pause between two sentences
            out.append((float(t[run[np.argmin(db[run])]]), float(db[run].min()), len(run) * hop / RATE))
    return out


def quiet(x: np.ndarray, words: list) -> list:
    """(dB against its surroundings, time, text) of every run of three words, quietest first. The loudest word of the run
    counts: "at the bank" has two weak words and one at full level, and nobody misses it; a swallowed phrase has none."""
    s = np.array([w["start"] / FPS for w in words])
    e = np.array([max(w["end"], w["start"] + 2) / FPS for w in words])
    # Only the sounding part of a word counts: "bank." at 5:46 of Eastern Montana was given 0.4 s of the pause after it, and
    # a phrase at its normal level was reported 10 dB down (2026-12-23).
    hop = RATE // 100
    p = (x[: len(x) // hop * hop].reshape(-1, hop) ** 2).mean(1)
    on = p > 10 ** (SOUNDING / 10)
    ce, ct = (np.concatenate([[0.0], np.cumsum(v)]) for v in (p * on * hop, on / 100.0))
    at = lambda t: np.clip((t * 100).astype(int), 0, len(p))
    word_e, word_t = ce[at(e)] - ce[at(s)], ct[at(e)] - ct[at(s)]
    level = np.where(word_t > 0.03, word_e / np.maximum(word_t, 1e-6), 1e-9)
    energy, spent = (np.concatenate([[0.0], np.cumsum(v)]) for v in (word_e, word_t))
    out = []
    for i in range(len(words) - 2):
        if s[i + 2] - s[i] > 2.0:
            continue
        a, b = np.searchsorted(s, s[i] - 4), np.searchsorted(s, e[i + 2] + 4)
        own_e, own_t = energy[i + 3] - energy[i], spent[i + 3] - spent[i]
        rest_e, rest_t = energy[b] - energy[a] - own_e, spent[b] - spent[a] - own_t
        if rest_t > 1:
            out.append((10 * np.log10(level[i:i + 3].max() / (rest_e / rest_t)), float(s[i]), " ".join(w["text"] for w in words[i:i + 3])))
    return sorted(out)


def maps(video: str, shots: list, out: Path, cols: int = 5, w: int = 400) -> list:
    """Contact sheets of every map 14 frames before its cut (later frames are inside the crossfade)."""
    from PIL import Image, ImageDraw
    out.mkdir(parents=True, exist_ok=True)
    todo = [(u["id"], u["startFrame"] + max(1, u["durationFrames"] - 14)) for u in shots if u["visual"] == "map"]

    def grab(m: tuple) -> Path:
        p = out / f"map_{m[1]:05d}.jpg"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{m[1] / FPS:.3f}", "-i", video, "-frames:v", "1", "-vf",
                        f"scale={w}:-2", "-q:v", "3", str(p)], check=True)
        return p

    with ThreadPoolExecutor(4) as ex:
        got = list(ex.map(grab, todo))
    h, per, sheets = round(w * 9 / 16), cols * 6, []
    for k in range(0, len(got), per):
        part = got[k:k + per]
        sheet = Image.new("RGB", (cols * (w + 4), -(-len(part) // cols) * (h + 4)))
        for i, p in enumerate(part):
            im = Image.open(p)
            name, f = todo[k + i]
            ImageDraw.Draw(im).text((4, h - 14), f"{name} {clock(f / FPS)}", fill="yellow")
            sheet.paste(im, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
        sheets.append(out / f"maps_{k // per + 1}.jpg")
        sheet.save(sheets[-1], quality=86)
    for p in got:
        try:
            p.unlink()
        except PermissionError:  # something on the PC still reads it: it goes with the next check
            pass
    return sheets


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--video")
    ap.add_argument("--timeline")
    ap.add_argument("--maps", action="store_true")
    a = ap.parse_args()
    if not a.slug and not (a.video and a.timeline):
        ap.error("give a slug, or --video and --timeline")
    video = a.video or str(VIDEOS / a.slug / f"{a.slug}.mp4")
    tl = json.loads(Path(a.timeline or VIDEOS / a.slug / "timeline.json").read_text(encoding="utf-8"))
    words = tl["words"]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                               capture_output=True, text=True, check=True).stdout)
    with ThreadPoolExecutor(3) as ex:
        fr, au, lo = ex.submit(still, video, dur), ex.submit(sound, video), ex.submit(
            ff, ["-i", video, "-vn", "-af", "ebur128=peak=true"])
        frozen, x, loud = fr.result(), au.result(), lo.result()
    gone = holes(x, words[0]["start"] / FPS, words[-1]["end"] / FPS)
    runs = quiet(x, words)
    low = [r for r in runs if r[0] < QUIET]
    level = {k: (re.findall(pat, loud) or ["?"])[-1] for k, pat in LOUD.items()}
    print(f"length {clock(dur)}, loudness {level['lufs']} LUFS, true peak {level['peak']} dBFS")
    print(f"still {STILL:g} s or more: {len(frozen)}", ", ".join(f"{clock(s)} ({d or 0:.0f} s)" for s, d in frozen))
    print(f"holes under {HOLE:g} dB: {len(gone)}", ", ".join(f"{clock(t)} ({d:.0f} dB, {n:.2f} s)" for t, d, n in gone[:12]))
    print(f"phrases under {QUIET:g} dB: {len(low)}", "; ".join(f"{clock(t)} {w!r} {d:.1f}" for d, t, w in low[:12]))
    print("   quietest: " + "; ".join(f"{clock(t)} {w!r} {d:.1f}" for d, t, w in runs[:5]))
    if a.maps:
        for p in maps(video, tl["shots"], Path(video).parent / "check"):
            print("maps:", p)
    bad = len(frozen) + len(gone) + len(low)
    print("OK" if not bad else f"LOOK: {bad} place(s) above")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
