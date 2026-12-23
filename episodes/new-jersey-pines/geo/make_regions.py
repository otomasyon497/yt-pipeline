"""Painted-map shapes of new-jersey-pines (venv python). The numbers on screen come from research.md, never from these simplified shapes.

Townships, counties, states, cities, bases: US Census Bureau (public domain). State forest: USGS PAD-US 4.1 (public domain).
Outer and inner line of the Pinelands: our own simplified drawing (tolerance about 400 m, holes closed) after the New Jersey Pinelands
Commission's open layers "Pinelands Area" and "Pinelands Management Areas" (terms read 2026-12-23: acknowledgement asked for maps and
products derived from them). The Commission's own files stay in the git-ignored cache and are never published here.
"""
import io, json, zipfile
from pathlib import Path
import shapefile, shapely
from pyproj import Transformer
from shapely.geometry import MultiPolygon, Polygon, mapping, shape
from shapely.ops import unary_union
HERE = Path(__file__).parent; ROOT = HERE.parents[2]; G = ROOT / ".cache/geo"; N = G / "njp"
CEN = "US Census Bureau (public domain)"
fwd = Transformer.from_crs(4326, 5070, always_xy=True); back = Transformer.from_crs(5070, 4326, always_xy=True)
P = lambda g: shapely.transform(g, fwd.transform, interleaved=False)
B = lambda g: shapely.transform(g, back.transform, interleaved=False)


def layer(stem):
    zf = zipfile.ZipFile(G / f"{stem}.zip")
    return shapefile.Reader(shp=io.BytesIO(zf.read(stem + ".shp")), dbf=io.BytesIO(zf.read(stem + ".dbf")), shx=io.BytesIO(zf.read(stem + ".shx")), encoding="utf-8")


def feats(name):
    return json.loads((N / f"{name}.geojson").read_text(encoding="utf-8"))["features"]


def write(name, label, gs, credit=CEN, tol=0.0008, areas=()):
    """areas: the name of each shape, for a living map (schema.Living.key = "area")."""
    fs = [{"type": "Feature", "properties": {"name": label, "credit": credit, **({"area": areas[k]} if areas else {})},
           "geometry": mapping(shapely.set_precision(shapely.make_valid(g.simplify(tol)), 1e-4))} for k, g in enumerate(gs)]
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": fs}), encoding="utf-8")
    c = unary_union(gs).representative_point()
    print(f"{name:28s} {sum(P(g).area for g in gs) / 2.589988e6:9,.1f} sq mi {(HERE / name).stat().st_size / 1e3:6.0f} kB  {c.x:.3f},{c.y:.3f}  {[round(b, 3) for b in unary_union(gs).bounds]}", flush=True)


def solid(g, close=0, least=0):
    """The shape without its holes; close (m) bridges narrow gaps; parts smaller than least (sq km) are left out."""
    q = P(g).buffer(close).buffer(-close) if close else P(g)
    parts = [Polygon(p.exterior) for p in (q.geoms if q.geom_type == "MultiPolygon" else [q]) if p.area >= least * 1e6]
    return B(unary_union(parts))


towns = {r.record["NAMELSAD"] + "|" + r.record["NAMELSADCO"]: shapely.make_valid(shape(r.shape.__geo_interface__))
         for r in shapefile.Reader(str(N / "cb_2024_34_cousub_500k.shp"), encoding="utf-8").iterShapeRecords()}
three = {n: towns[f"{n} township|Burlington County"] for n in ("Washington", "Woodland", "Bass River")}
write("region.geojson", "Three townships", [unary_union(list(three.values()))])
write("towns3.geojson", "Three townships", list(three.values()), areas=[f"{n} Township" for n in three])
for n, g in three.items():
    write(f"town_{n.lower().replace(' ', '_')}.geojson", f"{n} Township", [g])
write("jackson.geojson", "Jackson Township", [towns["Jackson township|Ocean County"]])
nj, nyc, phl, fl, oc = [], [], [], [], []
for r in layer("cb_2023_us_county_5m").iterShapeRecords():
    c, s = r.record["COUNTYFP"], r.record["STATEFP"]
    g = shapely.make_valid(shape(r.shape.__geo_interface__)) if s in ("34", "36", "42", "12") else None
    if s == "34": nj.append(g)
    if s == "12": fl.append(g)
    if s == "36" and c in ("005", "047", "061", "081", "085"): nyc.append(g)
    if s == "42" and c == "101": phl.append(g)
    if s == "34" and c == "029": oc.append(g)
write("new_jersey.geojson", "New Jersey", [unary_union(nj)], tol=0.002)
write("florida.geojson", "Florida", [unary_union(fl)], tol=0.004)
write("new_york_city.geojson", "New York City", [unary_union(nyc)], tol=0.001)
write("philadelphia.geojson", "Philadelphia", [unary_union(phl)], tol=0.001)
write("ocean_county.geojson", "Ocean County", [unary_union(oc)], tol=0.001)
OWN = "own simplified drawing after the New Jersey Pinelands Commission's Pinelands Area and Pinelands Management Areas"
pma = {}
for f in feats("pma"):
    pma.setdefault(f["properties"]["MGT_NAME"], []).append(shapely.make_valid(shape(f["geometry"])))
outer = solid(unary_union([shapely.make_valid(shape(f["geometry"])) for f in feats("area")]), close=300, least=20)
inner = solid(unary_union(pma["Preservation Area District"] + pma["Special AG Production Area"]), close=500, least=20)
write("pines_outer.geojson", "Pinelands", [outer], OWN, tol=0.004)
write("pines_inner.geojson", "Inner area", [inner], OWN, tol=0.004)
wh = unary_union([shapely.make_valid(shape(f["geometry"])) for f in feats("pad_fee") if (f["properties"]["Unit_Nm"] or "").startswith("Wharton State Forest")])
write("wharton.geojson", "Wharton State Forest", [solid(wh, close=250, least=2)], "USGS PAD-US 4.1 (public domain)", tol=0.0015)
for f in feats("mil"):
    nm = f["properties"].get("NAME") or ""
    key = "jb_mdl" if "Dix" in nm or "Lakehurst" in nm else "warren_grove_range" if "Warren" in nm else None
    if key: write(f"{key}.geojson", nm, [shapely.make_valid(shape(f["geometry"]))], tol=0.0008)
a, b = P(three["Washington"]), P(three["Woodland"]); c = P(three["Bass River"])
print("touching:", a.distance(b), a.distance(c), b.distance(c), "| centre three", B(unary_union([a, b, c]).centroid))
