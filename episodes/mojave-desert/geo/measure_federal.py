"""Federal share of the Mojave region (EPA L3 14, geo/mojave.geojson), from the USGS small-scale Federal Lands layer
(fedlanp010g, National Atlas / The National Map, public domain, 2014 edition). Used instead of the BLM SMA service,
whose BLM and state layers failed on the server on 2026-12-19 (twice).

Areas in Albers equal area (EPSG:5070). All federal polygons are unioned first, so overlaps (a wilderness inside BLM
land, say) are counted once. Writes nothing; prints the shares for research.md.
    venv python -I episodes/mojave-desert/geo/measure_federal.py
"""
import collections
import json
from pathlib import Path

import shapefile
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform, unary_union

ROOT = Path(__file__).resolve().parents[3]
SHP = ROOT / ".cache/geo/usgs_fedlands/fedlanp010g.shp"
HERE = Path(__file__).resolve().parent

region = unary_union([shape(f["geometry"]) for f in json.loads((HERE / "mojave.geojson").read_text())["features"]])
to_m = Transformer.from_crs(4326, 5070, always_xy=True).transform
region_m = transform(to_m, region)
SQMI = 2_589_988.11
print(f"region: {region_m.area / SQMI:,.0f} sq mi")

x0, y0, x1, y1 = region.bounds
by_admin = collections.defaultdict(list)
r = shapefile.Reader(str(SHP), encoding="latin-1")
for sr in r.iterShapeRecords():
    bx0, by0, bx1, by1 = sr.shape.bbox
    if bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1:
        continue
    g = shape(sr.shape.__geo_interface__).buffer(0)
    if not g.intersects(region):
        continue
    rec = sr.record.as_dict()
    by_admin[rec["ADMIN1"]].append(g.intersection(region))

parts = {}
for admin, geoms in by_admin.items():
    u = unary_union([g for g in geoms if g.geom_type in ("Polygon", "MultiPolygon")])
    parts[admin] = u
    print(f"  {admin:6s} {transform(to_m, u).area / SQMI:9,.0f} sq mi ({len(geoms)} polygons)")
fed = unary_union(list(parts.values()))
fed_m = transform(to_m, fed)
print(f"federal, all agencies (overlaps once): {fed_m.area / SQMI:,.0f} sq mi = {100 * fed_m.area / region_m.area:.1f} %")
for a in ("BLM", "DOD", "NPS"):
    if a in parts:
        print(f"  {a}: {100 * transform(to_m, parts[a]).area / region_m.area:.1f} % of the region")
