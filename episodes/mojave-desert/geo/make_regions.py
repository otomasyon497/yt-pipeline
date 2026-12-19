"""Painted-map regions of mojave-desert (venv python -I). Region: EPA L3 14 (geo/mojave.geojson, measure_population.py).
Counties and states: US Census Bureau cb_2023 5m. Parks: NPS Land Resources Division boundary service. Bases: USGS
small-scale Federal Lands (DOD units, 2014). Cities: TIGERweb 2020 incorporated places. All public domain.
Numbers on screen come from measure_*.py and data/*.py, never these shapes."""
import csv, io, json, zipfile
from pathlib import Path
import requests, shapefile, shapely
from pyproj import Transformer
from shapely.geometry import Point, box, mapping, shape
from shapely.ops import unary_union
from shapely.prepared import prep
HERE = Path(__file__).parent; ROOT = HERE.parents[2]; G = ROOT / ".cache/geo"
UA = {"User-Agent": "yt-pipeline map script"}
CEN = "US Census Bureau (public domain)"
fwd = Transformer.from_crs(4326, 5070, always_xy=True); inv = Transformer.from_crs(5070, 4326, always_xy=True)
P = lambda g: shapely.transform(g, fwd.transform, interleaved=False)
I = lambda g: shapely.transform(g, inv.transform, interleaved=False)


def write(name, label, gs, credit, tol=0.002):
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit},
              "geometry": mapping(shapely.set_precision(shapely.make_valid(g.simplify(tol)), 1e-4))} for g in gs]
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:28s} {sum(P(g).area for g in gs)/2.589988e6:8,.0f} sq mi {(HERE/name).stat().st_size/1e3:6.0f} kB", flush=True)


region = unary_union([shape(f["geometry"]) for f in json.loads((HERE / "mojave.geojson").read_text())["features"]])
write("region.geojson", "Mojave Desert (EPA ecoregion)", [region], "US EPA Level III ecoregions (public domain)", 0.004)

zf = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip"); st = "cb_2023_us_county_5m"
rd = shapefile.Reader(shp=io.BytesIO(zf.read(st + ".shp")), dbf=io.BytesIO(zf.read(st + ".dbf")), shx=io.BytesIO(zf.read(st + ".shx")))
cty, pa = {}, []
for r in rd.iterShapeRecords():
    g = shapely.make_valid(shape(r.shape.__geo_interface__))
    cty[r.record["STATEFP"] + r.record["COUNTYFP"]] = g
    if r.record["STATEFP"] == "42": pa.append(g)
for fips, n in (("32003", "Clark"), ("06071", "San Bernardino"), ("06029", "Kern"), ("06037", "Los Angeles"),
                ("49053", "Washington"), ("04015", "Mohave")):
    write(f"county_{n.lower().replace(' ', '_')}.geojson", f"{n} County", [cty[fips]], CEN)
PA = P(unary_union(pa)); R = P(region); a, b = R.centroid, PA.centroid  # Pennsylvania at its true size, over the region
write("pa_over.geojson", "Pennsylvania, same scale", [I(shapely.affinity.translate(PA, a.x - b.x, a.y - b.y))], CEN, 0.004)

# where the people are: 0.05-degree cells holding 90 % of the region's 2020 people (as measure_population.py)
pr = prep(region); cells = {}
for s in ("06", "32", "04", "49"):
    for r in csv.DictReader(open(G / f"census/CenPop2020_Mean_BG{s}.txt", encoding="utf-8-sig")):
        x, y = float(r["LONGITUDE"]), float(r["LATITUDE"])
        if pr.contains(Point(x, y)):
            k = (int(x // 0.05), int(y // 0.05)); cells[k] = cells.get(k, 0) + int(r["POPULATION"])
tot, run, keep = sum(cells.values()), 0, []
for k, p in sorted(cells.items(), key=lambda kv: -kv[1]):
    if run >= 0.9 * tot: break
    run += p; keep.append(box(k[0] * 0.05, k[1] * 0.05, (k[0] + 1) * 0.05, (k[1] + 1) * 0.05))
write("cells90.geojson", f"90 % of the people ({len(keep)} cells)", [unary_union(keep).intersection(region)], CEN, 0.0005)

# parks: NPS boundary service
u = ("https://services1.arcgis.com/fBc8EJBxQRMcHlei/arcgis/rest/services/NPS_Land_Resources_Division_Boundary_and_Tract_Data_Service/"
     "FeatureServer/2/query")
for code, label in (("DEVA", "Death Valley National Park"), ("JOTR", "Joshua Tree National Park"),
                    ("MOJA", "Mojave National Preserve"), ("LAKE", "Lake Mead National Recreation Area")):
    try:
        r = requests.get(u, params={"where": f"UNIT_CODE='{code}'", "outFields": "UNIT_NAME", "f": "geojson"}, timeout=90, headers=UA)
        write(f"park_{code.lower()}.geojson", label, [unary_union([shapely.make_valid(shape(f["geometry"])) for f in r.json()["features"]])],
              "National Park Service (public domain)", 0.001)
    except Exception as e:
        print("park", code, "missed:", type(e).__name__, e)

# military: DOD units of the USGS Federal Lands layer, by name
want = {"irwin": "Fort Irwin", "chinalake": "China Lake", "edwards": "Edwards", "twentynine": "Twentynine Palms"}
fl = shapefile.Reader(str(G / "usgs_fedlands/fedlanp010g.shp"), encoding="latin-1")
found = {k: [] for k in want}
for sr in fl.iterShapeRecords():
    rec = sr.record.as_dict()
    if rec["ADMIN1"] != "DOD": continue
    name = " ".join(str(rec[f]) for f in ("GNIS_Name1", "ORIG_NAME", "FEATURE1"))
    for k, w in want.items():
        if w.lower() in name.lower(): found[k].append(shapely.make_valid(shape(sr.shape.__geo_interface__)))
for k, gs in found.items():
    if gs: write(f"base_{k}.geojson", want[k], [unary_union(gs)], "USGS Federal Lands of the United States (public domain)", 0.002)
    else: print("base", k, "not found")

# cities: TIGERweb 2020 incorporated places
tw = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_Census2020/MapServer"
lid = next(l["id"] for l in requests.get(tw, params={"f": "json"}, timeout=60, headers=UA).json()["layers"] if l["name"] == "Incorporated Places")
for name, st_ in (("California City", "06"), ("Lake Havasu City", "04"), ("Las Vegas", "32"), ("Victorville", "06"), ("St. George", "49")):
    r = requests.get(f"{tw}/{lid}/query", params={"where": f"BASENAME='{name}' AND STATE='{st_}'", "outFields": "NAME", "outSR": 4326,
                                                   "f": "geojson"}, timeout=90, headers=UA).json()
    gs = [shapely.make_valid(shape(f["geometry"])) for f in r.get("features", [])]
    if gs: write(f"city_{name.lower().replace(' ', '_').replace('.', '')}.geojson", name, [unary_union(gs)], CEN, 0.0005)
    else: print("city", name, "not found", str(r)[:120])
