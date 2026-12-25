"""ESA WorldCover Sentinel-2 yearly composite (10 m, 2021): the seamless satellite picture under every map view.

One cloud-free median of a whole year of Sentinel-2 L2A over all land, made by the ESA WorldCover project and published
as 1 x 1 degree Cloud-Optimised GeoTIFFs on AWS Open Data (no account; overviews 2, 4, 8 and 16). A median of a year
has no seams between satellite passes and no clouds, so one source can carry the wide views (Blue Marble's 500 m pixels
looked muddy at 4-16 degrees: Texas render 6 at 2:24, 4:30, 8:25, 9:33 and 10:16) and every view a zoom passes through,
in one tone curve that does not change with the view (no brown -> green -> final swap during a move: 8:40).

Licence: CC BY 4.0 (written in every file's metadata). Credit: "ESA WorldCover project 2021 / Contains modified
Copernicus Sentinel data (2021) processed by ESA WorldCover consortium".
"""
import math
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import rasterio
import rasterio.errors
from PIL import Image, ImageEnhance, ImageFilter
from rasterio.windows import Window

from sentinel import READ_WAITS, TONE_GAMMA, read_env

BASE = "https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021"
TILE_PX = 12000  # full-resolution pixels per tile side (and per degree)
LEVELS = (16, 8, 4, 2, 1)  # overview factors: level L has TILE_PX / L pixels per degree
WHOLE_TILE_LEVEL = 8  # this level and coarser: whole tiles are read once per run and kept on disk (wide views share them)
# Per run only: the Actions cache (.cache) is near GitHub's 10 GB limit, and a run downloads a region's tiles in seconds.
TILE_DIR = Path(tempfile.gettempdir()) / "ytp_worldcover"
DARK = (0.04, 0.035, 0.03)  # fixed haze offset (red, green, blue reflectance): the same tone in every image
FOOT = (0.0065, 0.0105, 0.0058)  # reflectance (red, green, blue): how softly the curve starts at the haze offset; most in green (see _tone)
CONTRAST = 1.3  # a year's median is flatter than one clear day: contrast around mid-grey (tuned on Texas, 2026-12-10)
CREDIT = ("Satellite base map: ESA WorldCover Sentinel-2 composite 2021, (c) ESA WorldCover project 2021 / Contains "
          "modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium, licensed under CC BY 4.0 "
          "(creativecommons.org/licenses/by/4.0); reprojected and colour-graded.")
VERSION = "wc2"
DEEP_WATER = (17, 50, 64)  # even_water: open water of the aerial close-ups, near the blue of our relief maps


def _tile_url(ilat: int, ilon: int) -> str:
    ns = f"{'N' if ilat >= 0 else 'S'}{abs(ilat):02d}"
    ew = f"{'E' if ilon >= 0 else 'W'}{abs(ilon):03d}"
    return f"{BASE}/{ns}/ESA_WorldCover_10m_2021_v200_{ns}{ew}_S2RGBNIR.tif"


def _missing(exc: Exception) -> bool:
    """Open sea has no tile at all (HTTP 404)."""
    text = str(exc)
    return "404" in text or "does not exist" in text or "No such file" in text


