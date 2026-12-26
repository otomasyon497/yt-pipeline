"""Are the joins of a film drawn in pieces (pipeline/pieces.py) invisible?

    python tools/join_check.py <slug> <film.mp4> [--sheet build/joins.jpg]     (venv python; about two minutes for a film)

At every join the last frame of one piece and the first frame of the next are taken from the film and drawn once more here in one go from the
same timeline (remotion/stills.mjs, three processes). They have to be the same picture: a piece that starts a frame late, a cross-fade that was
cut off or a title that jumps shows as a low number. Needs build/<slug>/timeline.json and the episode's pictures in remotion/public/media.
A preview timeline (YTP_PREVIEW=1) has plainly enlarged old photographs: those come out a little lower, look at the sheet.
"""
import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import uniform_filter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import pieces  # noqa: E402

LOW = 0.90


def grey(p: Path) -> np.ndarray:
    return np.asarray(Image.open(p).convert("L").resize((960, 540), Image.LANCZOS), dtype=np.float32)


def ssim(a: np.ndarray, b: np.ndarray, n: int = 8) -> float:
    f = lambda x: uniform_filter(x, n)
    ma, mb = f(a), f(b)
    va, vb, cov = f(a * a) - ma * ma, f(b * b) - mb * mb, f(a * b) - ma * mb
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    return float((((2 * ma * mb + c1) * (2 * cov + c2)) / ((ma * ma + mb * mb + c1) * (va + vb + c2))).mean())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("film", type=Path)
    ap.add_argument("--sheet", type=Path)
    a = ap.parse_args()
    tl = pieces.load(a.slug)
    fps, ps = tl["fps"], pieces.pieces(tl)
    have = pieces.frames_of(a.film)
    print(f"{len(ps)} pieces, {len(ps) - 1} joins; film {have} frames, timeline {tl['totalFrames']}")
    frames = [f for p in ps[:-1] for f in (p["to"], p["to"] + 1)]
    out = ROOT / "build" / f"joins_{a.slug}"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.rglob("frame_*.jpg"):
        old.unlink()
    (out / "film").mkdir(exist_ok=True)

    def take(f: int) -> None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(f - 0.5) / fps:.5f}", "-i", str(a.film), "-frames:v", "1", "-q:v", "2",
                        str(out / "film" / f"frame_{f:05d}.jpg")], check=True)

    def draw(k: int) -> None:
        part = frames[2 * (len(ps) - 1) * k // 3 // 2 * 2:2 * (len(ps) - 1) * (k + 1) // 3 // 2 * 2]
        if part:
            subprocess.run(["node", "stills.mjs", str(ROOT / "build" / a.slug / "timeline.json"), str(out / f"new{k}"), ",".join(map(str, part))],
                           cwd=ROOT / "remotion", check=True, stdout=subprocess.DEVNULL)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(take, frames))
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(draw, range(3)))
    new = {int(p.stem.split("_")[1]): p for p in out.glob("new*/frame_*.jpg")}
    rows, low = [], 0
    for p, q in zip(ps, ps[1:]):
        vals = [ssim(grey(out / "film" / f"frame_{f:05d}.jpg"), grey(new[f])) for f in (p["to"], q["from"])]
        rows.append((p["to"], vals))
        low += min(vals) < LOW
        t = q["from"] / fps
        print(f"  {int(t // 60)}:{t % 60:04.1f}  last {vals[0]:.3f}  first {vals[1]:.3f}  {p['shots'].split('..')[-1]} | {q['shots'].split('..')[0]}{'   <- look at it' if min(vals) < LOW else ''}")
    if a.sheet:
        w, h = 384, 216
        s = Image.new("RGB", (4 * w, h * len(rows)))
        d = ImageDraw.Draw(s)
        for i, (f, vals) in enumerate(rows):
            for j, src in enumerate((out / "film" / f"frame_{f:05d}.jpg", new[f], out / "film" / f"frame_{f + 1:05d}.jpg", new[f + 1])):
                s.paste(Image.open(src).convert("RGB").resize((w, h)), (j * w, i * h))
            d.text((4, i * h + 4), f"{f / fps:.1f}s film | drawn | film | drawn  {vals[0]:.3f} {vals[1]:.3f}", fill=(255, 255, 0))
        s.save(a.sheet, quality=85)
    print(f"{'ALL JOINS CLEAN' if not low and have == tl['totalFrames'] else f'{low} join(s) to look at' + ('' if have == tl['totalFrames'] else '; FRAME COUNT DIFFERS')}")
    sys.exit(1 if low or have != tl["totalFrames"] else 0)


if __name__ == "__main__":
    main()
