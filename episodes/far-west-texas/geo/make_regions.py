"""Painted-map regions of far-west-texas (venv python). Counties and states: US Census Bureau cb_2023 5m (public domain).
Parks: NPS Land Resources Division boundary service (public domain). Numbers on screen come from data/*.py, never these shapes."""
import io, json, sys, zipfile
from pathlib import Path
import requests, shapefile, shapely
from pyproj import Transformer
from shapely.geometry import mapping, shape
from shapely.ops import unary_union
HERE = Path(__file__).parent; ROOT = HERE.parents[2]; G = ROOT / ".cache/geo"
CORE = {"043": "Brewster", "109": "Culberson", "229": "Hudspeth", "243": "Jeff Davis", "371": "Pecos", "377": "Presidio",
        "389": "Reeves", "443": "Terrell"}
EXTRA = {"141": "El Paso", "301": "Loving", "201": "Harris", "475": "Ward", "465": "Val Verde"}
CEN = "US Census Bureau (public domain)"
zf = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip"); st = "cb_2023_us_county_5m"
rd = shapefile.Reader(shp=io.BytesIO(zf.read(st + ".shp")), dbf=io.BytesIO(zf.read(st + ".dbf")), shx=io.BytesIO(zf.read(st + ".shx")))
cty, sc, tx = {}, [], []
for r in rd.iterShapeRecords():
    g = shapely.make_valid(shape(r.shape.__geo_interface__))
    if r.record["STATEFP"] == "48": cty[r.record["COUNTYFP"]] = g; tx.append(g)
    if r.record["STATEFP"] == "45": sc.append(g)
fwd = Transformer.from_crs(4326, 5070, always_xy=True); inv = Transformer.from_crs(5070, 4326, always_xy=True)
P = lambda g: shapely.transform(g, fwd.transform, interleaved=False)
I = lambda g: shapely.transform(g, inv.transform, interleaved=False)
def write(name, label, gs, credit, tol=0.002):
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit},
              "geometry": mapping(shapely.set_precision(shapely.make_valid(g.simplify(tol)), 1e-4))} for g in gs]
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:28s} {sum(P(g).area for g in gs)/2.589988e6:8,.0f} sq mi {(HERE/name).stat().st_size/1e3:6.0f} kB", flush=True)
C = {CORE[c]: cty[c] for c in CORE}; region = unary_union(list(C.values()))
write("region8.geojson", "Far West Texas", [region], CEN)
write("counties8.geojson", "Eight counties", list(C.values()), CEN, 0.003)
for n, g in list(C.items()) + [(EXTRA[c], cty[c]) for c in EXTRA]:
    write(f"county_{n.lower().replace(' ', '_')}.geojson", f"{n} County", [g], CEN)
write("texas.geojson", "Texas", [unary_union(tx)], CEN, 0.004)
SC = P(unary_union(sc)); R = P(region); a, b = R.centroid, SC.centroid  # South Carolina at its true size, moved over the region
write("sc_over.geojson", "South Carolina, same scale", [I(shapely.affinity.translate(SC, a.x - b.x, a.y - b.y))], CEN, 0.004)
# parks: NPS boundary service (Big Bend NP) - public domain
u = ("https://services1.arcgis.com/fBc8EJBxQRMcHlei/arcgis/rest/services/NPS_Land_Resources_Division_Boundary_and_Tract_Data_Service/"
     "FeatureServer/2/query")
for code, label in (("BIBE", "Big Bend National Park"), ("FODA", "Fort Davis National Historic Site")):
    try:
        r = requests.get(u, params={"where": f"UNIT_CODE='{code}'", "outFields": "UNIT_NAME", "f": "geojson"}, timeout=90,
                         headers={"User-Agent": "yt-pipeline map script"})
        gs = [shapely.make_valid(shape(f["geometry"])) for f in r.json()["features"]]
        write(f"park_{code.lower()}.geojson", label, [unary_union(gs)], "National Park Service (public domain)", 0.001)
    except Exception as e:
        print("park", code, "missed:", type(e).__name__, e)
