"""Writes the painted-map regions of west-virginia-coal (venv python -I) and prints their areas for the fact check.

Input (.cache/geo): cb_2023_us_county_5m.zip (Census cartographic boundary counties, public domain).
Writes (into this folder, or the folder given as the first argument):
  county_mcdowell.geojson   McDowell County (research: 98,887 people in 1950, 16,878 in 2025)
  county_wyoming.geojson    Wyoming County (research: top ten owners hold 75.8 % of its private land, 2013 study)
  county_logan / county_mingo / county_berkeley.geojson
  change_half.geojson       counties that lost half of their people or more, 1950-2025 (data/wv_counties_1900_2025.tsv)
  change_lost.geojson       counties that lost less than half
  change_grew.geojson       counties with more people in 2025 than in 1950
  coalfields.geojson        McDowell, Wyoming, Logan, Mingo, Mercer: the southern coalfields of this video (our choice)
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
sys.path.insert(0, str(ROOT / "tools"))
import geo_clean  # noqa: E402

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
for n in ("Logan", "Mingo", "Berkeley", "Fayette"):
    write(f"county_{n.lower()}.geojson", f"{n} County", wv[n])


def write_many(name, label, names):
    feats = [{"type": "Feature", "properties": {"name": label, "credit": CEN},
              "geometry": mapping(shapely.make_valid(wv[n].simplify(0.003)))} for n in names]
    (OUT / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    geo_clean.close(OUT / name)  # simplified one by one, their borders leave gaps
    print(f"{name:26s} {len(names)} counties: {', '.join(names)}")


change = {}
rows = (HERE.parent / "data" / "wv_counties_1900_2025.tsv").read_text(encoding="utf-8").splitlines()
cols = rows[0].split("\t")
for line in rows[1:]:
    r_ = dict(zip(cols, line.split("\t")))
    change[r_["county"].replace(" County", "")] = float(r_["pct_1950_2025"])
assert set(change) == set(wv), set(change) ^ set(wv)
write_many("change_half.geojson", "Lost half or more, 1950-2025", sorted(n for n, c in change.items() if c <= -50))
write_many("change_lost.geojson", "Lost less than half, 1950-2025", sorted(n for n, c in change.items() if -50 < c < 0))
write_many("change_grew.geojson", "Grew, 1950-2025", sorted(n for n, c in change.items() if c >= 0))
write_many("coalfields.geojson", "Southern coalfields", ["McDowell", "Wyoming", "Logan", "Mingo", "Mercer"])
