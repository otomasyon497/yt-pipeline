"""Who holds the Mojave (EPA L3 14, geo/mojave.geojson): BLM's national Surface Management Agency map, counted pixel by
pixel from its cached tiles (BLM_Natl_SMA_Cached_with_PriUnk, level 9, ~250 m pixels here).

Why tiles: the SMA query service failed on its BLM and state layers on 2026-12-19, and the USGS small-scale federal
lands layer draws BLM land as broad outlines that swallow towns (Lancaster, Victorville and California City all fall
"inside BLM" there). The cached SMA map is BLM's own, with private land drawn white.

Each pixel inside the region is classed by the nearest legend colour (JPEG tiles, so within a tolerance); pixels near
no legend colour (outlines, labels) are left out of the shares. Tiles cached in .cache/geo/sma_tiles/.
    venv python -I episodes/mojave-desert/geo/measure_federal_tiles.py
"""
import io
import json
import math
import time
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw
from shapely.geometry import shape
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
CACHE = ROOT / ".cache/geo/sma_tiles"
URL = "https://gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_Cached_with_PriUnk/MapServer/tile/{z}/{y}/{x}"
Z = 9
LEGEND = {  # MapServer/legend, layers 21-31
    "DOD": (251, 180, 206), "BLM": (254, 230, 121), "NPS": (202, 189, 220), "USFS": (204, 235, 197),
    "USFW": (127, 204, 167), "USBR": (255, 255, 179), "BIA": (253, 180, 108), "Other federal": (228, 196, 159),
    "State": (179, 227, 238), "Local": (143, 181, 190), "Private or unknown": (255, 255, 255),
}
FEDERAL = ("DOD", "BLM", "NPS", "USFS", "USFW", "USBR", "Other federal")  # BIA = tribal trust land, counted apart

region = unary_union([shape(f["geometry"]) for f in json.loads((HERE / "mojave.geojson").read_text())["features"]])
x0, y0, x1, y1 = region.bounds
n = 2 ** Z


def tx(lon):
    return (lon + 180) / 360 * n


def ty(lat):
    return (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def tile(x, y):
    p = CACHE / f"{Z}_{y}_{x}.jpg"
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        for t in range(4):
            try:
                r = requests.get(URL.format(z=Z, y=y, x=x), timeout=60, headers={"User-Agent": "yt-pipeline map script"})
                r.raise_for_status()
                p.write_bytes(r.content)
                break
            except Exception as e:
                print("retry", x, y, type(e).__name__)
                time.sleep(5)
        else:
            raise SystemExit(f"tile {x},{y} failed")
    return np.asarray(Image.open(io.BytesIO(p.read_bytes())).convert("RGB"), dtype=np.int32)


names = list(LEGEND)
cols = np.array([LEGEND[k] for k in names], dtype=np.int32)
counts = np.zeros(len(names))
unclassed = 0.0
polys = list(region.geoms) if region.geom_type == "MultiPolygon" else [region]
for X in range(int(tx(x0)), int(tx(x1)) + 1):
    for Y in range(int(ty(y1)), int(ty(y0)) + 1):
        mask = Image.new("L", (256, 256), 0)
        d = ImageDraw.Draw(mask)
        for pg in polys:
            ring = lambda cs: [((tx(lon) - X) * 256, (ty(lat) - Y) * 256) for lon, lat in cs]
            d.polygon(ring(pg.exterior.coords), fill=1)
            for hole in pg.interiors:
                d.polygon(ring(hole.coords), fill=0)
        m = np.asarray(mask, dtype=bool)
        if not m.any():
            continue
        img = tile(X, Y)
        # Mercator pixels shrink toward the pole: weight each row by cos(lat) so counts are areas.
        lat_rows = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (Y + (np.arange(256) + 0.5) / 256) / n))))
        w = np.cos(np.radians(lat_rows))[:, None] * np.ones((1, 256))
        px = img[m]
        ww = w[m]
        dist = ((px[:, None, :] - cols[None, :, :]) ** 2).sum(-1)
        k = dist.argmin(1)
        ok = dist[np.arange(len(k)), k] < 30 ** 2
        np.add.at(counts, k[ok], ww[ok])
        unclassed += ww[~ok].sum()

tot = counts.sum()
print(f"classed {100 * tot / (tot + unclassed):.1f} % of the region's pixels (rest: outlines, labels)")
for k, c in sorted(zip(names, counts), key=lambda t: -t[1]):
    print(f"  {k:20s} {100 * c / tot:5.1f} %")
fed = sum(c for k, c in zip(names, counts) if k in FEDERAL)
print(f"federal (DOD, BLM, NPS, USFS, USFW, USBR, other): {100 * fed / tot:.1f} %")
