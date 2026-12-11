"""Writes the painted-map regions of new-mexico-empty and prints the areas for the fact check (venv python -I).

Inputs (.cache/geo, all US Government or Natural Earth, public domain; downloaded 2026-12-11):
  cb_2023_us_county_5m.zip                Census cartographic boundary counties 2023
  census/co-est2025-alldata.csv           Census Vintage 2025 county population estimates (CEN-V25)
  census/2020_Gaz_counties_national.zip   Census 2020 Gazetteer, county land area (GAZ20)
  census/CenPop2020_Mean_BG35.txt         2020 census population and centre of population of every block group
  blm_sma_nm.geojson                      BLM Surface Management Agency (national dataset), New Mexico envelope,
                                          generalised to ~200 m (maxAllowableOffset 0.002 deg)
  nifc_hermits_peak.geojson               NIFC WFIGS Interagency Perimeters, 'Hermits Peak' (the merged fire, 341,735 GIS acres)
  ne/*                                    Natural Earth admin-1 (Hawaii, Delaware, Rhode Island) and rivers
Writes (geo/):
  nm.geojson               New Mexico with its 33 county lines
  county_<name>.geojson    Catron, Bernalillo, Mora, Rio Arriba, Los Alamos
  lea_eddy.geojson         Lea + Eddy counties (the Permian side, N119)
  river9.geojson           the nine counties the Rio Grande runs through or along (N12), county lines inside
  empty13.geojson          the counties under 5 people per sq mi (N13), recomputed here
  people.geojson           one disc per 2020 census block group, disc AREA proportional to its people (dot map)
  hawaii_by_catron.geojson Hawaii's eight main islands at true size, moved closer together, east of Catron County
  wsmr.geojson             White Sands Missile Range (largest DoD surface block in NM, SMA)
  dri_on_wsmr.geojson      Delaware + Rhode Island at true size, side by side, on the range
  federal.geojson / state_trust.geojson / tribal.geojson   SMA ownership classes inside New Mexico
  forests_n.geojson        Forest Service land in the north (Carson and Santa Fe national forests; SMA USFS parts
                           north of 35.3 N between 107.0 and 105.0 W)
  hermits.geojson          the Hermits Peak / Calf Canyon fire perimeter (2022)
  rio_route.json           the Rio Grande in New Mexico as route points (Natural Earth centerline), for routes=[...]
"""
import csv
import io
import json
import math
import sys
import zipfile
from pathlib import Path

import shapefile
import shapely
from pyproj import Transformer
from shapely.affinity import translate
from shapely.geometry import Point, mapping, shape
from shapely.ops import transform, unary_union

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
G = ROOT / ".cache/geo"
sys.path.insert(0, str(ROOT / "pipeline"))
import geo  # noqa: E402

alb = Transformer.from_crs(4326, 5070, always_xy=True).transform
CEN = "US Census Bureau (public domain)"
NE = "Natural Earth (public domain)"
SMA = "BLM Surface Management Agency (public domain)"
NIFC = "NIFC WFIGS (public domain)"
SQMI = 2.589988


def km2(g):
    return transform(alb, g).area / 1e6


def write(name, label, g, credit, tol=0.003, inner=None):
    g = shapely.make_valid(g.simplify(tol))
    g = unary_union([p for p in getattr(g, "geoms", [g]) if p.geom_type in ("Polygon", "MultiPolygon")])
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit}, "geometry": mapping(g)}]
    if inner is not None and not inner.is_empty:
        feats.append({"type": "Feature", "properties": {"role": "inner"}, "geometry": mapping(inner.simplify(tol))})
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:26s} {km2(g):9,.0f} km2 = {km2(g)/SQMI:8,.0f} sq mi  {(HERE / name).stat().st_size/1e3:6.0f} kB")
    return g


# ------------------------------------------------------------------ counties, population, land area
zf = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip")
stem = "cb_2023_us_county_5m"
r = shapefile.Reader(shp=io.BytesIO(zf.read(stem + ".shp")), dbf=io.BytesIO(zf.read(stem + ".dbf")),
                     shx=io.BytesIO(zf.read(stem + ".shx")))
fields = [f[0] for f in r.fields[1:]]
nm = {}
for sr in r.shapeRecords():
    rec = dict(zip(fields, sr.record))
    if rec["STATEFP"] == "35":
        nm[rec["NAME"]] = shape(sr.shape.__geo_interface__).buffer(0)
