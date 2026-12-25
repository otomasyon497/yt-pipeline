"""Sentinel-2 true-colour mosaics (10 m) for close map views.

Scenes: ESA Copernicus Sentinel-2 L2A surface reflectance, read straight from the AWS Open Data copy
(Cloud-Optimised GeoTIFFs, found through Element 84's Earth Search STAC; no account needed). Only the window
and overview level a view needs are downloaded. Licence: Copernicus Sentinel data is free for any use,
including commercial; credit "Contains modified Copernicus Sentinel data <years>".
"""
import hashlib
import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import rasterio
import rasterio.errors
import requests
import shapely
from PIL import Image, ImageEnhance, ImageFilter
from rasterio.enums import Resampling
from rasterio.transform import from_bounds
from affine import Affine
from rasterio.warp import reproject, transform_bounds
from rasterio.windows import Window
from rasterio.windows import from_bounds as from_bounds_window
from shapely.geometry import box as shp_box
from shapely.geometry import shape

from config import CACHE_DIR

STAC = "https://earth-search.aws.element84.com/v1/search"
OLDER = "sentinel-2-l2a"  # the first collection, for days "sentinel-2-c1-l2a" does not have
EARTH = 40075016.68557849  # Web Mercator world width (m)
RECENT = ("2023-01-01", "2024-12-31")  # default window for "today" mosaics
TONE_GAMMA = 0.72  # < 1 brightens dark ground; highlights barely move
CLOUD_SCL = {3, 8, 9, 10}  # cloud shadow, cloud medium/high, cirrus (Sen2Cor also flags bright sand: see mosaic)
GDAL_ENV = {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif",
            "GDAL_HTTP_MAX_RETRY": "4", "GDAL_HTTP_RETRY_DELAY": "2", "VSI_CACHE": "TRUE",
            "GDAL_HTTP_MERGE_CONSECUTIVE_RANGES": "YES", "GDAL_HTTP_MULTIPLEX": "YES", "GDAL_HTTP_VERSION": "2"}
# Seconds before each new try of a broken read. 3 + 6 + 9 s was too short: a busy line on the PC (70 photographs downloading at
# the same time) stopped a whole preparation (San Luis Valley, 2026-12-23), and a runner's hiccup would do the same to a render.
READ_WAITS = (3, 8, 20, 45, 60)
BANDS = ("red", "green", "blue", "scl")
YEARS_USED: set[int] = set()  # for the credit line


def read_env(attempt: int) -> dict:
    """GDAL settings of one try. From the second on, nothing of the address is taken from GDAL's own cache: a broken
    download would come back from there again and again."""
    return GDAL_ENV if attempt == 0 else {**GDAL_ENV, "VSI_CACHE": "FALSE", "CPL_VSIL_CURL_NON_CACHED": "/vsicurl/https://"}


def _post_page(body: dict) -> dict:
    for attempt in range(4):
        try:
            r = requests.post(STAC, json=body, timeout=90)
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(4 * (attempt + 1))
    return {"features": []}


def _post(body: dict) -> list[dict]:
    return _post_page(body)["features"]


# ---------------------------------------------------------------- pass planning (seamless wide mosaics)
# A view 2-3.5 degrees wide (its image 1.5 x that) needs two or three satellite passes: one swath is ~290 km. The
# least cloudy scene of each tile came from any day of a two-year window, so winter and spring tiles met in straight
# seams, a pass edge left a strip of Blue Marble between two swaths, and the colours changed block by block (Texas
# render 5b: Granite Mountain 6:14, Channing 9:52, Hartley County 7:34). Now the mosaic takes the fewest passes that
# cover the view, from days as close together as the clouds allow, colour-matched where they overlap and feathered
# across the seam; mosaic() reports what is left (quality: no-data share, seam strength) for maps.py to act on.
PASS_WINDOWS = (10, 20, 35, 60, 120, 800)  # days from the first pass the others may come from, tried in order
PASS_FIELDS = {"include": ["id", "geometry", "properties.datetime", "properties.eo:cloud_cover",
                           "properties.view:sun_elevation", "properties.s2:nodata_pixel_percentage",
                           "properties.grid:code"], "exclude": ["assets", "links"]}
