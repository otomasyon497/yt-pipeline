"""Writes the painted-map regions of upper-peninsula and prints the areas for the fact check (venv python -I).

Inputs (.cache/geo, US Government, public domain; downloaded 2026-12-11):
  cb_2023_us_county_5m.zip      Census cartographic boundary counties 2023
Writes (geo/):
  up.geojson                    the 15 Upper Peninsula counties, county lines inside
  lp.geojson                    the Lower Peninsula (Michigan's other 68 counties), for a neutral fill
  county_keweenaw / county_houghton / county_ontonagon .geojson
  copper3.geojson               Keweenaw + Houghton + Ontonagon (the copper range), county lines inside
  ceded1842.geojson             the U.P. west of Alger and Delta counties: the 1842 La Pointe cession (approximate)
  toledo_strip.geojson          Williams, Fulton and Lucas counties (Ohio) north of 41.62 N: the strip between the Fulton
                                line (due east from the southern tip of Lake Michigan) and today's border (approximate)
  iron4.geojson                 Marquette, Dickinson, Iron and Gogebic counties: the counties of the three iron ranges
                                (Marquette, Menominee, Gogebic), county lines inside
  superior.geojson              Lake Superior (Natural Earth 10m lakes, public domain)
"""
import io
import json
import sys
import zipfile
from pathlib import Path

import shapefile
import shapely
from pyproj import Transformer
from shapely.geometry import box, mapping, shape
from shapely.ops import transform, unary_union

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
G = ROOT / ".cache/geo"
alb = Transformer.from_crs(4326, 5070, always_xy=True).transform
CEN = "US Census Bureau (public domain)"
SQMI = 2.589988
UP = ["Alger", "Baraga", "Chippewa", "Delta", "Dickinson", "Gogebic", "Houghton", "Iron", "Keweenaw", "Luce",
      "Mackinac", "Marquette", "Menominee", "Ontonagon", "Schoolcraft"]
IRON = ["Marquette", "Dickinson", "Iron", "Gogebic"]
CEDED = ["Baraga", "Dickinson", "Gogebic", "Houghton", "Iron", "Keweenaw", "Marquette", "Menominee", "Ontonagon"]


def km2(g):
    return transform(alb, g).area / 1e6


def write(name, label, g, credit, tol=0.003, inner=None):
    g = shapely.make_valid(g.simplify(tol))
    g = unary_union([p for p in getattr(g, "geoms", [g]) if p.geom_type in ("Polygon", "MultiPolygon")])
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit}, "geometry": mapping(g)}]
    if inner is not None and not inner.is_empty:
        feats.append({"type": "Feature", "properties": {"role": "inner"}, "geometry": mapping(inner.simplify(tol))})
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:24s} {km2(g):9,.0f} km2 = {km2(g) / SQMI:8,.0f} sq mi  {(HERE / name).stat().st_size / 1e3:6.0f} kB")
    return g


def lines_inside(parts):
    """County boundaries inside a group of counties (drawn as thin lines on the fill)."""
    outer = unary_union(parts).boundary
    return unary_union([p.boundary for p in parts]).difference(outer.buffer(0.002))


zf = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip")
stem = "cb_2023_us_county_5m"
r = shapefile.Reader(shp=io.BytesIO(zf.read(stem + ".shp")), dbf=io.BytesIO(zf.read(stem + ".dbf")),
                     shx=io.BytesIO(zf.read(stem + ".shx")))
fields = [f[0] for f in r.fields[1:]]
mi, oh = {}, {}
for sr in r.shapeRecords():
    rec = dict(zip(fields, sr.record))
    if rec["STATEFP"] == "26":
        mi[rec["NAME"]] = shape(sr.shape.__geo_interface__).buffer(0)
    elif rec["STATEFP"] == "39" and rec["NAME"] in ("Williams", "Fulton", "Lucas"):
        oh[rec["NAME"]] = shape(sr.shape.__geo_interface__).buffer(0)
assert len(mi) == 83 and len(oh) == 3, (len(mi), len(oh))
assert all(c in mi for c in UP)

up = [mi[c] for c in UP]
write("up.geojson", "Upper Peninsula", unary_union(up), CEN, inner=lines_inside(up))
write("lp.geojson", "Lower Peninsula", unary_union([g for c, g in mi.items() if c not in UP]), CEN, tol=0.005)
for c in ("Keweenaw", "Houghton", "Ontonagon"):
    write(f"county_{c.lower()}.geojson", f"{c} County", mi[c], CEN)
cu = [mi[c] for c in ("Keweenaw", "Houghton", "Ontonagon")]
write("copper3.geojson", "Keweenaw, Houghton and Ontonagon counties", unary_union(cu), CEN, inner=lines_inside(cu))
write("ceded1842.geojson", "1842 La Pointe cession (approximate)", unary_union([mi[c] for c in CEDED]), CEN)
strip = unary_union(list(oh.values())).intersection(box(-85.0, 41.62, -83.0, 42.0))
write("toledo_strip.geojson", "Toledo Strip (approximate)", strip, CEN + "; Fulton line at 41.62 N (approximate)")
ir = [mi[c] for c in IRON]
write("iron4.geojson", "Marquette, Dickinson, Iron and Gogebic counties", unary_union(ir), CEN, inner=lines_inside(ir))
lakes = json.loads((G / "ne" / "ne_10m_lakes.geojson").read_text(encoding="utf-8"))
sup = [shape(f["geometry"]) for f in lakes["features"] if (f["properties"].get("name") or "") == "Lake Superior"]
assert sup, "Lake Superior not in ne_10m_lakes"
write("superior.geojson", "Lake Superior", unary_union(sup).buffer(0), "Natural Earth (public domain)", tol=0.01)