assert len(nm) == 33, len(nm)

pop = {}
with open(G / "census/co-est2025-alldata.csv", encoding="latin-1") as f:
    for row in csv.DictReader(f):
        if row["STATE"] == "35" and row["COUNTY"] != "000":
            pop[row["CTYNAME"].replace(" County", "")] = int(row["POPESTIMATE2025"])
gz = zipfile.ZipFile(G / "census/2020_Gaz_counties_national.zip")
land = {}
for row in csv.DictReader(io.TextIOWrapper(gz.open(gz.namelist()[0]), encoding="latin-1"), delimiter="\t"):
    row = {k.strip(): v for k, v in row.items()}
    if row["USPS"] == "NM":
        land[row["NAME"].replace(" County", "")] = float(row["ALAND_SQMI"])
def key(s):
    """County names differ in encoding between the files (Doña Ana): compare on the ASCII letters only."""
    return "".join(ch for ch in s if ch.isascii())


nm = {key(k): v for k, v in nm.items()}
pop = {key(k): v for k, v in pop.items()}
land = {key(k): v for k, v in land.items()}
names = sorted(nm)
miss = [c for c in names if c not in pop or c not in land]
assert not miss, miss
P, L = sum(pop.values()), sum(land.values())
print(f"New Mexico V2025 {P:,} people on {L:,.0f} sq mi (GAZ20 land)")


def lines_inside(cs):
    region = unary_union([nm[c] for c in cs])
    return unary_union([nm[c].boundary for c in cs]).difference(region.boundary.buffer(0.004))


state = write("nm.geojson", "New Mexico", unary_union(list(nm.values())), CEN, inner=lines_inside(names))
for c in ["Catron", "Bernalillo", "Mora", "Rio Arriba", "Los Alamos"]:
    write(f"county_{c.lower().replace(' ', '_')}.geojson", f"{c} County", nm[c], CEN)
    print(f"   {c}: {pop[c]:,} people, {land[c]:,.0f} sq mi land, {pop[c]/P*100:.1f} % of people, {land[c]/L*100:.1f} % of land")
write("lea_eddy.geojson", "Lea and Eddy counties", unary_union([nm["Lea"], nm["Eddy"]]), CEN, inner=lines_inside(["Lea", "Eddy"]))

RIVER9 = ["Taos", "Rio Arriba", "Santa Fe", "Sandoval", "Bernalillo", "Valencia", "Socorro", "Sierra", key("Doña Ana")]
write("river9.geojson", "The nine Rio Grande counties", unary_union([nm[c] for c in RIVER9]), CEN, inner=lines_inside(RIVER9))
print(f"   river9: {sum(pop[c] for c in RIVER9)/P*100:.1f} % of people on {sum(land[c] for c in RIVER9)/L*100:.1f} % of land (N12)")
EMPTY = sorted(c for c in names if pop[c] / land[c] < 5)
write("empty13.geojson", f"{len(EMPTY)} counties under 5 people per sq mi", unary_union([nm[c] for c in EMPTY]), CEN,
      inner=lines_inside(EMPTY))
print(f"   empty: {len(EMPTY)} counties {EMPTY}: {sum(land[c] for c in EMPTY)/L*100:.1f} % of land, "
      f"{sum(pop[c] for c in EMPTY)/P*100:.1f} % of people (N13)")
print(f"   Catron {pop['Catron']:,} people on {land['Catron']:,.0f} sq mi (N17)")

# ------------------------------------------------------------------ dot map: one disc per block group, area ~ people
aea_nm = Transformer.from_crs(4326, "+proj=laea +lat_0=34.4 +lon_0=-106.1", always_xy=True).transform
inv_nm = Transformer.from_crs("+proj=laea +lat_0=34.4 +lon_0=-106.1", 4326, always_xy=True).transform
rows = list(csv.DictReader(open(G / "census/CenPop2020_Mean_BG35.txt", encoding="utf-8-sig")))
M2_PER_PERSON = 2.0e4  # 1,000 people -> a disc of 20 km2 (r ~2.5 km); the state's 2.1 M people cover ~4 % of the map
discs = []
for row in rows:
    n = int(row["POPULATION"])
    if n <= 0:
        continue
    x, y = aea_nm(float(row["LONGITUDE"]), float(row["LATITUDE"]))
    discs.append(Point(x, y).buffer(math.sqrt(n * M2_PER_PERSON / math.pi), 8))