FEATHER_FRAC = 1 / 30  # seam feather, share of the image width
SEAM_FIX = 0.022  # reflectance: a seam still this strong after matching is reported (and wide views drop S2)
NODATA_FIX = 0.004  # share of the view's coverable ground left without Sentinel-2 data


def _pass_of(it: dict) -> str:
    return it["id"][:3] + it["properties"]["datetime"][:10]


def _all_items(lonlat_box, start: str, end: str, max_cloud: float, cap: int = 4000) -> list[dict]:
    """Every scene (light records, no assets) touching the box in the window, under max_cloud."""
    body = {"collections": ["sentinel-2-c1-l2a"], "bbox": list(lonlat_box),
            "datetime": f"{start}T00:00:00Z/{end}T23:59:59Z", "limit": 1000,
            "query": {"eo:cloud_cover": {"lt": max_cloud}}, "fields": PASS_FIELDS}
    out: list[dict] = []
    while body is not None and len(out) < cap:
        page = _post_page(body)
        out += page.get("features", [])
        nxt = next((l for l in page.get("links", []) if l.get("rel") == "next" and l.get("body")), None)
        body = {**body, **nxt["body"]} if nxt and page.get("features") else None
    return out


def _plan_passes(items: list[dict], lonlat_box) -> tuple[list[str], list[str]]:
    """(chosen pass keys in fill order, reserve pass keys for holes): the fewest passes that cover the box, from the
    narrowest spread of days around one reference pass, clearest and highest sun first."""
    gx, gy = np.meshgrid(np.linspace(lonlat_box[0], lonlat_box[2], 56), np.linspace(lonlat_box[1], lonlat_box[3], 32))
    gx, gy = gx.ravel(), gy.ravel()
    target = shp_box(*lonlat_box)
    passes: dict[str, list[dict]] = {}
    for it in items:
        if it["properties"].get("s2:nodata_pixel_percentage", 0) >= 99.5 or not shape(it["geometry"]).intersects(target):
            continue
        passes.setdefault(_pass_of(it), []).append(it)
    if not passes:
        return [], []
    cover = {k: shapely.contains_xy(shapely.union_all([shape(i["geometry"]) for i in v]), gx, gy) for k, v in passes.items()}
    coverable = np.zeros(gx.size, dtype=bool)
    for c in cover.values():
        coverable |= c
    n = max(1, int(coverable.sum()))
    day = {k: date.fromisoformat(k[3:]) for k in passes}
    cloud = {k: max(float(i["properties"].get("eo:cloud_cover", 0)) for i in v) for k, v in passes.items()}
    sun = {k: min(float(i["properties"].get("view:sun_elevation", 0) or 0) for i in v) for k, v in passes.items()}
    share = {k: (cover[k] & coverable).sum() / n for k in passes}
    refs = sorted(passes, key=lambda k: (-(round(share[k], 1)), int(cloud[k]), -sun[k]))[:14]
    best = None
    for ref in refs:
        for win in PASS_WINDOWS:
            chosen, got = [ref], cover[ref].copy()
            pool = [k for k in passes if k != ref and abs((day[k] - day[ref]).days) <= win]
            while (coverable & ~got).sum() > 0.003 * n:
                gains = [(int((cover[k] & coverable & ~got).sum()), k) for k in pool if k not in chosen]
                gains = [(g, k) for g, k in gains if g > 0]
                if not gains:
                    break
                top = max(g for g, _ in gains)
                # among passes that add nearly as much, the closest in date, then the clearest
                g, k = min((x for x in gains if x[0] >= 0.8 * top), key=lambda x: (abs((day[x[1]] - day[ref]).days), int(cloud[x[1]])))
                chosen.append(k)
                got |= cover[k]
            full = (coverable & ~got).sum() <= 0.003 * n
            if full:
                break
        spread = max(abs((day[k] - day[ref]).days) for k in chosen)
        key = (not full, next(w for w in PASS_WINDOWS if spread <= w), len(chosen), int(max(cloud[k] for k in chosen)),
               -sun[ref], spread)
        if best is None or key < best[0]:
            best = (key, chosen, ref)
    _, chosen, ref = best
    reserve = sorted((k for k in passes if k not in chosen), key=lambda k: (abs((day[k] - day[ref]).days), cloud[k]))[:8]
    print(f"  sentinel-2: {len(chosen)} pass(es) {', '.join(k[3:] + ' ' + k[:3] for k in chosen)} cover the view"
          f" ({len(passes)} candidates)")
    return chosen, reserve


