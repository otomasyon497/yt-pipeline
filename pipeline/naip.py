"""USDA NAIP aerial photographs (0.6-1 m, lower 48 US states) for very close map views.

Sentinel-2's 10 m pixels look soft on views narrower than ~0.3 degrees (Texas render 6: Cal Farley's Boys Ranch 10:14,
Downtown Amarillo 10:49). NAIP is flown every two to three years in summer (leaf-on) for the US Department of
Agriculture; USGS The National Map serves the latest mosaic as an ArcGIS image service: one exportImage call per view,
4000 px at most. Public domain (US Government work); credit USDA Farm Service Agency / USGS The National Map.
"""
import hashlib
import io
import json
import time
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageFilter

from config import CACHE_DIR

SERVICE = "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer"
EARTH = 40075016.68557849  # Web Mercator world width (m)
MAX_PX = 4000
MAX_HOLES = 0.01  # share of a view without photographs (a border, open lake or sea) above which Sentinel-2 is used
CREDIT = ("Aerial photographs: USDA Farm Service Agency, National Agriculture Imagery Program (NAIP), via USGS "
          "The National Map (public domain).")
VERSION = "n1"


def _get(url: str, params: dict, timeout: int = 120) -> requests.Response:
    for attempt in range(4):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(4 * (attempt + 1))
    raise RuntimeError("unreachable")


def years(lonlat) -> list[int]:
    """NAIP years of the photographs that cover a lon/lat box ([] where there are none, e.g. outside the US)."""
    lon0, lat0, lon1, lat1 = lonlat
    r = _get(f"{SERVICE}/query", {
        "geometry": f"{lon0},{lat0},{lon1},{lat1}", "geometryType": "esriGeometryEnvelope", "inSR": 4326,
        "spatialRel": "esriSpatialRelIntersects", "where": "Category = 1", "outFields": "Year",
        "returnGeometry": "false", "f": "json"}, timeout=60)
    return sorted({int(f["attributes"]["Year"]) for f in r.json().get("features", []) if f["attributes"].get("Year")})


def coverage(unit_box, px_width: int = 480) -> float:
    """Share of a unit-Mercator box that NAIP photographs cover (0.0 outside the US), read from a small image, so
    tools/episode_check.py can tell on the PC which close views mosaic() will refuse (more than MAX_HOLES without
    photographs) and leave to Sentinel-2's 10 m pixels."""
    from geo import unmerc

    store = CACHE_DIR / "naip" / "coverage.json"  # one small request per view and episode_check run is slow (2 min)
    key = hashlib.sha1(json.dumps([round(v, 8) for v in unit_box] + [px_width, VERSION]).encode()).hexdigest()
    seen = json.loads(store.read_text(encoding="utf-8")) if store.exists() else {}
    if key in seen:
        return seen[key]
    x0, y0, x1, y1 = unit_box
    lon0, lat1 = unmerc(x0, y0)
    lon1, lat0 = unmerc(x1, y1)
    share = _share(unit_box, px_width) if years((lon0, lat0, lon1, lat1)) else 0.0
    seen[key] = share
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(json.dumps(seen), encoding="utf-8")
    return share


def _share(unit_box, px_width: int) -> float:
    x0, y0, x1, y1 = unit_box
    height = max(32, round(px_width * (y1 - y0) / (x1 - x0)))
    r = _get(f"{SERVICE}/exportImage", {
        "bbox": f"{(x0 - 0.5) * EARTH:.2f},{(0.5 - y1) * EARTH:.2f},{(x1 - 0.5) * EARTH:.2f},{(0.5 - y0) * EARTH:.2f}",
        "bboxSR": 3857, "imageSR": 3857, "size": f"{px_width},{height}", "format": "png", "pixelType": "U8",
        "renderingRule": json.dumps({"rasterFunction": "NaturalColor"}), "f": "image"}, timeout=120)
    if not r.headers.get("content-type", "").startswith("image/"):
        raise RuntimeError(f"NAIP returned {r.headers.get('content-type')}: {r.text[:300]}")
    a = np.asarray(Image.open(io.BytesIO(r.content)).convert("RGBA"), dtype=np.uint8)
    return 1.0 - float(((a[..., 3] < 128) | (a[..., :3].max(-1) < 3)).mean())  # holes as in mosaic()


def mosaic(unit_box, px_width: int, out: Path, feather=None) -> dict | None:
    """NAIP photograph of a unit-Mercator box as a raster placement on the 's2' layer (like sentinel.mosaic), or None
    where NAIP does not cover the box."""
    from geo import unmerc

    x0, y0, x1, y1 = unit_box
    width = int(min(px_width, 4096))
    height = max(64, round(width * (y1 - y0) / (x1 - x0)))
    key = hashlib.sha1(json.dumps([round(v, 8) for v in (x0, y0, x1, y1)] + [width, VERSION]).encode()).hexdigest()
    cache = CACHE_DIR / "naip" / f"{key}.jpg"
    meta = cache.with_suffix(".json")
    if not cache.exists():
        lon0, lat1 = unmerc(x0, y0)
        lon1, lat0 = unmerc(x1, y1)
        found = years((lon0, lat0, lon1, lat1))
        if not found:
            return None
        # Asked for up to 4000 px and reduced here (Lanczos): the server's own resampling aliases fine detail.
        scale = min(MAX_PX / width, MAX_PX / height, 2.0)
        w_req, h_req = max(width, round(width * scale)), max(height, round(height * scale))
        r = _get(f"{SERVICE}/exportImage", {
            "bbox": f"{(x0 - 0.5) * EARTH:.2f},{(0.5 - y1) * EARTH:.2f},{(x1 - 0.5) * EARTH:.2f},{(0.5 - y0) * EARTH:.2f}",
            "bboxSR": 3857, "imageSR": 3857, "size": f"{w_req},{h_req}", "format": "png", "pixelType": "U8",
            "interpolation": "RSP_BilinearInterpolation", "renderingRule": json.dumps({"rasterFunction": "NaturalColor"}),
            "f": "image"}, timeout=240)
        if not r.headers.get("content-type", "").startswith("image/"):
            raise RuntimeError(f"NAIP returned {r.headers.get('content-type')}: {r.text[:300]}")
        img = Image.open(io.BytesIO(r.content)).convert("RGBA")
        a = np.asarray(img, dtype=np.uint8)
        # No data comes back transparent (or pure black): a view on the coast or the border of the coverage.
        hole = (a[..., 3] < 128) | (a[..., :3].max(-1) < 3)
        if hole.mean() > MAX_HOLES:
            print(f"  naip: {hole.mean():.0%} of the view without photographs; Sentinel-2 instead")
            return None
        img = img.convert("RGB").resize((width, height), Image.LANCZOS)
        img = img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
        cache.parent.mkdir(parents=True, exist_ok=True)
        img.save(cache, "JPEG", quality=92)
        meta.write_text(json.dumps({"years": found}), encoding="utf-8")
        print(f"  naip: {width}x{height} px, {found}")
    img = Image.open(cache).convert("RGBA")
    if feather is not None:
        img = feather(img)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "WEBP", quality=88, method=4)
    return {"src": out.name, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "layer": "s2", "px": width,
            "source": "naip", "years": json.loads(meta.read_text(encoding="utf-8"))["years"]}
