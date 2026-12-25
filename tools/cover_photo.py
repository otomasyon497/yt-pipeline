"""Photo covers with huge outlined words, the "95% OF URUGUAY IS EMPTY" grammar (thumbnail study 2026-11-19).

    %USERPROFILE%\\.yt-pipeline\\venv\\Scripts\\python.exe tools/cover_photo.py <slug> [--out x.jpg]   # episodes/<slug>/cover_photo.json

A bright, licence-checked photo of the place (Commons PD / CC0 / CC BY, through pipeline/commons.py) fills the frame,
lifted in colour; 2-4 short lines of heavy type sit on the clear side, white with one accent colour, a thick black
outline and a soft shadow, and an optional red underline under the last line. The words must be something the video
shows (see the cover-map skill: honest covers).

cover_photo.json:
    {"photo": "File:....jpg", "focus": [0.62, 0.55],          # point of the photo kept in frame when cropping to 16:9
     "zoom": 1.0,
     "lines": [{"t": "26% OF IT", "color": "white"}, {"t": "IS BELOW", "color": "yellow"}, {"t": "THE SEA", "color": "white"}],
     "text_at": [0.04, 0.05], "text_size": 150, "underline": true, "align": "left"}

Instead of "photo", "relief": {"lon": -80.2, "lat": 38.9, "span": 8.5, "admin1": "West Virginia"} draws the ground itself
(USGS 3DEP heights, US only) with that state in red: one of the three A/B covers may be such a map (user, 2026-12-13).
"map": {...} draws the map of tools/cover_map.py (its fields without "text"; "base": "satellite"), a region in red with the arrow, under the same words.
"""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import commons  # noqa: E402

W, H, SS = 1280, 720, 2
FONTS = [Path(__file__).parent / "assets" / "Anton-Regular.ttf", Path("C:/Windows/Fonts/impact.ttf"),
         Path(__file__).parent / "assets" / "BebasNeue-Regular.ttf"]
COLORS = {"white": (255, 255, 255), "yellow": (255, 214, 10), "red": (232, 36, 30), "amber": (245, 166, 35)}
# Brand (overhaul 2026-12-06, docs/io-overhaul-plan.md): navy 60 / cream 30 / amber 10, as remotion/src/theme.ts.
NAVY, CREAM, AMBER = (11, 15, 26), (244, 241, 234), (245, 166, 35)


def place_tag(img: Image.Image, text: str) -> None:
    """Fixed place label: amber box, navy capitals, bottom-LEFT (bottom-right stays free for the duration badge)."""
    f = font(64 * SS)
    d = ImageDraw.Draw(img)
    bb = f.getbbox(text)
    pad_x, pad_y = 22 * SS, 14 * SS
    x, y = 40 * SS, H * SS - 40 * SS - (bb[3] - bb[1]) - 2 * pad_y
    d.rectangle([x, y, x + bb[2] + 2 * pad_x, y + (bb[3] - bb[1]) + 2 * pad_y], fill=AMBER, outline=NAVY, width=5 * SS)
    d.text((x + pad_x, y + pad_y - bb[1]), text, font=f, fill=NAVY)


def area(spec: dict):
    """The subject's outline: "admin1" (a state) or "file" (a GeoJSON in the repo, e.g. episodes/<slug>/geo/region7.geojson)."""
    import geo
    if spec.get("file"):
        import json
        from shapely.geometry import shape
        from shapely.ops import unary_union
        data = json.loads((Path(__file__).resolve().parents[1] / spec["file"]).read_text(encoding="utf-8"))
        return unary_union([shape(f["geometry"]) for f in data["features"]])
    hit = geo.admin1(spec["admin1"]) if spec.get("admin1") else None
    return hit[1] if hit else None


