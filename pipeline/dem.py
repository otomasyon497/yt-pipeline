"""USGS 3DEP elevation for terrain devices and our own terrain measurements (2026-12-13).

Public domain (USGS National Map 3D Elevation Program); credit it in research notes, not in descriptions.

fetch(bbox, res)                     elevation in metres over (west, south, east, north), north-up, square lon/lat
                                     pixels of `res` degrees; NaN where the service has no data; cached .npy
fetch_merc(box, W, H)                the same on the Web Mercator grid of a unit-Mercator box (map pictures)
slope_deg(z, bbox, res)              slope in degrees from the geodesic pixel size
rasterize(geom, shape, bbox, res)    bool mask of a lon/lat shapely (Multi)Polygon on that grid
profile(a, b, step_m, res)           distances (m) and elevations (m) along the straight line a -> b (lon, lat):
                                     the data behind a cross-section
"""
from __future__ import annotations

import hashlib
import io
import math
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFilter

from config import CACHE_DIR

URL = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"
DEM_DIR = Path(CACHE_DIR) / "dem"
MAX_PX = 8000  # the service's maxImageWidth / maxImageHeight
M_PER_DEG = 111_320.0
HEADERS = {"User-Agent": "yt-pipeline terrain tools"}


_down_until = 0.0  # 3DEP failed twice on a view: until then every view takes the AWS terrain tiles


def grid_size(bbox, res: float) -> tuple[int, int]:
    w, s, e, n = bbox
    return int(round((e - w) / res)), int(round((n - s) / res))


def _cache_path(bbox, W: int, H: int) -> Path:
    tag = hashlib.sha1(("%.5f,%.5f,%.5f,%.5f,%d,%d" % (*bbox, W, H)).encode()).hexdigest()[:16]
    return DEM_DIR / f"3dep2_{tag}.npy"


def _request(bbox, W: int, H: int) -> np.ndarray:
    """One exportImage call (cached); retries server errors, which large requests hit (504 at 4923x3462)."""
    path = _cache_path(bbox, W, H)
    if path.exists():
        return np.load(path)
    params = {"bbox": ",".join(f"{v:.6f}" for v in bbox), "bboxSR": 4326, "imageSR": 4326, "size": f"{W},{H}",
              "format": "tiff", "pixelType": "F32", "noData": -9999,
              "interpolation": "RSP_BilinearInterpolation", "f": "image"}
    r = None
    for attempt in range(3):
        try:
            r = requests.get(URL, params=params, headers=HEADERS, timeout=(15, 120))
            if r.status_code < 500:
                break
        except requests.RequestException:
            r = None
        time.sleep(5 * (attempt + 1) ** 2)
    if r is None or r.status_code >= 500:
        print("  3DEP slow or down: heights from the AWS terrain tiles", flush=True)
        z = _terrarium_lonlat(bbox, W, H)
        np.save(path, z)
        return z
    r.raise_for_status()
    if not r.headers.get("Content-Type", "").startswith("image"):
        raise RuntimeError(f"3DEP returned {r.headers.get('Content-Type')}: {r.text[:300]}")
    z = np.asarray(Image.open(io.BytesIO(r.content)), dtype=np.float32).copy()
    if z.shape != (H, W):
        raise RuntimeError(f"3DEP returned {z.shape[1]}x{z.shape[0]} px, asked for {W}x{H}")
    z[z < -1000] = np.nan
    np.save(path, z)
    return z


def fetch(bbox, res: float = 0.001, tile_px: int = 1000) -> np.ndarray:
    """3DEP elevation over bbox in metres; rows run north to south, columns west to east. Large grids are fetched
    as tiles of at most tile_px on the same pixel grid and stitched."""
    W, H = grid_size(bbox, res)
    if max(W, H) > 4 * MAX_PX:
        raise ValueError(f"{W}x{H} px is too large; use a coarser res or a smaller box")
    DEM_DIR.mkdir(parents=True, exist_ok=True)
    path = _cache_path(bbox, W, H)
    if path.exists():
        return np.load(path)
    if max(W, H) <= tile_px:
        return _request(bbox, W, H)
    w, _, _, n = bbox
    z = np.empty((H, W), dtype=np.float32)
    for r0 in range(0, H, tile_px):
        for c0 in range(0, W, tile_px):
            r1, c1 = min(H, r0 + tile_px), min(W, c0 + tile_px)
            tb = (w + c0 * res, n - r1 * res, w + c1 * res, n - r0 * res)
            z[r0:r1, c0:c1] = _request(tb, c1 - c0, r1 - r0)
    np.save(path, z)
    return z