def _read_tile(ilat: int, ilon: int, level: int, rows: tuple[int, int], cols: tuple[int, int],
               bands: tuple[int, int, int] = (1, 2, 3)) -> np.ndarray | None:
    """uint16 (h, w, 3) red/green/blue reflectance x 10000 of one tile at `level` (rows/cols in that level's pixels,
    0 = no data), or None where the tile does not exist. `bands`: 4 is near infrared (water)."""
    whole = level >= WHOLE_TILE_LEVEL
    n = TILE_PX // level
    store = TILE_DIR / (f"{level}_{ilat}_{ilon}.npy" if bands == (1, 2, 3) else f"{level}_{ilat}_{ilon}_b{''.join(map(str, bands))}.npy")
    if whole:
        if store.with_suffix(".none").exists():
            return None
        if store.exists():
            try:
                return np.load(store, mmap_mode="r")[rows[0]:rows[1], cols[0]:cols[1]]
            except (OSError, ValueError):
                store.unlink(missing_ok=True)
        rows_r, cols_r = (0, n), (0, n)
    else:
        rows_r, cols_r = rows, cols
    url = "/vsicurl/" + _tile_url(ilat, ilon)
    kw = {} if level == 1 else {"overview_level": LEVELS[::-1].index(level) - 1}
    for attempt in range(len(READ_WAITS) + 1):
        try:
            with rasterio.Env(**read_env(attempt)):
                with rasterio.open(url, **kw) as src:
                    win = Window(cols_r[0], rows_r[0], cols_r[1] - cols_r[0], rows_r[1] - rows_r[0])
                    data = np.moveaxis(src.read(bands, window=win, boundless=False), 0, -1)
            break
        except rasterio.errors.RasterioIOError as exc:
            if _missing(exc):
                if whole:
                    TILE_DIR.mkdir(parents=True, exist_ok=True)
                    store.with_suffix(".none").touch()
                return None
            if attempt == len(READ_WAITS):
                raise
            time.sleep(READ_WAITS[attempt])
    if whole:
        TILE_DIR.mkdir(parents=True, exist_ok=True)
        tmp = store.with_suffix(".part.npy")
        np.save(tmp, data)
        tmp.replace(store)
        return data[rows[0]:rows[1], cols[0]:cols[1]]
    return data


def _divisor_at_most(n: int, k: float) -> int:
    """The largest divisor of n that is <= k (at least 1): block averaging then keeps the tiles' pixel grid."""
    k = max(1, int(k))
    while n % k:
        k -= 1
    return k


