"""ozark_region.geojson: the outline of the 62 Ozark counties as one shape (for the opening, and for West Virginia's last map).

    python episodes/ozarks/geo/make_region.py   (venv python: shapely)
"""
import json
from pathlib import Path

from shapely.geometry import mapping, shape
from shapely.ops import unary_union

HERE = Path(__file__).parent
d = json.loads((HERE / "ozark_counties.geojson").read_text(encoding="utf-8"))
u = unary_union([shape(f["geometry"]).buffer(0.004) for f in d["features"]]).buffer(-0.004).simplify(0.004)
if u.geom_type == "MultiPolygon":
    u = max(u.geoms, key=lambda g: g.area)
u = type(u)(u.exterior)  # no holes: the slivers between county lines
out = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": "The Ozarks"}, "geometry": mapping(u)}]}
(HERE / "ozark_region.geojson").write_text(json.dumps(out), encoding="utf-8", newline="\n")
print(len(d["features"]), "counties ->", u.geom_type, len(u.exterior.coords), "points, bounds", [round(x, 2) for x in u.bounds])
