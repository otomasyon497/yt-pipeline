"""NASA GIBS imagery (WMS) for map backdrops: satellite, night lights and shaded relief.

Layers (all NASA data, free to reuse with acknowledgement):
  day    - Blue Marble shaded relief + bathymetry (500 m)
  night  - VIIRS Black Marble 2016 (500 m)
  relief - ASTER GDEM greyscale shaded relief (NASA/METI, ~30 m; no redistribution limits since v3)
  modis  - MODIS Terra true colour of one chosen day (250 m, daily since 2000): wide before/after views over decades
Requests are cached by URL in CACHE_DIR/gibs, so re-renders do not hit NASA again.
"""
import hashlib
import io
import os
import time
from pathlib import Path

import math

import numpy as np
import requests
from PIL import Image, ImageEnhance, ImageFilter

from config import CACHE_DIR

WMS_3857 = "https://gibs.earthdata.nasa.gov/wms/epsg3857/best/wms.cgi"
WMS_4326 = "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi"
EARTH = 40075016.68557849  # Web Mercator world width in metres
# name -> (GIBS layer, TIME or None, image format, finest useful pixels per world width)
LAYERS = {
    "day": ("BlueMarble_ShadedRelief_Bathymetry", None, "image/jpeg", 2 ** 8 * 256),
    "night": ("VIIRS_Black_Marble", "2016-01-01", "image/jpeg", 2 ** 8 * 256),
    "relief": ("ASTER_GDEM_Greyscale_Shaded_Relief", None, "image/png", 2 ** 12 * 256),
    "modis": ("MODIS_Terra_CorrectedReflectance_TrueColor", None, "image/jpeg", 2 ** 9 * 256),  # TIME per request
}
CREDIT = ("Map imagery: NASA Blue Marble, NASA VIIRS Black Marble and ASTER GDEM (NASA/METI), via NASA's Global "
          "Imagery Browse Services (GIBS), part of NASA's Earth Science Data and Information System (ESDIS).")
MODIS_CREDIT = ("Dated satellite views: NASA MODIS Terra Corrected Reflectance, via NASA's Global Imagery Browse "
                "Services (GIBS).")
MAX_PX = 4096


def _get(url: str) -> Image.Image:
    cache = CACHE_DIR / "gibs" / (hashlib.sha1(url.encode()).hexdigest() + ".img")
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(4):
            try:
                r = requests.get(url, timeout=180)
                r.raise_for_status()
                if not r.headers.get("content-type", "").startswith("image/"):
                    raise RuntimeError(f"GIBS returned {r.headers.get('content-type')}: {r.text[:300]}")
                break
            except (requests.RequestException, RuntimeError):
                if attempt == 3:
                    raise
                time.sleep(4 * (attempt + 1))
        cache.write_bytes(r.content)
    return Image.open(io.BytesIO(cache.read_bytes())).convert("RGB")


