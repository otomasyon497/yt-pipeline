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


# ---------------------------------------------------------------- second part (2026-12-23): shapes that stand beside each other at the same scale
def _second():
    import json
    import math
    from pathlib import Path

    from pyproj import Geod
    from shapely.affinity import translate
    from shapely.geometry import box, mapping, shape
    from shapely.ops import unary_union

    here, g = Path(__file__).parent, Geod(ellps="WGS84")
    sqmi = lambda s: abs(g.geometry_area_perimeter(s)[0]) / 1609.344 ** 2
    load = lambda n: unary_union([shape(f["geometry"]).buffer(0) for f in json.loads((here / n).read_text(encoding="utf-8"))["features"]])

    def write(name, geom, label):
        (here / name).write_text(json.dumps({"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {"name": label}, "geometry": mapping(geom)}]}, separators=(",", ":")), encoding="utf-8")
        print(name, round(sqmi(geom), 1), "sq mi", [round(x, 3) for x in geom.bounds])

    # New York City's land beside the three townships, at the same scale (over them it was a mess of lines)
    reg, ny = load("region.geojson"), load("nyc_over.geojson")
    big = unary_union([p for p in ny.geoms if sqmi(p) > 0.6]).simplify(0.0012)
    write("nyc_side.geojson", translate(big, reg.bounds[2] + 0.16 - ny.bounds[0], (reg.bounds[1] + reg.bounds[3] - ny.bounds[1] - ny.bounds[3]) / 2), "New York City")

    # The airport of the 1964 plan: 50 square miles just west of Stafford (its exact outline is not known: a plain square), and beside
    # it Newark, LaGuardia and Kennedy put together (2,027 + 680 + 5,200 acres = 12.4 square miles)
    def square(lon, lat, area):
        a = math.sqrt(area) * 1609.344 / 2
        return box(g.fwd(lon, lat, 270, a)[0], g.fwd(lon, lat, 180, a)[1], g.fwd(lon, lat, 90, a)[0], g.fwd(lon, lat, 0, a)[1])

    write("airport_plan.geojson", square(-74.40, 39.72, 50), "Airport plan of 1964")
    write("airports3.geojson", square(-74.05, 39.655, (2027 + 680 + 5200) / 640), "Newark, LaGuardia and Kennedy")


if __name__ == "__main__":
    _second()
