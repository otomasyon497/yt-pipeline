"""USDA NAIP aerial photographs (0.6-1 m, lower 48 US states) for very close map views.

Sentinel-2's 10 m pixels look soft on views narrower than ~0.3 degrees (Texas render 6: Cal Farley's Boys Ranch 10:14,
Downtown Amarillo 10:49). NAIP is flown every two to three years in summer (leaf-on) for the US Department of
Agriculture; USGS The National Map serves the latest mosaic as an ArcGIS image service: one exportImage call per view,
4000 px at most. Public domain (US Government work); credit USDA Farm Service Agency / USGS The National Map.

The image service was down for hours on 2026-12-22 (502, timeouts) in the middle of a render. Then the same photographs
come from Microsoft's Planetary Computer, file by file (archive()), and assets/naip/ holds views fetched on the PC
(tools/naip_store.py) for runners that neither source serves.
"""
import hashlib
import io
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageFilter

from config import CACHE_DIR, ROOT

SERVICE = "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer"
EARTH = 40075016.68557849  # Web Mercator world width (m)
MAX_PX = 4000
MAX_HOLES = 0.01  # share of a view without photographs (a border, open lake or sea) above which Sentinel-2 is used
CREDIT = ("Aerial photographs: USDA Farm Service Agency, National Agriculture Imagery Program (NAIP), via USGS "
          "The National Map (public domain).")
VERSION = "n1"
ARCHIVE_STAC = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
ARCHIVE_SAS = "https://planetarycomputer.microsoft.com/api/sas/v1/token/naip"
STORE = ROOT / "assets" / "naip"
_down_until = 0.0  # the image service failed on a view: it is left alone until then
_refused_until = 0.0  # the same for the archive


def _get(url: str, params: dict, timeout: int = 120) -> requests.Response:
    """One answer of the image service; two tries, because archive() has the same photographs when it is down."""
    for attempt in range(2):
        try:
            r = requests.get(url, params=params, timeout=(15, timeout))
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt == 1:
                raise
            time.sleep(4)
    raise RuntimeError("unreachable")


def _service(unit_box, lonlat, w: int, h: int) -> tuple[Image.Image, list[int]] | None:
    """The view as one picture of the USGS image service (RGBA, transparent where there is no photograph), or None
    where NAIP has nothing."""
    x0, y0, x1, y1 = unit_box
    found = years(lonlat)
    if not found:
        return None
    r = _get(f"{SERVICE}/exportImage", {
        "bbox": f"{(x0 - 0.5) * EARTH:.2f},{(0.5 - y1) * EARTH:.2f},{(x1 - 0.5) * EARTH:.2f},{(0.5 - y0) * EARTH:.2f}",
        "bboxSR": 3857, "imageSR": 3857, "size": f"{w},{h}", "format": "png", "pixelType": "U8",
        "interpolation": "RSP_BilinearInterpolation", "renderingRule": json.dumps({"rasterFunction": "NaturalColor"}),
        "f": "image"}, timeout=150)
    if not r.headers.get("content-type", "").startswith("image/"):
        raise RuntimeError(f"NAIP returned {r.headers.get('content-type')}: {r.text[:300]}")
    return Image.open(io.BytesIO(r.content)).convert("RGBA"), found


def archive(unit_box, lonlat, w: int, h: int, window: str | None = None) -> tuple[Image.Image, list[int]] | None:
    """The same view put together from the photographs' own files (cloud-optimised GeoTIFFs), the newest of every
    quarter quadrangle, or the newest inside `window` ("YYYY-MM-DD/YYYY-MM-DD") where there is one."""
    import rasterio
    from rasterio.enums import ColorInterp, Resampling
    from rasterio.transform import from_bounds
    from rasterio.vrt import WarpedVRT
    from landsat import ENV  # signed URLs end in a query string

    x0, y0, x1, y1 = unit_box
    left, right, top, bottom = (x0 - 0.5) * EARTH, (x1 - 0.5) * EARTH, (0.5 - y0) * EARTH, (0.5 - y1) * EARTH
    r = requests.post(ARCHIVE_STAC, timeout=(15, 60), json={
        "collections": ["naip"], "bbox": list(lonlat), "limit": 400, "sortby": [{"field": "datetime", "direction": "desc"}]})
    r.raise_for_status()
    items = r.json().get("features", [])
    if window and "/" in window:
        a, b = (int(d[:4]) for d in window.split("/"))
        items = [f for f in items if a <= int(f["properties"]["naip:year"]) <= b] or items
    quads: dict = {}
    for f in items:  # ca_m_3311640_se_11_060_20220415: map sheet and quarter; newest first
        quads.setdefault("_".join(f["id"].split("_")[2:4]), f)
    if not quads:
        return None
    token = requests.get(ARCHIVE_SAS, timeout=(15, 60)).json()["token"]
    # The files are read at about the size asked for (their overviews), never below one metre a pixel.
    grid = from_bounds(left, bottom, right, top, w, h)

    def read(f):
        for attempt in range(3):
            try:
                with rasterio.Env(**ENV), rasterio.open(f["assets"]["image"]["href"] + "?" + token) as src:
                    fine = max(1, round((right - left) / w / (src.res[0] / np.cos(np.radians((lonlat[1] + lonlat[3]) / 2)))))
                    # The infrared band of some older files (2016) is marked as alpha: outside of the file is black then.
                    marked = ColorInterp.alpha in src.colorinterp
                    with WarpedVRT(src, crs="EPSG:3857", transform=grid * grid.scale(1 / fine, 1 / fine), width=w * fine,
                                   height=h * fine, resampling=Resampling.bilinear, add_alpha=not marked) as vrt:
                        a = vrt.read(indexes=(1, 2, 3, vrt.count), out_shape=(4, h, w), resampling=Resampling.average)
                    if marked:
                        a[3] = np.where(a[:3].max(0) > 0, 255, 0)
                    return np.moveaxis(a, 0, -1)
            except rasterio.errors.RasterioIOError:
                if attempt == 2:
                    raise
                time.sleep(3 * (attempt + 1))

    canvas = np.zeros((h, w, 4), dtype=np.uint8)
    with ThreadPoolExecutor(6) as ex:
        for part in ex.map(read, quads.values()):
            empty = (canvas[..., 3] < 255) & (part[..., 3] >= 250)
            canvas[empty] = part[empty]
            canvas[empty, 3] = 255
    return Image.fromarray(canvas, "RGBA"), sorted({int(f["properties"]["naip:year"]) for f in quads.values()})


