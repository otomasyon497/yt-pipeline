"""More shapes for New Jersey's pictures (venv python): a ring around the dark hole, and New York City laid over the three townships at the same scale."""
import json, math
from pathlib import Path
import shapely
from shapely.affinity import affine_transform
from shapely.geometry import mapping, shape
HERE = Path(__file__).parent
rd = lambda n: shapely.make_valid(shapely.union_all([shape(f["geometry"]) for f in json.loads((HERE / f"{n}.geojson").read_text(encoding="utf-8"))["features"]]))
def wr(name, g, credit):
    q = shapely.set_precision(g, 1e-4)
    (HERE / f"{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"credit": credit}, "geometry": mapping(q)}]}), encoding="utf-8")
    print(name, [round(v, 3) for v in q.bounds])
# a ring on the ground: 27 km from its middle in every direction
LON, LAT, R = -74.53, 39.79, 0.243
wr("hole_ring", shapely.Polygon([(LON + R / math.cos(math.radians(LAT)) * math.cos(t), LAT + R * math.sin(t)) for t in (2 * math.pi * k / 120 for k in range(120))]), "Ink & Orbit")
# New York City moved over the townships: degrees of longitude are wider in the south, so its width is corrected; its size stays true
city, reg = rd("nyc_land"), rd("region")
cx, cy = city.centroid.x, city.centroid.y; tx, ty = reg.centroid.x, reg.centroid.y
k = math.cos(math.radians(cy)) / math.cos(math.radians(ty))
wr("nyc_over", affine_transform(city, [k, 0, 0, 1, tx - k * cx, ty - cy]), "US Census Bureau (public domain)")
km = lambda g: g.area * 111.32 ** 2 * math.cos(math.radians(g.centroid.y))
over = rd("nyc_over"); print("city km2", round(km(city)), "moved", round(km(over)), "region", round(km(reg)))
