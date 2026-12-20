"""Painted-map regions of salton-sea (venv python -I). Lake: TIGERweb 2020 'Area Hydrography' (Census, public domain),
fallback Natural Earth 10m lakes. Shore places + valley cities: TIGERweb 2020 Census Designated Places / Incorporated
Places. Counties: US Census Bureau cb_2023 5m. Mexico border/states: Natural Earth (public domain).
Numbers on screen come from data/*.py, never these shapes."""
import io, json, zipfile
from pathlib import Path
import requests, shapefile, shapely
from pyproj import Transformer
from shapely.geometry import mapping, shape
from shapely.ops import unary_union
HERE = Path(__file__).parent; ROOT = HERE.parents[2]; G = ROOT / ".cache/geo"
UA = {"User-Agent": "yt-pipeline map script"}
CEN = "US Census Bureau (public domain)"
fwd = Transformer.from_crs(4326, 5070, always_xy=True)
P = lambda g: shapely.transform(g, fwd.transform, interleaved=False)


def write(name, label, gs, credit, tol=0.0008):
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit},
              "geometry": mapping(shapely.set_precision(shapely.make_valid(g.simplify(tol)), 1e-4))} for g in gs]
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:30s} {sum(P(g).area for g in gs)/2.589988e6:8,.1f} sq mi {(HERE/name).stat().st_size/1e3:6.0f} kB", flush=True)


tw = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/tigerWMS_Census2020/MapServer"
layers = {l["name"]: l["id"] for l in requests.get(tw, params={"f": "json"}, timeout=60, headers=UA).json()["layers"]}


def tiger(layer, where):
    r = requests.get(f"{tw}/{layers[layer]}/query", params={"where": where, "outFields": "NAME", "outSR": 4326,
                                                              "f": "geojson"}, timeout=120, headers=UA).json()
    return [shapely.make_valid(shape(f["geometry"])) for f in r.get("features", [])]


# the lake (TIGER area water, Imperial 025 + Riverside 065)
lake = []
for lname in [n for n in layers if "Hydrography" in n and "Area" in n]:
    lake = tiger(lname, "NAME='Salton Sea'")
    if lake: break
if lake:
    write("region.geojson", "Salton Sea", [unary_union(lake)], CEN + " TIGER 2020 area water", 0.0005)
else:
    ne = json.loads((G / "ne/ne_10m_lakes.geojson").read_text(encoding="utf-8"))
    g = [shape(f["geometry"]) for f in ne["features"] if (f["properties"].get("name") or "") == "Salton Sea"]
    write("region.geojson", "Salton Sea", [unary_union(g)], "Natural Earth (public domain)", 0.0005)

for name, layer in (("Salton City", "Census Designated Places"), ("Bombay Beach", "Census Designated Places"),
                    ("Desert Shores", "Census Designated Places"), ("Salton Sea Beach", "Census Designated Places"),
                    ("North Shore", "Census Designated Places"), ("Niland", "Census Designated Places"),
                    ("Indio", "Incorporated Places"), ("Coachella", "Incorporated Places"), ("Palm Springs", "Incorporated Places"),
                    ("El Centro", "Incorporated Places"), ("Brawley", "Incorporated Places"), ("Calexico", "Incorporated Places"),
                    ("Imperial", "Incorporated Places")):
    gs = tiger(layer, f"BASENAME='{name}' AND STATE='06'")
    if gs: write(f"place_{name.lower().replace(' ', '_')}.geojson", name, [unary_union(gs)], CEN, 0.0003)
    else: print("place", name, "not found")

zf = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip"); st = "cb_2023_us_county_5m"
rd = shapefile.Reader(shp=io.BytesIO(zf.read(st + ".shp")), dbf=io.BytesIO(zf.read(st + ".dbf")), shx=io.BytesIO(zf.read(st + ".shx")))
for r in rd.iterShapeRecords():
    f = r.record["STATEFP"] + r.record["COUNTYFP"]
    if f in ("06025", "06065"):
        write(f"county_{'imperial' if f == '06025' else 'riverside'}.geojson", r.record["NAME"] + " County",
              [shapely.make_valid(shape(r.shape.__geo_interface__))], CEN, 0.002)
