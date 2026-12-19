"""The Mojave drawn from data and its people counted (venv python -I).
Region: EPA Level III ecoregion 14 'Mojave Basin and Range' (us_eco_l3.zip, US EPA, public domain) -> mojave.geojson.
People: 2020 census population and centre of population of every block group (CenPop2020_Mean_BG06/32/04/49.txt,
US Census Bureau, public domain); a block group counts when its centre of population lies inside the region."""
import csv, io, json, sys, zipfile
from pathlib import Path
import shapefile, shapely
from pyproj import Transformer
from shapely.geometry import mapping, shape, Point
from shapely.ops import unary_union
from shapely.prepared import prep
HERE = Path(__file__).parent; ROOT = HERE.parents[2]; G = ROOT / ".cache/geo"
zf = zipfile.ZipFile(G / "epa/us_eco_l3.zip")
names = zf.namelist(); base = [n[:-4] for n in names if n.endswith(".shp")][0]
rd = shapefile.Reader(shp=io.BytesIO(zf.read(base + ".shp")), dbf=io.BytesIO(zf.read(base + ".dbf")), shx=io.BytesIO(zf.read(base + ".shx")))
prj = zf.read(base + ".prj").decode()
fields = [f[0] for f in rd.fields[1:]]
print("fields", fields)
parts = []
for r in rd.iterShapeRecords():
    if str(r.record["US_L3CODE"]) == "14": parts.append(shapely.make_valid(shape(r.shape.__geo_interface__)))
reg_native = unary_union(parts)
src = Transformer.from_crs(prj, 4326, always_xy=True)
reg = shapely.transform(reg_native, src.transform, interleaved=False)
eq = Transformer.from_crs(4326, 5070, always_xy=True)
P = lambda g: shapely.transform(g, eq.transform, interleaved=False)
area = P(reg).area / 2.589988e6
print(f"Mojave Basin and Range: {area:,.0f} sq mi, bounds {[round(v,2) for v in reg.bounds]}")
(HERE / "mojave.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature",
    "properties": {"name": "Mojave Desert", "credit": "US EPA Level III ecoregions (public domain)"},
    "geometry": mapping(shapely.set_precision(reg.simplify(0.003), 1e-4))}]}), encoding="utf-8")
pr = prep(reg)
rows = []
for s in ("06", "32", "04", "49"):
    for r in csv.DictReader(open(G / f"census/CenPop2020_Mean_BG{s}.txt", encoding="utf-8-sig")):
        x, y = float(r["LONGITUDE"]), float(r["LATITUDE"])
        if pr.contains(Point(x, y)): rows.append((s, r["COUNTYFP"], int(r["POPULATION"]), x, y))
tot = sum(r[2] for r in rows)
print(f"people inside (2020): {tot:,} in {len(rows)} block groups")
by = {}
for s, c, p, x, y in rows: by[(s, c)] = by.get((s, c), 0) + p
for k, v in sorted(by.items(), key=lambda kv: -kv[1])[:16]: print("  county", k, f"{v:,}")
by_state = {}
for s, c, p, x, y in rows: by_state[s] = by_state.get(s, 0) + p
print("by state", {k: f"{v:,}" for k, v in by_state.items()})
# density: how much land holds 90 % of the people? 1-km-ish grid (0.02 deg) cells, densest first
cell = {}
for s, c, p, x, y in rows:
    k = (int(x // 0.05), int(y // 0.05)); cell[k] = cell.get(k, 0) + p
from shapely.geometry import box
cells = sorted(cell.items(), key=lambda kv: -kv[1]); acc = 0; used = []
for k, p in cells:
    acc += p; used.append(k)
    if acc >= 0.9 * tot: break
a90 = sum(P(box(k[0]*0.05, k[1]*0.05, (k[0]+1)*0.05, (k[1]+1)*0.05).intersection(reg)).area for k in used) / 2.589988e6
print(f"90 % of the people live in {len(used)} cells of 0.05 deg = {a90:,.0f} sq mi = {100*a90/area:.1f} % of the region")

# federal share (BLM SMA, generalised): federal = DOD + BLM + NPS + USFS + USFWS + USBR + other federal; BIA and state separate
import json as _j
cls = {}
for name in ("dod", "blm", "nps", "usfs", "usfw", "usbr", "otherfed", "bia", "state"):
    f = G / f"blm_sma_mojave_{name}.geojson"
    if not f.exists(): continue
    gs = [shapely.make_valid(shape(x["geometry"])) for x in _j.load(open(f, encoding="utf-8"))["features"] if x.get("geometry")]
    u = unary_union(gs).intersection(reg) if gs else None
    cls[name] = u
    print(f"  {name:9s} {P(u).area/2.589988e6 if u else 0:8,.0f} sq mi {100*P(u).area/2.589988e6/area if u else 0:5.1f} %")
fed = unary_union([cls[k] for k in ("dod", "blm", "nps", "usfs", "usfw", "usbr", "otherfed") if cls.get(k) is not None])
print(f"federal total {P(fed).area/2.589988e6:,.0f} sq mi = {100*P(fed).area/2.589988e6/area:.1f} % of the Mojave")
