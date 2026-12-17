"""How much of the seven northernmost counties of California has burned: our own measurement.
Perimeters: CAL FIRE / FRAP "California Historic Fire Perimeters" (public ArcGIS layer). Overlaps counted once."""
import json, sys, time, zipfile, datetime
from pathlib import Path
import requests, shapely, shapefile
from shapely.geometry import shape
from shapely.ops import unary_union
from pyproj import Transformer
ROOT = Path(__file__).resolve().parents[3]; G = ROOT / ".cache/geo"
BASE = "https://services1.arcgis.com/jUJYIo9tSA7EHvfZ/arcgis/rest/services/California_Historic_Fire_Perimeters/FeatureServer"
CORE = {"015": "Del Norte", "093": "Siskiyou", "049": "Modoc", "023": "Humboldt", "105": "Trinity", "089": "Shasta", "035": "Lassen"}
z = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip"); n = [x for x in z.namelist() if x.endswith(".shp")][0][:-4]
rd = shapefile.Reader(shp=z.open(n + ".shp"), dbf=z.open(n + ".dbf"), shx=z.open(n + ".shx"))
cty = {r.record["COUNTYFP"]: shapely.make_valid(shape(r.shape.__geo_interface__)) for r in rd.iterShapeRecords() if r.record["STATEFP"] == "06"}
alb = Transformer.from_crs(4326, 5070, always_xy=True).transform
def proj(g):  # polygons only: some state perimeters carry stray lines
    g = shapely.make_valid(shapely.transform(g, lambda a, b: alb(a, b), interleaved=False), method="structure", keep_collapsed=False)
    return unary_union([p for p in shapely.get_parts(g) if p.geom_type in ("Polygon", "MultiPolygon")])
C = {CORE[c]: proj(cty[c]) for c in CORE}; region = unary_union(list(C.values()))
w, s, e, nn = unary_union([cty[c] for c in CORE]).bounds
layers = requests.get(BASE, params={"f": "json"}, timeout=60).json()["layers"]
print([(l["id"], l["name"]) for l in layers], flush=True)
lay = int(sys.argv[1]) if len(sys.argv) > 1 else 0
out = G / f"frap_nca_{lay}.geojson"
if not out.exists():
    feats, off = [], 0
    while True:
        q = dict(where="YEAR_>=1950", geometry=f"{w},{s},{e},{nn}", geometryType="esriGeometryEnvelope", inSR=4326, outSR=4326,
                 spatialRel="esriSpatialRelIntersects", outFields="YEAR_,FIRE_NAME,GIS_ACRES,ALARM_DATE", maxAllowableOffset=0.0005,
                 geometryPrecision=5, resultOffset=off, resultRecordCount=300, orderByFields="OBJECTID", f="geojson")
        for k in range(5):
            try: j = requests.get(f"{BASE}/{lay}/query", params=q, timeout=180).json(); j["features"]; break
            except Exception as x: print("retry", type(x).__name__, str(j)[:200] if "j" in dir() else "", flush=True); time.sleep(8 * (k + 1))
        else: sys.exit("server failed")
        feats += j["features"]
        if len(j["features"]) < 300: break
        off += 300
    out.write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
fs = [(f["properties"], proj(shape(f["geometry"])).intersection(region)) for f in json.loads(out.read_text(encoding="utf-8"))["features"] if f["geometry"]]
fs = [(p, g) for p, g in fs if not g.is_empty]
yr = lambda p: int(p["YEAR_"] or 0)
print(len(fs), "fires;", "latest year", max(yr(p) for p, _ in fs))
A = region.area
for a, b in ((1950, 1999), (2000, 2025), (2012, 2025), (2018, 2021), (2020, 2021)):
    u = unary_union([g for p, g in fs if a <= yr(p) <= b])
    print(f"{a}-{b}: {100*u.area/A:.1f} % of the region ({u.area/2.589988e6:,.0f} sq mi)", {k: round(100*u.intersection(c).area/c.area, 1) for k, c in C.items()})
print("largest inside the region:")
for p, g in sorted(fs, key=lambda t: -t[1].area)[:12]: print(yr(p), p["FIRE_NAME"], f"{g.area/4046.86:,.0f} acres inside; whole fire {p['GIS_ACRES'] or 0:,.0f}")