def _block_mean(a: np.ndarray, k: int) -> np.ndarray:
    """k x k mean of the pixels with data (0 = no data), as float32 reflectance x 10000."""
    a = np.asarray(a, dtype=np.float32)
    if k == 1:
        return a
    h, w = (a.shape[0] // k) * k, (a.shape[1] // k) * k
    a = a[:h, :w]
    ok = (a > 0).all(-1, keepdims=True).astype(np.float32)
    s = (a * ok).reshape(h // k, k, w // k, k, 3).sum(axis=(1, 3))
    c = ok.reshape(h // k, k, w // k, k, 1).sum(axis=(1, 3))
    return np.where(c > 0, s / np.maximum(c, 1), 0).astype(np.float32)


def _tone(refl: np.ndarray) -> np.ndarray:
    """Reflectance -> display 0..1: Sentinel-2's curve (sentinel._tone) with a fixed haze offset, so every image of
    the composite, at every scale, has exactly the same colours."""
    # A soft foot instead of a hard cut at the haze offset: pine forest reflects 3-4 %, less than the offset in red and blue, and
    # the New Jersey pines came out as a black hole on a day map (2026-12-23) where the narrator says "this big block of green".
    d = refl - np.asarray(DARK, dtype=np.float32)
    v = 0.5 * (d + np.sqrt(d * d + 4 * np.asarray(FOOT, dtype=np.float32) ** 2))
    out = np.clip((1 - np.exp(-v / 0.17)) / (1 - np.exp(-0.62 / 0.17)), 0, 1) ** TONE_GAMMA
    w = np.clip((out - 0.12) / 0.26, 0, 1)  # the contrast around mid-grey leaves the deepest shadows alone
    w = w * w * (3 - 2 * w)
    return np.clip(out + (out - 0.5) * (CONTRAST - 1) * w, 0, 1)


def render(unit_box, width: int, finest: int = 2, bands: tuple[int, int, int] = (1, 2, 3),
           raw: bool = False) -> tuple[np.ndarray, np.ndarray] | None:
    """(display RGB float 0..1 (h, w, 3), data share 0..1 (h, w)) of the composite over a unit-Mercator box, `width`
    pixels wide (Web Mercator, square pixels), or None where there is no land tile at all. `finest` caps the level
    read (2 = 20 m: views closer than that carry their own Sentinel-2 or aerial image). `raw`: reflectance, no tone."""
    from geo import unmerc

    x0, y0, x1, y1 = unit_box
    height = max(16, round(width * (y1 - y0) / (x1 - x0)))
    lon0, lat1 = unmerc(x0, y0)
    lon1, lat0 = unmerc(x1, y1)
    lat0, lat1 = max(lat0, -84.0), min(lat1, 84.0)
    if lat1 <= lat0 or lon1 <= lon0:
        return None
    need_x = width / (lon1 - lon0)  # output pixels per degree of longitude
    need_y = need_x / math.cos(math.radians(max(abs(lat0), abs(lat1))))  # ... of latitude, at the pole-ward edge
    level = next((lv for lv in LEVELS if TILE_PX / lv >= need_y / 1.35 or lv == finest), LEVELS[-1])
    n = TILE_PX // level
    k = _divisor_at_most(n, n / need_y)
    r = n // k  # canvas pixels per degree
    # One integer grid for the canvas and every tile (r pixels per degree; rows counted down from the north), so tiles
    # land on whole pixels and never overlap or leave a gap.
    gc0, gc1 = math.floor(lon0 * r), math.ceil(lon1 * r)
    gq0, gq1 = math.floor(-lat1 * r), math.ceil(-lat0 * r)
    c_lon0, c_lat1 = gc0 / r, -gq0 / r
    wc, hc = gc1 - gc0 + 2, gq1 - gq0 + 2
    canvas = np.zeros((hc, wc, 3), dtype=np.float32)

    jobs = []
    for ilat in range(math.floor(lat0), math.ceil(lat1)):
        for ilon in range(math.floor(lon0), math.ceil(lon1)):
            a0, a1 = max(gc0, ilon * r), min(gc1, (ilon + 1) * r)  # canvas columns this tile fills
            b0, b1 = max(gq0, -(ilat + 1) * r), min(gq1, -ilat * r)  # canvas rows
            if a1 > a0 and b1 > b0:  # tile pixels at this level: whole k-pixel blocks
                jobs.append((ilat, ilon, ((b0 + (ilat + 1) * r) * k, (b1 + (ilat + 1) * r) * k),
                             ((a0 - ilon * r) * k, (a1 - ilon * r) * k), (b0 - gq0, a0 - gc0)))
    if not jobs:
        return None

    def fetch(job):
        ilat, ilon, rows, cols, _ = job
        a = _read_tile(ilat, ilon, level, rows, cols, bands)
        return job, (None if a is None else _block_mean(a, k))

    got = 0
    with ThreadPoolExecutor(max_workers=8) as pool:
        for (_, _, _, _, (rr, cc)), a in pool.map(fetch, jobs):
            if a is None:
                continue
            got += 1
            h, w = min(a.shape[0], hc - rr), min(a.shape[1], wc - cc)
            if h > 0 and w > 0:
                canvas[rr:rr + h, cc:cc + w] = a[:h, :w]
    if not got:
        return None

    # Canvas (plate carree) -> Web Mercator: separable (x follows longitude only, y latitude only), bilinear.
    ys = y0 + (np.arange(height) + 0.5) / height * (y1 - y0)
    lats = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * ys))))
    v = np.clip((c_lat1 - lats) * r - 0.5, 0, hc - 1.001)
    xs = x0 + (np.arange(width) + 0.5) / width * (x1 - x0)
    u = np.clip((xs * 360.0 - 180.0 - c_lon0) * r - 0.5, 0, wc - 1.001)
    ok = (canvas > 0).all(-1).astype(np.float32)
    pre = np.concatenate([canvas * ok[..., None], ok[..., None]], -1)  # premultiplied: no dark rim at no-data edges
    v0 = v.astype(np.int64)
    fv = (v - v0).astype(np.float32)[:, None, None]
    rows_i = pre[v0] * (1 - fv) + pre[v0 + 1] * fv
    u0 = u.astype(np.int64)
    fu = (u - u0).astype(np.float32)[None, :, None]
    out = rows_i[:, u0] * (1 - fu) + rows_i[:, u0 + 1] * fu
    share = out[..., 3]
    refl = out[..., :3] / np.maximum(share, 1e-6)[..., None] / 10000.0
    return (refl if raw else _tone(refl)), share


