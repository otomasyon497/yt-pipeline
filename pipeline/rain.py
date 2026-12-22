"""Normal yearly rain and snow as a map picture: layer "rain" of a map step (2026-12-22, first used in Eastern Montana).

NOAA nClimGrid normals 1991-2020 (public domain; the 48 states, 1/24 degree), kept in assets/climate/ as hundredths of an inch.
Two colours meet in a neutral middle over the shaded relief of terrain.py: warm = dry, grey = about 20 inches, where corn
and wheat begin to grow without irrigation, blue = wet. Outside the 48 states the picture is transparent.

at(lon, lat)                 inches a year at a point (fact checks)
image(box, px_width, out)    one WebP for a unit-Mercator box -> its raster placement (layer "rain") or None
    python pipeline/rain.py prcp-1991_2020-monthly-normals-v1.0.nc     builds the asset once from NOAA's file (280 MB)
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy import ndimage

import terrain
from config import ROOT

ASSET = ROOT / "assets" / "climate" / "rain_1991_2020.npz"
CREDIT = "Rain and snow: NOAA nClimGrid normals 1991-2020 (public domain)."
TITLE = "Rain and snow in a normal year"
UNIT = "inches"
# upper edge of each class in inches -> its colour (None = no upper edge)
CLASSES = [(10, (176, 82, 30)), (14, (217, 136, 70)), (18, (238, 203, 160)), (24, (228, 226, 220)), (32, (166, 203, 226)),
           (45, (84, 149, 203)), (None, (30, 88, 158))]


@lru_cache(maxsize=1)
def _grid() -> tuple[np.ndarray, np.ndarray, float, float, float]:
    """inches (gaps filled from the nearest land), how much a cell belongs to the 48 states (0-1, soft edge), and the grid's
    west edge, north edge and step in degrees. NOAA leaves lakes empty: they are filled, the map's own lake shapes cut them."""
    d = np.load(ASSET)
    raw = d["hundredths"].astype(np.float32) / 100.0
    known = raw > 0
    near = ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True)
    inside = ndimage.gaussian_filter(ndimage.binary_fill_holes(known).astype(np.float32), 1.0)  # no 4-km steps along the border
    return raw[tuple(near)], inside, float(d["west"]), float(d["north"]), float(d["step"])


def at(lon: float, lat: float) -> float:
    z, inside, west, north, step = _grid()
    r, c = (north - lat) / step - 0.5, (lon - west) / step - 0.5
    if not (0 <= r < z.shape[0] - 1 and 0 <= c < z.shape[1] - 1) or inside[round(r), round(c)] < 0.5:
        raise ValueError(f"{lon}, {lat}: outside the 48 states")
    return float(ndimage.map_coordinates(z, [[r], [c]], order=1)[0])


def paint(z: np.ndarray, box) -> np.ndarray:
    """Colours of the rain classes on the pixels of a Mercator box; NaN where NOAA has no data."""
    inches, inside, west, north, step = _grid()
    H, W = z.shape
    x0, y0, x1, y1 = box
    lon = (x0 + (np.arange(W) + 0.5) * (x1 - x0) / W - 0.5) * 360.0
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (y0 + (np.arange(H) + 0.5) * (y1 - y0) / H)))))
    rows, cols = np.meshgrid((north - lat) / step - 0.5, (lon - west) / step - 0.5, indexing="ij")
    v = ndimage.map_coordinates(inches, [rows, cols], order=1, mode="nearest")
    v = ndimage.gaussian_filter(v, max(1.0, step / 360.0 * W / (x1 - x0) * 0.6))  # no 4-km steps along the class edges
    ok = ndimage.map_coordinates(inside, [rows, cols], order=1, mode="constant", cval=0.0) > 0.5
    rgb = np.empty((H, W, 3), dtype=np.float32)
    rgb[:] = CLASSES[0][1]
    soft = np.maximum(np.abs(np.gradient(v, axis=0)) + np.abs(np.gradient(v, axis=1)), 1e-4) * 1.2  # about a pixel wide
    for (edge, _), (_, colour) in zip(CLASSES, CLASSES[1:]):
        t = np.clip((v - edge) / (2 * soft) + 0.5, 0.0, 1.0)[..., None]
        rgb = rgb * (1 - t) + np.array(colour, dtype=np.float32) * t
    rgb[~ok] = np.nan
    return rgb


def image(box, px_width: int, out: Path, mask=None) -> dict | None:
    return terrain.image(box, px_width, out, mask=mask, paint=paint, layer="rain")


def legend() -> dict:
    """What the renderer writes beside the map: the classes and the numbers between them."""
    return {"title": TITLE, "unit": UNIT, "colors": ["#%02x%02x%02x" % c for _, c in CLASSES], "edges": [e for e, _ in CLASSES if e is not None]}


def build(nc: str) -> None:
    import rasterio
    with rasterio.open(f"netcdf:{nc}:annprcp_norm") as d:
        mm, t = d.read(1), d.transform
    h = np.where(mm > 0, np.round(mm / 25.4 * 100), 0).astype(np.uint16)
    ASSET.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(ASSET, hundredths=h, west=t.c, north=t.f, step=t.a)
    print(f"{ASSET.name}: {h.shape[1]} x {h.shape[0]}, {(h > 0).sum():,} points, {ASSET.stat().st_size / 1e3:.0f} kB")


if __name__ == "__main__":
    build(sys.argv[1])
