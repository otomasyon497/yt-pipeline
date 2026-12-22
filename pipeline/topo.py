"""USGS historical topographic maps as one side of a before/after wipe (user, 2026-12-22: "old map to today").

A compare side written "topo:<scan>" shows that scanned map laid exactly over the view; the other side is today's aerial
photo or satellite picture. <scan> is the file name in USGS's Historical Topographic Map Collection without "_geo.tif",
e.g. topo:MT_Nashua_472866_1914_62500 (two sheets: join them with "+"). `python pipeline/topo.py <lon> <lat>` lists the
scans over a place. The maps are works of the U.S. Geological Survey: public domain. The paper margin is cut off at the
sheet's own corner coordinates, so only the drawn map lies on the ground.
"""
import json
import math
import re
import sys
import urllib.parse
from pathlib import Path

import numpy as np
import requests

from config import CACHE_DIR

EARTH = 40075016.68557849  # Web Mercator world width (m)
BASE = "https://prd-tnm.s3.amazonaws.com/StagedProducts/Maps/HistoricalTopo/GeoTIFF"
CREDIT = "Historical maps: U.S. Geological Survey, Historical Topographic Map Collection (public domain)"
SHEET = {24000: (.125, .125), 31680: (.125, .125), 62500: (.25, .25), 63360: (.25, .25), 100000: (1.0, .5), 125000: (.5, .5),
         250000: (2.0, 1.0)}  # scale -> sheet width and height in degrees
MIN_COVER = 0.985  # share of the visible view the sheets must cover
NAME = re.compile(r"^[A-Z]{2}_.+_\d+_(1[89]\d\d|20\d\d)_(\d+)$")


def parse(ref: str) -> list[str]:
    names = [n.strip().removesuffix(".tif").removesuffix("_geo") for n in ref.split(":", 1)[1].split("+")]
    for n in names:
        if not NAME.match(n) or int(NAME.match(n).group(2)) not in SHEET:
            raise ValueError(f"topo scan {n!r}: use the USGS file name, e.g. MT_Nashua_472866_1914_62500")
    return names


def year(ref: str) -> int:
    return max(int(NAME.match(n).group(1)) for n in parse(ref))


def _file(name: str) -> Path:
    path = CACHE_DIR / "topo" / f"{name}.tif"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        r = requests.get(f"{BASE}/{name[:2]}/{name}_geo.tif", timeout=300)
        r.raise_for_status()
        tmp = path.with_suffix(".part")
        tmp.write_bytes(r.content)
        tmp.replace(path)
        print(f"  topo map: {name}, {len(r.content) / 1e6:.1f} MB")
    return path


def mosaic(unit_box, px_width: int, out: Path, ref: str, feather=None, inner: float = 1.0) -> dict | None:
    """The scans of `ref` on a unit-Mercator box. inner: the visible share of the box (it is drawn wider than the view)."""
    import rasterio
    from PIL import Image
    from rasterio.transform import from_bounds
    from rasterio.warp import Resampling, reproject, transform as to_crs

    x0, y0, x1, y1 = unit_box
    w = int(px_width)
    h = max(64, round(w * (y1 - y0) / (x1 - x0)))
    grid = from_bounds((x0 - .5) * EARTH, (.5 - y1) * EARTH, (x1 - .5) * EARTH, (.5 - y0) * EARTH, w, h)
    lon = (x0 + (np.arange(w) + .5) / w * (x1 - x0)) * 360 - 180
    lat = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (y0 + (np.arange(h) + .5) / h * (y1 - y0))))))
    acc, seen = np.zeros((h, w, 3), np.uint8), np.zeros((h, w), bool)
    for name in parse(ref):
        with rasterio.open(_file(name)) as d:
            cx, cy = to_crs(d.crs, "EPSG:4326", [(d.bounds.left + d.bounds.right) / 2], [(d.bounds.top + d.bounds.bottom) / 2])
            sw, sh = SHEET[int(NAME.match(name).group(2))]
            west, south = math.floor(cx[0] / sw) * sw, math.floor(cy[0] / sh) * sh
            on = np.outer((lat >= south) & (lat <= south + sh), (lon >= west) & (lon <= west + sw)) & ~seen
            if not on.any():
                continue
            rgb = np.zeros((3, h, w), np.uint8)
            for b in range(3):
                reproject(rasterio.band(d, b + 1), rgb[b], dst_transform=grid, dst_crs="EPSG:3857", resampling=Resampling.cubic)
            acc[on] = np.moveaxis(rgb, 0, -1)[on]
            seen |= on
    my, mx = round(h * (1 - inner) / 2), round(w * (1 - inner) / 2)
    cover = float(seen[my:h - my, mx:w - mx].mean())
    if cover < MIN_COVER:
        raise ValueError(f"{ref}: the sheet covers {cover:.0%} of the view; add the next sheet with '+' or move the view")
    img = Image.fromarray(np.dstack([acc, (seen * 255).astype(np.uint8)]), "RGBA")
    out.parent.mkdir(parents=True, exist_ok=True)
    (feather(img) if feather else img).save(out, "WEBP", quality=90, method=4)
    return {"src": out.name, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "layer": "s2", "px": w, "dates": [f"{year(ref)}-01-01"]}


def scans(lon: float, lat: float) -> list[str]:
    q = urllib.parse.urlencode({"datasets": "Historical Topographic Maps", "bbox": f"{lon - .01},{lat - .01},{lon + .01},{lat + .01}", "max": 80,
                                "outputFormat": "JSON"})
    items = requests.get("https://tnmaccess.nationalmap.gov/api/v1/products?" + q, timeout=60).json().get("items", [])
    names = [Path((i.get("urls") or {}).get("GeoTIFF") or i.get("downloadURL") or "").stem.removesuffix("_geo") for i in items]
    return sorted({n for n in names if NAME.match(n)}, key=lambda n: NAME.match(n).group(1))


if __name__ == "__main__":
    print(json.dumps(scans(float(sys.argv[1]), float(sys.argv[2])), indent=1))