EARTH = 40075016.686  # Web Mercator: metres across the whole map (unit Mercator 0..1)


# Terrain Tiles on AWS (Tilezen / Mapzen "terrarium"; in the US built from USGS 3DEP, 10 m): the fallback for a slow 3DEP.
TERRARIUM = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"


def _ice_sheet(zoom: int, x: int, y: int) -> bool:
    """Greenland or Antarctica: from zoom 5 on the tiles hold the rock under the ice there, up to zoom 4 the ice itself."""
    n = 2 ** zoom
    lon, lat = (x + 0.5) / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + 0.5) / n))))
    iceland = lon > -26 and lat < 68
    return lat < -60 or (lat > 59 and -73 < lon < -11 and not iceland and (lon > -57 or lat > 76))


def _from_coarser(zoom: int, x: int, y: int) -> np.ndarray:
    ox, oy = (x % 2) * 128, (y % 2) * 128
    return np.asarray(Image.fromarray(_terrarium_tile(zoom - 1, x // 2, y // 2)).resize((256, 256), Image.BILINEAR, box=(ox, oy, ox + 128, oy + 128)))


@lru_cache(maxsize=256)
def _terrarium_tile(zoom: int, x: int, y: int) -> np.ndarray:
    if zoom > 4 and _ice_sheet(zoom, x, y):  # half ice, half rock: a chessboard on the way from Europe (West Virginia, 2026-12-26)
        return _from_coarser(zoom, x, y)
    for attempt in range(4):
        try:
            r = requests.get(TERRARIUM.format(z=zoom, x=x, y=y), headers=HEADERS, timeout=(15, 60))
            r.raise_for_status()
            a = np.asarray(Image.open(io.BytesIO(r.content)).convert("RGB"), dtype=np.float32)
            return _without_holes(a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768, zoom, x, y)
        except (requests.RequestException, OSError):
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))


def _without_holes(a: np.ndarray, zoom: int, x: int, y: int) -> np.ndarray:
    """The finest tiles have holes: 850 pixels of -32768 m, blurred into what lies around them, on the top of Culebra Peak,
    Colorado, drawn as a dark green spot under the words THE MOUNTAIN (San Luis Valley, 2026-12-23). They are filled from
    the next coarser tile. Sea tiles, where low values are true, stay as they are."""
    if zoom == 0 or a.min() > -250 or (a.min() > -12000 and np.median(a) < 300):
        return a
    coarse = _from_coarser(zoom, x, y)
    hole = Image.fromarray((((a < -12000) | (a < coarse - 1000)) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
    return np.where(np.asarray(hole) > 0, coarse, a).astype(np.float32)


def _terrarium(bbox_m, W: int, H: int) -> np.ndarray:
    """The same grid as _request_merc from terrarium tiles (Web Mercator too): the zoom just finer than asked, resampled."""
    w, s_, e, n = bbox_m
    half = EARTH / 2
    zoom = min(15, max(0, math.ceil(math.log2(EARTH / 256 / ((e - w) / W)))))
    px = EARTH / 256 / 2 ** zoom  # metres a tile pixel
    x0, x1, y0, y1 = (w + half) / px, (e + half) / px, (half - n) / px, (half - s_) / px  # in tile pixels
    tx0, tx1, ty0, ty1 = int((x0 - 1) // 256), int((x1 + 1) // 256), int((y0 - 1) // 256), int((y1 + 1) // 256)
    big = np.empty(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), dtype=np.float32)
    # Eight at a time: a map of the whole country is some 170 tiles, and one after the other they took over ten minutes on a slow
    # line (West Virginia's opening, 26 December 2026).
    spots = [(tx, ty) for ty in range(ty0, ty1 + 1) for tx in range(tx0, tx1 + 1)]
    with ThreadPoolExecutor(8) as pool:
        for (tx, ty), tile in zip(spots, pool.map(lambda s: _terrarium_tile(zoom, s[0] % 2 ** zoom, s[1]), spots)):
            big[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = tile
    box = (x0 - tx0 * 256, y0 - ty0 * 256, x1 - tx0 * 256, y1 - ty0 * 256)
    return np.asarray(Image.fromarray(big).resize((W, H), Image.BILINEAR, box=box), dtype=np.float32).copy()


def _terrarium_lonlat(bbox, W: int, H: int) -> np.ndarray:
    """The grid of _request (even steps of longitude and latitude) from the same tiles."""
    w, s_, e, n = bbox
    my = lambda lat: EARTH / 2 / math.pi * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))
    top, bottom = float(my(n)), float(my(s_))
    z = _terrarium((w / 360 * EARTH, bottom, e / 360 * EARTH, top), W, H)
    lats = n - (np.arange(H) + 0.5) * (n - s_) / H
    rows = np.clip((top - my(lats)) / (top - bottom) * H - 0.5, 0, H - 1)
    lo = np.floor(rows).astype(int)
    hi = np.minimum(lo + 1, H - 1)
    f = (rows - lo)[:, None].astype(np.float32)
    return z[lo] * (1 - f) + z[hi] * f


def _request_merc(bbox_m, W: int, H: int) -> np.ndarray:
    """One exportImage call on the Web Mercator grid (bbox in EPSG:3857 metres: west, south, east, north), cached."""
    tag = hashlib.sha1(("m%.2f,%.2f,%.2f,%.2f,%d,%d" % (*bbox_m, W, H)).encode()).hexdigest()[:16]
    path = DEM_DIR / f"3dep_m2_{tag}.npy"  # m2: without the holes of the AWS tiles (2026-12-23)
    if path.exists():
        return np.load(path)
    params = {"bbox": ",".join(f"{v:.2f}" for v in bbox_m), "bboxSR": 3857, "imageSR": 3857, "size": f"{W},{H}",
              "format": "tiff", "pixelType": "F32", "noData": -9999,
              "interpolation": "RSP_BilinearInterpolation", "f": "image"}
    # Retried: server errors, and images cut off in transfer (2026-12-13 test render: "image file is truncated" on 2
    # of 23 views, which then fell back to satellite).
    # A hung service must not eat the job (2026-12-14: 148 min of preparation against the 150-min limit): two tries of at
    # most 90 s, then the same heights from the AWS terrain tiles.
    # Down for one view = down for the next: straight to AWS for 15 min instead of 3 min of waiting a view (2026-12-22).
    global _down_until
    z = None
    for attempt in range(2 if time.time() >= _down_until else 0):
        try:
            r = requests.get(URL, params=params, headers=HEADERS, timeout=(15, 90))
            r.raise_for_status()
            if not r.headers.get("Content-Type", "").startswith("image"):
                raise RuntimeError(f"3DEP returned {r.headers.get('Content-Type')}: {r.text[:300]}")
            z = np.asarray(Image.open(io.BytesIO(r.content)), dtype=np.float32).copy()
            break
        except (requests.RequestException, OSError, RuntimeError) as exc:
            if attempt == 0:
                time.sleep(5)
            else:
                print(f"  3DEP slow or down ({type(exc).__name__}): heights from the AWS terrain tiles", flush=True)
                _down_until = time.time() + 900
    if z is None:
        z = _terrarium(bbox_m, W, H)
    if z.shape != (H, W):
        raise RuntimeError(f"3DEP returned {z.shape[1]}x{z.shape[0]} px, asked for {W}x{H}")
    z[z < -1000] = np.nan
    np.save(path, z)
    return z


WORLD_SPAN = 60.0  # degrees: wider pictures come whole from the AWS tiles. 3DEP is a map of the US: Greenland was a chessboard in it, Labrador had a hole (2026-12-26)


def fetch_merc(box, W: int, H: int, tile_px: int = 1000) -> np.ndarray:
    """3DEP elevation (m) for a unit-Mercator box (x0, y0, x1, y1; y grows southwards) as W x H pixels on the Web
    Mercator grid, so the image lies on the map without warping. NaN where 3DEP has no data (outside the US)."""
    x0, y0, x1, y1 = box
    DEM_DIR.mkdir(parents=True, exist_ok=True)
    mx = lambda u: (u - 0.5) * EARTH
    my = lambda v: (0.5 - v) * EARTH
    if (x1 - x0) * 360 > WORLD_SPAN:
        bbox = (mx(x0), my(y1), mx(x1), my(y0))
        path = DEM_DIR / ("world2_" + hashlib.sha1(repr(([round(b) for b in bbox], W, H)).encode()).hexdigest() + ".npy")
        if not path.exists():
            np.save(path, _terrarium(bbox, W, H))
        return np.load(path)
    z = np.empty((H, W), dtype=np.float32)
    tiles = []
    for r0 in range(0, H, tile_px):
        for c0 in range(0, W, tile_px):
            r1, c1 = min(H, r0 + tile_px), min(W, c0 + tile_px)
            u0, u1 = x0 + (x1 - x0) * c0 / W, x0 + (x1 - x0) * c1 / W
            v0, v1 = y0 + (y1 - y0) * r0 / H, y0 + (y1 - y0) * r1 / H
            tiles.append(((r0, r1, c0, c1), (mx(u0), my(v1), mx(u1), my(v0))))
    # A few requests at a time: one 1000-px tile takes the service 9-16 s (2026-12-13), eight in a row over 2 min.
    with ThreadPoolExecutor(max_workers=4) as pool:
        parts = pool.map(lambda t: _request_merc(t[1], t[0][3] - t[0][2], t[0][1] - t[0][0]), tiles)
        for ((r0, r1, c0, c1), _), part in zip(tiles, parts):
            z[r0:r1, c0:c1] = part
    return z


def fill_gaps(z: np.ndarray, box, land: np.ndarray) -> np.ndarray:
    """Heights for the land pixels 3DEP has nothing for, from the AWS tiles: southern Labrador is an empty rectangle there, a dark
    box on the bright map of the whole country (West Virginia's opening, 26 December 2026). z, box as in fetch_merc; land: bool."""
    rows, cols = np.nonzero(~np.isfinite(z) & land)
    if not len(rows):
        return z
    (H, W), (x0, y0, x1, y1) = z.shape, box
    r0, r1 = max(0, rows.min() - 4), min(H, rows.max() + 5)
    c0, c1 = max(0, cols.min() - 4), min(W, cols.max() + 5)
    u, v = lambda c: (x0 + (x1 - x0) * c / W - 0.5) * EARTH, lambda r: (0.5 - y0 - (y1 - y0) * r / H) * EARTH
    bbox = (u(c0), v(r1), u(c1), v(r0))
    path = DEM_DIR / ("gap_" + hashlib.sha1(repr(([round(float(b)) for b in bbox], int(r1 - r0), int(c1 - c0))).encode()).hexdigest() + ".npy")
    if path.exists():
        other = np.load(path)
    else:
        other = _terrarium(bbox, int(c1 - c0), int(r1 - r0))
        np.save(path, other)
    out = z.copy()
    part = out[r0:r1, c0:c1]  # a view: written through
    part[...] = np.where(np.isfinite(part), part, other)
    return out


def pixel_lats(z: np.ndarray, bbox, res: float) -> np.ndarray:
    return bbox[3] - (np.arange(z.shape[0]) + 0.5) * res


def slope_deg(z: np.ndarray, bbox, res: float = 0.001) -> np.ndarray:
    dy = res * M_PER_DEG
    dx = (res * M_PER_DEG * np.cos(np.radians(pixel_lats(z, bbox, res))))[:, None]
    gy, gx = np.gradient(z)
    return np.degrees(np.arctan(np.hypot(gx / dx, gy / dy)))


def rasterize(geom, shape, bbox, res: float = 0.001) -> np.ndarray:
    H, W = shape
    w, _, _, n = bbox
    img = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(img)

    def px(coords):
        return [((x - w) / res, (n - y) / res) for x, y in coords]

    for poly in getattr(geom, "geoms", [geom]):
        draw.polygon(px(poly.exterior.coords), fill=1)
        for hole in poly.interiors:
            draw.polygon(px(hole.coords), fill=0)
    return np.asarray(img, dtype=bool)


def profile(a, b, step_m: float = 30.0, res: float = 0.0003, pad: float = 0.01):
    """Elevations every step_m metres along a -> b (lon, lat), bilinear from a 3DEP grid fetched around the line."""
    bbox = (min(a[0], b[0]) - pad, min(a[1], b[1]) - pad, max(a[0], b[0]) + pad, max(a[1], b[1]) + pad)
    z = fetch(bbox, res)
    lat0 = math.radians((a[1] + b[1]) / 2)
    dist = math.hypot((b[0] - a[0]) * M_PER_DEG * math.cos(lat0), (b[1] - a[1]) * M_PER_DEG)
    t = np.linspace(0.0, 1.0, max(2, int(dist / step_m) + 1))
    x = (a[0] + (b[0] - a[0]) * t - bbox[0]) / res - 0.5
    y = (bbox[3] - (a[1] + (b[1] - a[1]) * t)) / res - 0.5
    x0 = np.clip(np.floor(x).astype(int), 0, z.shape[1] - 2)
    y0 = np.clip(np.floor(y).astype(int), 0, z.shape[0] - 2)
    fx, fy = x - x0, y - y0
    v = (z[y0, x0] * (1 - fx) * (1 - fy) + z[y0, x0 + 1] * fx * (1 - fy)
         + z[y0 + 1, x0] * (1 - fx) * fy + z[y0 + 1, x0 + 1] * fx * fy)
    return t * dist, v
