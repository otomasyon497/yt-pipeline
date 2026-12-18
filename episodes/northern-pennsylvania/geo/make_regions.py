"""Painted-map regions of northern-pennsylvania (venv python). Counties and states: US Census Bureau. Public land: USGS PAD-US 4.1
(Fee layer, federal + state + local managers). Flat land: USGS 3DEP slope (as data/measure_land.py), smoothed for drawing only.
The numbers on screen come from data/*.py, never from these simplified shapes."""
import io, json, sys, zipfile
from pathlib import Path
import numpy as np, shapefile, shapely
from pyproj import Transformer
from shapely.geometry import box, mapping, shape
from shapely.ops import unary_union
HERE = Path(__file__).parent; ROOT = HERE.parents[2]; G = ROOT / ".cache/geo"
sys.path.insert(0, str(ROOT / "pipeline")); import dem  # noqa: E402
CORE = {"023": "Cameron", "031": "Clarion", "033": "Clearfield", "035": "Clinton", "047": "Elk", "053": "Forest", "065": "Jefferson",
        "081": "Lycoming", "083": "McKean", "105": "Potter", "117": "Tioga", "123": "Warren"}
CEN, PAD = "US Census Bureau (public domain)", "USGS PAD-US 4.1"
zf = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip"); st = "cb_2023_us_county_5m"
rd = shapefile.Reader(shp=io.BytesIO(zf.read(st + ".shp")), dbf=io.BytesIO(zf.read(st + ".dbf")), shx=io.BytesIO(zf.read(st + ".shx")))
cty, md, pa = {}, [], []
for r in rd.iterShapeRecords():
    g = shapely.make_valid(shape(r.shape.__geo_interface__))
    if r.record["STATEFP"] == "42": cty[r.record["COUNTYFP"]] = g; pa.append(g)
    if r.record["STATEFP"] == "24": md.append(g)
fwd = Transformer.from_crs(4326, 5070, always_xy=True); inv = Transformer.from_crs(5070, 4326, always_xy=True)
P = lambda g: shapely.transform(g, fwd.transform, interleaved=False)
I = lambda g: shapely.transform(g, inv.transform, interleaved=False)
poly = lambda g: unary_union([p for p in shapely.get_parts(shapely.make_valid(g, method="structure", keep_collapsed=False)) if p.geom_type in ("Polygon", "MultiPolygon")])
def write(name, label, gs, credit, tol=0.002):
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit}, "geometry": mapping(shapely.set_precision(shapely.make_valid(g.simplify(tol)), 1e-4))} for g in gs]
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:28s} {sum(P(g).area for g in gs)/2.589988e6:8,.0f} sq mi {(HERE/name).stat().st_size/1e3:6.0f} kB", flush=True)
C = {CORE[c]: cty[c] for c in CORE}; region = unary_union(list(C.values()))
write("region12.geojson", "The Pennsylvania Wilds", [region], CEN)
write("counties12.geojson", "Twelve counties", list(C.values()), CEN, 0.003)
for n in ("Cameron", "Potter", "Forest", "Tioga", "Lycoming", "McKean", "Warren"):
    write(f"county_{n.lower()}.geojson", f"{n} County", [C[n]], CEN)
write("county_lancaster.geojson", "Lancaster County", [cty["071"]], CEN)
write("tioga_lycoming.geojson", "Tioga and Lycoming", [unary_union([C["Tioga"], C["Lycoming"]])], CEN)
MD = P(unary_union(md)); R = P(region); a, b = R.centroid, MD.centroid  # Maryland at its true size, moved over the region
write("md_over.geojson", "Maryland, same scale", [I(shapely.affinity.translate(MD, a.x - b.x, a.y - b.y))], CEN, 0.004)
# public land: PAD-US Fee, federal + state + local managers (as measured: 34.1 %)
fs = json.loads((G / "padus41_fee_pa_wilds.geojson").read_text(encoding="utf-8"))["features"]
def layer(test):
    return unary_union([poly(P(shapely.make_valid(shape(f["geometry"])))) for f in fs if f["geometry"] and test(f["properties"])])
for nm, lb, test in (("public", "Public land", lambda p: p.get("Mang_Type") in ("FED", "STAT", "LOC")),
                     ("statefor", "State forest", lambda p: p.get("Mang_Name") == "SDNR"),
                     ("anf", "Allegheny National Forest", lambda p: p.get("Mang_Name") == "USFS"),
                     ("gamelands", "State game lands", lambda p: p.get("Mang_Name") == "SFW")):
    u = layer(test).intersection(R); raw = u.area
    u = unary_union([q for q in shapely.get_parts(u.buffer(250).buffer(-500).buffer(250)) if q.area > 1.5e6]).simplify(250)
    print(f"{nm}: {100*raw/R.area:.1f} % measured on these shapes, {100*u.area/R.area:.1f} % as drawn")
    write(nm + ".geojson", lb, [I(u)], PAD, 0.0005)
# flat land: slope under 5 degrees, smoothed (measured 39.7 %)
w, s, e, n = region.bounds; res = 0.001; bb = (w - .01, s - .01, e + .01, n + .01)
el = dem.fetch(bb, res); sl = dem.slope_deg(el, bb, res)
flat = np.where(np.isfinite(sl), (sl < 5).astype(float), 0.0)
k = np.exp(-0.5 * (np.arange(-24, 25) / 9.0) ** 2); k /= k.sum()
for ax in (0, 1): flat = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), ax, flat)
lat = dem.pixel_lats(el, bb, res); lon = bb[0] + (np.arange(flat.shape[1]) + .5) * res
on = flat[::4, ::4] > 0.43; h = 4 * res; cells = []  # 0.43: the drawn share comes close to the measured one
for i, row in enumerate(on):
    d = np.diff(np.concatenate([[0], row.astype(int), [0]])); y = lat[i * 4]
    cells += [box(lon[0] + x0 * h - h / 2, y - h / 2 - 1e-5, lon[0] + x1 * h - h / 2, y + h / 2 + 1e-5) for x0, x1 in zip(np.where(d == 1)[0], np.where(d == -1)[0])]
fl = P(unary_union(cells)).buffer(500).buffer(-1000).buffer(500).intersection(R)
fl = poly(unary_union([q for q in shapely.get_parts(fl) if q.area > 4e6]))
print(f"flat as drawn {100*fl.area/R.area:.1f} % (measured 39.7)"); write("flat.geojson", "Gentle land (slope under 5 degrees)", [I(fl.simplify(300))], "USGS 3DEP", 0.0005)
