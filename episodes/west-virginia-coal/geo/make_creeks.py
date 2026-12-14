"""Creek lines for the maps -> creeks.json {"elkhorn", "tug", "buffalo": [[lon, lat], ...]} (source to mouth).

USGS National Hydrography Dataset, flowlines by GNIS name inside a small box, joined and simplified (about 60 m).
python make_creeks.py   (the server is slow: every query is tried a few times; finished creeks are kept)
"""
import json
import time
from pathlib import Path

import requests
from shapely.geometry import LineString, MultiLineString
from shapely.ops import linemerge, unary_union

OUT = Path(__file__).with_name("creeks.json")
URL = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/{}/query"
#        name            box (w, s, e, n)                     source point        mouth (or last point wanted)
CREEKS = {
    "elkhorn": ("Elkhorn Creek", (-81.62, 37.33, -81.33, 37.46), (-81.3447, 37.3478), (-81.586, 37.4306)),
    "tug": ("Tug Fork", (-81.92, 37.36, -81.42, 37.62), (-81.47, 37.37), (-81.90, 37.50)),
    "buffalo": ("Buffalo Creek", (-81.90, 37.72, -81.64, 37.83), (-81.6722, 37.7997), (-81.8753, 37.7428)),
}


def query(layer, name, box):
    r = requests.get(URL.format(layer), timeout=150, params={
        "where": f"gnis_name='{name}'", "geometry": ",".join(map(str, box)), "geometryType": "esriGeometryEnvelope",
        "inSR": 4326, "outSR": 4326, "spatialRel": "esriSpatialRelIntersects", "outFields": "gnis_name",
        "returnGeometry": "true", "geometryPrecision": 5, "f": "json"})
    r.raise_for_status()
    return [LineString(p) for f in r.json().get("features", []) for p in f["geometry"]["paths"] if len(p) > 1]


def join(parts, start, end):
    """One line from the part ends nearest to start, always on to the nearest unused part."""
    merged = linemerge(unary_union(parts))
    left = list(merged.geoms) if isinstance(merged, MultiLineString) else [merged]
    pts, at = [], start
    while left:
        def gap(ln):
            return min(((ln.coords[k][0] - at[0]) ** 2 + (ln.coords[k][1] - at[1]) ** 2) ** 0.5 for k in (0, -1))
        ln = min(left, key=gap)
        if pts and gap(ln) > 0.02:
            break  # another creek of the same name
        left.remove(ln)
        c = list(ln.coords)
        if (c[0][0] - at[0]) ** 2 + (c[0][1] - at[1]) ** 2 > (c[-1][0] - at[0]) ** 2 + (c[-1][1] - at[1]) ** 2:
            c.reverse()
        pts += c
        at = c[-1]
    return LineString(pts)


done = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
for key, (name, box, start, end) in CREEKS.items():
    if key in done:
        continue
    for layer in (6, 5, 4, 6, 5, 4):
        try:
            parts = query(layer, name, box)
        except Exception as ex:  # noqa: BLE001  (a slow public server: the next layer or try)
            print(key, layer, type(ex).__name__, flush=True)
            time.sleep(8)
            continue
        if not parts:
            print(key, layer, "nothing", flush=True)
            continue
        ln = join(parts, start, end)
        s = ln.simplify(0.0008)
        done[key] = [[round(x, 4), round(y, 4)] for x, y in s.coords]
        OUT.write_text(json.dumps(done), encoding="utf-8")
        print(key, "layer", layer, len(parts), "parts ->", len(done[key]), "points", done[key][0], done[key][-1], flush=True)
        break
print("have", sorted(done))