def _finish(disp: np.ndarray, share: np.ndarray) -> Image.Image:
    img = Image.fromarray((np.clip(disp, 0, 1) * 255).astype(np.uint8))
    img = ImageEnhance.Color(img).enhance(0.88)  # Sentinel-2 mosaics: 1.22; at 1.1 the dry Panhandle still read orange
    # (2:24 test, 2026-12-10): 0.88 gives a natural tan
    img = img.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2))
    alpha = Image.fromarray((np.clip((share - 0.5) * 4, 0, 1) * 255).astype(np.uint8))
    # Soft edge where the data end (coasts of tiles next to open sea, which has no tiles): no 1-degree straight edges.
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(max(1.5, img.width / 900)))
    img.putalpha(alpha)
    return img


def mosaic(unit_box, px_width: int, out: Path, layer: str, feather=None, mask=None, finest: int = 2) -> dict | None:
    """Composite image for a unit-Mercator box, saved as WebP; returns its raster placement (like gibs.backdrop) on
    the renderer layer `layer` ('day' for wide views, 's2' for narrow ones), or None where it has no data."""
    x0, y0, x1, y1 = max(0.0, unit_box[0]), max(0.0, unit_box[1]), min(1.0, unit_box[2]), min(1.0, unit_box[3])
    if x1 - x0 <= 1e-9 or y1 - y0 <= 1e-9:
        return None
    width = int(min(px_width, 4096))
    t = time.time()
    got = render((x0, y0, x1, y1), width, finest)
    if got is None:
        return None
    disp, share = got
    if float((share > 0.5).mean()) < 0.02:
        return None
    img = _finish(disp, share)
    if mask is not None:  # e.g. land only on wide views (the sea from Blue Marble, as Sentinel-2 does)
        m = np.asarray(mask((x0, y0, x1, y1), img.size), dtype=np.float32) / 255.0
        img.putalpha(Image.fromarray((np.asarray(img.getchannel("A"), dtype=np.float32) * m).astype(np.uint8)))
    if feather is not None:
        img = feather(img)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "WEBP", quality=86, method=4)
    print(f"  worldcover: {width}x{img.height} px, {(x1 - x0) * 360:.2f} degrees wide, {time.time() - t:.1f} s")
    return {"src": out.name, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "layer": layer, "px": width, "source": "worldcover"}


def masks(unit_box, width: int = 1280) -> tuple[Image.Image | None, Image.Image | None]:
    """(open water, plants), white = yes, by the composite's bands (green / near infrared / red); None without data.
    For the bright look (gibs.daylight)."""
    got = render(unit_box, width, finest=1, bands=(1, 2, 4), raw=True)
    if got is None:
        return None, None
    refl, share = got
    r, g, n = refl[..., 0], refl[..., 1], refl[..., 2]
    water = ((g - n) / (g + n + 1e-6) > 0.12) & (share > 0.5)
    plants = np.clip(((n - r) / (n + r + 1e-6) - 0.35) / 0.2, 0, 1) * (share > 0.5) * ~water
    soft = lambda m: Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    return soft(water), soft(plants)