people = transform(inv_nm, unary_union(discs))
write("people.geojson", "Where New Mexicans live (2020 census, block groups)", people, CEN, 0.002)
print(f"   dots: {len(discs)} block groups, {sum(int(r['POPULATION']) for r in rows):,} people (2020 census)")


# ------------------------------------------------------------------ true-size comparisons
def moved(g, to_lon, to_lat):
    """g at true size, re-centred on (to_lon, to_lat): equal-area projection at the source, back from one at the target."""
    c = g.centroid
    a1 = Transformer.from_crs(4326, f"+proj=laea +lat_0={c.y} +lon_0={c.x}", always_xy=True).transform
    a2 = Transformer.from_crs(f"+proj=laea +lat_0={to_lat} +lon_0={to_lon}", 4326, always_xy=True).transform
    return transform(a2, transform(a1, g))


states = {p.get("name"): g for p, g in geo.ne_geoms("ne_10m_admin_1_states_provinces") if p.get("iso_a2") == "US"}
hi = states["Hawaii"].buffer(0)
isles = sorted([p for p in getattr(hi, "geoms", [hi]) if km2(p) > 50], key=lambda p: -p.area)  # the eight main islands
print(f"Hawaii (Natural Earth): {len(isles)} main islands, {sum(km2(p) for p in isles)/SQMI:,.0f} sq mi "
      f"(all parts {km2(hi)/SQMI:,.0f}); Census land area 6,422.5 sq mi (N17)")
# move the islands closer together around the Big Island (true size each), until they nearly touch
cat = nm["Catron"]
cx, cy = cat.bounds[2] + 0.55, cat.centroid.y  # just east of Catron's east line
hc = isles[0].centroid
aea_hi = Transformer.from_crs(4326, f"+proj=laea +lat_0={hc.y} +lon_0={hc.x}", always_xy=True).transform
inv_c = Transformer.from_crs(f"+proj=laea +lat_0={cy} +lon_0={cx}", 4326, always_xy=True).transform
pi = [transform(aea_hi, p) for p in isles]
# greedy packing: each island slides toward the Big Island along its own bearing until it is 2.5 km from the others
moved_isles = [pi[0]]
for p in sorted(pi[1:], key=lambda q: q.centroid.distance(pi[0].centroid)):
    c = p.centroid
    for t in [i / 40 for i in range(41)]:
        q = translate(p, -c.x * (1 - t), -c.y * (1 - t))
        if all(q.distance(o) > 2500 for o in moved_isles):
            break
    moved_isles.append(q)
k = 0
cl = unary_union(moved_isles)
cl = translate(cl, -cl.centroid.x, -cl.centroid.y)
# beside Catron, not on it: the cluster's west edge 0.15 degrees east of the county line
west = transform(inv_c, cl).bounds[0]
cx = cx + (cat.bounds[2] + 0.15 - west)
inv_c = Transformer.from_crs(f"+proj=laea +lat_0={cy} +lon_0={cx}", 4326, always_xy=True).transform
hawaii = write("hawaii_by_catron.geojson", "Hawaii's islands (same scale, moved closer together)", transform(inv_c, cl), NE, 0.003)
print(f"   islands packed 2.5 km apart; Catron {km2(cat)/SQMI:,.0f} sq mi (cartographic) vs Hawaii {km2(hawaii)/SQMI:,.0f}")

sma = json.load(open(G / "blm_sma_nm.geojson", encoding="utf-8"))["features"]


def agency(codes):
    parts = [shapely.make_valid(shape(f["geometry"])) for f in sma
             if f["properties"]["ADMIN_AGENCY_CODE"] in codes and f["properties"]["ADMIN_ST"] == "NM"]
    return unary_union(parts).intersection(state)


dod = agency({"DOD"})
blocks = sorted(getattr(dod, "geoms", [dod]), key=lambda p: -p.area)
for b in blocks[:4]:
    print(f"   DoD block at {b.centroid.x:.2f},{b.centroid.y:.2f}: {km2(b)/SQMI:,.0f} sq mi")
