"""The picture behind cover C: the three townships and New York City cut out of the same kind of satellite picture (Landsat, 2024), at the same scale.
venv python episodes/new-jersey-pines/media/make_compare_cover.py"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import shape
from shapely.ops import unary_union

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "tools")]
import cover_photo  # noqa: E402
import landsat  # noqa: E402

W, H, K = 1920, 1080, 2
KM = 13.2  # px per km on the 1920-px picture


def my(lat):
    return (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2


def cut(geom, name, when, colour):
    """The land inside the outline, KM px per km, on a transparent ground with a coloured rim."""
    x0, y0, x1, y1 = geom.bounds
    pad = 0.02
    x0, x1, y0, y1 = x0 - pad, x1 + pad, y0 - pad, y1 + pad
    lat = (y0 + y1) / 2
    w = round((x1 - x0) * 111.32 * math.cos(math.radians(lat)) * KM)
    ux0, ux1, uy0, uy1 = (x0 + 180) / 360, (x1 + 180) / 360, my(y1), my(y0)
    f = ROOT / "build" / "njp" / "landsat" / f"cover_{name}.webp"
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        print(name, {k: v for k, v in (landsat.mosaic((ux0, uy0, ux1, uy1), w, f, when) or {}).items() if k == "dates"})
    im = Image.open(f).convert("RGB")
    a = np.asarray(im, np.float32)
    lo, hi = np.percentile(a, (1, 99.3), axis=(0, 1))
    a = (np.clip((a - lo.mean()) / (hi.mean() - lo.mean()), 0, 1) ** 0.8 * 255).astype(np.uint8)
    im = Image.fromarray(a)
    mask = Image.new("L", (im.width * K, im.height * K))
    d = ImageDraw.Draw(mask)
    rim = Image.new("L", mask.size)
    r = ImageDraw.Draw(rim)
    for p in getattr(geom, "geoms", [geom]):
        q = [((lon + 180) / 360, my(la)) for lon, la in p.exterior.coords]
        q = [((x - ux0) / (ux1 - ux0) * mask.width, (y - uy0) / (uy1 - uy0) * mask.height) for x, y in q]
        d.polygon(q, fill=255)
        r.line(q + q[:1], fill=255, width=10 * K, joint="curve")
    mask, rim = mask.resize(im.size, Image.LANCZOS), rim.resize(im.size, Image.LANCZOS)
    out = Image.new("RGBA", im.size)
    out.paste(im, (0, 0), mask)
    out.paste(Image.new("RGB", im.size, colour), (0, 0), rim)
    return out


def main():
    three = unary_union([shape(f["geometry"]) for f in json.loads((HERE.parent / "geo" / "region.geojson").read_text(encoding="utf-8"))["features"]])
    ny = unary_union([shape(f["geometry"]) for f in json.loads((HERE.parent / "geo" / "nyc_land.geojson").read_text(encoding="utf-8"))["features"]])
    a, b = cut(three, "three", "2024-06-01/2024-10-10", (255, 60, 48)), cut(ny, "nyc", "2024-06-01/2024-10-10", (255, 255, 255))
    print(a.size, b.size)
    ground = Image.new("RGB", (W, H), (13, 24, 46))
    glow = Image.new("L", (W, H))
    ImageDraw.Draw(glow).ellipse([W * 0.1, H * 0.15, W * 0.9, H * 1.05], fill=120)
    ground = Image.composite(Image.new("RGB", (W, H), (38, 66, 112)), ground, glow.filter(ImageFilter.GaussianBlur(190)))
    for im, (cx, cy) in ((a, (0.27, 0.535)), (b, (0.735, 0.55))):
        x, y = round(cx * W - im.width / 2), round(cy * H - im.height / 2)
        sh = Image.new("L", (W, H))
        sh.paste(im.getchannel("A").point(lambda v: v * 0.7), (x + 10, y + 16))
        ground.paste(Image.new("RGB", (W, H), (2, 4, 10)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
        ground.paste(im, (x, y), im)
    d = ImageDraw.Draw(ground)
    f = cover_photo.font(168)
    for text, x, y, font, colour in (("8.6 MILLION", 0.735, 0.055, f, (255, 255, 255)), ("NEW YORK CITY", 0.735, 0.885, cover_photo.font(78), (255, 255, 255))):
        s = round(font.size * 0.075)
        d.text((x * W - d.textlength(text, font=font) / 2, y * H), text, font=font, fill=colour, stroke_width=s, stroke_fill=(8, 8, 10))
    ground.save(HERE / "compare_cover.jpg", quality=93)
    (HERE / "compare_cover.json").write_text(json.dumps({"licence": "public domain", "credit": "Satellite pictures: Landsat 8/9, USGS/NASA, 2024 (public domain); outlines: U.S. Census Bureau; drawing: Ink & Orbit"}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
