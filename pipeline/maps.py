"""Map blocks: consecutive map shots share one continuous camera (rendered by Remotion's `MapBlock`).

build_block() writes remotion/public/media/<block>.json (+ imagery) with everything pre-computed in unit
Mercator coordinates (see geo.py) and frames relative to the block start: camera keyframes, vector layers
per level of detail, highlights, places, routes, arrows, choropleths and true-size outlines.
"""
import ast
import calendar
from datetime import date
from functools import lru_cache
import hashlib
import json
import os
import math
import re
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFilter
import searoute
import shapely
from shapely import affinity
from shapely.geometry import shape

import bathy
import commons
import geo
import gibs
import landsat
import naip
import nasa_media
import sentinel
import rain
import terrain
import topo
import worldcover
from config import CACHE_DIR, FPS, HEIGHT, LABEL_INSET, MAP_DRIFT, MAP_SAFE, ROOT, SHORT, UI_SCALE, WIDTH

Q = 10_000_000  # unit Mercator -> int quantisation (0.07 px at a 1-degree view)
RHO = 1.25  # flight curvature (van Wijk & Nuij); sqrt(2) is d3's default, lower = less zoom-out mid-flight
RELIEF_ON_SATELLITE = 0.45  # soft-light strength of the relief layer over satellite imagery (script.map_relief)
LODS = [("10m", 25.0), ("50m", 110.0), ("110m", 1e9)]  # Natural Earth scale, widest view span (degrees) it serves
WORLD = {"x": 0.5, "y": 0.45, "w": 1.0}
DEFAULT_SPAN = {"city": 5.0, "capital": 6.0, "port": 4.0, "site": 5.0, "event": 5.0, "sea": 14.0}
SFX_GAIN = {"whoosh": -2.0, "whoosh_long": 0.0, "pop": -6.0, "thump": -4.0, "swoosh": -3.0}
WORLD_BANK = "https://api.worldbank.org/v2/country/all/indicator/{code}?date={year}&format=json&per_page=20000"
WORLD_BANK_CREDIT = "Data: World Bank, World Development Indicators (CC BY 4.0)."
_WORLD_IMAGES: dict[str, dict] = {}
MIN_VISIBLE = 1.6  # seconds an overlay stays up even if the next shot starts sooner
S2_MAX_SPAN = 3.5  # views narrower than this (degrees) get Sentinel-2 imagery (2.0 until 2026-12-07: 2-3 degree county views sat on blurry Blue Marble, "broken" to the user; a seam between days is the lesser evil)
S2_CLEAN_SPAN = 2.0  # wider views keep Sentinel-2 only when the mosaic is clean (no seam, no hole): see _s2_problems
S2_FIRST_DAY = "2016-01-01"  # dated views before this use Landsat (Sentinel-2 coverage starts mid-2015, sparse that year)
GLOBE_HAND_SPAN = 40.0  # degrees: the globe intro hands over to the flat map at this width (see _step)
S2_SEA_SPAN = 1.5  # wider than this: Sentinel-2 on land only (sea from Blue Marble, no patchwork of days)
# 2026-12-10 (Texas render 6, "blurry maps"): the ESA WorldCover composite (worldcover.py, 10 m, one seamless year)
# replaces Blue Marble on every view up to WC_MAX_SPAN degrees, in blocks whose camera never goes wider (a wider frame
# would show its edge on Blue Marble: the renderer fades only 's2' images by size). Views up to S2_MAX_SPAN carry it on
# the 's2' layer (the renderer blurs 'day' images at close zoom to hide Blue Marble's pixels).
WC_MAX_SPAN = 16.0
NAIP_MAX_SPAN = 0.3  # US views narrower than this: NAIP aerial photographs (naip.py, ~1 m) instead of Sentinel-2's 10 m
SEASON_DAYS = 60  # a date window this long or longer picks a season's look (summer fields), not an event
TERRAIN_MAX_SPAN = 30.0  # script.map_terrain: views up to this wide (degrees) get the height-coloured relief
TERRAIN_FULL_SPAN = 22.0  # ...fully opaque up to here (a two-state view: WV + Ohio is 21) (MapBlock fades it out to TERRAIN_MAX_SPAN): no satellite close-ups
WC_MATCH = 0.6  # how far Sentinel-2 / NAIP close-ups are pulled to the composite's light (worldcover.match)  # out_dir -> world image placements already written in this run


# ---------------------------------------------------------------- small geometry helpers

def unit_pt(lon: float, lat: float) -> tuple[float, float]:
    return float(geo.mx(lon)), float(geo.my(lat))


def view_box(v: dict, grow: float = 1.0) -> tuple[float, float, float, float]:
    w = v["w"] * grow
    h = w * HEIGHT / WIDTH
    return v["x"] - w / 2, v["y"] - h / 2, v["x"] + w / 2, v["y"] + h / 2


def unit_box_to_lonlat(b) -> tuple[float, float, float, float]:
    lon0, lat1 = geo.unmerc(max(b[0], 0.0), max(b[1], 0.0))
    lon1, lat0 = geo.unmerc(min(b[2], 1.0), min(b[3], 1.0))
    return lon0, lat0, lon1, lat1


def union_box(boxes):
    boxes = [b for b in boxes if b]
    if not boxes:
        return None
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)


FREE_MARGIN = 110  # px above and below an outline on a long video when neither captions nor a text box need the room


def _margins(captions: bool | None) -> tuple[int, int]:
    """(top, bottom) px kept clear of what a map has to show. captions None: no captions and no on-screen text box on this map, so
    an outline may use their room (a tall area like the New Jersey Pinelands filled only half of the frame, 2026-12-23)."""
    if captions is None and not SHORT:
        return FREE_MARGIN, FREE_MARGIN
    return MAP_SAFE["top"], MAP_SAFE["bottom"] if captions else MAP_SAFE["top"]


def fit(bounds, captions: bool | None, min_span: float = 2.0) -> dict:
    """Camera (x, y, w) that shows unit-Mercator `bounds` inside the safe area (clear of captions)."""
    x0, y0, x1, y1 = bounds
    top, bottom = _margins(captions)
    sw = WIDTH - MAP_SAFE["left"] - MAP_SAFE["right"]
    sh = HEIGHT - top - bottom
    w = max((x1 - x0) * WIDTH / sw, (y1 - y0) * WIDTH / sh) * 1.16  # margin: the slow push-in eats ~10 % on long holds
    w = min(max(w, min_span / 360.0), 1.0)
    sx, sy = MAP_SAFE["left"] + sw / 2, top + sh / 2
    return {"x": (x0 + x1) / 2 - (sx - WIDTH / 2) * w / WIDTH, "y": (y0 + y1) / 2 - (sy - HEIGHT / 2) * w / WIDTH, "w": w}


TITLE_BAND = (650, 890)  # px: the dark band behind a chapter's title, bottom left (components/ChapterTag.tsx)
TITLE_COVERS = 0.03  # a title over more than this share of the coloured area moves the camera
TITLE_FRAMES = 112  # its cross-fade in, its 84 frames and its way out (timeline.CHAPTER_TAG_FRAMES)


def title_box(title: str) -> tuple[float, float, float, float]:
    """Screen box (px) of a chapter's title with the dark part of its band (its words as chapterBox in ChapterTag.tsx)."""
    words = 96 + 8 + 26 + len(title) * 70 * 0.43 + max(0, len(title) - 1) * 2 + 36
    return 0.0, TITLE_BAND[0], max(words, 900.0), TITLE_BAND[1]


def title_covers(title: str, view: dict, items) -> float:
    """Share of what the step shows (areas by their surface in the frame, else marks by number) that the title hides."""
    b, k = title_box(title), view["w"] / WIDTH
    box = shapely.box(view["x"] + (b[0] - WIDTH / 2) * k, view["y"] + (b[1] - HEIGHT / 2) * k,
                      view["x"] + (b[2] - WIDTH / 2) * k, view["y"] + (b[3] - HEIGHT / 2) * k)
    areas = [geo.to_unit(g).buffer(0) for kind, g in items if kind == "geom"]
    if areas:
        seen = shapely.union_all(areas).intersection(shapely.box(*view_box(view)))
        return seen.intersection(box).area / seen.area if seen.area else 0.0
    marks = [shapely.Point(g[0], g[1]) for kind, g in items if kind == "pt"]
    return sum(box.contains(m) for m in marks) / len(marks) if marks else 0.0


def beside_title(title: str, bounds, captions: bool | None, min_span: float) -> dict:
    """Camera that shows `bounds` clear of the chapter's title: above its band or right of it, whichever shows it larger."""
    x0, y0, x1, y1 = bounds
    top, bottom = _margins(captions)
    b, right, best = title_box(title), WIDTH - MAP_SAFE["right"], None
    for l, t, r, d in ((MAP_SAFE["left"], top, right, b[1] - 20), (b[2] + 30, top, right, HEIGHT - bottom)):
        if r - l < 400:
            continue
        w = min(max((x1 - x0) * WIDTH / (r - l) * 1.08, (y1 - y0) * WIDTH / (d - t) * 1.08, min_span / 360.0), 1.0)
        if best is None or w < best["w"] * 0.97:
            best = {"x": (x0 + x1) / 2 - ((l + r) / 2 - WIDTH / 2) * w / WIDTH,
                    "y": (y0 + y1) / 2 - ((t + d) / 2 - HEIGHT / 2) * w / WIDTH, "w": w}
    return best


def flight_length(a: dict, b: dict) -> float:
    """Length S of the smooth zoom-and-pan path (same formula as remotion/src/map/camera.ts)."""
    dx, dy = b["x"] - a["x"], b["y"] - a["y"]
    w0, w1 = a["w"], b["w"]
    d2 = dx * dx + dy * dy
    if d2 < 1e-18:
        return abs(math.log(w1 / w0)) / RHO
    d1 = math.sqrt(d2)
    b0 = (w1 * w1 - w0 * w0 + RHO ** 4 * d2) / (2 * w0 * RHO ** 2 * d1)
    b1 = (w1 * w1 - w0 * w0 - RHO ** 4 * d2) / (2 * w1 * RHO ** 2 * d1)
    r0 = math.log(math.sqrt(b0 * b0 + 1) - b0)
    r1 = math.log(math.sqrt(b1 * b1 + 1) - b1)
    return abs(r1 - r0) / RHO


def _flight(a: dict, b: dict):
    """The zoom-and-pan path from view a to view b, t in [0, 1] -> view (port of camera.ts flight())."""
    dx, dy = b["x"] - a["x"], b["y"] - a["y"]
    d2 = dx * dx + dy * dy
    rho2 = RHO * RHO
    if d2 < 1e-18:
        S = math.log(b["w"] / a["w"]) / RHO
        return lambda t: {"x": a["x"] + t * dx, "y": a["y"] + t * dy, "w": a["w"] * math.exp(RHO * t * S)}
    d1 = math.sqrt(d2)
    b0 = (b["w"] ** 2 - a["w"] ** 2 + rho2 * rho2 * d2) / (2 * a["w"] * rho2 * d1)
    b1 = (b["w"] ** 2 - a["w"] ** 2 - rho2 * rho2 * d2) / (2 * b["w"] * rho2 * d1)
    r0 = math.log(math.sqrt(b0 * b0 + 1) - b0)
    r1 = math.log(math.sqrt(b1 * b1 + 1) - b1)
    S = (r1 - r0) / RHO
    c0 = math.cosh(r0)

    def at(t: float) -> dict:
        u = a["w"] / (rho2 * d1) * (c0 * math.tanh(RHO * t * S + r0) - math.sinh(r0))
        return {"x": a["x"] + u * dx, "y": a["y"] + u * dy, "w": a["w"] * c0 / math.cosh(RHO * t * S + r0)}
    return at


def _ease(t: float) -> float:
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def hold_drift(held: float) -> float:
    """Seconds' worth of push-in after `held` seconds of hold: in for 16 s, eased back out, in again (camera.ts holdDrift)."""
    return held if held <= 16 else 8 * (1 + math.cos(math.pi * (held - 16) / 16))


def camera_at(cams: list[dict], f: float) -> dict:
    """The block camera at frame f, as the renderer moves it (camera.ts makeCamera: eased flights, slow push-in)."""
    keys = sorted(cams, key=lambda c: c["start"])
    if not keys:
        return dict(WORLD)
    paths: list = []

    def segment(k: int, fr: float) -> dict:
        key = keys[k]
        t = min(1.0, max(0.0, (fr - key["start"]) / key["frames"])) if key["frames"] > 0 else 1.0
        v = paths[k](_ease(t)) if t < 1 else {"x": key["x"], "y": key["y"], "w": key["w"]}
        held = max(0.0, fr - key["start"] - key["frames"]) / FPS
        # push-in up to 16 s (camera.ts HOLD_DRIFT_SEC; was 9: the closing map stood still, user 2026-12-12)
        return {"x": v["x"], "y": v["y"], "w": v["w"] * math.exp(-MAP_DRIFT * hold_drift(held))}

    for k, key in enumerate(keys):
        start = {"x": key["x"], "y": key["y"], "w": key["w"]} if k == 0 else segment(k - 1, key["start"])
        paths.append(_flight(start, key))
    k = max((i for i, c in enumerate(keys) if c["start"] <= f), default=-1)
    if k < 0:
        return {"x": keys[0]["x"], "y": keys[0]["y"], "w": keys[0]["w"]}
    return segment(k, f)