def locator(img: Image.Image, spec: dict) -> None:
    """North America locator inset, top-right: cream land on navy, the subject in red (admin-1 name or lon/lat)."""
    import geo
    from shapely.geometry import box
    clip = box(*spec.get("bounds", (-135, 18, -55, 60)))  # lon/lat; default: the US, southern Canada, northern Mexico
    land = [geo.country_geom(c, "50m").intersection(clip) for c in ("USA", "CAN", "MEX")]
    bx0, by0, bx1, by1 = clip.bounds
    x0, x1 = float(geo.mx(bx0)), float(geo.mx(bx1))
    y0, y1 = float(geo.my(by1)), float(geo.my(by0))
    size = 300 * SS
    sx = size / (x1 - x0)
    hgt = int((y1 - y0) * sx)
    inset = Image.new("RGB", (size, hgt), NAVY)
    d = ImageDraw.Draw(inset)

    def polys(g):
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon":
                yield [((float(geo.mx(lo)) - x0) * sx, (float(geo.my(la)) - y0) * sx) for lo, la in p.exterior.coords]
    for g in land:
        for pts in polys(g):
            d.polygon(pts, fill=CREAM)
    if (g := area(spec)) is not None:
        for pts in polys(g):
            d.polygon(pts, fill=COLORS["red"])
    if spec.get("lonlat"):
        lo, la = spec["lonlat"]
        cx, cy = (float(geo.mx(lo)) - x0) * sx, (float(geo.my(la)) - y0) * sx
        r = 13 * SS
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=COLORS["red"], outline=NAVY, width=3 * SS)
    border = 6 * SS
    framed = Image.new("RGB", (size + 2 * border, hgt + 2 * border), AMBER)
    framed.paste(inset, (border, border))
    img.paste(framed, (W * SS - framed.width - 36 * SS, 36 * SS))
VIDEOS = Path.home() / "Videos" / "yt-pipeline"


def font(size: int) -> ImageFont.FreeTypeFont:
    for f in FONTS:
        if f.exists():
            return ImageFont.truetype(str(f), size)
    raise SystemExit("no heavy font found (Anton / Impact / Bebas)")


def frame(img: Image.Image, focus, zoom: float) -> Image.Image:
    w, h = W * SS, H * SS
    s = max(w / img.width, h / img.height) * zoom
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = min(max(int(focus[0] * img.width - w / 2), 0), img.width - w)
    y = min(max(int(focus[1] * img.height - h / 2), 0), img.height - h)
    return img.crop((x, y, x + w, y + h))


def relief(spec: dict) -> Image.Image:
    """The ground around (lon, lat) from 3DEP heights, the admin-1 subject in red with a cream border."""
    import dem
    import geo
    import numpy as np
    import terrain
    w, h = W * SS, H * SS
    x, y, span = float(geo.mx(spec["lon"])), float(geo.my(spec["lat"])), spec["span"] / 360
    box = (x - span / 2, y - span * h / w / 2, x + span / 2, y + span * h / w / 2)
    z = dem.fetch_merc(box, w, h)
    ground = span * 40075016.686 * np.cos(np.radians(spec["lat"])) / w
    light = terrain.shade(z, box, terrain.exaggeration(ground) * spec.get("lift", 1.5))[..., None]
    rgb = terrain.colour(z)
    if spec.get("sea"):  # a coast: the open water in dark blue (the height colours would paint it as green lowland)
        sea = Image.new("L", (w, h), 255)
        sd = ImageDraw.Draw(sea)
        for c in ("USA", "CAN", "MEX"):
            land = geo.country_geom(c, "10m")
            for p in getattr(land, "geoms", [land]):
                sd.polygon([((float(geo.mx(lo)) - box[0]) / span * w, (float(geo.my(la)) - box[1]) / span * w) for lo, la in p.exterior.coords], fill=0)
        water = np.asarray(sea, dtype=np.float32)[..., None] / 255
        rgb = rgb * (1 - water) + np.array([22, 58, 96], dtype=np.float32) * water
        light = light * (1 - water) + 0.8 * water
    mask = Image.new("L", (w, h), 0)
    d, rings = ImageDraw.Draw(mask), []
    g = area(spec)
    for p in getattr(g, "geoms", [g]):
        rings.append([((float(geo.mx(lo)) - box[0]) / span * w, (float(geo.my(la)) - box[1]) / span * w) for lo, la in p.exterior.coords])
        d.polygon(rings[-1], fill=255)
    inside = np.asarray(mask, dtype=np.float32)[..., None] / 255
    red = 0.30 * rgb + 0.70 * np.array([236, 52, 40], dtype=np.float32)
    rgb = (red * inside + rgb * (1 - inside)) * (0.30 + 0.72 * light)
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for ring in rings:
        d.line(ring + ring[:1], fill=CREAM, width=5 * SS, joint="curve")
    return img


