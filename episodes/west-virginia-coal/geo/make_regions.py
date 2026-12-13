"""Writes the painted-map regions of west-virginia-coal (venv python -I) and prints their areas for the fact check.

Input (.cache/geo): cb_2023_us_county_5m.zip (Census cartographic boundary counties, public domain).
Writes (into this folder, or the folder given as the first argument):
  county_mcdowell.geojson   McDowell County (research: 98,887 people in 1950, 16,878 in 2025)
  county_wyoming.geojson    Wyoming County (research: top ten owners hold 75.8 % of its private land, 2013 study)
"""
import io
import json
import sys
import zipfile
from pathlib import Path

import shapefile
import shapely
from pyproj import Transformer
from shapely.geometry import mapping, shape
from shapely.ops import transform

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
alb = Transformer.from_crs(4326, 5070, always_xy=True).transform
CEN = "US Census Bureau (public domain)"
SQMI = 2.589988


def write(name, label, g, tol=0.002):
    g = shapely.make_valid(g.simplify(tol))
    feats = [{"type": "Feature", "properties": {"name": label, "credit": CEN}, "geometry": mapping(g)}]
    (OUT / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    km2 = transform(alb, g).area / 1e6
    print(f"{name:26s} {km2:8,.0f} km2 = {km2 / SQMI:7,.0f} sq mi  {(OUT / name).stat().st_size / 1e3:5.0f} kB")


zf = zipfile.ZipFile(ROOT / ".cache/geo/cb_2023_us_county_5m.zip")
stem = "cb_2023_us_county_5m"
r = shapefile.Reader(shp=io.BytesIO(zf.read(stem + ".shp")), dbf=io.BytesIO(zf.read(stem + ".dbf")),
                     shx=io.BytesIO(zf.read(stem + ".shx")))
fields = [f[0] for f in r.fields[1:]]
wv = {}
for sr in r.shapeRecords():
    rec = dict(zip(fields, sr.record))
    if rec["STATEFP"] == "54":
        wv[rec["NAME"]] = shape(sr.shape.__geo_interface__).buffer(0)
assert len(wv) == 55, len(wv)
OUT.mkdir(parents=True, exist_ok=True)
write("county_mcdowell.geojson", "McDowell County", wv["McDowell"])
write("county_wyoming.geojson", "Wyoming County", wv["Wyoming"])
