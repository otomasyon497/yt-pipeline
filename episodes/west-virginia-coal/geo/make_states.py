"""Writes states_grew.geojson: the 49 states with more people in 2025 than in 1950 (all but West Virginia), for the opening on one map (drawn: the 47 of them between the two oceans).

Input: .cache/geo/cb_2023_us_county_5m.zip (Census cartographic boundary counties, public domain), data/states_pop_1950_vs_latest_fred.csv
(1950 census and the 2025 estimates, checked for the film: every state but one is above its 1950 number; the next lowest is Iowa, 1.23 times).
"""
import csv
import io
import json
import zipfile
from pathlib import Path

import shapefile
import shapely
from shapely.geometry import mapping, shape

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
rows = list(csv.DictReader((HERE.parent / "data/states_pop_1950_vs_latest_fred.csv").read_text(encoding="utf-8-sig").splitlines()))
ratio = {r["st"]: float(r["ratio"].replace(",", ".")) for r in rows}
grew = {s for s, v in ratio.items() if v > 1 and s != "DC"}
assert len(grew) == 49 and [s for s, v in ratio.items() if v < 1 and s != "DC"] == ["WV"], sorted(ratio.items(), key=lambda t: t[1])[:4]
z = zipfile.ZipFile(ROOT / ".cache/geo/cb_2023_us_county_5m.zip")
name = next(n for n in z.namelist() if n.endswith(".shp"))[:-4]
sf = shapefile.Reader(shp=io.BytesIO(z.read(name + ".shp")), dbf=io.BytesIO(z.read(name + ".dbf")), shx=io.BytesIO(z.read(name + ".shx")))
parts = {}
for rec in sf.iterShapeRecords():
    st = rec.record["STUSPS"]
    if st in grew:
        parts.setdefault(st, []).append(shapely.make_valid(shape(rec.shape.__geo_interface__)))
assert len(parts) == 49
whole = shapely.union_all([shapely.union_all(p).buffer(0.004) for p in parts.values()]).simplify(0.02)
whole = shapely.make_valid(whole)
# a strip of bare land round West Virginia: the blue edge lay on its red one
wv = shape(json.loads((HERE / "wv_state.geojson").read_text(encoding="utf-8"))["features"][0]["geometry"])
whole = whole.difference(wv.buffer(0.45))
whole = shapely.MultiPolygon([p for p in getattr(whole, "geoms", [whole]) if p.geom_type == "Polygon" and p.area > 0.02 and -125 < p.centroid.x < -66 and p.centroid.y > 24])  # Alaska and Hawaii grew too, but would push the camera out to the whole world
out = HERE / "states_grew.geojson"
feat = {"type": "Feature", "properties": {"name": "49 states", "credit": "US Census Bureau (public domain)"}, "geometry": mapping(shapely.set_precision(whole, 0.001))}
out.write_text(json.dumps({"type": "FeatureCollection", "features": [feat]}), encoding="utf-8")
print(len(whole.geoms), "parts", out.stat().st_size // 1024, "kB", [round(v, 1) for v in whole.bounds])