wsmr = write("wsmr.geojson", "White Sands Missile Range (with Holloman AFB)", blocks[0], SMA, 0.004)
de, ri = states["Delaware"].buffer(0), states["Rhode Island"].buffer(0)
c = wsmr.centroid
aea = Transformer.from_crs(4326, f"+proj=laea +lat_0={c.y} +lon_0={c.x}", always_xy=True).transform
inv = Transformer.from_crs(f"+proj=laea +lat_0={c.y} +lon_0={c.x}", 4326, always_xy=True).transform
d1, r1 = transform(aea, moved(de, c.x, c.y)), transform(aea, moved(ri, c.x, c.y))
w1, w2 = d1.bounds[2] - d1.bounds[0], r1.bounds[2] - r1.bounds[0]
pair = unary_union([translate(d1, -w2 / 2 - 5000), translate(r1, w1 / 2 + 5000)])
write("dri_on_wsmr.geojson", "Delaware + Rhode Island (same scale)", transform(inv, pair), NE, 0.003)
print(f"   DE {km2(de)/SQMI:,.0f} + RI {km2(ri)/SQMI:,.0f} sq mi (Natural Earth, with water); N84: range 'more than 3,200 sq mi'")

FED = {"BLM", "USFS", "NPS", "FWS", "DOD", "DOE", "USBR", "USACE", "USDA", "OTHFE"}
fed = agency(FED)
st = agency({"ST"})
tri = agency({"BIA"})
A = km2(state)
write("federal.geojson", "Federal land", fed, SMA, 0.01)
write("state_trust.geojson", "State trust land", st, SMA, 0.01)
write("tribal.geojson", "Tribal land", tri, SMA, 0.01)
print(f"   SMA shares of NM: federal {km2(fed)/A*100:.1f} %, state {km2(st)/A*100:.1f} %, tribal {km2(tri)/A*100:.1f} %, "
      f"rest {100 - (km2(fed) + km2(st) + km2(tri))/A*100:.1f} % (N79-N83: ~31.6 % five agencies, ~12 % state, ~10 % tribal, ~43 % private)")
usfs = agency({"USFS"})
north = unary_union([p for p in getattr(usfs, "geoms", [usfs])
                     if p.representative_point().y > 35.3 and -107.0 < p.representative_point().x < -105.0])
write("forests_n.geojson", "Carson and Santa Fe national forests", north, SMA, 0.006)

# ------------------------------------------------------------------ the 2022 fire
fire = json.loads((G / "nifc_hermits_peak.geojson").read_text(encoding="utf-8"))
# WFIGS stores the merged fire in two features: 'Calf Canyon' holds most of the burned area, 'Hermits Peak' the rest
# (its attribute IncidentSize 341,735 acres is the whole fire); their union is the perimeter of the one merged fire
g = unary_union([shapely.make_valid(shape(f["geometry"])) for f in fire["features"]
                 if f["properties"]["poly_IncidentName"] in ("Hermits Peak", "Calf Canyon")])
g = shapely.MultiPolygon([p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-4])
fire_g = write("hermits.geojson", "Hermits Peak / Calf Canyon fire, 2022", g, NIFC, 0.003)
print(f"   union {km2(fire_g) * 247.105:,.0f} acres (N113: 341,735 acres)")

# ------------------------------------------------------------------ the Rio Grande as route points
rivers = json.loads((G / "ne/ne_10m_rivers_lake_centerlines.geojson").read_text(encoding="utf-8"))["features"]
rg = unary_union([shape(f["geometry"]) for f in rivers if (f["properties"].get("name") or "") in ("Rio Grande", "Río Bravo")])
box = shapely.box(-107.5, 31.75, -105.3, 37.3)
seg = rg.intersection(box)
parts = [list(q.coords) for q in getattr(seg, "geoms", [seg]) if q.length > 0.02]
parts = [q if q[0][1] > q[-1][1] else q[::-1] for q in parts]  # each piece north to south
parts.sort(key=lambda q: -q[0][1])  # pieces in order down the river (gaps at the reservoirs are bridged)
pts = list(shapely.LineString([c for q in parts for c in q]).simplify(0.03).coords)
(HERE / "rio_route.json").write_text(json.dumps([[round(x, 3), round(y, 3)] for x, y in pts]), encoding="utf-8")
print(f"rio_route.json: {len(pts)} points from {pts[0]} to {pts[-1]} ({len(parts)} pieces)")