def even_water(img: Image.Image, unit_box) -> Image.Image:
    """An aerial mosaic (RGBA) with its open water in one colour: the photographs' own at the shore, deep blue-green
    further out. NAIP is flown at different angles and hours, so a lake came out as a patchwork of green, black and
    glaring strips (Salton Sea 1:00 and 11:07, 2026-12-22). Water = near infrared darker than green in the composite;
    the shore keeps its photograph."""
    x0, x1 = unit_box[0], unit_box[2]
    small = min(960, img.width)
    got = render(unit_box, small, finest=1, bands=(2, 4, 4), raw=True)
    if got is None:
        return img
    refl, share = got
    g, n = refl[..., 0], refl[..., 1]
    water = ((g - n) / (g + n + 1e-6) > 0.12) & (share > 0.5)
    if water.mean() < 0.02:
        return img
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - (unit_box[1] + unit_box[3])))))
    mpp = (x1 - x0) * 40075016.686 * math.cos(math.radians(lat)) / small
    r = min(12.0, max(1.5, 45.0 / mpp))  # the photograph's own shore: ~45 m of water stay as they are
    full = Image.fromarray((water * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    core = full.filter(ImageFilter.MinFilter(2 * int(round(r)) + 1))
    m = core.filter(ImageFilter.GaussianBlur(r * 0.8))
    out = img.convert("RGBA")
    photo = np.asarray(out.convert("RGB").resize((small, water.shape[0]), Image.BILINEAR), dtype=np.float32)
    # Seams of a patchwork show as edges out on the water (99th percentile 5-7 grey levels a pixel in ten Salton Sea views);
    # one flight's water has none (1-2: Desert Shores) and stays as photographed, or its shallows turned into smudges.
    calm_w = Image.fromarray(photo.astype(np.uint8)).resize((720, max(1, round(720 * photo.shape[0] / small))), Image.BILINEAR)
    lum = np.asarray(calm_w.filter(ImageFilter.GaussianBlur(4)), dtype=np.float32).mean(-1)
    inner = np.asarray(core.resize(calm_w.size, Image.NEAREST)) > 127
    edge = np.maximum(np.abs(np.diff(lum, axis=1))[:-1], np.abs(np.diff(lum, axis=0))[:, :-1])[inner[:-1, :-1]]
    if edge.size and np.percentile(edge, 99) < 3.0:
        return img
    band = (np.asarray(full) > 127) & (np.asarray(core) < 128)  # the strip of water along the shore
    shore = np.median(photo[band if band.sum() > 200 else water], axis=0)
    far = np.asarray(core.filter(ImageFilter.GaussianBlur(small / 26)), dtype=np.float32) / 255
    t = np.clip((far - 0.45) / 0.5, 0, 1)
    t = (t * t * (3 - 2 * t))[..., None]
    deep = np.asarray(DEEP_WATER, np.float32)
    shallow = shore * 0.35 + deep * 0.65  # near the open water's colour: a pale rim glowed along the shore
    calm = Image.fromarray(np.clip(shallow * (1 - t) + deep * t, 0, 255).astype(np.uint8))
    a = out.getchannel("A")
    out = Image.composite(calm.resize(img.size, Image.BICUBIC), out.convert("RGB"), m.resize(img.size, Image.BICUBIC))
    out.putalpha(a)
    return out


def match(img: Image.Image, unit_box, strength: float = 0.6) -> Image.Image:
    """Pull an RGBA image of the same box (a Sentinel-2 day, an aerial photo) towards the composite's brightness and
    colour cast, per channel (median gain, contrast kept), so the hand-over at the end of a zoom from the composite to
    it is a blend of detail, not a change of light (8:40 brown -> green -> final). The content may differ (a summer
    day's green fields against a year's median): strength 0..1 and a clipped gain keep the image's own colours."""
    got = render(unit_box, 480, finest=4)
    if got is None:
        return img
    disp, share = got
    ref = np.asarray(_finish(disp, share).convert("RGBA"), dtype=np.float32)
    small = np.asarray(img.convert("RGBA").resize((ref.shape[1], ref.shape[0]), Image.BILINEAR), dtype=np.float32)
    both = (ref[..., 3] > 250) & (small[..., 3] > 250)
    if both.sum() < 2000:
        return img
    a = np.asarray(img.convert("RGBA"), dtype=np.float32)
    for c in range(3):
        gain = float(np.clip(np.median(ref[..., c][both]) / max(float(np.median(small[..., c][both])), 1.0), 0.75, 1.33))
        a[..., c] *= 1 + (gain - 1) * strength
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
