"""The national forest cut to one county and to the block around the Current River (a close map must not list an outline that is far bigger than its view).
Run after make_places.py and make_counties.py:  python episodes/ozarks/geo/make_clips.py"""
import json
from pathlib import Path

from shapely.geometry import mapping, shape
from shapely.ops import unary_union

G = Path(__file__).parent
load = lambda n: unary_union([shape(f["geometry"]).buffer(0) for f in json.loads((G / f"{n}.geojson").read_text(encoding="utf-8"))["features"]])
forest = load("forest_mo")
for name, area in (("forest_carter", load("county_carter")), ("forest_river", load("core_river"))):
    g = forest.intersection(area)
    parts = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-4]
    g = unary_union(parts).simplify(0.002)
    (G / f"{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": name, "source": "USGS PAD-US 4.1 and Census county outlines (public domain)"},
                                                                                           "geometry": mapping(g)}]}), encoding="utf-8", newline="\n")
    print(name, f"{len(parts)} parts, {100 * g.area / area.area:.0f} % of the area", [round(x, 2) for x in g.bounds])