def build(cfg: dict) -> Image.Image:
    if cfg.get("map"):
        import cover_map
        cover_map.GEO_DIR = ROOT / "episodes" / cfg["slug"] / "geo"
        img = cover_map.picture(cfg["map"]).resize((W * SS, H * SS), Image.LANCZOS)
    elif cfg.get("relief"):
        img = relief(cfg["relief"])
    else:
        path, _ = commons.fetch(cfg["photo"])
        img = frame(Image.open(path).convert("RGB"), cfg.get("focus", (0.5, 0.5)), cfg.get("zoom", 1.0))
    img = ImageEnhance.Color(img).enhance(1.3)
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Brightness(img).enhance(1.05)
    size = cfg.get("text_size", 150) * SS
    f = font(size)
    x0, y0 = cfg.get("text_at", (0.04, 0.05))
    x, y = x0 * W * SS, y0 * H * SS
    stroke = int(size * 0.075)
    layout = []
    for ln in cfg["lines"]:
        bb = f.getbbox(ln["t"], stroke_width=stroke)
        layout.append((ln, x, y, bb))
        y += (bb[3] - bb[1]) * 1.02
    # soft shadow behind the words so they read on any sky
    shadow = Image.new("L", img.size, 0)
    sd = ImageDraw.Draw(shadow)
    for ln, lx, ly, bb in layout:
        sd.text((lx + 10 * SS, ly + 12 * SS), ln["t"], font=f, fill=200, stroke_width=stroke, stroke_fill=200)
    shadow = shadow.filter(ImageFilter.GaussianBlur(14 * SS))
    img = Image.composite(Image.new("RGB", img.size, (0, 0, 0)), img, shadow.point(lambda v: int(v * 0.75)))
    d = ImageDraw.Draw(img)
    for ln, lx, ly, bb in layout:
        d.text((lx, ly), ln["t"], font=f, fill=COLORS.get(ln.get("color", "white"), (255, 255, 255)),
               stroke_width=stroke, stroke_fill=(8, 8, 10))
    if cfg.get("underline"):
        ln, lx, ly, bb = layout[-1]
        y_line = ly + bb[3] + 6 * SS
        x_end = lx + bb[2] * 0.95
        th = 26 * SS
        d.polygon([(lx + 6 * SS, y_line), (x_end, y_line - th * 0.6), (x_end + 10 * SS, y_line + th * 0.2),
                   (lx + 10 * SS, y_line + th)], fill=COLORS["red"], outline=(8, 8, 10))
    if cfg.get("place"):
        place_tag(img, cfg["place"])
    if cfg.get("locator"):
        locator(img, cfg["locator"])
    return img.resize((W, H), Image.LANCZOS)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--config")
    ap.add_argument("--out")
    a = ap.parse_args()
    cfg = json.loads(Path(a.config or ROOT / "episodes" / a.slug / "cover_photo.json").read_text(encoding="utf-8"))
    cfg["slug"] = a.slug
    out = Path(a.out) if a.out else VIDEOS / a.slug / "cover_photo.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    build(cfg).save(out, quality=92)
    print(f"cover: {out}")


if __name__ == "__main__":
    main()
