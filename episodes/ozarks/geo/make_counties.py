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
feats = []
for rec in sf.iterShapeRecords():
    key = f"{rec.record['NAME']}, {rec.record['STUSPS']}"
    if key in pop:
        g = shapely.set_precision(shapely.make_valid(shape(rec.shape.__geo_interface__)).simplify(0.002), 0.0005)
        feats.append({"type": "Feature", "properties": {"name": "The Ozarks", "area": key, "credit": "US Census Bureau (public domain)"}, "geometry": mapping(g)})
found = {f["properties"]["area"] for f in feats}
assert found == set(pop), sorted(set(pop) - found)
(HERE / "ozark_counties.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
(HERE / "county_population.json").write_text(json.dumps({"years": years, "values": pop}, indent=0), encoding="utf-8")
low = [k for k, v in pop.items() if v[-1] < v[0]]
mid = [sum(pop[k][i] for k in low) for i in range(len(years))]
edge = [sum(v[i] for k, v in pop.items() if k not in low) for i in range(len(years))]
b = shapely.union_all([shape(f["geometry"]) for f in feats]).bounds
print(len(feats), "counties", [round(x, 2) for x in b])
print("fewer than in 1900:", len(low), "| these together", mid[0], "->", mid[-1], "lowest", min(zip(mid, years)), "| all others", edge[0], "->", edge[-1])