def water(land: np.ndarray) -> np.ndarray:
    """Seas and lakes of the bright look (script.map_light): clear blue, lighter along the shore. land 0..1 -> RGB 0..255."""
    H, W = land.shape
    small = Image.fromarray((land * 255).astype(np.uint8), "L").resize((max(2, W // 4), max(2, H // 4)), Image.BILINEAR)
    near = np.asarray(small.filter(ImageFilter.GaussianBlur(max(1.0, W * 0.013 / 4))).resize((W, H), Image.BICUBIC), dtype=np.float32) / 255.0
    near = np.clip(near * 1.9, 0, 1)[..., None] ** 1.4
    return np.array([12, 42, 98], dtype=np.float32) * (1 - near) + np.array([40, 112, 178], dtype=np.float32) * near


def _bright(img: Image.Image, land: np.ndarray | None) -> Image.Image:
    """Blue Marble in daylight (script.map_light "bright"): the dark half lifted, greens fuller, water a clear blue."""
    a = np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0
    black = a.max(axis=2) < 4 / 255  # no data stays black (made transparent below)
    a = a ** 0.66 * 1.06
    grey = a.mean(axis=2, keepdims=True)
    a = np.clip(grey + (a - grey) * 1.28, 0, 1) * 255
    if land is not None:
        a = a * land[..., None] + water(land) * (1 - land[..., None])
        black &= land > 0.5
    a[black] = 0.0
    return Image.fromarray((a + 0.5).clip(0, 255).astype(np.uint8), "RGB")


AERIAL_AIR, AERIAL_COLOUR, AERIAL_OLIVE = 0.89, 1.28, 0.82  # an aerial photograph's haze left, its colour strength, red of its woods (share of the green)
DAY_LIGHT = 0.30  # brightness (0..1) the middle of a close satellite picture gets in the bright look


def daylight_lift(img: Image.Image) -> float:
    """The strength of daylight() that brings this picture's middle brightness to DAY_LIGHT. Taken once per map, from its
    widest picture, so that a zoom never changes its light."""
    small = np.asarray(img.convert("RGBA").resize((320, 180), Image.BILINEAR), dtype=np.float32) / 255.0
    lum = (small[..., 0] * 0.3 + small[..., 1] * 0.59 + small[..., 2] * 0.11)[small[..., 3] > 0.9]
    mid = float(np.median(lum)) if lum.size > 500 else 0.25
    return float(np.clip(math.log(1 - DAY_LIGHT) / math.log(1 - min(max(mid, 0.02), 0.6)), 1.0, 2.6))


def daylight(img: Image.Image, water: Image.Image | None = None, aerial: bool = False, lift: float | None = None,
             plants: Image.Image | None = None) -> Image.Image:
    """Close satellite and aerial pictures of the bright look (script.map_light). `lift` (daylight_lift) raises the light,
    dark parts more than bright ones, the colours keep their hue; dark woods lose their neon green; water (mask `water`,
    white = water) becomes one clear blue. aerial: a NAIP photograph, whose woods carry a blue cast (White Pine looked like a
    lake, 2026-12-25); its lakes were already evened out (worldcover.even_water). plants: only for the year's median
    (WorldCover), where a wood that is bare half the year came out reddish brown (West Virginia, 2026-12-25): summer green
    again. Alpha stays."""
    rgba = img.convert("RGBA")
    a = np.asarray(rgba, dtype=np.float32)[..., :3] / 255.0
    r, g, b = a[..., 0:1], a[..., 1:2], a[..., 2:3]
    lum = r * 0.3 + g * 0.59 + b * 0.11
    if aerial or lift is None:
        up = np.minimum(lum ** 0.62 * 1.04, 1 - (1 - lum) * AERIAL_AIR)
    else:
        up = 1 - (1 - lum) ** lift
    out = a * (up / np.maximum(lum, 1e-3))
    grey = out.mean(axis=2, keepdims=True)
    neon = np.clip((g - np.maximum(r, b)) / np.maximum(g, 1e-3) * 1.6 - 0.35, 0, 1)  # how far green stands alone
    out = grey + (out - grey) * ((AERIAL_COLOUR if aerial else 1.1) - 0.5 * neon) + np.array([0.05, 0.02, 0.0], dtype=np.float32) * neon
    full = lambda m, blur: np.asarray(m.convert("L").resize(rgba.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur)),
                                      dtype=np.float32)[..., None] / 255.0
    if water is not None:  # gaps of the map inside a lake (a cloud, a glint): filled where the picture shows water, never an island
        from scipy.ndimage import binary_fill_holes
        m = np.asarray(water.convert("L")) > 127
        gap = binary_fill_holes(m) & ~m
        if gap.any() and m.any():
            q = np.asarray(rgba.convert("RGB").resize(water.size, Image.BILINEAR), dtype=np.float32) / 255.0
            like = (np.abs(q - np.median(q[m], axis=0)).max(axis=2) < 0.14) & (q[..., 2] > 0.92 * q[..., 1])
            water = Image.fromarray(((m | (gap & like)) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    paint = water
    if aerial:  # the haze's blue leaves the woods, the same green on every flight; judged on a soft copy, so that the
        # shadows between the trees go with the wood. Water is known from the map (mask), not guessed from its colour.
        s = np.asarray(rgba.convert("RGB").filter(ImageFilter.GaussianBlur(3)), dtype=np.float32) / 255.0
        wood = np.clip((0.99 - s[..., 0:1] / np.maximum(s[..., 1:2], 1e-3)) / 0.06, 0, 1)
        if water is not None:
            wood = wood * (1 - full(water.filter(ImageFilter.MaxFilter(9)), 2.0))  # no green rim along a shore
            big = water.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(11))
            paint = big if np.asarray(big).mean() > 25 else None  # a tenth of the view: a lake; mine pits keep their turquoise
        og = out[..., 1:2]
        out[..., 2:3] += wood * 0.85 * (np.minimum(out[..., 2:3], 0.7 * og) - out[..., 2:3])
        out[..., 0:1] += wood * 0.5 * (np.maximum(out[..., 0:1], 0.72 * og) - out[..., 0:1])
        out[..., 0:1] += wood * 0.6 * (np.minimum(out[..., 0:1], AERIAL_OLIVE * og) - out[..., 0:1])  # olive woods: summer green
    elif plants is not None:
        p, l2 = full(plants, 1.0), out[..., 0:1] * 0.3 + out[..., 1:2] * 0.59 + out[..., 2:3] * 0.11
        out = out * (1 - 0.8 * p) + l2 * np.array([0.78, 1.17, 0.62], dtype=np.float32) * 0.8 * p
    if paint is not None:
        wet = full(paint, 1.5)
        core = wet[..., 0] > 0.9
        if core.any():  # one even blue: the days' and flights' different water comes together, a bridge or a boat stays bright
            mid = min(float(np.median(lum[core])), 0.3)
            d = lum - mid
            calm = mid + 0.3 * d + 0.7 * np.maximum(d - 0.16, 0)
            clear = np.array([0.07, 0.24, 0.44], dtype=np.float32) + calm * np.array([0.6, 1.0, 1.1], dtype=np.float32)
            out = out * (1 - wet) + (0.12 * out + 0.88 * clear) * wet
    # bare ground beside deep green woods reads pink: a red-blue cast (green the weakest) goes to a sandy tone
    cast = np.clip((np.minimum(out[..., 0:1], out[..., 2:3] * 1.12) - out[..., 1:2]) / 0.05, 0, 1)
    out[..., 1:2] += cast * 0.75 * (out[..., 0:1] * 0.9 - out[..., 1:2])
    out[..., 2:3] += cast * 0.75 * (out[..., 0:1] * 0.74 - out[..., 2:3])
    done = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").convert("RGBA")
    done.putalpha(rgba.getchannel("A"))
    return done


def _relief(img: Image.Image) -> Image.Image:
    """Greyscale hillshade: stretch contrast around flat ground, make water (flat constant grey) transparent."""
    g = np.asarray(img.convert("L"), dtype=np.float32)
    flat = np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.BoxBlur(2)), dtype=np.float32)
    water = (np.abs(g - flat) < 0.75) & (g < 100)  # ASTER water is one flat dark grey
    land_vals = g[~water]
    mid = float(np.median(land_vals)) if land_vals.size else 128.0
    v = np.clip(128 + (g - mid) * 2.2, 0, 255)
    v = np.asarray(Image.fromarray(v.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), dtype=np.uint8)
    alpha = np.where(water, 0, 255).astype(np.uint8)
    return Image.merge("RGBA", [Image.fromarray(v)] * 3 + [Image.fromarray(alpha)])


def _feather(img: Image.Image, frac: float = 0.07) -> Image.Image:
    """Soft edges so a detail image blends into the coarser one under it."""
    img = img.convert("RGBA")
    w, h = img.size
    fx = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / max(1, w * frac), 0, 1)
    fy = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / max(1, h * frac), 0, 1)
    ramp = np.outer(fy, fx)
    a = np.asarray(img.getchannel("A"), dtype=np.float32) * (ramp * ramp * (3 - 2 * ramp))
    img.putalpha(Image.fromarray(a.astype(np.uint8)))
    return img