def flight_views(cams: list[dict], step: float = 2.0) -> list[dict]:
    """Views the camera passes through on its big zooms (more than `step` x between two stops), about `step` x apart,
    so imagery can be fetched for them too. Without them a pull-back from a 0.4-degree close-up to a 12-degree map
    crossed 1-3 degrees on Blue Marble's 500 m pixels alone, the whole frame blurred (Texas render 5b, 7:37), and
    the globe's dive landed through the same coarse pixels (0:59)."""
    keys = sorted(cams, key=lambda c: c["start"])
    out = []
    for a, b in zip(keys, keys[1:]):
        lo, hi = sorted((a["w"], b["w"]))
        if hi / lo <= step * 1.1:
            continue
        path = _flight(a, b)
        samples = [path(i / 240) for i in range(241)]
        w = lo * step
        while w < hi / 1.3:
            best = min(samples, key=lambda v: abs(math.log(v["w"] / w)))
            narrow = a if a["w"] < b["w"] else b  # the imagery of the close end (its day or window)
            out.append({"x": best["x"], "y": best["y"], "w": best["w"], "start": -1, "frames": 0,
                        **({"date": narrow["date"]} if narrow.get("date") else {})})
            w *= step
    return out


def encode(geom) -> list[list[int]]:
    """Rings / lines of a unit-Mercator geometry as flat int lists [x0, y0, x1, y1, ...] (x Q)."""
    out = []
    for g in getattr(geom, "geoms", [geom]):
        if g.is_empty:
            continue
        if g.geom_type == "Polygon":
            rings = [g.exterior, *g.interiors]
        elif g.geom_type == "LineString":
            rings = [g]
        else:
            out += encode(g)
            continue
        for ring in rings:
            a = np.asarray(ring.coords)[:, :2]
            if len(a) >= 2:
                out.append(np.round(a * Q).astype(np.int64).ravel().tolist())
    return out


def prepare_geom(geom_ll, region, w_finest: float, polygons: bool):
    """Clip a lon/lat geometry to a unit box, project, simplify to ~0.4 px at the finest view, drop specks."""
    if region is not None:
        lon0, lat0, lon1, lat1 = unit_box_to_lonlat(region)
        geom_ll = shapely.clip_by_rect(geom_ll, lon0, lat0, lon1, lat1)
    if geom_ll.is_empty:
        return None
    px = w_finest / WIDTH
    g = geo.to_unit(geom_ll).simplify(px * 0.4, preserve_topology=False)
    if polygons:
        parts = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area >= (1.2 * px) ** 2]
        g = shapely.MultiPolygon(parts) if parts else None
    return None if g is None or g.is_empty else g


# ---------------------------------------------------------------- name resolution

FILE_CREDITS: dict[str, str] = {}  # "file:<name>.geojson" -> its "credit" property
FILE_INNER: dict[str, object] = {}  # "file:<name>.geojson" -> its line features (drawn thin inside the region)


def resolve_area(name: str, episode_dir: Path | None = None, near: tuple[float, float] | None = None):
    """('country' | 'admin1' | 'custom', id, lon/lat geom, label, (lon, lat)) or None.

    near: (lon, lat) of what the map shows; of several states with one name it takes the nearest (geo.admin1), and a state
    there before a country of the same name on another continent (Georgia).

    "file:<name>.geojson" loads your own polygons from episodes/<slug>/geo/ (historical borders, empires);
    the label comes from a "name" property or the file name. "seafloor:<basin>:<metres>" is the bed a lake or
    inland sea would lose if its level fell that far (bathy.py), labelled "-10 METRES".
    """
    if name.startswith("seafloor:"):
        try:
            _, basin, metres = name.split(":")
            drop = float(metres)
        except ValueError:
            raise ValueError(f"{name!r}: use seafloor:<basin>:<metres>, e.g. seafloor:caspian:10") from None
        g = bathy.exposed(basin, drop)
        biggest = max(getattr(g, "geoms", [g]), key=lambda p: p.area)
        pt = biggest.representative_point()
        return "custom", name, g, f"−{drop:g} metres", (pt.x, pt.y)
    if name.startswith("file:"):
        if episode_dir is None:
            raise ValueError(f"{name!r}: custom GeoJSON needs the episode folder")
        path = episode_dir / "geo" / name[5:]
        if not path.exists():
            raise ValueError(f"{name!r}: {path} does not exist")
        data = json.loads(path.read_text(encoding="utf-8"))
        feats = data["features"] if data.get("type") == "FeatureCollection" else [data]
        # Simplified or reprojected polygons (rounded coordinates) can self-touch; repair them before the union, and
        # keep only the polygonal parts make_valid returns.
        parts, lines = [], []
        for f in feats:
            if f.get("geometry"):
                if f["geometry"]["type"] in ("LineString", "MultiLineString"):
                    lines.append(shape(f["geometry"]))  # e.g. county borders inside the region
                    continue
                fixed = shapely.make_valid(shape(f["geometry"]))
                parts += [p for p in getattr(fixed, "geoms", [fixed]) if p.geom_type in ("Polygon", "MultiPolygon")]
        if lines:
            FILE_INNER[name] = shapely.union_all(lines)
        if not parts:
            raise ValueError(f"{name!r}: no polygons in {path}")
        g = shapely.union_all(parts)
        label = next((f.get("properties", {}).get("name") for f in feats if f.get("properties", {}).get("name")), None)
        # A "credit" property (data source and licence) goes into the video's credits when the area is shown.
        credit = next((f.get("properties", {}).get("credit") for f in feats if f.get("properties", {}).get("credit")), None)
        if credit:
            FILE_CREDITS[name] = credit
        pt = g.representative_point()
        return "custom", name, g, label or path.stem.replace("_", " ").title(), (pt.x, pt.y)
    code = geo.country_code(name)
    hit = geo.admin1(name, near)
    if code:
        c = geo.country(code)
        if not (near and hit and hit[2][0] is not None and math.dist(c.label, near) > math.dist(hit[2], near) + 25):
            return "country", code, geo.country_geom(code, "10m"), c.name, c.label
    if hit:
        label, g, pt = hit
        return "admin1", name, g, label, pt if pt[0] is not None else (g.representative_point().x, g.representative_point().y)
    return None


def resolve_point(ref) -> tuple[float, float, str, str]:
    """(lon, lat, label, kind) for a PlaceRef: [lon, lat] or a gazetteer name / country."""
    if not isinstance(ref, str):
        return float(ref[0]), float(ref[1]), "", "site"
    area = resolve_area(ref) if geo.country_code(ref) else None
    if area:
        return area[4][0], area[4][1], area[3], "country"
    p = geo.place(ref)
    return p.lon, p.lat, p.name, p.kind


def lonlat_line_to_unit(coords) -> list[tuple[float, float]]:
    """Project a lon/lat polyline, unwrapping across the antimeridian so the line stays continuous."""
    a = np.asarray(coords, dtype=float)
    lon = np.degrees(np.unwrap(np.radians(a[:, 0])))
    return list(zip(((lon + 180.0) / 360.0).tolist(), geo.my(a[:, 1]).tolist()))


def great_circle(p0, p1, n: int = 72):
    lon0, lat0, lon1, lat1 = map(math.radians, (*p0, *p1))
    v0 = np.array([math.cos(lat0) * math.cos(lon0), math.cos(lat0) * math.sin(lon0), math.sin(lat0)])
    v1 = np.array([math.cos(lat1) * math.cos(lon1), math.cos(lat1) * math.sin(lon1), math.sin(lat1)])
    omega = math.acos(max(-1.0, min(1.0, float(v0 @ v1))))
    if omega < 1e-9:
        return [p0, p1]
    pts = []
    for t in np.linspace(0, 1, n):
        v = (math.sin((1 - t) * omega) * v0 + math.sin(t * omega) * v1) / math.sin(omega)
        pts.append((math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(max(-1.0, min(1.0, v[2]))))))
    return pts


LINES = Path(__file__).with_name("lines.json")


def line_credit(path: str) -> str | None:
    """Credit line for a curated polyline whose source is not Natural Earth (lines.json "_credits")."""
    return json.loads(LINES.read_text(encoding="utf-8")).get("_credits", {}).get(path)


def route_coords(route) -> list[tuple[float, float]]:
    if route.path:
        lines = json.loads(LINES.read_text(encoding="utf-8"))
        if route.path not in lines:
            raise ValueError(f"route path {route.path!r} is not in pipeline/lines.json")
        return [tuple(p) for p in lines[route.path]]
    stops = [resolve_point(p)[:2] for p in [route.from_, *route.via, route.to]]
    coords: list[tuple[float, float]] = []
    for a, b in zip(stops, stops[1:]):
        if route.mode == "sea":
            seg = searoute.searoute(a, b, append_orig_dest=True, restrictions=sorted({"northwest", *route.avoid}))
            part = [tuple(c) for c in seg.geometry["coordinates"]]
        elif route.mode == "air":
            part = great_circle(a, b)
        else:
            part = [a, b]
        coords += part if not coords else part[1:]
    return coords


def world_bank(code: str, year: int) -> dict[str, float]:
    cache = CACHE_DIR / "worldbank" / f"{code}_{year}.json"
    if not cache.exists():
        r = requests.get(WORLD_BANK.format(code=code, year=year), timeout=90)
        r.raise_for_status()
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(r.text, encoding="utf-8")
    payload = json.loads(cache.read_text(encoding="utf-8"))
    rows = payload[1] if isinstance(payload, list) and len(payload) > 1 and payload[1] else []
    return {r["countryiso3code"]: float(r["value"]) for r in rows if r.get("value") is not None and r.get("countryiso3code")}


# ---------------------------------------------------------------- the block plan

@dataclass
class Element:
    kind: str
    data: dict
    start: int
    end: int = 10 ** 9
    geom: object = None  # lon/lat geometry, built into the JSON at the end (needs the final camera plan)
    sub: int = 0
    bounds: tuple | None = None  # unit-Mercator box the camera keeps in frame while the element is on screen
    inner: object = None  # lon/lat lines drawn thin inside a highlight (e.g. its county borders)


@dataclass
class Plan:
    style: str
    captions: bool
    frames: int
    boxed: bool = False  # an on-screen text box stands on one of this block's maps
    cams: list = field(default_factory=list)  # {"start", "frames", "x", "y", "w"}
    elements: list = field(default_factory=list)
    layers: list = field(default_factory=list)  # {"f", "layer"}
    globe: dict | None = None
    events: list = field(default_factory=list)  # (frame, kind, gain_db)
    flights: list = field(default_factory=list)  # (frame, flight length) of every camera move (devices: big-move whoosh)
    credits: set = field(default_factory=set)
    warnings: list = field(default_factory=list)
    episode_dir: Path | None = None
    pins: set = field(default_factory=set)  # names of every place marked in the shot being built (its areas go unnamed)
    quiet: list = field(default_factory=list)  # (from, to) frames of the shots that want no background names (MapSpec.names)

    @property
    def room(self) -> bool | None:
        """What `fit` and `_inside_safe` keep clear: None = nothing above or below the map needs the room."""
        return None if not self.captions and not self.boxed else self.captions

    @property
    def view(self):
        return self.cams[-1] if self.cams else None

    def clear(self, at: int, sub: int | None = None, grace: int = 0, kinds=None) -> None:
        """End overlays at frame `at` (all, or only these `kinds`); with `grace`, anything that appeared less than `grace` frames
        ago stays a bit longer."""
        for e in self.elements:
            if e.end > at and (sub is None or e.sub == sub) and (kinds is None or e.kind in kinds):
                e.end = max(at, e.start + grace)

    def add(self, el: "Element") -> bool:
        """Add an overlay. One identical to an overlay still up, or cleared moments ago (the next shot of a merged
        block repeating it), continues that one instead of drawing in again: no reload at the shot change
        (user, 2026-12-07: "the same map loads again, the markings repeat"). Returns True if it is new."""
        for e in self.elements:
            if e.kind == el.kind and e.data == el.data and e.start <= el.start <= e.end + round(1.5 * FPS):
                e.end = max(e.end, el.end)
                return False
        self.elements.append(el)
        return True

    def move_to(self, target: dict, f: int, *, instant: bool = False) -> int:
        """Add a camera keyframe; returns the frame by which the move is mostly done."""
        cur = self.view
        if cur and abs(math.log(target["w"] / cur["w"])) < 0.05 and math.dist((cur["x"], cur["y"]), (target["x"], target["y"])) < cur["w"] * 0.03:
            return f
        if cur is None or instant:
            self.cams.append({"start": f, "frames": 0, **target})
            return f
        s = flight_length(cur, target)
        # 2026-11-05: about 30 % quicker (was 0.75 + 0.42 s, 0.9-2.8 s): the user found the moves heavy next to the feature demo
        seconds = min(max(0.6 + 0.3 * s, 0.8), 1.9)
        # Not before the last move is mostly done: a move starting inside another one jerked the view (1:08, 2026-12-07)
        last = self.cams[-1]
        start = max(f - round(0.25 * FPS), last["start"] + max(1, round(last["frames"] * 0.85)), 0)
        frames = round(seconds * FPS)
        self.cams.append({"start": start, "frames": frames, **target})
        self.flights.append((start, s))
        if s > 0.35:
            self.events.append((start, "whoosh", SFX_GAIN["whoosh"] + min(0.0, (s - 2.0) * 1.5)))
        return start + round(frames * 0.55)


