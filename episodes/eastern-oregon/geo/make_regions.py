"""Writes the painted-map regions of eastern-oregon and prints their areas (venv python -I).

Inputs:
  .cache/geo/cb_2023_us_county_5m.zip          US Census county boundaries (public domain)
  .cache/geo/ne/ne_10m_admin_1_states_provinces.geojson   Natural Earth states (public domain)
Writes (geo/<name>.geojson):
  oregon, east (18 counties east of the Cascade crest), west, willamette (10 counties: Portland + Willamette Valley),
  southeast (Harney + Lake + Malheur), harney, lake, wasco, deschutes, morrow_umatilla (Lower Umatilla Basin counties),
  gi13 (the 13 counties that passed Greater Idaho measures 2020-2024), idaho, washington, california, nevada,
  new_jersey (moved onto Harney County for scale)
"""
import io, json, zipfile
from pathlib import Path
import shapefile
from shapely.geometry import shape, mapping
from shapely.ops import unary_union, transform
from shapely import affinity
from pyproj import Transformer

HERE = Path(__file__).parent
G = HERE.parents[2] / ".cache/geo"
alb = Transformer.from_crs(4326, 5070, always_xy=True).transform
to_ll = Transformer.from_crs(5070, 4326, always_xy=True).transform
CEN, NE = "US Census Bureau (public domain)", "Natural Earth (public domain)"
EAST = ["001", "013", "017", "021", "023", "025", "027", "031", "035", "037", "045", "049", "055", "059", "061", "063", "065", "069"]
WILL = ["005", "009", "039", "043", "047", "051", "053", "067", "071", "003"]
GI13 = ["001", "013", "023", "025", "031", "035", "037", "045", "049", "055", "061", "063", "069"]

z = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip")
r = shapefile.Reader(shp=io.BytesIO(z.read("cb_2023_us_county_5m.shp")), dbf=io.BytesIO(z.read("cb_2023_us_county_5m.dbf")))
names = [f[0] for f in r.fields[1:]]
cty = {}
for sr in r.iterShapeRecords():
    a = dict(zip(names, sr.record))
    if a["STATEFP"] == "41":
        cty[a["COUNTYFP"]] = shape(sr.shape.__geo_interface__)
st = {f["properties"]["name"]: shape(f["geometry"]) for f in
      json.load(open(G / "ne/ne_10m_admin_1_states_provinces.geojson", encoding="utf-8"))["features"]
      if f["properties"].get("iso_a2") == "US"}


def u(codes):
    return unary_union([cty[c] for c in codes]).buffer(0)


oregon = unary_union(list(cty.values())).buffer(0)
east = u(EAST)
regions = {
    "oregon": (oregon, CEN), "east": (east, CEN), "west": (oregon.difference(east).buffer(0), CEN),
    "willamette": (u(WILL), CEN), "southeast": (u(["025", "037", "045"]), CEN), "harney": (cty["025"], CEN),
    "lake": (cty["037"], CEN), "wasco": (cty["065"], CEN), "deschutes": (cty["017"], CEN),
    "morrow_umatilla": (u(["049", "059"]), CEN), "gi13": (u(GI13), CEN),
    "idaho": (st["Idaho"], NE), "washington": (st["Washington"], NE), "california": (st["California"], NE),
    "nevada": (st["Nevada"], NE),
}
# New Jersey, moved (equal-area) so its centroid sits on Harney County's
nj = transform(alb, st["New Jersey"])
hc = transform(alb, cty["025"]).centroid
nj = affinity.translate(nj, hc.x - nj.centroid.x, hc.y - nj.centroid.y)
regions["new_jersey"] = (transform(to_ll, nj), NE + ", moved onto Harney County for scale")

LABEL = {"oregon": "OREGON", "east": "EASTERN OREGON", "west": "WESTERN OREGON", "willamette": "WILLAMETTE VALLEY",
         "southeast": "HARNEY, LAKE, MALHEUR", "harney": "HARNEY COUNTY", "lake": "LAKE COUNTY", "wasco": "WASCO COUNTY",
         "deschutes": "DESCHUTES COUNTY", "morrow_umatilla": "MORROW + UMATILLA", "gi13": "13 COUNTIES", "idaho": "IDAHO",
         "washington": "WASHINGTON", "california": "CALIFORNIA", "nevada": "NEVADA", "new_jersey": "NEW JERSEY"}
for name, (g, src) in regions.items():
    area = transform(alb, g).area / 1e6
    (HERE / f"{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"name": LABEL[name], "source": src}, "geometry": mapping(g.simplify(0.003))}]}),
        encoding="utf-8")
    print(f"{name:<16} {area:>10,.0f} km2  {area/2.58999:>9,.0f} sq mi")
