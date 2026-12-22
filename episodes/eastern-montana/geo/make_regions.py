"""Painted-map regions of eastern-montana (venv python). Counties and reservations: US Census Bureau.
The numbers on screen come from research.md (Census, NASS), never from these simplified shapes."""
import io, json, sys, zipfile
from pathlib import Path
import shapefile, shapely
from pyproj import Transformer
from shapely.geometry import mapping, shape
from shapely.ops import unary_union
HERE = Path(__file__).parent; ROOT = HERE.parents[2]; G = ROOT / ".cache/geo"
CEN = "US Census Bureau (public domain)"
REGION = ("Big Horn,Carter,Custer,Daniels,Dawson,Fallon,Garfield,McCone,Phillips,Powder River,Prairie,Richland,Roosevelt,Rosebud,Sheridan,Treasure,"
          "Valley,Wibaux").split(",")
UP = ["Big Horn", "Custer", "Richland", "Rosebud"]           # more people in 2025 than in 1930 (research.md M12)
THREE = ["Big Horn", "Roosevelt", "Rosebud"]                 # the three counties with the reservations
NEW = json.loads((HERE / "created_1913_1920.json").read_text(encoding="utf-8")) if (HERE / "created_1913_1920.json").exists() else []


def layer(stem):
    zf = zipfile.ZipFile(G / f"{stem}.zip")
    return shapefile.Reader(shp=io.BytesIO(zf.read(stem + ".shp")), dbf=io.BytesIO(zf.read(stem + ".dbf")), shx=io.BytesIO(zf.read(stem + ".shx")), encoding="utf-8")


fwd, inv = Transformer.from_crs(4326, 5070, always_xy=True), Transformer.from_crs(5070, 4326, always_xy=True)
P = lambda g: shapely.transform(g, fwd.transform, interleaved=False)
I = lambda g: shapely.transform(g, inv.transform, interleaved=False)


def write(name, label, gs, credit=CEN, tol=0.002, areas=()):
    """areas: the name of each shape, for a living map (schema.Living.key = "area")."""
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit, **({"area": areas[k]} if areas else {})},
              "geometry": mapping(shapely.set_precision(shapely.make_valid(g.simplify(tol)), 1e-4))} for k, g in enumerate(gs)]
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:28s} {sum(P(g).area for g in gs) / 2.589988e6:9,.0f} sq mi {(HERE / name).stat().st_size / 1e3:6.0f} kB", flush=True)


mt, de_ri = {}, {}
for r in layer("cb_2023_us_county_5m").iterShapeRecords():
    g = shapely.make_valid(shape(r.shape.__geo_interface__))
    if r.record["STATEFP"] == "30":
        mt[r.record["NAME"]] = g
    if r.record["STATEFP"] in ("10", "44"):
        de_ri.setdefault(r.record["STATEFP"], []).append(g)
missing = [n for n in REGION if n not in mt]
assert not missing, missing
C = {n: mt[n] for n in REGION}
write("region.geojson", "Eastern Montana", [unary_union(list(C.values()))])
write("montana.geojson", "Montana", [unary_union(list(mt.values()))])
write("counties18.geojson", "Eighteen counties", list(C.values()), tol=0.003, areas=REGION)
write("up4.geojson", "More people than in 1930", [C[n] for n in UP])
write("down14.geojson", "Fewer people than in 1930", [C[n] for n in REGION if n not in UP])
write("three.geojson", "The counties with the reservations", [C[n] for n in THREE])
for n in ("Garfield", "Valley", "Prairie", "Rosebud", "Big Horn", "Roosevelt", "Custer", "Richland"):
    write(f"county_{n.lower().replace(' ', '_')}.geojson", f"{n} County", [C[n]])
if NEW:
    write("new14.geojson", "Counties created 1913-1920", [C[n] for n in NEW])
# reservations: Census TIGERweb, layer "Federal American Indian Reservations" (the main bodies, without scattered trust land)
import urllib.parse, urllib.request  # noqa: E401,E402
TW = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/AIANNHA/MapServer/2/query?"
for full, out in (("Crow Reservation", "res_crow"), ("Northern Cheyenne Indian Reservation", "res_northern_cheyenne"), ("Fort Peck Indian Reservation", "res_fort_peck")):
    u = TW + urllib.parse.urlencode({"where": f"NAME = '{full}'", "outFields": "NAME", "f": "geojson", "outSR": 4326, "geometryPrecision": 5})
    fs = json.loads(urllib.request.urlopen(u, timeout=60).read())["features"]
    write(f"{out}.geojson", full, [unary_union([shapely.make_valid(shape(f["geometry"])) for f in fs])])
# Delaware and Rhode Island at their true size, laid inside Garfield County (land and water as drawn on the Census map)
ga = P(C["Garfield"])
for code, name, dx in (("10", "Delaware", -0.20), ("44", "Rhode Island", 0.26)):
    s = P(unary_union(de_ri[code]))
    a, b = ga.centroid, s.centroid
    w = ga.bounds[2] - ga.bounds[0]
    write(f"{name.lower().replace(' ', '_')}_over.geojson", f"{name}, same scale", [I(shapely.affinity.translate(s, a.x - b.x + dx * w, a.y - b.y))])
