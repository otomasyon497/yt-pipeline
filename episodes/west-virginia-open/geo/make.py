"""West Virginia's 55 counties, Wyoming County and the other 47 contiguous states, from the Census boundary file (venv python -I)."""
import io, json, zipfile
from pathlib import Path
import shapefile, shapely
from shapely.geometry import mapping, shape
from shapely.ops import unary_union
HERE = Path(__file__).parent; Z = zipfile.ZipFile(HERE.parents[2] / ".cache/geo/cb_2023_us_county_5m.zip")
n = [x for x in Z.namelist() if x.endswith(".shp")][0][:-4]
R = shapefile.Reader(shp=io.BytesIO(Z.read(n + ".shp")), dbf=io.BytesIO(Z.read(n + ".dbf")), shx=io.BytesIO(Z.read(n + ".shx")))
C = "US Census Bureau (public domain)"
def write(name, items):
    f = [{"type": "Feature", "properties": {"name": k, "credit": C}, "geometry": mapping(shapely.make_valid(g))} for k, g in items]
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": f}), encoding="utf-8"); print(name, len(f))
def whole(g):
    """The state without the hair-thin holes between its counties."""
    g = g.buffer(0.02).buffer(-0.02)
    parts = getattr(g, "geoms", [g])
    return shapely.make_valid(unary_union([shapely.Polygon(p.exterior) for p in parts if p.area > 0.01]).simplify(0.01))
wv, states = [], {}
for r in R.iterShapeRecords():
    d, g = r.record.as_dict(), shapely.make_valid(shape(r.shape.__geo_interface__))
    if d["STATEFP"] == "54": wv.append((d["NAME"], g))
    elif d["STATEFP"] not in ("02", "15", "60", "66", "69", "72", "78"): states.setdefault(d["STUSPS"], []).append(g)
write("wv.geojson", wv); write("wyoming_county.geojson", [x for x in wv if x[0] == "Wyoming"])
write("others.geojson", [(k, whole(unary_union(v))) for k, v in states.items()])
