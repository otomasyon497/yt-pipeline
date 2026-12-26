"""Writes ozark_counties.geojson (62 counties of the Ozarks in Missouri and Arkansas) and county_population.json, 1900-2025, for the living map
of chapter 1 (schema.Living). Run with the venv python (shapely, pyshp).

Input: .cache/geo/cb_2023_us_county_5m.zip (Census cartographic boundary counties, public domain), data/mo_counties.json + data/ar_counties.json
(every census from 1900 on and the estimate for 2025, tools/county_series.py).
"""
import io
import json
import zipfile
from pathlib import Path

import shapefile
import shapely
from shapely.geometry import mapping, shape

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
pop, years = {}, None
for st in ("mo", "ar"):
    d = json.loads((HERE.parent / f"data/{st}_counties.json").read_text(encoding="utf-8"))
    assert years in (None, d["years"])
    years = d["years"]
    pop.update({f"{k}, {d['state']}": v for k, v in d["values"].items()})
z = zipfile.ZipFile(ROOT / ".cache/geo/cb_2023_us_county_5m.zip")
name = next(n for n in z.namelist() if n.endswith(".shp"))[:-4]
sf = shapefile.Reader(shp=io.BytesIO(z.read(name + ".shp")), dbf=io.BytesIO(z.read(name + ".dbf")), shx=io.BytesIO(z.read(name + ".shx")))
feats, real = [], {}
for rec in sf.iterShapeRecords():
    key = f"{rec.record['NAME']}, {rec.record['STUSPS']}"
    if key in pop:
        real[key] = shape(rec.shape.__geo_interface__).buffer(0)
        g = shapely.set_precision(shapely.make_valid(shape(rec.shape.__geo_interface__)).simplify(0.002), 0.0005)
        feats.append({"type": "Feature", "properties": {"name": "The Ozarks", "area": key, "credit": "US Census Bureau (public domain)"}, "geometry": mapping(g)})
found = {f["properties"]["area"] for f in feats}
assert found == set(pop), sorted(set(pop) - found)
(HERE / "ozark_counties.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
(HERE / "county_population.json").write_text(json.dumps({"years": years, "values": pop}, indent=0), encoding="utf-8")
low = [k for k, v in pop.items() if v[-1] < v[0]]
# Sixteen counties have fewer people than in 1900, but they do NOT lie side by side (checked 26 December 2026 with the length of the shared borders) and five of them lost next to
# nothing (Lawrence -1 %, Fulton -3 %, Madison -7 %, Hickory -9 %, Maries -13 %): pale on the map. The film speaks of the eleven that lost at least a sixth; they stay red to the end.
red = [k for k in low if pop[k][-1] <= pop[k][0] * 5 / 6]
assert len(red) == 11, red
near = {a: [b for b in red if b != a and real[a].boundary.intersection(real[b].boundary).length > 0.03] for a in red}
patches, seen = [], set()
for a in red:
    if a not in seen:
        todo, patch = [a], set()
        while todo:
            k = todo.pop()
            if k not in patch:
                patch.add(k)
                todo += near[k]
        seen |= patch
        patches.append(sorted(patch))
patches.sort(key=len, reverse=True)
assert [len(p) for p in patches] == [7, 2, 2], patches
core = [k for p in patches for k in p]
shapes = {f["properties"]["area"]: shape(f["geometry"]).buffer(0.004) for f in feats}
rows = [{"type": "Feature", "properties": {"name": "The eleven red counties", "credit": "US Census Bureau (public domain)"},
         "geometry": mapping(shapely.set_precision(shapely.union_all([shapes[k] for k in p]).buffer(-0.004).simplify(0.002), 0.0005))} for p in patches]
(HERE / "ozark_core.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": rows}), encoding="utf-8")
(HERE / "core.json").write_text(json.dumps(core, indent=0), encoding="utf-8")
for p in patches:
    print("patch:", p, sum(pop[k][0] for k in p), "->", sum(pop[k][-1] for k in p))
mid = [sum(pop[k][i] for k in low) for i in range(len(years))]
edge = [sum(v[i] for k, v in pop.items() if k not in low) for i in range(len(years))]
b = shapely.union_all([shape(f["geometry"]) for f in feats]).bounds
print(len(feats), "counties", [round(x, 2) for x in b])
print("fewer than in 1900:", len(low), "| these together", mid[0], "->", mid[-1], "lowest", min(zip(mid, years)), "| all others", edge[0], "->", edge[-1])
print("the eleven:", *[sum(pop[k][i] for k in core) for i in (0, -1)], "| the other 51:", *[sum(v[i] for k, v in pop.items() if k not in core) for i in (0, -1)], "| lowest", min((sum(pop[k][i] for k in core), y) for i, y in enumerate(years)))
