"""The Osage River as it runs under the Lake of the Ozarks (National Hydrography Dataset, USGS, public domain): the river before the lake.

    python episodes/ozarks/geo/make_osage.py   (venv python: shapely)
"""
import json
from pathlib import Path

import requests
from shapely.geometry import LineString, box, shape
from shapely.ops import linemerge, unary_union

HERE = Path(__file__).parent
RAW = HERE.parents[2] / ".cache/geo/ozarks/osage.json"
NHD = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6/query"
if not RAW.exists():
    feats, off = [], 0
    while True:
        r = requests.get(NHD, params={"where": "gnis_name='Osage River'", "outFields": "gnis_name", "maxAllowableOffset": "0.0008", "geometry": "-93.45,37.8,-92.35,38.5", "geometryType": "esriGeometryEnvelope", "inSR": "4326",
                                      "outSR": "4326", "geometryPrecision": "5", "resultOffset": off, "f": "geojson"}, headers={"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}, timeout=100)
        r.raise_for_status()
        d = r.json()
        feats += d["features"]
        if not (d.get("exceededTransferLimit") or d.get("properties", {}).get("exceededTransferLimit")) or not d["features"]:
            break
        off += len(d["features"])
    RAW.write_text(json.dumps(feats), encoding="utf-8")
g = linemerge(unary_union([shape(f["geometry"]) for f in json.loads(RAW.read_text(encoding="utf-8"))]))
g = g.intersection(box(-93.38, 37.9, -92.42, 38.5))
parts = sorted(g.geoms if g.geom_type == "MultiLineString" else [g], key=lambda p: -p.length)
print(len(parts), [round(p.length, 2) for p in parts[:6]], [tuple(round(v, 2) for v in p.bounds) for p in parts[:3]])
line = parts[0].simplify(0.0025)
pts = [[round(x, 4), round(y, 4)] for x, y in line.coords]
if pts[0][0] > pts[-1][0]:
    pts.reverse()  # downstream: from the west to the dam
(HERE / "osage.json").write_text(json.dumps(pts), encoding="utf-8", newline="\n")
print("osage:", len(pts), "points", pts[0], "->", pts[-1])
