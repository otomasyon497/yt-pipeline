"""Pre-render sharpness check of close satellite map stops (rendered stills, not plans).

    python tools/map_sharpness.py build/<slug>/mapcheck.json build/<slug>/mapcheck

Input: the stills that `node remotion/stills.mjs` rendered for the frames `python pipeline/run.py mapcheck <slug>`
listed (frame_00000.jpg names). For each still, the "detail ratio" is the edge strength at full size divided by the
edge strength at half size, measured in the middle of the frame (title, locator and caption bands left out). A sharp
picture keeps most of its edges at full size; an image stretched several times does not.

Calibrated 2026-12-11 on New Mexico's Abiquiú block: the NAIP photograph on screen 0.82-0.83; the WorldCover composite
that covered it by mistake 0.42-0.47 (video frames of New Mexico 5:00-5:07 and Texas 10:52: 0.40-0.50).
Below FAIL the render stops (exit 1): the user must never be the one who finds a blurry map.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageFilter, ImageStat

FAIL = 0.55
NOTE = 0.65
MATCH = 0.8  # a frame at least this share of its own image's score shows that image faithfully
BOX = (0.0, 0.18, 0.78, 0.84)  # left, top, right, bottom as shares of the frame: no title tag, locator or captions


def _detail(g: Image.Image) -> float:
    def edges(width: int) -> float:
        t = g.resize((width, max(1, round(g.height * width / g.width))), Image.LANCZOS)
        return ImageStat.Stat(t.filter(ImageFilter.FIND_EDGES)).mean[0]

    half = edges(g.width // 2)
    return edges(g.width) / half if half > 0 else 0.0


def detail(path: Path) -> float:
    g = Image.open(path).convert("L")
    w, h = g.size
    return _detail(g.crop((round(BOX[0] * w), round(BOX[1] * h), round(BOX[2] * w), round(BOX[3] * h))))


def source_detail(src: dict) -> float:
    """The same measure on the top image itself, cut to the measured part of the frame and sized like it. Flat land
    (Texas fields) scores low even when sharp; a frame far below its own image is a render fault (2026-12-12)."""
    img = Image.open(src["file"]).convert("L")
    (x0, y0, x1, y1), (cx, cy, cw) = src["box"], src["cam"]
    ch = cw * 9 / 16
    fx = lambda u: (u - x0) / (x1 - x0) * img.width
    fy = lambda v: (v - y0) / (y1 - y0) * img.height
    crop = img.crop((round(fx(cx - cw / 2 + BOX[0] * cw)), round(fy(cy - ch / 2 + BOX[1] * ch)),
                     round(fx(cx - cw / 2 + BOX[2] * cw)), round(fy(cy - ch / 2 + BOX[3] * ch))))
    return _detail(crop.resize((round((BOX[2] - BOX[0]) * 1920), round((BOX[3] - BOX[1]) * 1080)), Image.LANCZOS))


def main() -> None:
    items = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    stills = Path(sys.argv[2])
    if not items:
        print("map sharpness: no close satellite stops")
        return
    bad, notes = [], []
    for it in items:
        p = stills / f"frame_{it['frame']:05d}.jpg"
        if not p.exists():
            bad.append(f"{it['label']}: still missing ({p.name})")
            continue
        d = detail(p)
        line = f"{it['label']}: detail {d:.2f}"
        if d < FAIL and it.get("source"):  # the top image at its own scale (run.py mapcheck): is the frame as sharp as it?
            sd = source_detail(it["source"])
            if d >= MATCH * sd:
                notes.append(f"{line} (source limit: {it['source']['what']}; the image itself {sd:.2f})")
            else:
                bad.append(f"{line} (softer than its own image, {sd:.2f}: drawn under another image or stretched?)")
        elif d < FAIL:
            bad.append(line)
        elif d < NOTE:
            notes.append(line)
        print(f"  {line}")
    for line in notes:
        print(f"  note (soft, check it): {line}")
    if bad:
        print(f"FIX: {len(bad)} close map stop(s) look blurry (detail < {FAIL}):\n  " + "\n  ".join(bad))
        print("The sharp image is missing or covered: check the block's rasters (pipeline/maps.py) and their order "
              "(remotion/src/map/MapBlock.tsx), or widen the view.")
        sys.exit(1)
    print(f"map sharpness OK: {len(items)} close satellite stops, {len(notes)} soft note(s)")


if __name__ == "__main__":
    main()
