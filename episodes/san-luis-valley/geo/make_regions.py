"""Painted-map regions of san-luis-valley (venv python). Counties: US Census Bureau.
The numbers on screen come from research.md (Census), never from these simplified shapes."""
import io, json, zipfile
from pathlib import Path
import shapefile, shapely
from pyproj import Transformer
from shapely.geometry import mapping, shape
from shapely.ops import unary_union
HERE = Path(__file__).parent; ROOT = HERE.parents[2]; G = ROOT / ".cache/geo"
CEN = "US Census Bureau (public domain)"
REGION = ["Alamosa", "Conejos", "Costilla", "Mineral", "Rio Grande", "Saguache"]


def layer(stem):
    zf = zipfile.ZipFile(G / f"{stem}.zip")
    return shapefile.Reader(shp=io.BytesIO(zf.read(stem + ".shp")), dbf=io.BytesIO(zf.read(stem + ".dbf")), shx=io.BytesIO(zf.read(stem + ".shx")), encoding="utf-8")


fwd = Transformer.from_crs(4326, 5070, always_xy=True)
P = lambda g: shapely.transform(g, fwd.transform, interleaved=False)


def write(name, label, gs, credit=CEN, tol=0.002, areas=()):
    """areas: the name of each shape, for a living map (schema.Living.key = "area")."""
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit, **({"area": areas[k]} if areas else {})},
              "geometry": mapping(shapely.set_precision(shapely.make_valid(g.simplify(tol)), 1e-4))} for k, g in enumerate(gs)]
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:28s} {sum(P(g).area for g in gs) / 2.589988e6:9,.0f} sq mi {(HERE / name).stat().st_size / 1e3:6.0f} kB", flush=True)


co, nj = {}, []
for r in layer("cb_2023_us_county_5m").iterShapeRecords():
    g = shapely.make_valid(shape(r.shape.__geo_interface__))
    if r.record["STATEFP"] == "08":
        co[r.record["NAME"]] = g
    if r.record["STATEFP"] == "34":
        nj.append(g)
missing = [n for n in REGION if n not in co]
assert not missing, missing
C = {n: co[n] for n in REGION}
write("region.geojson", "San Luis Valley", [unary_union(list(C.values()))])
write("colorado.geojson", "Colorado", [unary_union(list(co.values()))])
write("counties6.geojson", "Six counties", list(C.values()), tol=0.002, areas=REGION)
write("new_jersey.geojson", "New Jersey", [unary_union(nj)])
for n in REGION:
    write(f"county_{n.lower().replace(' ', '_')}.geojson", f"{n} County", [C[n]])
