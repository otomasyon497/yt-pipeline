"""Writes the painted-map regions of texas-panhandle and prints the areas for the fact check (venv python -I).

Inputs (.cache/geo): cb_2023_us_county_5m.zip (Census cartographic boundary counties, public domain); ne/* (Natural Earth).
Writes:
  panhandle.geojson      the 26 Panhandle counties as one region
  county_<name>.geojson  single counties used on screen (Oldham, Hartley, Hutchinson, Hemphill, Gray, Wheeler, Dallam, Randall, Potter)
  amarillo2.geojson      Potter + Randall (the Amarillo area: 60.5 % of the Panhandle's people, research R3)
  shrank.geojson         the 24 counties with fewer people in 2024 than in 2010 (research R2)
  xit10.geojson          the ten counties the XIT spread across (R7) - NOT the ranch outline; labelled as counties on screen
  wv_on_ph.geojson       West Virginia at true size on the Panhandle's centre
  dri_on_ph.geojson      Delaware + Rhode Island at true size, side by side on the Panhandle (3 M acres comparison, P1)
  ri_on_fire.geojson     Rhode Island at true size on the Smokehouse Creek burn area (approximate centre)
"""
import io
import json
import sys
import zipfile
from pathlib import Path

import shapefile
import shapely
from pyproj import Transformer
from shapely.affinity import translate
from shapely.geometry import mapping, shape
from shapely.ops import transform, unary_union

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
G = ROOT / ".cache/geo"
sys.path.insert(0, str(ROOT / "pipeline"))
import geo  # noqa: E402

alb = Transformer.from_crs(4326, 5070, always_xy=True).transform
CEN = "US Census Bureau (public domain)"
NE = "Natural Earth (public domain)"
SQMI = 2.589988

PANHANDLE = ["Dallam", "Sherman", "Hansford", "Ochiltree", "Lipscomb", "Hartley", "Moore", "Hutchinson", "Roberts",
             "Hemphill", "Oldham", "Potter", "Carson", "Gray", "Wheeler", "Deaf Smith", "Randall", "Armstrong", "Donley",
             "Collingsworth", "Parmer", "Castro", "Swisher", "Briscoe", "Hall", "Childress"]
GREW = {"Randall", "Dallam"}  # the only two counties with more people in 2024 than in 2010 (R2)
XIT = ["Dallam", "Hartley", "Oldham", "Deaf Smith", "Parmer", "Castro", "Bailey", "Lamb", "Cochran", "Hockley"]
SINGLE = ["Oldham", "Hartley", "Hutchinson", "Hemphill", "Gray", "Wheeler", "Dallam", "Randall", "Potter", "Deaf Smith"]
FIRE_CENTRE = (-100.55, 35.85)  # approximate middle of the Smokehouse Creek burn (NASA EO image, 2 Mar 2024)


def km2(g):
    return transform(alb, g).area / 1e6


def write(name, label, g, credit, tol=0.003, inner=None):
    """inner: lines drawn thin inside the region on screen (county borders), stored as a line feature."""
    g = shapely.make_valid(g.simplify(tol))
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit}, "geometry": mapping(g)}]
    if inner is not None:
        feats.append({"type": "Feature", "properties": {"role": "inner"}, "geometry": mapping(inner.simplify(tol))})
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:22s} {km2(g):9,.0f} km2 = {km2(g)/SQMI:8,.0f} sq mi  {(HERE / name).stat().st_size/1e3:6.0f} kB")
    return g


zf = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip")
stem = "cb_2023_us_county_5m"
r = shapefile.Reader(shp=io.BytesIO(zf.read(stem + ".shp")), dbf=io.BytesIO(zf.read(stem + ".dbf")),
                     shx=io.BytesIO(zf.read(stem + ".shx")))
fields = [f[0] for f in r.fields[1:]]
tx = {}
for sr in r.shapeRecords():
    rec = dict(zip(fields, sr.record))
    if rec["STATEFP"] == "48":
        tx[rec["NAME"]] = shape(sr.shape.__geo_interface__).buffer(0)
missing = [c for c in PANHANDLE + XIT if c not in tx]
assert not missing, missing

def county_lines(names):
    """Borders between the given counties (their shared edges), without the region's outer edge."""
    region = unary_union([tx[c] for c in names])
    return unary_union([tx[c].boundary for c in names]).difference(region.boundary.buffer(0.004))


ph = write("panhandle.geojson", "Texas Panhandle (26 counties)", unary_union([tx[c] for c in PANHANDLE]), CEN,
           inner=county_lines(PANHANDLE))
for c in SINGLE:
    write(f"county_{c.lower().replace(' ', '_')}.geojson", f"{c} County", tx[c], CEN)
write("amarillo2.geojson", "Potter and Randall counties", unary_union([tx["Potter"], tx["Randall"]]), CEN)
write("shrank.geojson", "Fewer people than in 2010 (24 of 26)", unary_union([tx[c] for c in PANHANDLE if c not in GREW]), CEN)
write("xit10.geojson", "XIT Ranch counties (the ranch covered parts of all ten)", unary_union([tx[c] for c in XIT]), CEN, inner=county_lines(XIT))


def moved(g, to_lon, to_lat):
    """g at true size, re-centred on (to_lon, to_lat): equal-area projection at the source, back from one at the target."""
    c = g.centroid
    a1 = Transformer.from_crs(4326, f"+proj=laea +lat_0={c.y} +lon_0={c.x}", always_xy=True).transform
    a2 = Transformer.from_crs(f"+proj=laea +lat_0={to_lat} +lon_0={to_lon}", 4326, always_xy=True).transform
    return transform(a2, transform(a1, g))


states = {p.get("name"): g for p, g in geo.ne_geoms("ne_10m_admin_1_states_provinces") if p.get("iso_a2") == "US"}
wv, de, ri = states["West Virginia"].buffer(0), states["Delaware"].buffer(0), states["Rhode Island"].buffer(0)
c = ph.centroid
write("wv_on_ph.geojson", "West Virginia (same scale)", moved(wv, c.x, c.y), NE, 0.005)
# Delaware and Rhode Island side by side: shift them apart in an equal-area frame centred on the Panhandle
aea = Transformer.from_crs(4326, f"+proj=laea +lat_0={c.y} +lon_0={c.x}", always_xy=True).transform
inv = Transformer.from_crs(f"+proj=laea +lat_0={c.y} +lon_0={c.x}", 4326, always_xy=True).transform
d1, r1 = transform(aea, moved(de, c.x, c.y)), transform(aea, moved(ri, c.x, c.y))
w1 = d1.bounds[2] - d1.bounds[0]
w2 = r1.bounds[2] - r1.bounds[0]
pair = unary_union([translate(d1, -w2 / 2 - 5000), translate(r1, w1 / 2 + 5000)])
write("dri_on_ph.geojson", "Delaware + Rhode Island (same scale)", transform(inv, pair), NE, 0.003)
write("ri_on_fire.geojson", "Rhode Island (same scale)", moved(ri, *FIRE_CENTRE), NE, 0.003)
print(f"Natural Earth land areas: WV {km2(wv)/SQMI:,.0f}, DE {km2(de)/SQMI:,.0f}, RI {km2(ri)/SQMI:,.0f} sq mi;"
      f" 3,000,000 acres = {3e6/640:,.0f} sq mi; Smokehouse Creek 1,058,482 acres = {1058482/640:,.0f} sq mi")