def backdrop(layer: str, box: tuple[float, float, float, float], px_width: int, out: Path, feather: bool = True,
             mask=None, water_of=None, when: str | None = None) -> dict | None:
    """Fetch `layer` for a unit-Mercator box (x0, y0, x1, y1), save as WebP, return its placement.

    `mask(box, (w, h))` may return an L image; its values scale the alpha (e.g. land only for relief).
    `when` ("YYYY-MM-DD") picks the day of a daily layer (modis).
    """
    name, default_when, fmt, finest = LAYERS[layer]
    when = when or default_when
    if layer == "modis" and not when:
        raise ValueError("the modis layer needs a day")
    x0, y0, x1, y1 = max(0.0, box[0]), max(0.0, box[1]), min(1.0, box[2]), min(1.0, box[3])
    if x1 - x0 <= 1e-6 or y1 - y0 <= 1e-6:
        return None
    width = int(min(px_width, MAX_PX, max(256, (x1 - x0) * finest)))
    height = max(64, round(width * (y1 - y0) / (x1 - x0)))
    if height > MAX_PX:
        width, height = round(width * MAX_PX / height), MAX_PX
    bbox = f"{(x0 - 0.5) * EARTH:.1f},{(0.5 - y1) * EARTH:.1f},{(x1 - 0.5) * EARTH:.1f},{(0.5 - y0) * EARTH:.1f}"
    url = (f"{WMS_3857}?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS={name}&STYLES=&CRS=EPSG:3857"
           f"&BBOX={bbox}&WIDTH={width}&HEIGHT={height}&FORMAT={fmt}" + (f"&TIME={when}" if when else ""))
    img = _get(url)
    if layer == "day":  # baked-in grade (cheaper than a CSS filter on every frame); 0.8 -> 0.92 on 2026-11-13: episodes read too dark
        img = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(img).enhance(0.92)).enhance(1.06)).enhance(1.0)
        if os.environ.get("MAP_LIGHT") == "bright":
            img = _bright(img, np.asarray(water_of((x0, y0, x1, y1), img.size), dtype=np.float32) / 255.0 if water_of else None)
    img = _relief(img) if layer == "relief" else img.convert("RGBA")
    if layer in ("day", "modis", "night"):
        # GIBS returns pure black where it has no data: Blue Marble past ~170 E in close 3857 requests (Russia's Far
        # East render 2 showed a black strip and the world image beyond it), Black Marble the same (render 3; its night
        # ocean is ~14, no-data 0-2), MODIS between swaths. Imagery is never
        # that black, so those pixels become transparent and the world image under them shows.
        a = np.asarray(img, dtype=np.uint8).copy()
        hole = a[..., :3].max(axis=2) < 4
        if hole.any():
            keep = Image.fromarray(np.where(hole, 0, 255).astype(np.uint8), "L")
            keep = keep.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(max(2, img.width // 40)))
            a[..., 3] = np.minimum(a[..., 3], np.asarray(keep))  # soft edge into the world image, no hard seam
            img = Image.fromarray(a, "RGBA")
    if mask is not None:
        m = np.asarray(mask((x0, y0, x1, y1), img.size), dtype=np.float32) / 255.0
        a = np.asarray(img.getchannel("A"), dtype=np.float32) * m
        img.putalpha(Image.fromarray(a.astype(np.uint8)))
    if feather:
        img = _feather(img)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "WEBP", quality=84, method=4)
    return {"src": out.name, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "layer": layer, "px": width}


def globe_texture(layer: str, out: Path, width: int = 4096) -> str:
    """Equirectangular world image (for the spinning globe)."""
    name, when, fmt, _ = LAYERS[layer]
    url = (f"{WMS_4326}?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&LAYERS={name}&STYLES=&CRS=EPSG:4326"
           f"&BBOX=-90,-180,90,180&WIDTH={width}&HEIGHT={width // 2}&FORMAT={fmt}" + (f"&TIME={when}" if when else ""))
    img = _get(url)
    if layer == "relief":
        img = _relief(img)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, "JPEG", quality=88)  # globe keeps full brightness (it is lit by its own shading)
    return out.name
