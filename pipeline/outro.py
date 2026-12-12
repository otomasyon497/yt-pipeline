"""The closing shot of a long video as a recap map (user, 2026-12-12: "the map at the end looked a bit empty").

The 16 s after the last word (YouTube's end screen sits on top of them) show the episode's main region in red, framed
to its bounds, with the places the story named on it: the most mentioned first, spaced so their labels never touch.
Long videos without their own `outro` get it automatically (schema.load_script); `outro_region` / `outro_layer` in
script.json steer it (e.g. New Mexico: the state, at night).
"""
from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path

MAX_PLACES = 9
MARGIN = 1.3  # the region's bounds fill 1/MARGIN of the frame
INSET = (0.1, 0.15)  # labelled places stay this far inside the frame (x, y share), also after the 16-s push-in
KIND_ORDER = {"capital": 0, "city": 1, "site": 2, "event": 3, "port": 4, "label": 5}


def _my(lat: float) -> float:
    """Web Mercator y in longitude degrees."""
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def _lat(my: float) -> float:
    return math.degrees(2 * math.atan(math.exp(math.radians(my))) - math.pi / 2)


def _steps(script: dict):
    for ch in script.get("chapters", []):
        for pa in ch.get("paragraphs", []):
            for sh in pa.get("shots", []):
                yield from (sh.get("map") or {}).get("steps", [])


def _bounds(path: Path) -> tuple[float, float, float, float] | None:
    """lon/lat bounds of the polygons in a GeoJSON file."""
    xs, ys = [], []

    def walk(c):
        if c and isinstance(c[0], (int, float)):
            xs.append(c[0])
            ys.append(c[1])
        else:
            for k in c:
                walk(k)

    for f in json.loads(path.read_text(encoding="utf-8")).get("features", []):
        g = f.get("geometry") or {}
        if g.get("type") in ("Polygon", "MultiPolygon"):
            walk(g["coordinates"])
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def view_for(b: tuple[float, float, float, float], margin: float = MARGIN) -> dict:
    """The 16:9 view that frames lon/lat bounds with a margin."""
    x0, y0, x1, y1 = b
    m0, m1 = _my(y0), _my(y1)
    span = margin * max(x1 - x0, (m1 - m0) * 16 / 9)
    return {"lon": round((x0 + x1) / 2, 3), "lat": round(_lat((m0 + m1) / 2), 3), "span": round(span, 3)}


def _frame(view: dict, lon: float, lat: float) -> tuple[float, float]:
    """Position in the frame, 0..1 across and down."""
    return (0.5 + (lon - view["lon"]) / view["span"],
            0.5 - (_my(lat) - _my(view["lat"])) / (view["span"] * 9 / 16))


def _box_w(text: str) -> float:
    """Rough label width as a share of the frame width (dot + text at 1080p)."""
    return 0.03 + 0.0085 * len(text)


def recap(script: dict, episode_dir: Path, region: str | None = None, layer: str | None = None) -> dict | None:
    """A map Shot (dict) recapping the episode; None when the episode has no painted region to recap."""
    steps = list(_steps(script))
    reds = Counter(h for st in steps for h in st.get("highlight", []) if h.endswith("@red"))
    region = region or (reds.most_common(1)[0][0] if reds else None)
    if region is None:
        return None
    first = next((st for st in steps if region in st.get("highlight", [])), {})
    name = region.rsplit("@", 1)[0]
    b = _bounds(episode_dir / "geo" / name[5:]) if name.startswith("file:") and (episode_dir / "geo" / name[5:]).exists() else None
    view = view_for(b) if b else first.get("view")
    if not view:
        return None

    counts, places = Counter(), {}
    for st in steps:
        for p in st.get("places", []):
            if p.get("lon") is None or p.get("label") == "" or p.get("kind") == "sea":
                continue
            key = p.get("label") or p["name"]
            counts[key] += 1
            places.setdefault(key, p)
    chosen, boxes = [], []
    # places with an icon mark the story's events (a fire, a battle, the bomb test): they count two mentions more
    score = {k: counts[k] + (2 if places[k].get("icon") else 0) for k in counts}
    for key in sorted(counts, key=lambda k: (-score[k], KIND_ORDER.get(places[k].get("kind"), 9), k)):
        p = places[key]
        fx, fy = _frame(view, p["lon"], p["lat"])
        if not (INSET[0] <= fx <= 1 - INSET[0] and INSET[1] <= fy <= 1 - INSET[1]):
            continue
        w = _box_w(key)
        if any(abs(fx - x) < (w + bw) / 2 and abs(fy - y) < 0.075 for x, y, bw in boxes):
            continue
        boxes.append((fx, fy, w))
        chosen.append({k: v for k, v in p.items() if v is not None})
        if len(chosen) == MAX_PLACES:
            break

    step = {"view": view, "highlight": [region], "places": chosen}
    if first.get("dim"):
        step["dim"] = True
    if layer or first.get("layer"):
        step["layer"] = layer or first.get("layer")
    return {"type": "map", "map": {"cut": True, "steps": [step]}}
