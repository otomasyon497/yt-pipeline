"""The night photograph behind cover A: New York's and Philadelphia's lights with the dark hole between them (NASA ISS024-E-16051, laid on the map by
geo/make_night_photo.py).  venv python episodes/new-jersey-pines/media/make_night_cover.py"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
GEO = HERE.parent / "geo"
LON, LAT, SPAN = -74.255, 39.965, 3.25
W, H = 1920, 1080


def my(lat):
    return (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2


def main():
    j = json.loads((GEO / "night_photo.json").read_text(encoding="utf-8"))
    im = Image.open(GEO / "night_photo.webp").convert("RGB")
    k = im.width / (j["x1"] - j["x0"])
    cx, cy, w = (LON + 180) / 360, my(LAT), SPAN / 360
    h = w * H / W
    box = [(cx - w / 2 - j["x0"]) * k, (cy - h / 2 - j["y0"]) * k, (cx + w / 2 - j["x0"]) * k, (cy + h / 2 - j["y0"]) * k]
    a = np.asarray(im.resize((W, H), Image.LANCZOS, box=box), np.float32) / 255
    glow = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    a = np.clip(a * 1.5 + glow * 0.9, 0, 1) ** 0.82
    a = 1 - (1 - a) * (1 - np.array([10, 18, 44], np.float32) / 255)  # the night is deep blue, not black
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    big = Image.new("L", (W * 2, H * 2))
    x, y = ((-74.53 + 180) / 360 - cx) / w * W + W / 2, (my(39.79) - cy) / w * W + H / 2
    r = 0.33 / SPAN * W
    ImageDraw.Draw(big).ellipse([(x - r) * 2, (y - r * 0.96) * 2, (x + r) * 2, (y + r * 0.96) * 2], outline=255, width=30)
    ring = big.resize((W, H), Image.LANCZOS)
    out.paste(Image.new("RGB", (W, H), (120, 0, 0)), (0, 0), ring.filter(ImageFilter.GaussianBlur(16)))
    out.paste(Image.new("RGB", (W, H), (255, 48, 40)), (0, 0), ring)
    out.save(HERE / "night_cover.jpg", quality=93)
    print("ring at", round(x), round(y), round(r))


if __name__ == "__main__":
    main()