def _whole_years(window: str | None) -> list[int] | None:
    """[2016, 2016] for "2016-01-01/2016-12-31": the photographs of those flight years, whatever is newer."""
    m = re.fullmatch(r"(\d{4})-01-01/(\d{4})-12-31", window or "")
    return [int(m[1]), int(m[2])] if m else None


def _photographs(unit_box, lonlat, w: int, h: int, window: str | None) -> tuple[Image.Image, list[int]] | None:
    """The archive first: it has the newest flights (2025 over Montana, where the image service still served 2021, paler
    and softer: St. Marie's empty houses, 2026-12-22). Then the image service. A source that fails is left alone for 15
    minutes: waiting for its timeouts on every view ate the preparation time. Photographs of a given year are only in
    the archive."""
    global _down_until, _refused_until
    wanted = _whole_years(window)
    if wanted:
        got = archive(unit_box, lonlat, w, h, window)
        if got and not (wanted[0] <= got[1][0] and got[1][-1] <= wanted[1]):
            raise RuntimeError(f"no aerial photographs of {wanted} here, only of {got[1]}")
        return got
    got, answered = None, False
    if time.time() >= _refused_until:
        try:
            got, answered = archive(unit_box, lonlat, w, h, window), True
            if got and float(_holes(got[0]).mean()) <= MAX_HOLES:
                return got
        except Exception as exc:  # noqa: BLE001  (no answer, a refusal, an unreadable file: the image service)
            _refused_until = time.time() + 900
            print(f"  naip: the archive does not answer ({type(exc).__name__}); USGS image service", flush=True)
    if time.time() >= _down_until:
        try:
            return _service(unit_box, lonlat, w, h) or got
        except (requests.RequestException, RuntimeError, OSError, ValueError) as exc:
            _down_until = time.time() + 900
            print(f"  naip: USGS image service down ({type(exc).__name__})", flush=True)
    if not answered:
        raise RuntimeError("neither source of aerial photographs answers")
    return got


def years(lonlat) -> list[int]:
    """NAIP years of the photographs that cover a lon/lat box ([] where there are none, e.g. outside the US)."""
    lon0, lat0, lon1, lat1 = lonlat
    r = _get(f"{SERVICE}/query", {
        "geometry": f"{lon0},{lat0},{lon1},{lat1}", "geometryType": "esriGeometryEnvelope", "inSR": 4326,
        "spatialRel": "esriSpatialRelIntersects", "where": "Category = 1", "outFields": "Year",
        "returnGeometry": "false", "f": "json"}, timeout=25)  # a second when the service is well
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
    got = _photographs(unit_box, (lon0, lat0, lon1, lat1), px_width, max(32, round(px_width * (y1 - y0) / (x1 - x0))), None)
    share = 0.0 if got is None else 1.0 - float(_holes(got[0]).mean())
    seen[key] = share
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(json.dumps(seen), encoding="utf-8")
    return share


def _holes(img: Image.Image) -> np.ndarray:
    """Pixels without a photograph: they come back transparent (or pure black) on a coast or a border."""
    a = np.asarray(img, dtype=np.uint8)
    return (a[..., 3] < 128) | (a[..., :3].max(-1) < 3)


def mosaic(unit_box, px_width: int, out: Path, feather=None, window: str | None = None) -> dict | None:
    """NAIP photograph of a unit-Mercator box as a raster placement on the 's2' layer (like sentinel.mosaic), or None
    where NAIP does not cover the box. `window` picks the years when the picture has to come from the archive."""
    from geo import unmerc

    x0, y0, x1, y1 = unit_box
    width = int(min(px_width, 4096))
    height = max(64, round(width * (y1 - y0) / (x1 - x0)))
    key = hashlib.sha1(json.dumps([round(v, 8) for v in (x0, y0, x1, y1)] + [width, VERSION]
                                  + (_whole_years(window) or [])).encode()).hexdigest()
    cache = CACHE_DIR / "naip" / f"{key}.jpg"
    if not cache.exists() and (STORE / cache.name).exists():
        cache = STORE / cache.name
    meta = cache.with_suffix(".json")
    if not cache.exists():
        lon0, lat1 = unmerc(x0, y0)
        lon1, lat0 = unmerc(x1, y1)
        # Asked for up to 4000 px and reduced here (Lanczos): the server's own resampling aliases fine detail.
        scale = min(MAX_PX / width, MAX_PX / height, 2.0)
        w_req, h_req = max(width, round(width * scale)), max(height, round(height * scale))
        got = _photographs(unit_box, (lon0, lat0, lon1, lat1), w_req, h_req, window)
        if got is None:
            return None
        img, found = got
        hole = float(_holes(img).mean())  # a view on the coast or the border of the coverage
        if hole > MAX_HOLES:
            print(f"  naip: {hole:.0%} of the view without photographs; Sentinel-2 instead")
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
            "source": "naip", "key": key, "years": json.loads(meta.read_text(encoding="utf-8"))["years"]}