def _items_by_id(ids: list[str]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for i in range(0, len(ids), 100):
        for it in _post({"collections": ["sentinel-2-c1-l2a"], "ids": ids[i:i + 100], "limit": 100}):
            out[it["id"]] = it
    return out


def _planned(lonlat_box, start: str, end: str, max_cloud: float) -> list[dict]:
    """Full scene items in fill order: the planned passes (each pass's widest scene first), then reserves for holes."""
    light = _all_items(lonlat_box, start, end, max_cloud)
    chosen, reserve = _plan_passes(light, lonlat_box)
    if not chosen:
        return []
    target = shp_box(*lonlat_box)
    order = []
    for k in chosen + reserve:
        scenes = [i for i in light if _pass_of(i) == k]
        order += sorted(scenes, key=lambda i: -shape(i["geometry"]).intersection(target).area)
    full = _items_by_id([i["id"] for i in order])
    return [full[i["id"]] for i in order if i["id"] in full]


def _feather_into(acc: np.ndarray, rgb: np.ndarray, ok: np.ndarray, radius: float) -> None:
    """Blend a new scene into the mosaic near the edges of what is already there, where both see the ground, so the
    seam fades over `radius` px instead of cutting straight (the new scene then fills the rest as usual)."""
    have = np.isfinite(acc[..., 0])
    both = have & ok
    if not both.any() or have.all():
        return
    blur = Image.fromarray((have * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius / 2))
    keep = np.clip((np.asarray(blur, dtype=np.float32) / 255.0 - 0.5) * 2.0, 0.0, 1.0)  # 0 at the edge, 1 inside
    mix = both & (keep < 1.0)
    if mix.any():
        k = keep[mix][:, None]
        acc[mix] = acc[mix] * k + rgb[mix] * (1.0 - k)


def _seam_of(acc: np.ndarray, rgb: np.ndarray, ok: np.ndarray) -> float | None:
    """How different a scene still is from the mosaic where both see the ground (after colour matching): the 75th
    percentile of the mean channel difference on a 4x smoothed grid (reflectance). None for a sliver of overlap."""
    both = ok & np.isfinite(acc[..., 0])
    if both.sum() < 2000:
        return None
    h, w = (both.shape[0] // 4) * 4, (both.shape[1] // 4) * 4
    if h == 0 or w == 0:
        return None

    def small(a):
        return a[:h, :w].reshape(h // 4, 4, w // 4, 4, *a.shape[2:]).mean(axis=(1, 3))
    b = small(both.astype(np.float32)) > 0.99
    if b.sum() < 100:
        return None
    d = np.abs(small(np.where(both[..., None], acc, 0)) - small(np.where(both[..., None], rgb, 0))).mean(-1)[b]
    return float(np.percentile(d, 75))


def _search(lonlat_box, start: str, end: str, max_cloud: float) -> list[dict]:
    """Least-cloudy scenes per Sentinel-2 tile (MGRS) touching the box, best first.

    A single search returns at most a few hundred items and the clearest tiles fill it, so we first list the
    tiles (two recent months are enough to see every tile), then ask for the best scenes of each tile.
    """
    base = {"collections": ["sentinel-2-c1-l2a"], "bbox": list(lonlat_box), "datetime": f"{start}T00:00:00Z/{end}T23:59:59Z"}
    if start == end or (date.fromisoformat(end) - date.fromisoformat(start)).days <= 7:  # event imagery: few items
        # Collection 1 has no scenes of February - November 2022 yet (Klamath dams, 2026-12-18): the older collection does.
        return _by_pass(_post({**base, "limit": 200}) or _post({**base, "collections": [OLDER], "limit": 200}), lonlat_box)
    one_day = _covering_day(base, lonlat_box, max_cloud)
    probe_end = date.fromisoformat(end)
    probe = _post({**base, "datetime": f"{probe_end - timedelta(days=45)}T00:00:00Z/{probe_end}T23:59:59Z", "limit": 250,
                   "fields": {"include": ["id", "properties.grid:code"], "exclude": ["assets", "links", "geometry"]}})
    tiles = sorted({i["properties"].get("grid:code") for i in probe if i["properties"].get("grid:code")})
    items = []
    for tile in tiles:
        # Full scenes first: thin slivers at the edge of an orbit report ~0 % cloud but cover almost nothing.
        query = {"grid:code": {"eq": tile}, "eo:cloud_cover": {"lt": max_cloud}}
        found = _post({**base, "limit": 5, "query": {**query, "s2:nodata_pixel_percentage": {"lt": 5}},
                       "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}]})
        items += found or _post({**base, "limit": 3, "query": query,
                                 "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}]})
    # Scenes from the same day (same orbit pass) match in colour: put the days that cover most tiles first.
    tiles_per_day: dict[str, set] = {}
    for i in items:
        tiles_per_day.setdefault(i["properties"]["datetime"][:10], set()).add(i["properties"].get("grid:code"))
    return one_day + sorted(items, key=lambda i: (-len(tiles_per_day[i["properties"]["datetime"][:10]]),
                                                  i["properties"]["datetime"][:10], _rank(i)))


def _covering_day(base: dict, lonlat_box, max_cloud: float) -> list[dict]:
    """The scenes of the clearest day whose passes cover the whole box, best first ([] if no day does).

    The least cloudy scenes of each tile usually come from different days, and different days rarely match:
    tides on mudflats, wet ground, snow, crops (the Colorado delta split down the middle between a March and a
    May tile). The scenes of one day match, even when two satellites took them minutes apart.
    """
    target = shp_box(*lonlat_box)
    found = _post({**base, "limit": 300, "query": {"eo:cloud_cover": {"lt": max_cloud}},
                   "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}],
                   "fields": {"include": ["id", "geometry", "properties.datetime", "properties.eo:cloud_cover",
                                          "properties.view:sun_elevation"], "exclude": ["assets", "links"]}})
    days: dict[str, list[dict]] = {}
    for f in found:
        days.setdefault(f["properties"]["datetime"][:10], []).append(f)
    best = None
    for day, feats in days.items():
        cover = shapely.union_all([shape(f["geometry"]) for f in feats]).intersection(target).area / target.area
        if cover < 0.995:
            continue
        # Clear first (under 1 % counts as clear), then the highest sun: short shadows in canyons, no winter snow
        # (the clearest day of a two-year window at Hoover Dam was a January one).
        key = (int(max(f["properties"]["eo:cloud_cover"] for f in feats)),
               -min(f["properties"].get("view:sun_elevation", 0) for f in feats))
        if best is None or key < best[0]:
            best = (key, day)
    if best is None:
        return []
    day = best[1]
    print(f"  sentinel-2: {day} covers the whole view in one day")
    return _by_pass(_post({**base, "datetime": f"{day}T00:00:00Z/{day}T23:59:59Z", "limit": 50,
                           "query": {"eo:cloud_cover": {"lt": max_cloud}}}), lonlat_box)


def _by_pass(items: list[dict], lonlat_box) -> list[dict]:
    """Scenes, the satellite pass (satellite and day) that covers most of the box first, then by _rank.

    Since 2025 two satellites can pass on the same day minutes apart, and their colours differ (Lake Powell, 20 Sep
    2026: blue +20 across the tile boundary where S2A and S2B alternated). Filled pass by pass, a mosaic has one seam
    at most, at the edge of the first pass's swath.
    """
    target = shp_box(*lonlat_box)
    feet: dict[str, list] = {}
    for it in items:
        feet.setdefault(it["id"][:3] + it["properties"]["datetime"][:10], []).append(shape(it["geometry"]))
    share = {k: round(shapely.union_all(v).intersection(target).area / target.area, 3) for k, v in feet.items()}
    # Then the pass, and in it the scene, that covers most of the box alone: one scene over the whole view has no
    # seam at all (Barataria, 13 Oct 2026: S2B's 16RBT ended at 90.09 W inside views that S2A's 15RYN covered whole,
    # 13 minutes later with a different glint on the water; no colour match can hide that).
    alone = {it["id"]: round(shape(it["geometry"]).intersection(target).area / target.area, 2) for it in items}
    best = {k: max(alone[it["id"]] for it in items if it["id"][:3] + it["properties"]["datetime"][:10] == k) for k in feet}
    return sorted(items, key=lambda it: (-share[it["id"][:3] + it["properties"]["datetime"][:10]],
                                         -best[it["id"][:3] + it["properties"]["datetime"][:10]],
                                         it["id"][:3] + it["properties"]["datetime"][:10], -alone[it["id"]], _rank(it)))


def _rank(item: dict) -> tuple:
    p = item["properties"]
    return (p.get("s2:nodata_pixel_percentage", 0) > 50, round(p.get("eo:cloud_cover", 100), 1),
            p.get("s2:nodata_pixel_percentage", 0))


def _candidates(items: list[dict], lonlat_box) -> list[dict]:
    """Public COG scenes touching the box, least cloudy first, one per tile and acquisition (two satellites can
    pass on the same day, each covering part of a tile)."""
    out, seen = [], set()
    target = shp_box(*lonlat_box)
    for it in items:
        if not all(it["assets"].get(b, {}).get("href", "").startswith("https://") for b in BANDS[:3]):
            continue  # requester-pays JP2 copies are not readable without an AWS account
        key = (it["properties"].get("grid:code") or it["id"][4:10], it["properties"]["datetime"][:16])
        if key in seen or not shape(it["geometry"]).intersects(target):
            continue
        seen.add(key)
        out.append(it)
    return out


def _scale_offset(asset: dict) -> tuple[float, float]:
    b = (asset.get("raster:bands") or [{}])[0]
    return float(b.get("scale", 1e-4)), float(b.get("offset", 0.0))


def _read(href: str, dst: np.ndarray, dst_transform, ground_res: float, nearest: bool) -> None:
    """Warp the part of one COG band that covers `dst` (EPSG:3857) into it.

    Reads only the needed window, decimated to about the output resolution (GDAL then reads the matching
    overview), and reprojects that small array in memory.
    """
    h, w = dst.shape
    left, top = dst_transform * (0, 0)
    right, bottom = dst_transform * (w, h)
    with rasterio.open(href) as src:
        sb = transform_bounds("EPSG:3857", src.crs, left, bottom, right, top, densify_pts=21)
        win = from_bounds_window(*sb, transform=src.transform)
        win = win.intersection(Window(0, 0, src.width, src.height))
        if win.width < 1 or win.height < 1:
            return
        factor = max(1.0, ground_res / abs(src.res[0]) / 1.2)
        out_w, out_h = max(1, int(win.width / factor)), max(1, int(win.height / factor))
        data = src.read(1, window=win, out_shape=(out_h, out_w),
                        resampling=Resampling.nearest if nearest else Resampling.average)
        t = src.window_transform(win) * Affine.scale(win.width / out_w, win.height / out_h)
        reproject(data, dst, src_transform=t, src_crs=src.crs, dst_transform=dst_transform, dst_crs="EPSG:3857",
                  src_nodata=0, dst_nodata=0, resampling=Resampling.nearest if nearest else Resampling.bilinear)


def _tone(rgb: np.ndarray, valid: np.ndarray, stretch: bool) -> np.ndarray:
    """Reflectance -> display.

    Clear mosaics: light haze removal and a filmic shoulder (bright desert never clips).
    Event imagery (stretch=True, e.g. a dust storm day): percentile stretch on luminance, which brings the
    contrast back without changing the colours' balance.
    """
    out = np.empty_like(rgb)
    if stretch and valid.any():
        lum = rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11
        lo, hi = np.percentile(lum[valid], [0.8, 99.7])
        out = np.clip((rgb - lo) / max(1e-6, hi - lo), 0, 1) ** (1 / 1.12)
        return out
    for c in range(3):
        ch = rgb[..., c]
        vals = ch[valid]
        dark = min(float(np.percentile(vals, 0.5)), 0.05) if vals.size else 0.0
        v = np.clip(ch - dark * 0.8, 0, None)
        out[..., c] = (1 - np.exp(-v / 0.17)) / (1 - np.exp(-0.62 / 0.17))
    # Lift the shadows: true-colour marsh, forest and water sit at 3-6 % reflectance, and a whole episode came out
    # at a median frame brightness of 33/255 (Louisiana, 2026-11-13) next to a niche of bright painted maps.
    return np.clip(out, 0, 1) ** TONE_GAMMA


def _match_overlap(rgb: np.ndarray, ok: np.ndarray, ref: np.ndarray) -> np.ndarray:
    """Bring a later scene's colours to the scenes already in the mosaic, fitted where both see the ground.

    Tiles of one pass still differ when they sit in different UTM zones: Sen2Cor corrects each tile on its own
    (Louisiana, 13 Oct 2026: 15RYN darker than 16RBT, a straight seam at 90.1 W through Barataria Bay). Per channel,
    the 10th and 90th percentiles of the overlap set a gain and offset; a sliver of overlap is left alone.
    """
    both = ok & np.isfinite(ref[..., 0])
    if both.sum() < 2000:
        return rgb
    out = rgb.copy()
    for c in range(3):
        a10, a90 = np.percentile(ref[..., c][both], [10, 90])
        b10, b90 = np.percentile(rgb[..., c][both], [10, 90])
        gain = float(np.clip((a90 - a10) / max(b90 - b10, 1e-4), 0.6, 1.6))
        out[..., c] = rgb[..., c] * gain + (a10 - gain * b10)
    return out


HAZY = 0.32  # a land picture whose darkest 2 % are still this bright in green lies under smoke or thin cloud (clear: 0.12-0.18)


def hazy(path: Path) -> bool:
    """Smoke or thin cloud over the whole picture: no scene list calls it cloudy (Seney, summer 2025: a pale turquoise map)."""
    with Image.open(path) as im:
        a = np.asarray(im.convert("RGB").resize((320, 180), Image.BILINEAR), dtype=np.float32) / 255.0
    return float(np.percentile(a[..., 1], 2)) > HAZY


def last_summer() -> str:
    """The latest finished summer of the north, as a window."""
    now = time.gmtime()
    y = now.tm_year if now.tm_mon >= 10 else now.tm_year - 1
    return f"{y}-06-01/{y}-09-15"


def clear_mosaic(unit_box, px_width: int, out: Path, when: str | None = None, feather=None, mask=None) -> dict | None:
    """mosaic(), but a summer under smoke ("2025-06-01/2025-09-15") gives way to the same weeks of a year before (three tries).
    A window inside one month, a single day and a winter stay as asked: there the day itself, or its snow, is the subject."""
    r = mosaic(unit_box, px_width, out, when, feather, mask)
    a, _, b = (when or "").partition("/")
    summer = len(b) == 10 and a[:4] == b[:4] and a[5:7] in ("05", "06", "07", "08") and a[5:7] != b[5:7]
    if not r or not summer or not hazy(out):
        return r
    keep = out.read_bytes()
    for back in (1, 2, 3):
        y = str(int(a[:4]) - back)
        try:
            other = mosaic(unit_box, px_width, out, f"{y}{a[4:]}/{y}{b[4:]}", feather, mask)
        except Exception:
            other = None
        if other and not hazy(out):
            print(f"  sentinel-2: {when} lies under haze; {y} instead")
            return other
    out.write_bytes(keep)
    print(f"  sentinel-2: FIX: {when} lies under haze and no clear summer was found before it")
    return r


def mosaic(unit_box, px_width: int, out: Path, when: str | None = None, feather=None, mask=None) -> dict | None:
    """True-colour mosaic for a unit-Mercator box. `when` = "YYYY-MM-DD" for imagery of that day (events),
    "YYYY-MM-DD/YYYY-MM-DD" for the least cloudy scenes in that window (before/after pairs); otherwise the
    least cloudy recent scenes. Returns a raster placement like gibs.backdrop (plus scene "dates"), or None."""
    from geo import mx as geo_mx, my as geo_my
    from maps import unit_box_to_lonlat  # local import: maps imports this module

    x0, y0, x1, y1 = max(0.0, unit_box[0]), max(0.0, unit_box[1]), min(1.0, unit_box[2]), min(1.0, unit_box[3])
    width = int(min(px_width, 4096))
    height = max(64, round(width * (y1 - y0) / (x1 - x0)))
    lonlat = unit_box_to_lonlat((x0, y0, x1, y1))
    mid_lat = (lonlat[1] + lonlat[3]) / 2
    ground_res = (x1 - x0) * EARTH / width * math.cos(math.radians(mid_lat))  # metres per output pixel on the ground
    event = bool(when) and "/" not in when  # a single day: event imagery, no cloud mask, stretched tone
    # A one-day window "D/D" is a clear day picked by hand: normal tone, and no cloud mask either (Sen2Cor's false
    # cloud on bright ground would be filled from the other satellite's pass, in its colours).
    picked_day = bool(when) and "/" in when and len(set(when.split("/"))) == 1
    # v5: planned passes (fewest, closest days), every scene colour-matched and feathered in (seamless wide views);
    # v4m: tiles colour-matched in their overlap; v3: brighter tone (TONE_GAMMA); v4: widest scene first (_by_pass)
    version = "v5"
    key = hashlib.sha1(json.dumps([round(v, 7) for v in (x0, y0, x1, y1)] + [width, when, version]).encode()).hexdigest()
    cache = CACHE_DIR / "s2" / f"{key}.png"
    meta = cache.with_suffix(".json")
    if not cache.exists():
        if picked_day:
            items = _search(lonlat, *when.split("/"), 10)
        elif when and not event:
            items = _planned(lonlat, *when.split("/"), 10) or _search(lonlat, *when.split("/"), 10)
        elif when:
            d = date.fromisoformat(when)
            items = _search(lonlat, str(d - timedelta(days=1)), str(d + timedelta(days=1)), 70)
        else:
            items = _planned(lonlat, *RECENT, 12) or _search(lonlat, *RECENT, 12)
        scenes = _candidates(items, lonlat)
        if not scenes:
            return None
        transform = from_bounds((x0 - 0.5) * EARTH, (0.5 - y1) * EARTH, (x1 - 0.5) * EARTH, (0.5 - y0) * EARTH, width, height)
        acc = np.full((height, width, 3), np.nan, dtype=np.float32)
        # Coarse check points: which ones any scene can cover (open sea has no Sentinel-2 data at all).
        gx, gy = np.meshgrid(np.linspace(lonlat[0], lonlat[2], 64), np.linspace(lonlat[1], lonlat[3], 36))
        gx, gy = gx.ravel(), gy.ravel()
        px = np.clip(((np.asarray(geo_mx(gx)) - x0) / (x1 - x0) * width).astype(int), 0, width - 1)
        py = np.clip(((np.asarray(geo_my(gy)) - y0) / (y1 - y0) * height).astype(int), 0, height - 1)
        feet = [shape(it["geometry"]) for it in scenes]
        coverable = np.zeros(gx.size, dtype=bool)
        for foot in feet:
            coverable |= shapely.contains_xy(foot, gx, gy)

        def read_band(it, name):
            buf = np.zeros((height, width), dtype=np.float32)
            if name not in it["assets"]:
                return buf
            for attempt in range(len(READ_WAITS) + 1):  # transient network errors (DNS, resets) happen on long runs
                try:
                    with rasterio.Env(**read_env(attempt)):
                        _read(it["assets"][name]["href"], buf, transform, ground_res, nearest=(name == "scl"))
                    return buf
                except rasterio.errors.RasterioIOError:
                    if attempt == len(READ_WAITS):
                        raise
                    time.sleep(READ_WAITS[attempt])
            return buf

        used, read, seams = [], [], []
        raw = np.full_like(acc, np.nan)  # each pixel's first observation, before the cloud mask
        radius = max(24.0, width * FEATHER_FRAC)
        with ThreadPoolExecutor(max_workers=4) as pool:
            for it, foot in zip(scenes, feet):
                missing = coverable & np.isnan(acc[py, px, 0])
                if not missing.any():
                    break
                if not shapely.contains_xy(foot, gx[missing], gy[missing]).any():
                    continue
                # Cloud mask only for scenes with real clouds, never for event imagery: Sen2Cor flags
                # bright desert and dust as cloud, which punched holes into otherwise clear scenes.
                use_scl = not event and not picked_day and float(it["properties"].get("eo:cloud_cover", 0)) >= 2.0
                names = BANDS if use_scl else BANDS[:3]
                red, green, blue, *rest = pool.map(lambda b: read_band(it, b), names)
                bands = []
                for name, buf in zip(BANDS[:3], (red, green, blue)):
                    scale, offset = _scale_offset(it["assets"][name])
                    if it.get("collection") == OLDER:  # its files have the offset taken off already, whatever the
                        offset = 0.0  # metadata says (11 Jul 2022: values from 170 up, flagged "not applied")
                    bands.append(np.where(buf > 0, buf * scale + offset, np.nan))
                rgb = np.stack(bands, -1)
                ok = np.isfinite(rgb).all(-1)
                # The outermost pixels of a scene's data (swath and tile edges) are often darker or half-filled.
                ok &= np.asarray(Image.fromarray((ok * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))) > 0
                if read and not event:  # every later scene in the colours of the mosaic so far (cloud-free part)
                    rgb = _match_overlap(rgb, ok, acc if np.isfinite(acc[..., 0]).sum() >= 2000 else raw)
                first = ok & np.isnan(raw[..., 0])
                raw[first] = rgb[first]
                read.append(it)
                if rest:
                    scl = rest[0]
                    ok &= ~np.isin(scl.astype(np.int32), list(CLOUD_SCL))
                fill = ok & np.isnan(acc[..., 0])
                if fill.any():
                    seam = _seam_of(acc, rgb, ok)
                    if seam is not None:
                        seams.append(seam)
                    if not event:
                        _feather_into(acc, rgb, ok, radius)
                    acc[fill] = rgb[fill]
                    used.append(it)
        # Pixels the cloud mask removed and no other scene filled keep their first observation: Sen2Cor flags bright
        # ground (salt, sand, dust) as cloud, and the hole would show Blue Marble's blurred 2004 image through it.
        holes = np.isnan(acc[..., 0]) & np.isfinite(raw[..., 0])
        if holes.any():
            acc[holes] = raw[holes]
            used += [it for it in read if it not in used]
        scenes = used
        valid = np.isfinite(acc[..., 0])
        if not valid.any():
            return None
        filled = float(np.isfinite(acc[py, px, 0])[coverable].mean()) if coverable.any() else 0.0
        if filled < 0.9:  # a half-filled mosaic shows as a pale patch over Blue Marble: better none at all
            print(f"  sentinel-2: skipped, only {filled:.0%} of the view filled")
            return None
        disp = _tone(np.where(np.isfinite(acc), acc, 0), valid, stretch=event)
        img = Image.fromarray((disp * 255).astype(np.uint8))
        img = ImageEnhance.Color(img).enhance(1.22)
        img = img.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2))
        alpha = Image.fromarray((valid * 255).astype(np.uint8))
        img.putalpha(alpha)
        cache.parent.mkdir(parents=True, exist_ok=True)
        img.save(cache)
        YEARS_USED.update(int(i["properties"]["datetime"][:4]) for i in scenes)
        meta.write_text(json.dumps({"years": sorted({int(i["properties"]["datetime"][:4]) for i in scenes}),
                                    "scenes": [i["id"] for i in scenes],
                                    "dates": sorted({i["properties"]["datetime"][:10] for i in scenes}),
                                    "seam": round(max(seams), 4) if seams else None}), encoding="utf-8")
        print(f"  sentinel-2: {len(scenes)} scene(s) for {width}x{height} px at {ground_res:.0f} m/px"
              f"{' on ' + when if when else ''}; seam {max(seams) if seams else 0:.3f}")
    meta_d = json.loads(meta.read_text(encoding="utf-8"))
    YEARS_USED.update(meta_d["years"])
    img = Image.open(cache).convert("RGBA")
    if mask is not None:  # e.g. land only on wide views: sea tiles from different days look patchy
        m = np.asarray(mask((x0, y0, x1, y1), img.size), dtype=np.float32) / 255.0
        img.putalpha(Image.fromarray((np.asarray(img.getchannel("A"), dtype=np.float32) * m).astype(np.uint8)))
    if feather is not None:
        img = feather(img)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "WEBP", quality=86, method=4)
    return {"src": out.name, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "layer": "s2", "px": width,
            "dates": meta_d.get("dates", []), "seam": meta_d.get("seam")}


def credit() -> str | None:
    if not YEARS_USED:
        return None
    return f"Satellite images: contains modified Copernicus Sentinel data {', '.join(map(str, sorted(YEARS_USED)))}."