def _inside_safe(bounds, view: dict, captions: bool | None, slack: float = 0.03) -> bool:
    """True if unit-Mercator `bounds` sit inside the view's safe area (clear of edges and captions)."""
    if bounds is None:
        return True
    k = view["w"] / WIDTH  # unit per pixel
    top, bottom = _margins(captions)
    x0 = view["x"] + (MAP_SAFE["left"] - WIDTH / 2) * k
    x1 = view["x"] + (WIDTH / 2 - MAP_SAFE["right"]) * k
    y0 = view["y"] + (top - HEIGHT / 2) * k
    y1 = view["y"] + (HEIGHT / 2 - bottom) * k
    pad = slack * view["w"]
    return bounds[0] >= x0 - pad and bounds[2] <= x1 + pad and bounds[1] >= y0 - pad and bounds[3] <= y1 + pad


def _bounds_of(items) -> tuple | None:
    boxes = []
    for kind, payload in items:
        if kind == "geom":
            boxes.append(geo.to_unit(payload).bounds)
        elif kind == "pt":
            boxes.append((payload[0], payload[1], payload[0], payload[1]))
        elif kind == "line":
            xs, ys = zip(*payload)
            boxes.append((min(xs), min(ys), max(xs), max(ys)))
    return union_box(boxes)


def _span_for(items) -> float:
    """Minimum span when framing: points alone get a sensible zoom instead of an infinite one."""
    kinds = [payload[2] for kind, payload in items if kind == "pt" and len(payload) > 2]
    if any(kind != "pt" for kind, _ in items):
        return 2.0
    return min((DEFAULT_SPAN.get(k, 5.0) for k in kinds), default=5.0)


# (box, window) of every aerial photograph the blocks prepared without pictures would have asked for: tools/naip_store.py --collect
# fetches exactly these on the PC, because the archive refuses GitHub's runners.
AERIAL_WANTS: list[tuple] = []
STREET_Q = 200_000_000  # finer than Q: a street view is 0.03-0.1 degrees wide (0.1 px at 0.03)
STREET_LATE = 0.6  # the last street starts at this part of the drawing time
STREET_CREDIT = "Streets drawn over aerial photographs: U.S. Census Bureau, TIGER/Line Shapefiles 2025 (public domain)."


def _street_net(spec, view: dict, episode_dir: Path) -> dict:
    """The lines of a step's `streets`: each starts at its end nearer to the middle of the view, the far ones later."""
    path = episode_dir / "geo" / spec.file[5:]
    lines = []
    for feat in json.loads(path.read_text(encoding="utf-8"))["features"]:
        g = shape(feat["geometry"])
        lines += [np.asarray(part.coords)[:, :2] for part in getattr(g, "geoms", [g]) if part.geom_type == "LineString"]
    if not lines:
        raise ValueError(f"streets: no lines in {path}")
    out, far = [], []
    for ll in lines:
        xy = np.column_stack([geo.mx(ll[:, 0]), geo.my(ll[:, 1])])
        d = np.hypot(xy[[0, -1], 0] - view["x"], xy[[0, -1], 1] - view["y"])
        out.append(xy if d[0] <= d[1] else xy[::-1])
        far.append(float(d.min()))
    top = max(far) or 1.0
    order = sorted(range(len(out)), key=far.__getitem__)
    return {"q": STREET_Q, "lines": [np.round(out[i] * STREET_Q).astype(np.int64).ravel().tolist() for i in order],
            "late": [round(STREET_LATE * far[i] / top, 3) for i in order], "span": STREET_LATE,
            "tint": spec.color, "draw": round(spec.seconds * FPS), "veil": spec.veil}


def _step(plan: Plan, step, f: int, sub: int, sub_end: int, globe: bool, next_f: int | None = None,
          first: bool = False, title: tuple[str, int] | None = None) -> None:
    """title: (words, last frame) of a chapter's title that stands over this step."""
    if step.clear:
        plan.clear(*((f, sub) if step.clear is True else (f, None, 0, step.clear)))  # named kinds: also those an earlier shot left standing

    # Everything this step shows, resolved to geometry (used for auto-framing too).
    frame_items = []
    highlights = []
    tint_of = {}
    near = ((step.view.lon, step.view.lat) if step.view else tuple(geo.unmerc(plan.view["x"], plan.view["y"])) if plan.view else None)
    for name in step.highlight:
        # "Western Australia@red": a solid colour for that region (accent | alt | red | blue | green | neutral). The niche's
        # hits paint their subject in one strong colour over the satellite base (research 2026-11-13).
        name, _, tint = name.partition("@")
        # "...@red:quiet": the area without its name (many areas at once crowd the map with names: Mojave 9:43).
        tint, _, mode = tint.partition(":")
        if tint and tint not in ("accent", "alt", "red", "blue", "green", "neutral"):
            raise ValueError(f"map highlight tint {tint!r}: use accent, alt, red, blue, green or neutral")
        if mode and mode != "quiet":
            raise ValueError(f"map highlight {name!r}: unknown mode {mode!r} (only :quiet)")
        area = resolve_area(name, plan.episode_dir, near)
        if area is None:
            raise ValueError(f"map highlight {name!r} is not a country, state/province, file:<name>.geojson or seafloor:<basin>:<m>")
        if name.startswith("seafloor:"):
            plan.credits.add(bathy.CREDIT)
        if name in FILE_CREDITS:
            plan.credits.add(FILE_CREDITS[name])
        if mode == "quiet":
            area = (*area[:3], "", area[4])
        highlights.append(area)
        if tint:
            tint_of[area[1]] = tint
        if name.startswith("seafloor:") and step.view:
            continue  # a drawdown covers a whole basin: it is a layer under the hand-picked view, not the subject to frame
        frame_items.append(("geom", geo.main_body(area[2]) if area[0] == "country" else area[2]))
    places = []
    for p in step.places:
        if p.lon is not None:
            lon, lat, label, kind = p.lon, p.lat, p.name, p.kind or "city"
        else:
            lon, lat, label, kind = resolve_point(p.name)
            label = p.name
            kind = p.kind or ("site" if kind == "country" else kind)
        x, y = unit_pt(lon, lat)
        places.append({"label": p.name if p.label is None else p.label, "marker": kind, "x": x, "y": y, "icon": p.icon,
                       "tint": p.tint})
        frame_items.append(("pt", (x, y, kind)))
    routes = []
    for r in step.routes:
        pts = lonlat_line_to_unit(route_coords(r))
        if r.path and (credit := line_credit(r.path)):
            plan.credits.add(credit)
        routes.append((r, pts))
        if not r.cross:
            frame_items.append(("line", pts))
    arrows = []
    for a in step.arrows:
        p0, p1 = resolve_point(a.from_), resolve_point(a.to)
        arrows.append((a, unit_pt(*p0[:2]), unit_pt(*p1[:2])))
        frame_items.append(("line", _arrow_hull(unit_pt(*p0[:2]), unit_pt(*p1[:2]), a.bend)))
    callouts = []
    for c in step.callouts:
        lon, lat = resolve_point(c.where)[:2]
        x, y = unit_pt(lon, lat)
        callouts.append({"x": x, "y": y, "value": c.value, "label": c.label, "from": c.count_from, "tint": c.color})
        frame_items.append(("pt", (x, y, "site")))
    measures = []
    for m in step.measures:
        a, b = resolve_point(m.from_)[:2], resolve_point(m.to)[:2]
        p0, p1 = unit_pt(*a), unit_pt(*b)
        label = (m.label or "{d}").replace("{d}", _length_text(_geodesic_m(a, b), m.unit))
        measures.append({"from": p0, "to": p1, "label": label, "draw": round(0.8 * FPS)})
        frame_items.append(("line", [p0, p1]))
    true_size = None
    if step.true_size:
        code = geo.country_code(step.true_size.country)
        if not code:
            raise ValueError(f"true_size country {step.true_size.country!r} not found")
        body = geo.main_body(geo.country_geom(code, "50m"))
        to = resolve_point(step.true_size.to)[:2]
        c = body.centroid
        true_size = (code, body, (c.x, c.y), to)
        moved = affinity.translate(body, to[0] - c.x, to[1] - c.y)
        frame_items += [("geom", body), ("geom", moved)]

    # Camera
    target = None
    if step.view:
        target = {"x": float(geo.mx(step.view.lon)), "y": float(geo.my(step.view.lat)), "w": step.view.span / 360.0}
        if frame_items and not _inside_safe(_bounds_of(frame_items), target, plan.room, slack=0.0):
            # Content wins over a hand-picked view: every arrow, route, area and marker of this step must show from
            # start to end, so zoom out around them and keep the middle of the requested view.
            # The hand-picked span is the zoom floor: _span_for's 2-degree floor (meant for countries) would throw
            # away a close view of a small area that only just misses the safe box.
            target = fit(union_box([_bounds_of(frame_items), view_box(target, 0.4)]), plan.room,
                         min(_span_for(frame_items), step.view.span))
    elif step.world:
        target = dict(WORLD)
    elif step.focus:
        items = []
        for ref in step.focus:
            if not isinstance(ref, str):
                items.append(("pt", (*unit_pt(ref[0], ref[1]), "site")))
            elif (code := geo.country_code(ref)) is not None:
                items.append(("geom", geo.main_body(geo.country_geom(code, "10m"))))
            elif (p := _place_or_none(ref)) is not None:
                items.append(("pt", (*unit_pt(p.lon, p.lat), p.kind)))
            elif (area := resolve_area(ref, plan.episode_dir, near)) is not None:
                items.append(("geom", area[2]))
            else:
                raise ValueError(f"map focus {ref!r} is not a country, place or state/province")
        target = fit(_bounds_of(items), plan.room, _span_for(items))
    elif plan.view is None:
        target = fit(_bounds_of(frame_items), plan.room, _span_for(frame_items)) if frame_items else dict(WORLD)
    elif frame_items and not _inside_safe(_bounds_of(frame_items), plan.view, plan.room):
        # The camera follows the new content and keeps what is on screen right now from earlier steps in frame
        # (overlays that are already out of view, e.g. a city from a world view, do not pull it back out).
        cur = view_box(plan.view)
        still = [e.bounds for e in plan.elements if e.end > f and e.bounds and e.bounds[0] < cur[2] and cur[0] < e.bounds[2]
                 and e.bounds[1] < cur[3] and cur[1] < e.bounds[3]]
        target = fit(union_box([_bounds_of(frame_items), *still]), plan.room, _span_for(frame_items))

    # A chapter's title lies over the bottom left of its first map and hid the very area it spoke of (West Virginia: all
    # eight chapters, 2026-12-25): the camera starts with the area beside the title and glides home when that has left.
    home = None
    if title and target is not None and not globe and not SHORT and not step.compare and not step.world and frame_items \
            and title_covers(title[0], target, frame_items) > TITLE_COVERS:
        aside = beside_title(title[0], _bounds_of(frame_items), plan.room, target["w"] * 360 * 0.8)
        if aside["w"] <= target["w"] * 2.2:
            home, target = (dict(target) if not step.date else None), aside
        else:
            plan.warnings.append(f"FIX: the chapter's title '{title[0]}' covers the subject of its first map; give the step a view with it above or right of the title")
    if target is not None and step.date:
        target["date"] = step.date  # imagery of that day around this view (events)
    appear = f
    if globe and target is not None:
        g_frames = min(max(round(3.4 * FPS), 1), max(sub_end - f - 12, round(2.0 * FPS)))
        lon, lat = geo.unmerc(target["x"], target["y"])
        # The globe hands over to the flat map at GLOBE_HAND_SPAN, where its world texture is still sharp, and the
        # flat map zooms the rest of the way on its own imagery straight into the first view. Diving all the way on
        # the globe went through its texture's 10 km pixels and landed beside the target while it still spun
        # (Texas render 5b, 0:58-1:00: blocky, over Baja California instead of the Panhandle).
        hand = {"x": target["x"], "y": target["y"], "w": max(target["w"], GLOBE_HAND_SPAN / 360.0)}
        zoom = 0
        if hand["w"] > target["w"] * 1.3:
            zoom = round(min(max(0.6 + 0.3 * flight_length(hand, target), 0.8), 1.4) * FPS)
            zoom = min(zoom, max(0, g_frames - round(1.4 * FPS)))
        g_glob = g_frames - zoom
        plan.globe = {"frames": f + g_glob, "toLon": lon, "toLat": lat, "fromLon": lon - 75.0, "fromLat": 18.0}
        if zoom:
            plan.cams.append({"start": f + g_glob, "frames": 0, **hand})
            plan.cams.append({"start": f + g_glob + 1, "frames": zoom, **target})
        else:
            plan.move_to(target, f + g_frames, instant=True)
        plan.events.append((f, "whoosh_long", SFX_GAIN["whoosh_long"]))
        appear = f + g_frames - 4
    elif target is not None:
        appear = plan.move_to(target, f)
        if home and min(next_f if next_f is not None else sub_end, sub_end) - title[1] >= 3 * FPS:
            plan.move_to(home, title[1])

    if step.compare:  # before/after wipe over the view the camera now holds
        c, cam = step.compare, plan.view
        # On the block's first step the 'before' image is there from frame 0, so the present-day imagery
        # underneath never shows before the wipe. hold: given seconds, else until the shot's next step
        # (the narration cue), else 1.8 s; frames counted from the element's start.
        start = 0 if first else max(0, appear - 8)
        hold = (round(c.hold * FPS) + appear - start if c.hold is not None
                else max(0, next_f - start) if next_f is not None else round(1.8 * FPS) + appear - start)
        plan.elements.append(Element("compare", {
            "cam": {"x": cam["x"], "y": cam["y"], "w": cam["w"]}, "before": c.before, "after": c.after,
            "source": c.source, "labelBefore": c.label_before, "labelAfter": c.label_after,
            "hold": hold, "wipe": round(c.seconds * FPS)}, start, sub=sub))
        plan.events.append((start + hold, "swoosh", SFX_GAIN["swoosh"]))

    if step.streets:
        if plan.add(Element("streets", _street_net(step.streets, plan.view, plan.episode_dir), 0 if first else appear, sub=sub)):
            plan.events.append((0 if first else appear, "swoosh", SFX_GAIN["swoosh"]))
        plan.credits.add(STREET_CREDIT)

    # Overlays, staggered so they land one after another.
    k = 0
    new_area = False
    # A pin with the same name as an area in the step names it once: both names printed side by side
    # (Mojave render 4: "CALIFORNIA CITY" twice at 14:30, "LAKE HAVASU CITY" twice at 15:24).
    # The same across the steps of a shot: the area came first, its pin some words later, and both names stood there
    # (Salton Sea 1:22-1:38: "SALTON CITY" and "NORTH SHORE" twice). plan.pins = every pin of the shot (build_block).
    pin_names = {pl["label"].strip().lower() for pl in places if pl.get("label")} | plan.pins
    highlights = [(a, b, c, "" if (d or "").strip().lower() in pin_names else d, e) for a, b, c, d, e in highlights]
    for code_kind, code, geom, label, pt in highlights:
        x, y = unit_pt(*pt)
        body = geo.main_body(geom) if code_kind == "country" else geom
        for e in plan.elements:  # painted again in another colour: the new one replaces it (0:26: "SALTON SEA" twice)
            if e.kind == "highlight" and e.data["id"] == code and e.data["tint"] != tint_of.get(code) and e.end > appear + 3 * k:
                e.end = max(e.start + 1, appear + 3 * k + 8)
        if plan.add(Element("highlight", {"id": code, "name": label, "lx": x, "ly": y, "dim": step.dim, "tint": tint_of.get(code)},
                            appear + 3 * k, geom=geom, sub=sub, bounds=_bounds_of([("geom", body)]), inner=FILE_INNER.get(code))):
            new_area = True
            k += 1
    if new_area:
        plan.events.append((appear, "thump", SFX_GAIN["thump"]))
    i = 0
    popped = []  # (x, y) of this step's marked places: an arrow ending at one starts after it (MapBlock.tidy)
    for p in places:
        start = appear + 4 + 6 * i
        if plan.add(Element("place", p, start, sub=sub, bounds=(p["x"], p["y"], p["x"], p["y"]))):
            i += 1
            if p["marker"] not in ("sea", "label"):
                plan.events.append((start, "pop", SFX_GAIN["pop"]))
                popped.append((p["x"], p["y"]))
    for r, pts in routes:
        draw = round(r.seconds * FPS)
        if plan.add(Element("route", {"pts": [round(v * Q) for xy in pts for v in xy], "mode": r.mode,
                                      "tint": r.color, "label": r.label, "draw": draw}, appear, sub=sub,
                            bounds=_bounds_of([("line", pts)]))):
            plan.events.append((appear, "swoosh", SFX_GAIN["swoosh"]))
    for a, p0, p1 in arrows:
        if plan.add(Element("arrow", {"from": p0, "to": p1, "tint": a.color, "label": a.label, "bend": a.bend,
                                      "draw": round(0.9 * FPS)}, appear, sub=sub,
                            bounds=_bounds_of([("line", _arrow_hull(p0, p1, a.bend))]))):
            # The renderer pops the places at the arrow's ends first (4 + 6 k frames in) and starts the arrow
            # ARROW_AFTER = 10 frames after the last of them: the swoosh goes with the arrow, not the step start.
            tol = plan.view["w"] * 0.005
            ends = sum(1 for x, y in popped if any(math.hypot(x - q[0], y - q[1]) < tol for q in (p0, p1)))
            plan.events.append((appear + (4 + 6 * (ends - 1) + 10 if ends else 0), "swoosh", SFX_GAIN["swoosh"] - 2))
    for m in measures:  # after the places at its ends have popped in
        start = appear + 4 + 6 * i
        if plan.add(Element("measure", m, start, sub=sub, bounds=_bounds_of([("line", [m["from"], m["to"]])]))):
            plan.events.append((start, "swoosh", SFX_GAIN["swoosh"] - 3))
    for j, c in enumerate(callouts):  # numbers on the map land one after another, after the step's marks
        start = appear + 6 + 6 * i + 9 * j
        # A new number on the spot of one still up replaces it: both stayed and printed over each other
        # (Mojave render 4, 0:30: "3,657,878" under "90 % ON 2.4 %").
        near_ = plan.view["w"] * 0.05 if plan.view else 0.0
        for e in plan.elements:
            if (e.kind == "callout" and e.end > start and e.data != c
                    and math.hypot(e.data["x"] - c["x"], e.data["y"] - c["y"]) < near_):
                e.end = max(e.start + 1, start - 2)
        if plan.add(Element("callout", c, start, sub=sub, bounds=(c["x"], c["y"], c["x"], c["y"]))):
            plan.events.append((start, "pop", SFX_GAIN["pop"]))
    for j, c in enumerate(step.cards):  # photographs lying on the map: each goes back into its place when the next step begins
        (x, y), (cx, cy) = (unit_pt(*resolve_point(p)[:2]) for p in (c.at, c.where))
        start = max(f, min(appear, f + round(0.35 * FPS))) + 9 * j  # it may grow out of its place while the camera is still arriving
        end = 10 ** 9 if c.keep or next_f is None else next_f + 4
        if end - start < 2.2 * FPS:
            plan.warnings.append(f"FIX: the photograph '{c.caption}' lies on the map for only {(end - start) / FPS:.1f} s (2.2 s at least): start it on an earlier word or keep it")
        if plan.add(Element("card", {"x": x, "y": y, "cx": cx, "cy": cy, "share": c.width, "caption": c.caption, "spec": c}, start, end, sub=sub)):
            plan.events.append((start, "pop", SFX_GAIN["pop"] - 2))
    if step.choropleth:
        plan.elements.append(Element("choropleth", {"spec": step.choropleth}, appear, sub=sub))
        plan.events.append((appear, "swoosh", SFX_GAIN["swoosh"] - 1))
        if step.choropleth.world_bank:
            plan.credits.add(WORLD_BANK_CREDIT)
    if step.living:  # the years run from here to the end of the shot (or by later steps' 'year')
        plan.elements.append(Element("living", {"spec": step.living, "keys": [[appear + round(0.7 * FPS), step.living.years[0]]],
                                                "until": sub_end}, appear, sub=sub))
        plan.events.append((appear, "swoosh", SFX_GAIN["swoosh"] - 1))
    if step.year is not None:
        keys = next(e for e in reversed(plan.elements) if e.kind == "living").data["keys"]
        keys.append([max(f, keys[-1][0] + 2), step.year])
    if true_size:
        code, body, c, to = true_size
        label = step.true_size.label if step.true_size.label is not None else geo.country(code).name
        plan.elements.append(Element("truesize", {"from": c, "to": to, "label": label, "move": round(3.0 * FPS)},
                                     appear + 6, geom=body, sub=sub))
        plan.events.append((appear + 6, "swoosh", SFX_GAIN["swoosh"]))
    if step.layer:
        plan.layers.append({"f": appear, "layer": step.layer})


