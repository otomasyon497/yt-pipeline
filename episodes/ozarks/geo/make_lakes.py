"""The big lakes of the Ozarks as outlines (National Hydrography Dataset, USGS, public domain): on the height relief a lake is only seen when it is drawn.
All of them were made by dams, so the film can show the land before the water and then the water. Raw answers stay in .cache/geo/ozarks.

    python episodes/ozarks/geo/make_lakes.py   (venv python: shapely)
"""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from shapely.geometry import MultiPolygon, Polygon, mapping, shape
from shapely.ops import unary_union

HERE = Path(__file__).parent
RAW = HERE.parents[2] / ".cache/geo/ozarks"
H = {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
BASE = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/"
BOX = "-95.6,35.2,-90.0,38.8"
LAKES = {  # key: the names of the lake in the data
    "lake_ozarks": ["Lake of the Ozarks"],
    "norfork": ["Norfork Lake"],
    "bull_shoals": ["Bull Shoals Lake"],
    "table_rock": ["Table Rock Lake"],
    "beaver": ["Beaver Lake"],
    "taneycomo": ["Lake Taneycomo"],
}


def layer():
    d = requests.get(BASE, params={"f": "json"}, headers=H, timeout=60).json()
    return [(x["id"], x["name"]) for x in d["layers"] if "aterbod" in x["name"] or "Area" in x["name"]]


def ask(job):
    key, names, lay = job
    f = RAW / f"lake_{key}_{lay}.json"
    if f.exists():
        return key, lay, json.loads(f.read_text(encoding="utf-8"))
    where = " OR ".join(f"gnis_name='{n}'" for n in names)
    feats, off = [], 0
    while True:
        r = requests.get(f"{BASE}{lay}/query", params={"where": where, "outFields": "*", "geometry": BOX, "geometryType": "esriGeometryEnvelope", "inSR": "4326", "outSR": "4326",
                                                       "maxAllowableOffset": "0.0004", "geometryPrecision": "5", "resultOffset": off, "f": "geojson"}, headers=H, timeout=120)
        r.raise_for_status()
        d = r.json()
        if "features" not in d:
            return key, lay, {"error": json.dumps(d)[:200]}
        feats += d["features"]
        if not (d.get("exceededTransferLimit") or d.get("properties", {}).get("exceededTransferLimit")) or not d["features"]:
            break
        off += len(d["features"])
    f.write_text(json.dumps(feats), encoding="utf-8")
    return key, lay, feats


if __name__ == "__main__":
    ls = layer()
    print(ls)
    want = [i for i, n in ls if "arge" in n and "aterbod" in n] or [i for i, n in ls if "aterbod" in n]
    got = {}
    with ThreadPoolExecutor(4) as ex:
        for key, lay, d in ex.map(ask, [(k, n, i) for k, n in LAKES.items() for i in want]):
            assert not isinstance(d, dict) and d, (key, d)
            parts = [p for x in d for p in (lambda g: g.geoms if g.geom_type == "MultiPolygon" else [g])(shape(x["geometry"]).buffer(0))]
            big = max(parts, key=lambda p: p.area)  # other small lakes of the same name lie far away: only what is near the big one
            got[key] = unary_union([p for p in parts if p.distance(big) < 0.15])
    CREDIT = "USGS National Hydrography Dataset (public domain)"

    def solid(g, hole=2e-5):  # small islands are only noise at this size
        return MultiPolygon([Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > hole]) for p in (g.geoms if g.geom_type == "MultiPolygon" else [g])])

    def put(name, g, label):
        (HERE / f"{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": label, "credit": CREDIT}, "geometry": mapping(g)}]}), encoding="utf-8", newline="\n")
        print(f"{name}: {len(g.geoms)} parts, bounds {[round(v, 2) for v in g.bounds]}, {(HERE / f'{name}.geojson').stat().st_size // 1024} KB")

    put("lake_ozarks", solid(got["lake_ozarks"].simplify(0.0004)), "Lake of the Ozarks")
    put("lake_norfork", solid(got["norfork"].simplify(0.0004)), "Norfork Lake")
    put("ozark_lakes", solid(unary_union(list(got.values())).simplify(0.0016)), "The big lakes of the Ozarks")  # for maps of the whole region
