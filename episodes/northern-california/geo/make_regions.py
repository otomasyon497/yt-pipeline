"""Painted-map regions of northern-california (venv python). Counties: US Census Bureau. Fires: CAL FIRE / FRAP perimeters. Federal
land: BLM Surface Management Agency. Flat land: USGS 3DEP slope (as data/measure_land.py), smoothed for drawing only.
The numbers on screen come from data/*.py, never from these simplified shapes."""
import io, json, sys, zipfile
from pathlib import Path
import numpy as np, shapefile, shapely
from pyproj import Transformer
from shapely.geometry import box, mapping, shape
from shapely.ops import unary_union
HERE = Path(__file__).parent; ROOT = HERE.parents[2]; G = ROOT / ".cache/geo"
sys.path.insert(0, str(ROOT / "pipeline")); import dem  # noqa: E402
CORE = {"015": "Del Norte", "093": "Siskiyou", "049": "Modoc", "023": "Humboldt", "105": "Trinity", "089": "Shasta", "035": "Lassen"}
CEN, FR = "US Census Bureau (public domain)", "CAL FIRE / FRAP fire perimeters"
zf = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip"); st = "cb_2023_us_county_5m"
rd = shapefile.Reader(shp=io.BytesIO(zf.read(st + ".shp")), dbf=io.BytesIO(zf.read(st + ".dbf")), shx=io.BytesIO(zf.read(st + ".shx")))
cty, wv = {}, []
for r in rd.iterShapeRecords():
    if r.record["STATEFP"] == "06": cty[r.record["NAME"]] = shapely.make_valid(shape(r.shape.__geo_interface__))
    if r.record["STATEFP"] == "54": wv.append(shapely.make_valid(shape(r.shape.__geo_interface__)))
fwd = Transformer.from_crs(4326, 5070, always_xy=True); inv = Transformer.from_crs(5070, 4326, always_xy=True)
P = lambda g: shapely.transform(g, fwd.transform, interleaved=False)
I = lambda g: shapely.transform(g, inv.transform, interleaved=False)
poly = lambda g: unary_union([p for p in shapely.get_parts(shapely.make_valid(g, method="structure", keep_collapsed=False)) if p.geom_type in ("Polygon", "MultiPolygon")])
def write(name, label, gs, credit, tol=0.002, dens=None):
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit}, "geometry": mapping(shapely.set_precision(shapely.make_valid(g.simplify(tol)), 1e-4))} for g in gs]
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:28s} {sum(P(g).area for g in gs)/2.589988e6:8,.0f} sq mi {(HERE/name).stat().st_size/1e3:6.0f} kB", flush=True)
C = {n: cty[n] for n in CORE.values()}; region = unary_union(list(C.values()))
write("region7.geojson", "The far north", [region], CEN)
write("counties7.geojson", "Seven counties", list(C.values()), CEN, 0.003)
for n in C: write(f"county_{n.lower().replace(' ', '')}.geojson", f"{n} County", [C[n]], CEN)
write("six.geojson", "Six of the seven counties", [unary_union([C[n] for n in C if n != "Lassen"])], CEN)
write("county_marin.geojson", "Marin County", [cty["Marin"]], CEN)
WV = P(unary_union(wv)); R = P(region); a, b = R.centroid, WV.centroid  # West Virginia at its true size, moved over the region
write("wv_over.geojson", "West Virginia, same scale", [I(shapely.affinity.translate(WV, a.x - b.x, a.y - b.y))], CEN, 0.006)
fs = [(f["properties"], poly(P(shape(f["geometry"])))) for f in json.loads((G / "frap_nca_0.geojson").read_text(encoding="utf-8"))["features"] if f["geometry"]]
yr = lambda p: int(p["YEAR_"] or 0)
for nm, lb, a0, a1 in (("burn_1950_1999", "Burned 1950-1999", 1950, 1999), ("burn_2000_2025", "Burned since 2000", 2000, 2025), ("burn_2020_2021", "Burned in 2020 and 2021", 2020, 2021)):
    u = unary_union([g for p, g in fs if a0 <= yr(p) <= a1]).intersection(R)
    u = unary_union([q for q in shapely.get_parts(u.buffer(250).buffer(-250)) if q.area > 1.5e6]).simplify(350)
    write(nm + ".geojson", lb, [I(u)], FR, 0.0005)
