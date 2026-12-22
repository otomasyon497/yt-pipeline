"""Render every chart of an episode as a still and put them on one sheet, to look at before a render.

The user found years written over each other under two Far West Texas charts (2020 and 2025, 2026-12-19): a true time
axis puts close years close together. ChartScene now spreads crowded labels apart; this check shows each chart fully
drawn (the last frame of its animation, reveals included) so a crowded chart is seen here, not in the finished video.

    python tools/chart_check.py far-west-texas
    -> build/chart_check/<slug>/chart_NN.jpg + sheet.jpg (two charts a row, numbered in script order)
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def charts(node, found: list) -> list:
    if isinstance(node, dict):
        if node.get("type") == "chart" and isinstance(node.get("chart"), dict):
            found.append(node["chart"])
            return found
        for v in node.values():
            charts(v, found)
    elif isinstance(node, list):
        for v in node:
            charts(v, found)
    return found


def main(slug: str) -> None:
    script = json.loads((ROOT / "episodes" / slug / "script.json").read_text(encoding="utf-8"))
    found = charts(script, [])
    if not found:
        print("no charts")
        return
    out = ROOT / "build" / "chart_check" / slug
    out.mkdir(parents=True, exist_ok=True)
    stills = []
    for i, chart in enumerate(found, 1):
        c = dict(chart)
        # Reveals are narration cues (words or frames) resolved at build time: the still shows every item at once.
        c.pop("reveal", None)
        if c.get("second"):
            c["reveal"] = [60]
        if c.get("stress"):
            c["stress"] = {**c["stress"], "at": 60}
        props = out / f"props_{i:02d}.json"
        props.write_text(json.dumps({"chart": c}), encoding="utf-8")
        dest = out / f"chart_{i:02d}.jpg"
        r = subprocess.run(
            ["npx", "remotion", "still", "src/index.ts", "ChartStill", str(dest), f"--props={props}", "--frame=399",
             "--image-format=jpeg", "--jpeg-quality=88", "--log=warn"],
            cwd=ROOT / "remotion", capture_output=True, text=True, shell=sys.platform == "win32",
        )
        props.unlink()
        if r.returncode != 0:
            sys.exit(f"chart {i}: remotion still failed:\n{(r.stdout + r.stderr)[-1500:]}")
        stills.append(dest)
        print(f"  chart {i:02d}: {c.get('type')} '{c.get('title')}' -> {dest.relative_to(ROOT)}")
    w, h = 960, 540
    cols = 2
    rows = (len(stills) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, h * rows), "black")
    for k, p in enumerate(stills):
        im = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS)
        ImageDraw.Draw(im).text((12, 8), str(k + 1), fill="yellow")
        sheet.paste(im, ((k % cols) * w, (k // cols) * h))
    sheet.save(out / "sheet.jpg", quality=88)
    print(f"sheet: {(out / 'sheet.jpg').relative_to(ROOT)} ({len(stills)} charts)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