def _geodesic_m(a, b) -> float:
    """Great-circle distance in metres between two (lon, lat) points."""
    lon0, lat0, lon1, lat1 = map(math.radians, (*a, *b))
    h = math.sin((lat1 - lat0) / 2) ** 2 + math.cos(lat0) * math.cos(lat1) * math.sin((lon1 - lon0) / 2) ** 2
    return 2 * 6371008.8 * math.asin(math.sqrt(h))


def _length_text(m: float, unit: str) -> str:
    """A measured length as said on screen: rounded to two significant figures (it is a map measurement)."""
    v = {"m": m, "km": m / 1000, "mi": m / 1609.344, "ft": m / 0.3048}[unit]
    digits = max(0, 1 - math.floor(math.log10(v))) if v > 0 else 0
    r = round(v, digits) if digits else round(v, -(len(str(int(v))) - 2)) if v >= 100 else round(v)
    text = f"{r:,.{digits}f}" if digits else f"{int(r):,}"
    return f"{text} {unit.upper()}"


def _arrow_hull(p0, p1, bend: float) -> list[tuple[float, float]]:
    """Ends plus the bulge of a bent arrow (control point of its curve), for framing."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2 - dy * bend, (y0 + y1) / 2 + dx * bend
    return [(x0, y0), ((x0 + cx) / 2, (y0 + cy) / 2), ((cx + x1) / 2, (cy + y1) / 2), (x1, y1)]


STATE_SPAN = 22.0  # views narrower than this (degrees) name the states / provinces in them, every country's
# Wider views, up to a whole country (the US at 59 degrees), name the biggest states of the country at the view's
# centre only, fewer of them and smaller (Texas render 5b: the Missouri Compromise, the Capitol Syndicate and the
# whole-Texas map showed no state at all).
STATE_SPAN_WIDE = 70.0
STATE_COUNTRIES = {"USA", "CAN", "MEX", "AUS", "BRA", "IND", "ARG", "CHN", "RUS"}


def _state_limit(span: float) -> int:
    """How many state names a view of `span` degrees carries (thinned for the scale)."""
    return 7 if span <= STATE_SPAN else 6 if span <= 40 else 5


@lru_cache(maxsize=1)
def _big_lakes():
    """The big lakes as one shape (unit coordinates). A state owns its share of the Great Lakes, but its name stands on its land
    (Michigan, 2026-12-25: MINNESOTA and WISCONSIN stood on Lake Superior)."""
    return shapely.union_all([geo.to_unit(g).buffer(0) for _, g in geo.ne_geoms("ne_10m_lakes") if g.area > 0.3])


def _state_names(c: dict, span: float, k: float, painted=None) -> list[tuple]:
    """(area, NAME, x, y, country) for the states in a view, each named at the middle of its visible part.
    2026-12-07 (user): regional maps looked empty, with only one or two of our labels on bare land; the
    neighbouring states give the viewer the surroundings.
    painted: the highlighted areas of the stop (lon/lat). A state's name keeps out of a painted part of it, where it would name
    that part: "COLORADO" stood inside the outline of Costilla County (San Luis Valley, 2026-12-23)."""
    from shapely.ops import polylabel
    x0, y0, x1, y1 = view_box(c, 0.8)
    lon0, lat0, lon1, lat1 = unit_box_to_lonlat((x0, y0, x1, y1))
    view = shapely.box(x0, y0, x1, y1)
    home = None
    if span > STATE_SPAN:  # wide views: only the states of the country the camera is over
        clon, clat = geo.unmerc(c["x"], c["y"])
        centre = shapely.Point(clon, clat)
        for p, g in geo.ne_geoms("ne_50m_admin_0_countries"):
            if p.get("ADM0_A3") in STATE_COUNTRIES and g.contains(centre):
                home = p.get("ADM0_A3")
                break
        if home is None:
            return []
    out = []
    for p, g in geo.ne_geoms("ne_10m_admin_1_states_provinces"):
        a3 = p.get("adm0_a3")
        if a3 not in STATE_COUNTRIES or (home is not None and a3 != home):
            continue
        b = g.bounds
        if b[2] < lon0 or b[0] > lon1 or b[3] < lat0 or b[1] > lat1:
            continue
        part = geo.to_unit(g).intersection(view)
        if part.is_empty:
            continue
        name = (p.get("name_en") or p.get("name") or "").upper()

        def spot(land):
            """The middle of the biggest piece of `land`, None when its name does not fit there."""
            poly = max(getattr(land, "geoms", [land]), key=lambda q: q.area)
            if poly.geom_type != "Polygon":
                return None
            pb = poly.bounds
            if (pb[2] - pb[0]) * k < len(name) * 17 * UI_SCALE + 60 or (pb[3] - pb[1]) * k < 70 * UI_SCALE:
                return None  # too little of it on screen for its name
            return poly, polylabel(poly, tolerance=(x1 - x0) / 400)

        land = part.difference(_big_lakes()) if part.intersects(_big_lakes()) else part
        if land.is_empty:
            continue  # only its water is in the picture
        found = spot(land)
        # An area that covers (nearly) the whole of the state is the state itself, not a part of it.
        mine = [g for g in painted or [] if g.intersection(part).area < 0.8 * part.area]
        if found and mine:
            half_w, half_h = (len(name) * 8.5 + 12) * UI_SCALE / k, 24 * UI_SCALE / k
            at = found[1]
            name_box = shapely.box(at.x - half_w, at.y - half_h, at.x + half_w, at.y + half_h)
            if any(g.intersects(name_box) for g in mine):
                rest = land.difference(shapely.union_all(mine))
                found = spot(rest) if rest.area > 0.2 * part.area else found
        if found is None:
            continue
        poly, pt = found
        out.append((poly.area, name, pt.x, pt.y, a3))
    return sorted(out, reverse=True)[:_state_limit(span)]


def _context_labels(plan: Plan, frames: int) -> list[dict]:
    """Quiet names of the countries and big cities around each camera stop, so viewers know where they are.

    Countries: label point inside the view and wide enough on screen for the name; not when the story already labels
    them (highlights). Cities: Natural Earth scale rank by zoom, at most 8 per view, never next to a story marker.
    Placed with the lowest priority: story labels always win the space."""
    out = []
    countries = [(p, g) for p, g in geo.ne_geoms("ne_50m_admin_0_countries")]
    cities = [(p, g) for p, g in geo.ne_geoms("ne_10m_populated_places")]
    cams = plan.cams
    for i, c in enumerate(cams):
        start = c["start"] + round(c["frames"] * 0.7)
        end = cams[i + 1]["start"] + 6 if i + 1 < len(cams) else frames + 1
        if end - start < round(1.2 * FPS):
            continue  # gone before anyone could read it
        span = c["w"] * 360
        k = WIDTH / c["w"]  # px per unit
        x0, y0, x1, y1 = view_box(c, 0.84)
        story = [e for e in plan.elements if e.start < end and e.end > start]
        named = {e.data.get("id") for e in story if e.kind == "highlight"}
        marks = [(e.data["x"], e.data["y"]) for e in story if e.kind == "place"]
        # Texas render 8 (user, 2026-12-11): AMARILLO twice on close-ups - the story's point (35.20 N) and Natural
        # Earth's (35.23 N) are 3 km apart, which is more than 60 px once zoomed in. A story name always wins.
        marked_names = {_town_key(e.data.get("label") or "") for e in story if e.kind == "place"}
        shown = []
        for p, g in countries:
            code = p.get("ADM0_A3")
            if code in named or span > 140 or str(p.get("ISO_N3", "-99")) in ("-99", "-099"):
                continue  # story labels win; only places with an ISO code (not e.g. Somaliland, N. Cyprus)
            lx, ly = float(geo.mx(p.get("LABEL_X", g.centroid.x))), float(geo.my(p.get("LABEL_Y", g.centroid.y)))
            if not (x0 < lx < x1 and y0 < ly < y1):
                continue
            name = p.get("NAME_EN") or p.get("NAME") or ""
            name = name if len(name) <= 16 else (p.get("NAME") or name)
            bx = geo.to_unit(geo.main_body(g)).bounds
            if (bx[2] - bx[0]) * k < len(name) * 15 * UI_SCALE + 40:
                continue  # too small on screen for its name
            shown.append(((bx[2] - bx[0]) * (bx[3] - bx[1]), name, lx, ly, code))
        areas = [e.geom for e in story if e.kind == "highlight" and e.geom is not None]
        painted = [geo.to_unit(g).buffer(0) for g in areas]
        states = _state_names(c, span, k, painted) if span <= STATE_SPAN_WIDE else []
        by_country: dict[str, int] = {}
        for _, _, _, _, a3 in states:
            by_country[a3] = by_country.get(a3, 0) + 1
        # Michigan 0:38 (2026-12-25): OHIO stood in the middle of the state and again at the end of its highlight's line
        said = {_town_key(e.data.get("name") or "") for e in story if e.kind == "highlight"}
        for _, name, lx, ly, a3 in states:
            if _town_key(name) in said:
                continue
            out.append({"kind": "context", "in": start, "out": end, "text": name, "x": round(lx, 7), "y": round(ly, 7),
                        "level": "state", **({"small": True} if span > STATE_SPAN else {})})
        shown = [s_ for s_ in shown if by_country.get(s_[4], 0) < 2]  # its states are named: no country name across them
        for _, name, lx, ly, _ in sorted(shown, reverse=True)[:10 if span > 40 else 8]:  # the biggest on screen
            out.append({"kind": "context", "in": start, "out": end, "text": name, "x": round(lx, 7), "y": round(ly, 7),
                        "level": "country"})
        rank = 1 if span > 25 else 3 if span > 10 else 5 if span > 4 else 6 if span > 1.5 else 8
        # Natural Earth sets a town up to a few km off: over a photograph of the town itself its ring stood on a field south
        # of Glasgow (Eastern Montana 11:01, 2026-12-22). The story names the town with its own point there.
        if span > 60 or span < 0.8:
            continue
        picked = []
        for p, g in sorted(cities, key=lambda pg: (pg[0].get("SCALERANK", 10), -(pg[0].get("POP_MAX") or 0))):
            if p.get("SCALERANK", 10) > rank or len(picked) >= 8:
                break
            ux, uy = float(geo.mx(g.x)), float(geo.my(g.y))
            if not (x0 < ux < x1 and y0 < uy < y1):
                continue
            if any(math.hypot((ux - mx_) * k, (uy - my_) * k) < 60 * UI_SCALE for mx_, my_ in marks + picked):
                continue  # a story marker (or another city) is already there
            if _town_key(p.get("NAME_EN") or p.get("NAME") or "") in marked_names:
                continue  # the story marks this town already (its own point may sit a few km away)
            picked.append((ux, uy))
            out.append({"kind": "context", "in": start, "out": end, "text": p.get("NAME_EN") or p.get("NAME") or "", "x": round(ux, 7),
                        "y": round(uy, 7), "level": "city"})
    return out


def _town_key(name: str) -> str:
    """'Amarillo, 7:20 pm' / 'Panhandle (town)' / 'AMARILLO' -> 'amarillo' / 'panhandle': compares town names."""
    return " ".join(re.split(r"[,(]", name, maxsplit=1)[0].lower().replace(".", " ").split())


def _place_or_none(name: str):
    try:
        return geo.place(name)
    except ValueError:
        return None


# ---------------------------------------------------------------- output

def _lod_for(w: float) -> str:
    span = w * 360.0
    return next(name for name, widest in LODS if span <= widest)


def _active_cams(plan: Plan, start: int, end: int, min_overlap: int = 12) -> list[dict]:
    """Camera keyframes that are on screen for a while during [start, end) (brief overlaps at the edges don't count)."""
    out, best = [], None
    for i, c in enumerate(plan.cams):
        nxt = plan.cams[i + 1]["start"] if i + 1 < len(plan.cams) else 10 ** 9
        overlap = min(end, nxt) - max(start, c["start"])
        if overlap >= min(min_overlap, end - start):
            out.append(c)
        if overlap > 0 and (best is None or overlap > best[0]):
            best = (overlap, c)
    return out or ([best[1]] if best else plan.cams[:1])


def land_mask(box, size, lakes: bool = True) -> Image.Image:
    """Natural Earth land rasterised over a unit-Mercator box, minus its lakes unless lakes=False: relief shading
    stays on land. Sentinel-2 keeps the lakes (lakes=False): Natural Earth draws reservoirs at full pool, and a
    shrunken lake is often the point of the view (Lake Powell at 1.6 degrees showed Blue Marble's 2004 lake inside
    the full-pool outline)."""
    w, h = size
    img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(img)
    lon0, lat0, lon1, lat1 = unit_box_to_lonlat(box)
    sx, sy = w / (box[2] - box[0]), h / (box[3] - box[1])

    def pix(ring):
        a = np.asarray(ring.coords)[:, :2]
        return list(zip(((geo.mx(a[:, 0]) - box[0]) * sx).tolist(), ((geo.my(a[:, 1]) - box[1]) * sy).tolist()))

    for layer, value in (("ne_10m_land", 255), ("ne_10m_lakes", 0))[:2 if lakes else 1]:
        for _, g in geo.ne_geoms(layer):
            b = g.bounds
            if b[2] < lon0 or b[0] > lon1 or b[3] < lat0 or b[1] > lat1:
                continue
            clipped = shapely.clip_by_rect(g, lon0 - 0.5, lat0 - 0.5, lon1 + 0.5, lat1 + 0.5)
            for poly in getattr(clipped, "geoms", [clipped]):
                if poly.geom_type != "Polygon" or poly.is_empty:
                    continue
                draw.polygon(pix(poly.exterior), fill=value)
                for hole in poly.interiors:
                    draw.polygon(pix(hole), fill=255 - value)
    return img.filter(ImageFilter.GaussianBlur(1.2))


def _layer_cams(plan: Plan, name: str) -> list[dict]:
    """Keyframes on screen while a picture layer (night, rain) is (becoming) visible."""
    out = []
    changes = sorted(plan.layers, key=lambda l: l["f"])
    for k, l in enumerate(changes):
        if l["layer"] != name:
            continue
        end = changes[k + 1]["f"] if k + 1 < len(changes) else 10 ** 9
        out += [c for c in _active_cams(plan, l["f"] - 24, end, 1) if c not in out]
    return out


def _night_photo(plan: Plan, bx, px: int, out: Path) -> dict | None:
    """The episode's own night photograph laid on the ground (geo/night_photo.webp + .json: unit-Mercator box, credit), where it covers the
    view: a real picture from the Space Station, twice as fine as NASA's night map (New Jersey, 2026-12-23)."""
    meta = plan.episode_dir / "geo" / "night_photo.json"
    if not meta.exists():
        return None
    m = json.loads(meta.read_text(encoding="utf-8"))
    if bx[0] < m["x0"] or bx[1] < m["y0"] or bx[2] > m["x1"] or bx[3] > m["y1"]:
        return None
    img = Image.open(meta.with_suffix(".webp")).convert("RGB")
    k = img.width / (m["x1"] - m["x0"])
    img = img.crop(tuple(round(v) for v in ((bx[0] - m["x0"]) * k, (bx[1] - m["y0"]) * k, (bx[2] - m["x0"]) * k, (bx[3] - m["y0"]) * k)))
    w = int(min(px, 4096, max(img.width, 2 * WIDTH)))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.resize((w, max(64, round(w * img.height / img.width))), Image.LANCZOS).save(out, "WEBP", quality=90, method=4)
    plan.credits.add(m["credit"])
    return {"src": out.name, "x0": bx[0], "y0": bx[1], "x1": bx[2], "y1": bx[3], "layer": "night", "px": w}


def _region(cams: list[dict]):
    return union_box([view_box(c, 2.2) for c in cams])


def _layers_for(lod: str, region, w_finest: float, vector: bool, rivers: bool = False) -> dict:
    out = {}
    specs = [("borders", f"ne_{lod}_admin_0_boundary_lines_land", False)]
    if lod in ("10m", "50m"):  # state / province lines: regional maps name and show the neighbours (2026-12-07)
        specs.append(("states", f"ne_{lod}_admin_1_states_provinces_lines", False))
    if rivers and not vector:  # the terrain picture has no water of its own: the big rivers drawn over it
        specs.append(("rivers", f"ne_{lod}_rivers_lake_centerlines", False))
    if vector:
        specs = [("land", f"ne_{lod}_land", True), ("lakes", f"ne_{lod}_lakes", True),
                 ("rivers", f"ne_{lod}_rivers_lake_centerlines", False), ("coast", f"ne_{lod}_coastline", False)] + specs
    lon0, lat0, lon1, lat1 = unit_box_to_lonlat(region)
    for name, layer, polys in specs:
        parts = []
        for p, g in geo.ne_geoms(layer):
            if name == "rivers" and lod == "10m" and (p.get("scalerank") or 0) > 7:
                continue  # only the larger rivers at this scale
            bx = g.bounds
            if bx[2] < lon0 or bx[0] > lon1 or bx[3] < lat0 or bx[1] > lat1:
                continue
            parts += [q for q in getattr(g, "geoms", [g]) if q.geom_type == ("Polygon" if polys else "LineString")]
        merged = (shapely.MultiPolygon(parts) if polys else shapely.MultiLineString(parts)) if parts else None
        g = prepare_geom(merged, region, w_finest, polys) if merged is not None else None
        out[name] = encode(g) if g is not None else []
    return out


LIVING_PANEL = 0.39  # share of the frame the living map's panel takes (MapBlock LivingPanel)
LIVING_HOLD = round(1.8 * FPS)  # the last year stays this long before the shot ends


def _living(e: Element, cams: list[dict], plan: Plan) -> dict:
    """A living map's areas with their values, the total's curve and the frames at which the year reaches a year."""
    spec = e.data["spec"]
    path = plan.episode_dir / "geo" / spec.file[5:]
    if not path.exists():
        raise ValueError(f"living: {path} does not exist")
    w, region, shapes = min(c["w"] for c in cams), _region(cams), {}
    for f in json.loads(path.read_text(encoding="utf-8"))["features"]:
        p = f.get("properties") or {}
        if p.get("credit"):
            plan.credits.add(p["credit"])
        shapes[p.get(spec.key)] = shapely.make_valid(shape(f["geometry"]))
    if set(shapes) != set(spec.values):
        raise ValueError(f"living: {path.name} and the values name different areas: {sorted(map(str, set(shapes) ^ set(spec.values)))[:8]}")
    items = []
    for name, g in shapes.items():
        pg = prepare_geom(g, region, w, True)
        if pg is None:
            if spec.look == "lights":
                continue  # a closer view of a whole state's towns
            raise ValueError(f"living: {name} lies outside the view")
        items.append({"name": name, "v": spec.values[name], "rings": encode(pg)})
    # Every area must stay clear of the panel (the outer PANEL share of the frame) while it is up.
    b = [round(v, 7) for v in geo.to_unit(shapely.union_all(list(shapes.values()))).bounds]
    for c in cams:
        x0, x1 = (b[0] - c["x"]) / c["w"] + 0.5, (b[2] - c["x"]) / c["w"] + 0.5
        if (x1 > 1 - LIVING_PANEL) if spec.side == "right" else (x0 < LIVING_PANEL):
            plan.warnings.append(f"living map: the areas reach under the panel ({spec.side} side); move the view so they fill the other "
                                 f"{1 - LIVING_PANEL:.0%} of the frame")
            break
    keys, end = [list(k) for k in e.data["keys"]], min(e.end, e.data["until"])
    if keys[-1][1] < spec.years[-1]:
        keys.append([max(keys[-1][0] + 2, end - LIVING_HOLD), spec.years[-1]])
    total = spec.total or [sum(v[k] for v in spec.values.values()) for k in range(len(spec.years))]
    return {"title": spec.title, "years": spec.years, "total": total, "keys": keys, "full": spec.full, "side": spec.side, "look": spec.look, "items": items}


def _choropleth(spec, cams: list[dict]) -> dict:
    w = min(c["w"] for c in cams)
    lod = "110m" if w * 360 > 160 else "50m" if w * 360 > 30 else "10m"
    region = _region(cams)
    values: dict[str, float] = {}
    if spec.world_bank:
        wb = world_bank(spec.world_bank, spec.year)
        for code in geo.country_geoms("10m"):
            c = geo.country(code)
            v = wb.get(c.wb3, wb.get(c.iso3))
            if v is not None:
                values[code] = v
    for name, v in spec.values.items():
        code = geo.country_code(name)
        if not code:
            raise ValueError(f"choropleth value for unknown country {name!r}")
        values[code] = v
    if not values:
        raise ValueError(f"choropleth {spec.title!r} has no data")
    vals = np.array(list(values.values()), dtype=float)
    if spec.scale == "log":
        vals = vals[vals > 0]
    lo, hi = float(vals.min()), float(vals.max())

    def t_of(v: float) -> float:
        if spec.scale == "log":
            return 0.0 if v <= 0 else (math.log(v) - math.log(lo)) / max(1e-9, math.log(hi) - math.log(lo))
        return (v - lo) / max(1e-12, hi - lo)

    items = []
    for code, g in geo.country_geoms(lod).items():
        pg = prepare_geom(g, region, w, True)
        if pg is None:
            continue
        v = values.get(code)
        items.append({"t": None if v is None else round(min(max(t_of(v), 0.0), 1.0), 4), "rings": encode(pg)})
    return {"title": spec.title, "unit": spec.unit, "source": spec.source, "min": lo, "max": hi, "scale": spec.scale, "items": items}


def _season_or_recent(day: str | None) -> bool:
    """No date, or a window of SEASON_DAYS or more since Sentinel-2 began: a look, not an event or a past state."""
    if not day:
        return True
    if "/" not in day:
        return False
    a, b = day.split("/")
    try:
        long_enough = (date.fromisoformat(b) - date.fromisoformat(a)).days >= SEASON_DAYS
    except ValueError:
        return False
    return long_enough and a >= S2_FIRST_DAY


def _covers(r: dict, v: dict, need_px: float) -> bool:
    """True if raster r holds the whole frame of view v with at least need_px pixels per unit."""
    b = view_box(v, 1.08)  # the image's 7 % feather must stay outside the frame
    return (r["x0"] <= b[0] and r["y0"] <= b[1] and r["x1"] >= b[2] and r["y1"] >= b[3]
            and r["px"] / (r["x1"] - r["x0"]) >= need_px)


def _composites(plan: Plan, frames: int, block_id: str, out_dir: Path, rasters: list[dict]) -> list[dict]:
    """ESA WorldCover composite images for the block: every stop, every view a big zoom passes (flight_views) and any
    frame of the camera's path (pans zoom out mid-flight) that no image covers yet, so the composite fills every frame
    up to WC_MAX_SPAN in one tone. Wider blocks get it only on views up to S2_MAX_SPAN (the renderer fades those)."""
    path = [camera_at(plan.cams, f) for f in range(0, frames + 1, 6)]
    widest = max([v["w"] for v in path] + [c["w"] for c in plan.cams]) * 360
    if plan.globe:
        widest = max(widest, GLOBE_HAND_SPAN)
    top = WC_MAX_SPAN if widest <= WC_MAX_SPAN else S2_MAX_SPAN
    made: list[dict] = []
    for c in sorted(plan.cams + flight_views(plan.cams) + path, key=lambda v: -v["w"]):
        span = c["w"] * 360
        if span > top:
            continue
        layer = "day" if span > S2_MAX_SPAN else "s2"
        need = 0.7 * WIDTH / c["w"]
        if any(r["layer"] == layer and _covers(r, c, need) for r in made):
            continue
        bx = view_box(c, 1.6)
        try:
            r = worldcover.mosaic(bx, round(1.6 * WIDTH * 1.1), out_dir / f"{block_id}_{len(rasters) + 1}_wc.webp", layer,
                                  gibs._feather, (lambda b, s: land_mask(b, s, lakes=False)) if span > S2_SEA_SPAN else None,
                                  finest=2 if span >= 0.5 else 4)
        except Exception as exc:  # imagery is decoration: Blue Marble stays under this view
            plan.warnings.append(f"WorldCover image failed ({type(exc).__name__}: {exc}); Blue Marble for this view")
            continue
        if r:
            rasters.append(r)
            made.append(r)
            plan.credits.add(worldcover.CREDIT)
    return made


def _match_file(r: dict, out_dir: Path) -> None:
    """worldcover.match on a saved close-up (Sentinel-2 or NAIP) in place."""
    path = out_dir / r["src"]
    box = (r["x0"], r["y0"], r["x1"], r["y1"])
    img = worldcover.match(Image.open(path).convert("RGBA"), box, WC_MATCH)
    if r.get("source") == "naip" and not bright():  # the bright look paints its lakes itself (gibs.daylight)
        img = worldcover.even_water(img, box)
    img.save(path, "WEBP", quality=88, method=4)


def terrain_spans() -> tuple[float, float]:
    """(opaque up to, gone at) in degrees of width; the bright look keeps the relief for its wide views too (MapBlock HYPSO):
    up to the whole world (26 December 2026: West Virginia went dark for its views of all the states and of the way from Europe)."""
    return (400.0, 500.0) if bright() else (TERRAIN_FULL_SPAN, TERRAIN_MAX_SPAN)


def bright() -> bool:
    return os.environ.get("MAP_LIGHT") == "bright"


def _daylight_file(r: dict, out_dir: Path, lift: float | None = None, painted: bool = True) -> None:
    """gibs.daylight on a saved close picture in place (script.map_light "bright"). lift: the light of its map (daylight_lift
    of the widest picture); painted=False leaves the water as it is (an old Landsat day: its lakes were others)."""
    path, aerial = out_dir / r["src"], r.get("source") == "naip"
    img = Image.open(path)
    water, plants = worldcover.masks((r["x0"], r["y0"], r["x1"], r["y1"])) if painted else (None, None)
    gibs.daylight(img, water, aerial, lift if lift else gibs.daylight_lift(img),
                  plants if r.get("source") == "worldcover" else None).save(path, "WEBP", quality=88, method=4)


BLOCKS = CACHE_DIR / "blocks"
_NAME = re.compile(r"^[\w.-]+\.(webp|jpg|jpeg|png|json)$")


@lru_cache(maxsize=1)
def _code_key() -> str:
    """The code a map block is made by: this module and every pipeline module it imports, directly or not."""
    here, seen, todo = Path(__file__).resolve().parent, set(), ["maps"]
    while todo:
        m = todo.pop()
        f = here / f"{m}.py"
        if m in seen or not f.is_file():
            continue
        seen.add(m)
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            todo += [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
    h = hashlib.sha256()
    for m in sorted(seen):
        h.update(m.encode() + b"\0" + (here / f"{m}.py").read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def _names_in(x) -> set:
    if isinstance(x, str):
        return {x} if _NAME.match(x) else set()
    return set().union(*map(_names_in, x.values() if isinstance(x, dict) else x)) if isinstance(x, (dict, list)) and x else set()


def cached_block(block_id: str, subs: list[dict], style: str, captions: bool, frames: int, out_dir: Path,
                 episode_dir: Path | None = None, pictures: bool = True) -> dict:
    """build_block, or the block of an earlier run when nothing it is made of has changed (2026-12-26: after a repair only the changed map is
    made again, not all fifty). The key holds the shots, their times, the code, the settings and the content of the shapes and own pictures they
    name. Finished files lie once each in .cache/blocks/files, named by their content (the world picture is shared by every block)."""
    if not pictures:
        return build_block(block_id, subs, style, captions, frames, out_dir, episode_dir, pictures)
    spec = json.dumps([{**{k: v for k, v in s.items() if k != "shot"}, "shot": s["shot"].model_dump(mode="json")} for s in subs], sort_keys=True)
    named = [p for p in sorted((episode_dir / "geo").glob("*")) if p.is_file() and p.stem in spec] if episode_dir else []
    named += [q for q in (ROOT / m for m in sorted(set(re.findall(r'repo:([^"]+)', spec)))) if q.is_file()]
    env = [os.environ.get(k) or "" for k in ("MAP_RELIEF", "MAP_LIGHT", "MAP_TERRAIN", "YTP_PREVIEW")]
    parts = [block_id, style, captions, frames, WIDTH, HEIGHT, FPS, env, _code_key(), spec, [[p.name, hashlib.sha256(p.read_bytes()).hexdigest()] for p in named]]
    note = BLOCKS / f"{hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:32]}.json"
    if note.is_file():
        old = json.loads(note.read_text(encoding="utf-8"))
        kept = {name: BLOCKS / "files" / sha for name, sha in old["files"].items()}
        if all(p.is_file() for p in kept.values()):
            out_dir.mkdir(parents=True, exist_ok=True)
            for name, p in kept.items():
                shutil.copyfile(p, out_dir / name)
                os.utime(p)  # tools/trim_cache.py takes the oldest files first
            os.utime(note)
            print(f"  {block_id}: unchanged, taken from the store")
            return {**old["result"], "credits": set(old["result"]["credits"])}
    res = build_block(block_id, subs, style, captions, frames, out_dir, episode_dir, pictures)
    names = {res["file"]} | {n for n in _names_in(json.loads((out_dir / res["file"]).read_text(encoding="utf-8"))) if (out_dir / n).is_file()}
    (BLOCKS / "files").mkdir(parents=True, exist_ok=True)
    files = {}
    for n in sorted(names):
        data = (out_dir / n).read_bytes()
        files[n] = f"{hashlib.sha256(data).hexdigest()[:32]}{Path(n).suffix}"
        if not (BLOCKS / "files" / files[n]).is_file():
            (BLOCKS / "files" / files[n]).write_bytes(data)
    if not any("failed" in w for w in res["warnings"]):  # a picture that could not be fetched today is tried again next time
        note.write_text(json.dumps({"files": files, "result": {**res, "credits": sorted(res["credits"])}}), encoding="utf-8")
    return res


def build_block(block_id: str, subs: list[dict], style: str, captions: bool, frames: int, out_dir: Path,
                episode_dir: Path | None = None, pictures: bool = True) -> dict:
    """pictures=False leaves out every image (run.py names: only the names' places are looked at).
    subs: [{"shot": Shot, "startFrame": block-relative int, "frames": int, "steps": [block-relative step frame],
    "title": the chapter's title that stands over the shot's start, if any}].

    Returns {"file", "events": [(block frame, kind, gain_db)], "credits": set, "warnings": list,
    "flights": [(block frame, flight length)]}.
    """
    plan = Plan(style, captions, frames, boxed=any(sub["shot"].on_screen_text for sub in subs), episode_dir=episode_dir)
    for si, sub in enumerate(subs):
        spec = sub["shot"].map
        if si > 0 and not spec.keep:
            plan.clear(sub["startFrame"], grace=round(MIN_VISIBLE * FPS))
        sub_end = sub["startFrame"] + sub["frames"]
        if not spec.names:
            plan.quiet.append((sub["startFrame"], sub_end))
        plan.pins = {(p.name if p.label is None else p.label).strip().lower() for s in spec.steps for p in s.places} - {""}
        for j, (step, f) in enumerate(zip(spec.steps, sub["steps"])):
            nxt = sub["steps"][j + 1] if j + 1 < len(sub["steps"]) else None
            if step.compare and step.compare.until is not None:  # 'before' holds through the steps up to that one
                nxt = next(sub["steps"][k] for k in range(j + 1, len(spec.steps)) if spec.steps[k].at == step.compare.until)
            _step(plan, step, f, si, sub_end, globe=(si == 0 and j == 0 and spec.globe), next_f=nxt, first=(si == 0 and j == 0),
                  title=(sub["title"], sub["startFrame"] + TITLE_FRAMES) if j == 0 and sub.get("title") else None)
    if not plan.cams:
        plan.move_to(dict(WORLD), 0, instant=True)

    vector = style != "satellite"
    terrain_on = os.environ.get("MAP_TERRAIN") == "1"
    # Levels of detail: every keyframe asks for the scale that suits its zoom, around its view.
    lods = []
    by_lod: dict[str, list[dict]] = {}
    for c in plan.cams:
        by_lod.setdefault(_lod_for(c["w"]), []).append(c)
    for lod, max_span in LODS:
        cams = by_lod.get(lod, [])
        if lod == "110m":
            region, w_finest = (0.0, 0.0, 1.0, 1.0), min([c["w"] for c in cams] + [1.0])
        elif cams:
            region, w_finest = _region(cams), min(c["w"] for c in cams)
        else:
            continue
        lods.append({"lod": lod, "maxSpan": max_span, "box": region, **_layers_for(lod, region, w_finest, vector, terrain_on)})

    out_elements = []
    for e in plan.elements:
        e.end = min(e.end, frames + 1)
        if e.end <= e.start:
            continue
        item = {"kind": e.kind, "in": e.start, "out": e.end, **{k: v for k, v in e.data.items() if k != "spec"}}
        cams = _active_cams(plan, e.start, e.end)
        if e.kind == "highlight":
            body = geo.main_body(e.geom) if e.geom.geom_type == "MultiPolygon" else e.geom
            item["bb"] = [round(v, 7) for v in geo.to_unit(body).bounds]
            w = min(c["w"] for c in cams)
            lod = _lod_for(w)
            g = prepare_geom(geo.country_geom(e.data["id"], lod) if geo.country_code(e.data["id"]) else e.geom,
                             _region(cams), w, True)
            item["rings"] = encode(g) if g is not None else []
            if e.inner is not None:
                gi = prepare_geom(e.inner, _region(cams), w, False)
                item["inner"] = encode(gi) if gi is not None else []
        elif e.kind == "choropleth":
            item.update(_choropleth(e.data["spec"], cams))
        elif e.kind == "living":
            item.update(_living(e, cams, plan))
        elif e.kind == "truesize":
            simple = e.geom.simplify(0.05)
            item["rings"] = [np.round(np.asarray(r.coords)[:, :2], 3).ravel().tolist()
                             for p in getattr(simple, "geoms", [simple]) for r in [p.exterior]]
        elif e.kind == "card":
            item.update(_card_picture(e.data["spec"], out_dir, plan))
        elif e.kind == "compare":
            if not pictures or not _compare_images(item, block_id, len(out_elements), out_dir, plan):
                continue
        out_elements.append(item)

    # No state or town names of the background across a living map's coloured areas (the panel names what is shown).
    lived = [(e, geo.to_unit(shapely.union_all([shapely.make_valid(shape(f["geometry"])) for f in json.loads(
        (plan.episode_dir / "geo" / e.data["spec"].file[5:]).read_text(encoding="utf-8"))["features"]])))
        for e in plan.elements if e.kind == "living"]
    wide = max((c["w"] for c in plan.cams), default=0)

    def words(c):
        """The ground a background name covers (its letters about 0.9 % of the view each): "PENNSYLVANIA" lay across the lights of Philadelphia."""
        half, up = 0.005 * wide * len(c["text"]), 0.012 * wide
        return shapely.box(c["x"] - half, c["y"] - up, c["x"] + half, c["y"] + up)

    out_elements += [c for c in _context_labels(plan, frames)
                     if not any(c["in"] < e.end and c["out"] > e.start and g.intersects(words(c)) for e, g in lived)
                     and not any(c["in"] < to - 6 and c["out"] > from_ + 6 for from_, to in plan.quiet)]

    # Imagery: a world image under everything, plus a sharper one around each distinct camera view.
    raster_layer = "day" if style == "satellite" else "relief"
    rasters: list[dict] = []
    world_cache = _WORLD_IMAGES.setdefault(str(out_dir), {})

    def add(layer: str, bx, px: int, feather: bool, name: str) -> dict | None:
        if layer == "night" and feather and (r := _night_photo(plan, bx, px, out_dir / name)):
            rasters.append(r)
            return r
        try:
            r = gibs.backdrop(layer, bx, px, out_dir / name, feather, land_mask if layer == "relief" else None,
                              water_of=land_mask if layer == "day" else None)
        except Exception as exc:  # imagery is decoration: a failed fetch must not stop the render
            plan.warnings.append(f"GIBS {layer} image failed ({exc}); map continues without it")
            return None
        if r:
            rasters.append(r)
        return r

    layers_used = [raster_layer] + (["night"] if any(l["layer"] == "night" for l in plan.layers) else [])
    # script.map_relief (2026-11-19): ASTER shaded relief over satellite imagery too, blended soft-light in MapBlock,
    # so mountains, valleys and dikes read in depth. run.py sets MAP_RELIEF for the episode.
    relief_on_satellite = style == "satellite" and os.environ.get("MAP_RELIEF") == "1"
    if relief_on_satellite:
        layers_used.append("relief")
    # Under the terrain picture (opaque up to TERRAIN_FULL_SPAN) satellite close-ups would never show: not fetched.
    under_terrain = (lambda c: terrain_on and c["w"] * 360 <= terrain_spans()[0])
    wc = _composites(plan, frames, block_id, out_dir, rasters) if pictures and style == "satellite" and not terrain_on else []
    for layer in layers_used if pictures else []:
        world_name = f"world_{layer}.webp"
        if layer == "relief":
            pass  # relief only around close views: at world scale ASTER is blocky near the poles and adds little
        elif world_cache.get(world_name):
            rasters.append(world_cache[world_name])
        else:
            world_cache[world_name] = add(layer, (0.0, 0.0, 1.0, 1.0), 4096, False, world_name)
        # Views that reach past 180 degrees (Chukotka, the Bering Strait) showed black there: the world image ends at
        # x = 1. A second copy of it, one world to the east (or west), fills the frame (Russia's Far East, render 1).
        world = world_cache.get(world_name)
        if world and layer != "relief":
            for side in (1.0, -1.0):
                if any((view_box(c)[2] > 1.0) if side > 0 else (view_box(c)[0] < 0.0) for c in plan.cams):
                    rasters.append({**world, "x0": world["x0"] + side, "x1": world["x1"] + side})
        done: list[dict] = []
        for c in (plan.cams + flight_views(plan.cams) if layer != "night" else _layer_cams(plan, "night")):
            if c["w"] > 0.45:  # the world image is sharp enough for continent-sized views
                continue
            bx = view_box(c, 1.6)
            need = 1.6 * WIDTH * 1.1 / (bx[2] - bx[0])  # wanted pixels per unit width
            if layer == "day" and any(r["layer"] == "day" and _covers(r, c, 0.7 * WIDTH / c["w"]) for r in wc):
                continue  # the composite is this view's picture
            if any(d["x0"] <= bx[0] and d["y0"] <= bx[1] and d["x1"] >= bx[2] and d["y1"] >= bx[3]
                   and d["px"] / (d["x1"] - d["x0"]) >= min(need, gibs.LAYERS[layer][3]) * 0.75 for d in done):
                continue
            r = add(layer, bx, round(need * (bx[2] - bx[0])), True, f"{block_id}_{len(rasters) + 1}_{layer}.webp")
            if r:
                done.append(r)
    if not pictures and style == "satellite":
        for c in plan.cams:
            if c["start"] >= 0 and c["w"] * 360 < NAIP_MAX_SPAN and not under_terrain(c) and _season_or_recent(c.get("date")):
                AERIAL_WANTS.append((view_box(c, 1.5), c.get("date")))
        for e in plan.elements:
            if e.kind == "compare" and e.data["source"] == "naip":
                AERIAL_WANTS.extend((view_box(e.data["cam"], 1.5), e.data[side]) for side in ("before", "after")
                                    if not e.data[side].startswith("topo:"))
    if pictures and style == "satellite":
        # A single-day date on a wide view: that day's MODIS image over Blue Marble (whose coasts date from 2004),
        # e.g. a shrinking sea's present shoreline. Windows and close views stay with Sentinel-2 below.
        done_modis: list[tuple] = []
        for c in plan.cams:
            day = c.get("date")
            if not day or "/" in day or c["w"] * 360 <= S2_MAX_SPAN:
                continue
            bx = view_box(c, 1.6)
            if any(d == day and b[0] <= bx[0] and b[1] <= bx[1] and b[2] >= bx[2] and b[3] >= bx[3] for b, d in done_modis):
                continue
            try:
                r = gibs.backdrop("modis", bx, round(1.6 * WIDTH * 1.1), out_dir / f"{block_id}_{len(rasters) + 1}_modis.webp",
                                  True, None, when=day)
            except Exception as exc:  # imagery is decoration: Blue Marble stays
                plan.warnings.append(f"MODIS image for {day} failed ({exc}); Blue Marble only for this view")
                continue
            if r:
                rasters.append(r)
                done_modis.append((bx, day))
                plan.credits.add(gibs.MODIS_CREDIT)
        done_s2: list[tuple] = []
        stop_day: dict[str, str] = {}  # a stop's season window -> the one day its Sentinel-2 image came from
        # The stops, then the views the camera passes on a big zoom between them (flight_views): a pull-back from a
        # close-up stays on Sentinel-2 until the frame is wide enough for Blue Marble.
        for c in plan.cams + [v for v in flight_views(plan.cams) if v["w"] * 360 <= S2_MAX_SPAN]:
            span = c["w"] * 360
            if span > S2_MAX_SPAN or under_terrain(c):
                continue
            bx = view_box(c, 1.5)
            key = (round(bx[0], 5), round(bx[1], 5), c.get("date"))
            if key in done_s2:
                continue
            done_s2.append(key)
            day = c.get("date")
            in_wc = any(r["layer"] == "s2" and _covers(r, c, 0.7 * WIDTH / c["w"]) for r in wc)
            if c["start"] < 0 and day in stop_day:
                # A zoom into a season-window close-up: the views it passes use the close-up's own satellite day, so
                # the summer fields arrive once, mid-move, and stay (Texas render 6, 8:40: the composite's dry-year
                # median, then the summer day, swapped at the end of the zoom). Not covered that day: the composite.
                day = f"{stop_day[day]}/{stop_day[day]}"
            elif in_wc and (c["start"] < 0 and (not day or "/" in day) and (not day or day.split("/")[-1] >= S2_FIRST_DAY)
                          or not day and span > S2_CLEAN_SPAN):
                # The composite carries the views a zoom passes and the undated wide ones: one source and one tone
                # through the move (a Sentinel-2 mosaic per view, each from other days, swapped brown -> green ->
                # final at 8:40 and popped in blocks at 7:36), and no seams between passes.
                continue
            if c["start"] >= 0 and span < NAIP_MAX_SPAN and _season_or_recent(day):
                try:
                    file = out_dir / f"{block_id}_{len(rasters) + 1}_naip.webp"
                    try:
                        r = naip.mosaic(bx, round(1.5 * WIDTH), file, gibs._feather, window=day)
                    except Exception as exc:
                        if not naip._whole_years(day):
                            raise
                        # The asked flight year cannot be had right now: another year's photograph, never 10 m pixels.
                        plan.warnings.append(f"NAIP {day[:4]}: {type(exc).__name__}: {exc}; the newest flight that answers instead")
                        r = naip.mosaic(bx, round(1.5 * WIDTH), file, gibs._feather)
                except Exception as exc:  # Sentinel-2 below instead
                    r = None
                    plan.warnings.append(f"NAIP image failed ({type(exc).__name__}: {exc}); Sentinel-2 for this view")
                if r:
                    _match_file(r, out_dir)
                    rasters.append(r)
                    plan.credits.add(naip.CREDIT)
                    continue
            if not day and bright() and (bx[1] + bx[3]) / 2 < 0.42:
                day = sentinel.last_summer()  # north of ~28 degrees: no autumn-red or winter-brown day by chance (West Virginia 3:06)
            if day and day.split("/")[-1] < S2_FIRST_DAY:
                # Sentinel-2 has nothing this early: the view fell back to Blue Marble's 500 m pixels and showed a
                # blurred blob for seconds (Langtang 2014 and October 2015 views). Landsat reaches back to 1982.
                r = landsat.mosaic(bx, round(1.5 * WIDTH), out_dir / f"{block_id}_{len(rasters) + 1}_ls.webp", day,
                                   gibs._feather)
                if r is None:
                    raise RuntimeError(f"{block_id}: no clear Landsat day covers the view in {day}; pick another date")
                rasters.append(r)
                continue
            try:
                r = sentinel.clear_mosaic(bx, round(1.5 * WIDTH), out_dir / f"{block_id}_{len(rasters) + 1}_s2.webp", day,
                                    gibs._feather,
                                    (lambda b, s: land_mask(b, s, lakes=False)) if span > S2_SEA_SPAN else None)
            except Exception as exc:  # imagery is decoration: fall back to Blue Marble
                plan.warnings.append(f"Sentinel-2 image failed ({exc}); Blue Marble only for this view")
                continue
            if r:
                what = f"{block_id} view ({span:.2f} degrees{', passed on a zoom' if c['start'] < 0 else ''}, "                        f"{c.get('date') or 'recent'})"
                bad = _s2_problems(r, c, out_dir)
                if bad and span > S2_CLEAN_SPAN:
                    # A seam or a hole on a wide view: the composite (or Blue Marble) instead rather than a patchwork of
                    # days on screen.
                    plan.warnings.append(f"FIX: {what}: Sentinel-2 left out ({bad}); "
                                         f"{'the WorldCover composite' if in_wc else 'Blue Marble'} there. Narrow the view "
                                         f"to {S2_CLEAN_SPAN:g} degrees or less, or give it a date window")
                    (out_dir / r["src"]).unlink(missing_ok=True)
                    continue
                if bad:
                    plan.warnings.append(f"FIX: {what}: Sentinel-2 image has {bad}; check it, or give the view a "
                                         f"date window 'YYYY-MM-DD/YYYY-MM-DD'")
                if c["start"] >= 0 and day and "/" in day and len(r.get("dates", [])) == 1:
                    stop_day.setdefault(day, r["dates"][0])
                if in_wc and not bright() and (_season_or_recent(day) or c["start"] < 0 and day and day.split("/")[0] == day.split("/")[-1]):
                    _match_file(r, out_dir)  # in the composite's light: no change of colour as it fades in
                rasters.append(r)
        # The renderer draws narrower images on top. A composite above a Sentinel-2 day (or a NAIP photo) that already
        # holds its view would bring the year's median back in the middle of a zoom (green -> tan -> green): it goes.
        days = [r for r in rasters if r["layer"] == "s2" and r.get("source") != "worldcover"]
        for r in [r for r in rasters if r["layer"] == "s2" and r.get("source") == "worldcover"]:
            w, h = r["x1"] - r["x0"], r["y1"] - r["y0"]
            cx, cy = r["x0"] + w / 2, r["y0"] + h / 2
            if any(q["x1"] - q["x0"] >= w and q["x0"] <= cx - w / 3.2 and q["x1"] >= cx + w / 3.2
                   and q["y0"] <= cy - h / 3.2 and q["y1"] >= cy + h / 3.2 for q in days):
                rasters.remove(r)
                (out_dir / r["src"]).unlink(missing_ok=True)
    if terrain_on and pictures:
        _terrain(plan, block_id, out_dir, rasters)
    rain_on = any(l["layer"] == "rain" for l in plan.layers)
    if rain_on and pictures:
        _relief(plan, _layer_cams(plan, "rain"), rain, block_id, out_dir, rasters)
    plan.credits.add(gibs.CREDIT)  # the Sentinel-2 line is added once by run.py, with the years of every block

    globe = None
    if plan.globe:
        globe = dict(plan.globe)
        globe["texture"] = None
        if pictures and style == "satellite":
            try:
                globe["texture"] = gibs.globe_texture("day", out_dir / "globe_day.jpg")
            except Exception as exc:
                plan.warnings.append(f"globe texture failed ({exc}); vector globe instead")
        globe["land"] = encode_lonlat_land()

    if bright():
        close = [r for r in rasters if r["layer"] == "s2"]
        far = max((r for r in close if r.get("source") != "naip"), key=lambda r: r["x1"] - r["x0"], default=None)
        lift = gibs.daylight_lift(Image.open(out_dir / far["src"])) if far else None
        for r in close:  # one light for the whole map
            _daylight_file(r, out_dir, lift)

    safe_bottom = MAP_SAFE["bottom"] if captions else MAP_SAFE["top"]
    data = {
        "style": style, "light": os.environ.get("MAP_LIGHT") or "normal", "frames": frames, "fps": FPS, "drift": MAP_DRIFT, "rho": RHO, "q": Q,
        "safeBottom": safe_bottom,
        # screen box map labels must stay inside (clear of captions, and in a Short of the hook line and YouTube's buttons)
        "labelBox": [LABEL_INSET["left"], LABEL_INSET["top"], WIDTH - LABEL_INSET["right"],
                     HEIGHT - LABEL_INSET.get("bottom", safe_bottom - 40)],
        "cams": plan.cams, "globe": globe, "layers": plan.layers, "rasters": rasters, "lods": lods,
        "reliefOpacity": RELIEF_ON_SATELLITE if relief_on_satellite else None,
        "rain": rain.legend() if rain_on else None,
        "elements": out_elements,
    }
    out = out_dir / f"{block_id}.json"
    out.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"  {block_id}: {len(plan.cams)} camera moves, {len(out_elements)} overlays, {len(rasters)} images, "
          f"{out.stat().st_size / 1e6:.2f} MB json, lods {[l['lod'] for l in lods]}")
    return {"file": out.name, "events": plan.events, "credits": plan.credits, "warnings": plan.warnings,
            "flights": plan.flights}


def _terrain(plan: Plan, block_id: str, out_dir: Path, rasters: list[dict]) -> None:
    """Height-coloured relief (terrain.py) around every stop and every view a zoom passes, up to TERRAIN_MAX_SPAN."""
    _relief(plan, plan.cams + flight_views(plan.cams), terrain, block_id, out_dir, rasters)


def _relief(plan: Plan, cams: list[dict], source, block_id: str, out_dir: Path, rasters: list[dict]) -> None:
    """Shaded relief pictures of these views in the colours of a module (terrain: heights, rain: yearly rain)."""
    name = source.__name__
    done: list[dict] = []
    for c in cams:
        if c["w"] * 360 > terrain_spans()[1]:
            continue
        bx = view_box(c, 1.6)
        need = (1.6 if c["start"] >= 0 else 1.2) * WIDTH * 1.1 / (bx[2] - bx[0])  # pixels per unit width
        if any(d["x0"] <= bx[0] and d["y0"] <= bx[1] and d["x1"] >= bx[2] and d["y1"] >= bx[3]
               and d["px"] / (d["x1"] - d["x0"]) >= need * 0.75 for d in done):
            continue
        try:
            for attempt in range(4 if bright() else 1):  # a line that drops for a moment must not cost the picture
                try:
                    r = source.image(bx, round(need * (bx[2] - bx[0])), out_dir / f"{block_id}_{len(rasters) + 1}_{name}.webp",
                                     mask=land_mask)  # seas and lakes stay the satellite picture (3DEP colours them as land)
                    break
                except Exception:
                    if attempt == 3 or not bright():
                        raise
                    time.sleep(20 * (attempt + 1))
        except Exception as exc:  # decoration: the satellite picture stays
            if bright():  # here the relief IS the look: one map fell back to the dark satellite picture without a word (West Virginia, 2026-12-26)
                raise RuntimeError(f"{block_id}: the bright relief could not be fetched ({type(exc).__name__}: {exc}); run it again") from exc
            plan.warnings.append(f"{name} image failed ({type(exc).__name__}: {exc}); satellite for this view")
            continue
        if r:
            rasters.append(r)
            done.append(r)
    if done:
        plan.credits.add(source.CREDIT)


def _s2_problems(r: dict, c: dict, out_dir: Path) -> str:
    """What is wrong with a Sentinel-2 image inside its view (empty if nothing): a seam still strong after the colour
    match (sentinel.mosaic's measure), or land in the view the image leaves without data (Blue Marble would show
    through: the dark strip between two swaths at Granite Mountain, Texas render 5b)."""
    out = []
    if r.get("seam") is not None and r["seam"] > sentinel.SEAM_FIX:
        out.append(f"a seam between days (difference {r['seam']:.3f} after matching)")
    try:
        img = Image.open(out_dir / r["src"])
        alpha = np.asarray(img.getchannel("A").resize((480, max(1, round(480 * img.height / img.width)))), dtype=np.float32)
    except (OSError, ValueError):
        return "; ".join(out)
    ih, iw = alpha.shape
    v = view_box(c)
    sx, sy = iw / (r["x1"] - r["x0"]), ih / (r["y1"] - r["y0"])
    px0, py0 = max(0, int((v[0] - r["x0"]) * sx)), max(0, int((v[1] - r["y0"]) * sy))
    px1, py1 = min(iw, int((v[2] - r["x0"]) * sx)), min(ih, int((v[3] - r["y0"]) * sy))
    if px1 - px0 < 8 or py1 - py0 < 8:
        return "; ".join(out)
    land = np.asarray(land_mask((r["x0"], r["y0"], r["x1"], r["y1"]), (iw, ih), lakes=False), dtype=np.float32)
    a, m = alpha[py0:py1, px0:px1], land[py0:py1, px0:px1] > 200
    if m.sum() > 100:
        hole = float(((a < 100) & m).sum() / m.sum())
        if hole > sentinel.NODATA_FIX:
            out.append(f"{hole:.1%} of the land in view without data")
    return "; ".join(out)


def _note_mixed_days(r: dict, what: str, plan: Plan) -> None:
    """Flag a Sentinel-2 image stitched from several days: tiles of different days can meet in a straight seam
    (tides, wet ground, snow). The storyboard review then knows where to look."""
    dates = r.get("dates", [])
    if len(dates) > 1:
        plan.warnings.append(f"{what}: Sentinel-2 scenes of {len(dates)} days ({', '.join(dates)}); check for a seam, "
                             f"or give the view a one-day window 'YYYY-MM-DD/YYYY-MM-DD'")


def _month_label(dates: list[str]) -> str:
    """'MARCH 2020' for the month most of the scenes come from."""
    if not dates:
        return ""
    months = [d[:7] for d in dates]
    y, m = max(set(months), key=months.count).split("-")
    return f"{calendar.month_name[int(m)].upper()} {y}"


def _card_picture(c, out_dir: Path, plan: Plan) -> dict:
    """The photograph of a MapCard, cleaned like every photo and made as large as it is ever shown."""
    path, credit = (nasa_media.fetch if c.photo.lower().startswith("nasa:") else commons.fetch)(c.photo)
    wide = round(c.width * WIDTH * 1.35)
    img = commons.picture(path, c.photo, strict=False, crop=c.crop, restore=c.restore, faded=c.unfade, min_long=wide)
    shown = round(c.width * WIDTH)
    if img.width < shown:
        raise ValueError(f"{c.photo}: {img.width} px wide, but its card on the map is {shown} px")
    if (detail := commons.quality(img, at=shown)["detail"]) < commons.MIN_DETAIL:  # judged at the size it is shown, not at the scan's
        raise ValueError(f"{c.photo}: soft at {shown} px (detail {detail:.2f} < {commons.MIN_DETAIL}): a smaller card or a sharper file")
    if img.width > wide:
        img = img.resize((wide, round(wide * img.height / img.width)), Image.LANCZOS)
    name = f"card_{hashlib.sha1(json.dumps([c.photo, c.crop, c.restore, c.unfade, wide]).encode()).hexdigest()[:12]}.jpg"
    out_dir.mkdir(parents=True, exist_ok=True)
    img.save(out_dir / name, "JPEG", quality=91)
    plan.credits.add(f"{credit} (cropped)" if c.crop else credit)
    return {"src": name, "aspect": round(img.width / img.height, 4)}


def _compare_images(item: dict, block_id: str, n: int, out_dir: Path, plan: Plan) -> bool:
    """Fetch the before/after images of a compare element (same box; Sentinel-2 mosaics share one tone curve)."""
    bx = view_box(item.pop("cam"), 1.5)
    source = item.get("source", "sentinel-2")  # kept in the JSON: the sharpness check reads it (run.py mapcheck)
    sheet = any(str(item[side]).startswith("topo:") for side in ("before", "after"))  # an old map keeps its paper
    for side, label in (("before", "labelBefore"), ("after", "labelAfter")):
        out = out_dir / f"{block_id}_cmp{n}_{side}.webp"
        r, error = None, ""
        for attempt in range(3):  # a network hiccup must not stop an hour-long render (Texas, 2026-12-06)
            try:
                if item[side].startswith("topo:"):  # an old USGS map laid over the same ground
                    r = topo.mosaic(bx, round(1.5 * WIDTH), out, item[side], gibs._feather, inner=1 / 1.5)
                    item[label] = item[label] or str(topo.year(item[side]))
                    item["big"] = True  # the two years are the story: drawn large
                    plan.credits.add(topo.CREDIT)
                elif source == "modis":
                    r = gibs.backdrop("modis", bx, round(1.5 * WIDTH), out, True, None, when=item[side])
                    if r:
                        r["dates"] = [item[side]]
                        plan.credits.add(gibs.MODIS_CREDIT)
                elif source == "landsat":  # 30 m, back to 1982: one day per side
                    r = landsat.mosaic(bx, round(1.5 * WIDTH), out, item[side], gibs._feather)
                elif source == "naip":  # aerial photographs, about 1 m: one flight year per side
                    r = naip.mosaic(bx, round(1.5 * WIDTH), out, gibs._feather, window=item[side])
                    if r:
                        plan.credits.add(naip.CREDIT)
                else:
                    r = sentinel.mosaic(bx, round(1.5 * WIDTH), out, item[side], gibs._feather, None)
                    if r:
                        _note_mixed_days(r, f"{block_id} compare {side} ({item[side]})", plan)
                break  # None here means no usable day, not a network error: retrying will not help
            except ValueError:  # a wrong date or sheet: trying again will not help
                raise
            except Exception as exc:
                r, error = None, f"{type(exc).__name__}: {exc}"
                print(f"  compare {side} {item[side]}: attempt {attempt + 1} failed ({error[:300]})")
                time.sleep(20 * (attempt + 1))
        if r is None:
            # The narration is written to this picture ("1990. Now, 2026."): a silent drop leaves it talking over nothing.
            why = f" (download failed: {error[:300]})" if error else "; pick another date"
            raise RuntimeError(f"compare: no usable {source} image for {item[side]} in {block_id}{why}")
        item[label] = item[label] or _month_label(r.pop("dates", []))
        item[side] = r
    if bright() and source in ("landsat", "sentinel-2") and not sheet:
        lift = gibs.daylight_lift(Image.open(out_dir / item["before"]["src"]))
        for side in ("before", "after"):  # the same light on both sides: only the ground may differ
            _daylight_file(item[side], out_dir, lift, painted=False)
    return True


def encode_lonlat_land() -> list[list[float]]:
    """110m land outlines in lon/lat (the spinning globe re-projects them every frame)."""
    rings = []
    for _, g in geo.ne_geoms("ne_110m_land"):
        for p in getattr(g, "geoms", [g]):
            rings.append(np.round(np.asarray(p.exterior.coords)[:, :2], 2).ravel().tolist())
    return rings
