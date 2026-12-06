"""Relaunch channel art (2026-12-06, docs/studio-drafts.md section 5): banner 2560x1440 and profile 800x800.

North America in cream on navy, a red dot on every place an episode covered, one amber brand stroke, Anton type.
Data: Natural Earth (public domain) through pipeline/geo.py. Font: Anton (SIL OFL, tools/assets).
Usage: python tools/channel_art_na.py <out_dir>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pipeline"))
import geo  # noqa: E402

NAVY, CREAM, AMBER, RED = (11, 15, 26), (244, 241, 234), (245, 166, 35), (232, 36, 30)
ANTON = Path(__file__).parent / "assets" / "Anton-Regular.ttf"
SS = 2
# Episodes already made in North America (approximate centre points, lon/lat); new episodes are added here.
PLACES = {
    "northern-maine-empty": (-68.9, 46.8), "nevada-empty": (-116.6, 39.3), "wyoming-empty": (-107.5, 43.0),
    "northern-idaho": (-116.3, 47.4), "eastern-oregon": (-118.5, 43.8), "canadian-shield": (-85.0, 52.0),
    "florida-big-bend": (-83.6, 29.9), "olympic-peninsula": (-123.6, 47.8), "louisiana-land-loss": (-90.5, 29.5),
    "outer-banks": (-75.6, 35.5), "florida-keys": (-81.3, 24.8), "chesapeake-bay-bridge-tunnel": (-76.1, 37.0),
    "great-salt-lake": (-112.5, 41.1), "colorado-river": (-112.1, 36.1), "ogallala-aquifer": (-101.0, 37.5),
    "permian-basin": (-102.5, 31.9), "mississippi-old-river": (-91.7, 31.1),
}
BOUNDS = (-135, 18, -55, 60)


def land_layer(width: int, bounds=BOUNDS, dots=True, dot_r=9) -> Image.Image:
    clip = box(*bounds)
    x0, x1 = float(geo.mx(bounds[0])), float(geo.mx(bounds[2]))
    y0, y1 = float(geo.my(bounds[3])), float(geo.my(bounds[1]))
    s = width / (x1 - x0)
    img = Image.new("RGBA", (width, int((y1 - y0) * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def xy(lo, la):
        return (float(geo.mx(lo)) - x0) * s, (float(geo.my(la)) - y0) * s
    for c in ("USA", "CAN", "MEX"):
        g = geo.country_geom(c, "50m").intersection(clip)
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon":
                d.polygon([xy(lo, la) for lo, la in p.exterior.coords], fill=CREAM)
                for hole in p.interiors:
                    d.polygon([xy(lo, la) for lo, la in hole.coords], fill=(0, 0, 0, 0))
    if dots:
        for lo, la in PLACES.values():
            cx, cy = xy(lo, la)
            d.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r], fill=RED, outline=NAVY, width=max(2, dot_r // 3))
    return img


def fade_edges(img: Image.Image, frac: float = 0.16) -> Image.Image:
    """Soft edges so the clipped map melts into the navy instead of ending in straight cuts."""
    import numpy as np
    a = np.asarray(img).astype(float)
    h, w = a.shape[:2]
    fx = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / (w * frac), 0, 1)
    fy = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / (h * frac), 0, 1)
    a[..., 3] *= np.outer(fy, fx) ** 0.8
    return Image.fromarray(a.astype("uint8"), "RGBA")


def banner() -> Image.Image:
    W, H = 2560 * SS, 1440 * SS
    img = Image.new("RGB", (W, H), NAVY)
    # map on the right half of the TV-safe band, text in the 1546x423 centre safe area
    # bounds chosen so every cut edge is in the ocean or off the canvas: north and east run off the frame
    m = land_layer(1500 * SS, bounds=(-135, 14, -50, 70), dot_r=12 * SS)
    img.paste(m, (1250 * SS, 1250 * SS - m.height), m)
    d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(str(ANTON), 112 * SS)
    f2 = ImageFont.truetype(str(ANTON), 54 * SS)
    left = (W - 1546 * SS) // 2 + 10 * SS
    top = (H - 423 * SS) // 2
    d.text((left, top + 20 * SS), "WHY ALMOST NOBODY", font=f1, fill=CREAM)
    d.text((left, top + 170 * SS), "LIVES HERE", font=f1, fill=CREAM)
    d.rectangle([left, top + 318 * SS, left + 560 * SS, top + 330 * SS], fill=AMBER)  # the brand stroke
    d.text((left, top + 345 * SS), "NEW VIDEO EVERY SUNDAY", font=f2, fill=AMBER)
    return img.resize((2560, 1440), Image.LANCZOS)


def profile() -> Image.Image:
    S = 800 * SS
    img = Image.new("RGB", (S, S), NAVY)
    pb, pw = (-160, 0, -30, 78), 1100 * SS  # wide bounds: every clipped edge falls outside the circle
    m = land_layer(pw, bounds=pb, dots=False)
    x0, x1, y0 = float(geo.mx(pb[0])), float(geo.mx(pb[2])), float(geo.my(pb[3]))
    sc = pw / (x1 - x0)

    def xy(lo, la):
        return (float(geo.mx(lo)) - x0) * sc, (float(geo.my(la)) - y0) * sc
    cx0, cy0 = xy(-97, 44)  # North America's middle at the centre of the picture
    ox, oy = int(S / 2 - cx0), int(S / 2 - cy0)
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    layer.paste(m, (ox, oy), m)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([82 * SS, 82 * SS, S - 82 * SS, S - 82 * SS], fill=255)
    layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (S, S), 0), mask))
    img.paste(layer, (0, 0), layer)
    d = ImageDraw.Draw(img)
    wx, wy = xy(-107.5, 43.0)  # one red dot: Wyoming, the channel's signature empty place
    r = 30 * SS
    d.ellipse([wx + ox - r, wy + oy - r, wx + ox + r, wy + oy + r], fill=RED, outline=NAVY, width=7 * SS)
    d.ellipse([60 * SS, 60 * SS, S - 60 * SS, S - 60 * SS], outline=AMBER, width=22 * SS)
    return img.resize((800, 800), Image.LANCZOS)


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    banner().save(out / "banner_na.png")
    profile().save(out / "profile_na.png")
    print(f"banner and profile written to {out}")


if __name__ == "__main__":
    main()