for key, y in (("CARR", 2018), ("AUGUST COMPLEX", 2020)):
    u = unary_union([g for p, g in fs if yr(p) == y and key in (p["FIRE_NAME"] or "").upper()])
    write(key.split()[0].lower() + "_fire.geojson", key.title() + (" Fire" if key == "CARR" else ""), [I(poly(u).simplify(120))], FR, 0.0005)
FED = {"BLM", "USFS", "NPS", "FWS", "DOD", "USBR", "BOR", "OTHFE", "USACE", "ARS"}
fed = unary_union([poly(P(shape(f["geometry"]))) for f in json.loads((G / "blm_sma_nca.geojson").read_text(encoding="utf-8"))["features"] if f["geometry"] and f["properties"].get("ADMIN_AGENCY_CODE") in FED]).intersection(R)
print(f"federal before simplifying {100*fed.area/R.area:.1f} %")
fed = unary_union([q for q in shapely.get_parts(fed.buffer(300).buffer(-600).buffer(300)) if q.area > 4e6]).simplify(350)
print(f"federal as drawn {100*fed.area/R.area:.1f} %"); write("federal.geojson", "Federal land", [I(fed)], "BLM Surface Management Agency", 0.0005)
w, s, e, n = region.bounds; res = 0.001; bb = (w - .01, s - .01, e + .01, n + .01)
el = dem.fetch(bb, res); sl = dem.slope_deg(el, bb, res)
flat = np.where(np.isfinite(sl), (sl < 5).astype(float), 0.0)
k = np.exp(-0.5 * (np.arange(-24, 25) / 9.0) ** 2); k /= k.sum()
for ax in (0, 1): flat = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), ax, flat)
lat = dem.pixel_lats(el, bb, res); lon = bb[0] + (np.arange(flat.shape[1]) + .5) * res
on = flat[::4, ::4] > 0.5; h = 4 * res; cells = []
for i, row in enumerate(on):  # one box per run of gentle cells, joined and rounded below
    d = np.diff(np.concatenate([[0], row.astype(int), [0]])); y = lat[i * 4]
    cells += [box(lon[0] + x0 * h - h / 2, y - h / 2 - 1e-5, lon[0] + x1 * h - h / 2, y + h / 2 + 1e-5) for x0, x1 in zip(np.where(d == 1)[0], np.where(d == -1)[0])]
fl = P(unary_union(cells)).buffer(500).buffer(-1000).buffer(500).intersection(R)
fl = poly(unary_union([q for q in shapely.get_parts(fl) if q.area > 4e6]))
print(f"flat as drawn {100*fl.area/R.area:.1f} % (measured 35.5)"); write("flat.geojson", "Gentle land (slope under 5 degrees)", [I(fl.simplify(300))], "USGS 3DEP", 0.0005)

# Layers cut to one county (flat_modoc, federal_trinity, burn00_trinity, burn21_trinity), so a county view stays on its county.
from shapely.geometry import mapping as _mapping, shape as _shape  # noqa: E402
from shapely.ops import unary_union as _union  # noqa: E402
_g = lambda n: _union([_shape(f["geometry"]) for f in json.loads((HERE / f"{n}.geojson").read_text(encoding="utf-8"))["features"]]).buffer(0)  # noqa: E731
for _out, _lay, _cty, _name in (("flat_modoc", "flat", "modoc", "Gentle land"), ("federal_trinity", "federal", "trinity", "Federal land"),
                                ("burn00_trinity", "burn_2000_2025", "trinity", "Burned since 2000"),
                                ("burn21_trinity", "burn_2020_2021", "trinity", "Burned in 2020 and 2021")):
    (HERE / f"{_out}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": _name},
        "geometry": _mapping(_g(_lay).intersection(_g(f"county_{_cty}")))}]}), encoding="utf-8")
