"""Second round of relaunch channel art (2026-12-06; the user did not like the map-dots version).

Banners 2560x1440 (text inside the 1546x423 centre safe area) and profiles 800x800:
  banner_v2_road    the Loneliest Road photo, navy gradient from the left, title + channel name
  banner_v3_ink     cream paper, North America drawn as a navy ink outline, an amber orbit arc
  banner_v4_desert  the Alvord Desert photo, centred title on a dark band
  profile_v2_mono   "I&O" monogram on navy with an amber orbit and a red satellite dot
  profile_v3_paper  the same monogram, navy ink on cream
  profile_v4_road   the road photo in a circle with the monogram
Photos come from Wikimedia Commons through pipeline/commons.py (licence-checked); their credits are printed.
Usage: python tools/channel_art_v2.py <out_dir>
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import commons  # noqa: E402
import geo  # noqa: E402
from channel_art_na import land_layer  # noqa: E402,F401  (kept for parity; the ink banner draws outlines itself)

NAVY, CREAM, AMBER, RED, INK = (11, 15, 26), (244, 241, 234), (245, 166, 35), (232, 36, 30), (24, 32, 52)
ANTON = str(Path(__file__).parent / "assets" / "Anton-Regular.ttf")
ROAD = "File:Us Route 50 The Loneliest Road In America (225539129).jpeg"
DESERT = "File:Alvord Desert (21987528533).jpg"
BW, BH = 2560, 1440
SAFE = ((BW - 1546) // 2, (BH - 423) // 2)


def photo(title: str, w: int, h: int, focus=(0.5, 0.5)) -> Image.Image:
    path, credit = commons.fetch(title)
    print(f"  photo: {title} -- {credit}")
    img = Image.open(path).convert("RGB")
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = min(max(int(focus[0] * img.width - w / 2), 0), img.width - w)
    y = min(max(int(focus[1] * img.height - h / 2), 0), img.height - h)
    img = img.crop((x, y, x + w, y + h))
    img = ImageEnhance.Color(img).enhance(1.2)
    return ImageEnhance.Contrast(img).enhance(1.08)


def title_block(d: ImageDraw.ImageDraw, x: int, y: int, ink=CREAM, accent=AMBER, sub="NEW VIDEO EVERY SUNDAY") -> None:
    f0, f1, f2 = ImageFont.truetype(ANTON, 46), ImageFont.truetype(ANTON, 118), ImageFont.truetype(ANTON, 44)
    d.text((x, y), "INK & ORBIT", font=f0, fill=accent)
    d.text((x, y + 58), "WHY ALMOST NOBODY", font=f1, fill=ink)
    d.text((x, y + 196), "LIVES HERE", font=f1, fill=ink)
    d.rectangle([x, y + 342, x + 420, y + 352], fill=accent)
    d.text((x, y + 368), sub, font=f2, fill=accent)


def banner_road() -> Image.Image:
    img = photo(ROAD, BW, BH, (0.5, 0.55))
    grad = Image.linear_gradient("L").rotate(90).resize((BW, BH))  # left dark -> right clear
    grad = grad.point(lambda v: int(255 - v * 0.95))
    img = Image.composite(Image.new("RGB", (BW, BH), NAVY), img, grad.point(lambda v: int(v * 0.92)))
    title_block(ImageDraw.Draw(img), SAFE[0] + 10, SAFE[1] - 6)
    return img


def banner_ink() -> Image.Image:
    img = Image.new("RGB", (BW, BH), CREAM)
    d = ImageDraw.Draw(img)
    from shapely.geometry import box
    bounds = (-135, 14, -50, 70)
    x0, x1, y0 = float(geo.mx(bounds[0])), float(geo.mx(bounds[2])), float(geo.my(bounds[3]))
    sc = 1500 / (x1 - x0)
    ox, oy = 1250, 1250 - int((float(geo.my(bounds[1])) - y0) * sc)
    for c in ("USA", "CAN", "MEX"):
        g = geo.country_geom(c, "50m").intersection(box(*bounds))
        for p in getattr(g, "geoms", [g]):
            if p.geom_type != "Polygon" or p.area < 0.3:
                continue
            pts = [((float(geo.mx(lo)) - x0) * sc + ox, (float(geo.my(la)) - y0) * sc + oy) for lo, la in p.exterior.coords]
            d.line(pts + pts[:1], fill=INK, width=4, joint="curve")
    # the amber orbit: an ellipse arc sweeping over the continent, a small satellite on it
    cx, cy, rx, ry = 1900, 640, 760, 260
    d.arc([cx - rx, cy - ry, cx + rx, cy + ry], start=190, end=350, fill=AMBER, width=10)
    a = math.radians(300)
    sx, sy = cx + rx * math.cos(a), cy + ry * math.sin(a)
    d.ellipse([sx - 16, sy - 16, sx + 16, sy + 16], fill=RED, outline=INK, width=4)
    title_block(d, SAFE[0] + 10, SAFE[1] - 6, ink=INK, accent=(206, 120, 10))
    return img


def banner_desert() -> Image.Image:
    img = photo(DESERT, BW, BH, (0.5, 0.5))
    band = Image.new("L", (BW, BH), 0)
    ImageDraw.Draw(band).rectangle([0, SAFE[1] - 20, BW, SAFE[1] + 443], fill=170)
    band = band.filter(ImageFilter.GaussianBlur(40))
    img = Image.composite(Image.new("RGB", (BW, BH), NAVY), img, band)
    d = ImageDraw.Draw(img)
    f0, f1, f2 = ImageFont.truetype(ANTON, 46), ImageFont.truetype(ANTON, 150), ImageFont.truetype(ANTON, 44)
    for text, f, y, col in (("INK & ORBIT", f0, SAFE[1] + 10, AMBER), ("WHY ALMOST NOBODY LIVES HERE", f1, SAFE[1] + 80, CREAM),
                            ("NEW VIDEO EVERY SUNDAY", f2, SAFE[1] + 300, AMBER)):
        w = d.textbbox((0, 0), text, font=f)[2]
        d.text(((BW - w) // 2, y), text, font=f, fill=col)
    return img


def monogram(bg, ink, ring, dot=RED, base: Image.Image | None = None) -> Image.Image:
    S = 1600
    img = base.resize((S, S)) if base else Image.new("RGB", (S, S), bg)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(ANTON, 430)
    w, h = d.textbbox((0, 0), "I&O", font=f)[2:]
    d.text(((S - w) // 2, (S - h) // 2 - 70), "I&O", font=f, fill=ink, stroke_width=10 if base else 0, stroke_fill=NAVY)
    # orbit: a tilted ellipse around the letters with the satellite dot
    orbit = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(orbit)
    od.ellipse([170, 560, S - 170, S - 560], outline=ring, width=34)
    od.ellipse([S - 260, 700, S - 140, 820], fill=dot, outline=NAVY, width=10)
    orbit = orbit.rotate(-18, resample=Image.BICUBIC)
    img.paste(orbit, (0, 0), orbit)
    return img.resize((800, 800), Image.LANCZOS)


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    banner_road().save(out / "banner_v2_road.jpg", quality=93)
    banner_ink().save(out / "banner_v3_ink.png")
    banner_desert().save(out / "banner_v4_desert.jpg", quality=93)
    monogram(NAVY, CREAM, AMBER).save(out / "profile_v2_mono.png")
    monogram(CREAM, INK, (206, 120, 10)).save(out / "profile_v3_paper.png")
    road = photo(ROAD, 1600, 1600, (0.5, 0.6))
    road = Image.blend(road, Image.new("RGB", road.size, NAVY), 0.35)
    monogram(NAVY, CREAM, AMBER, base=road).save(out / "profile_v4_road.png")
    print(f"written to {out}")


if __name__ == "__main__":
    main()
