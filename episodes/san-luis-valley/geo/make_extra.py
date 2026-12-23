"""More map shapes of san-luis-valley (venv python; plan in drafts/shot-plan.md). Everything is made from public data:
US Census, National Park Service, Bureau of Land Management, USGS names.

    python episodes/san-luis-valley/geo/make_extra.py           all parts
    python episodes/san-luis-valley/geo/make_extra.py jersey     only these
"""
import io
import json
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import shapely
from pyproj import Transformer
from shapely.geometry import mapping, shape
from shapely.ops import unary_union

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
CACHE = ROOT / ".cache/geo/slv_extra"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
ACRE = 4046.8564224


def get(url, name, **params):
    """JSON answer of a public service, kept in .cache/geo/slv_extra."""
    f = CACHE / f"{name}.json"
    if not f.exists():
        q = url + ("?" + urllib.parse.urlencode(params) if params else "")
        with urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=50) as r:
            d = json.load(r)
        if "error" in d:
            raise SystemExit(f"{name}: {d['error']}")
        f.write_text(json.dumps(d), encoding="utf-8")
    return json.loads(f.read_text(encoding="utf-8"))


def write(name, label, shapes, credit, tol=0.0, digits=5):
    feats = [{"type": "Feature", "properties": {"name": label, "credit": credit},
              "geometry": mapping(shapely.set_precision(g.simplify(tol) if tol else g, 10 ** -digits))} for g in shapes]
    (HERE / name).write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(f"{name:30s} {len(feats):3d} shapes {(HERE / name).stat().st_size / 1e3:6.0f} kB", flush=True)


def moved(g, lon, lat):
    """The shape at its true size, centred on another place: metres of an equal-area map around itself, read around (lon, lat)."""
    c = g.centroid
    laea = "+proj=laea +lat_0={} +lon_0={} +units=m +ellps=GRS80"
    there = Transformer.from_crs(4326, laea.format(c.y, c.x), always_xy=True)
    here = Transformer.from_crs(laea.format(lat, lon), 4326, always_xy=True)
    return shapely.transform(shapely.transform(g, there.transform, interleaved=False), here.transform, interleaved=False)


def acres(g):
    c = g.centroid
    t = Transformer.from_crs(4326, f"+proj=laea +lat_0={c.y} +lon_0={c.x} +units=m +ellps=GRS80", always_xy=True)
    return shapely.transform(g, t.transform, interleaved=False).area / ACRE


def area(name):
    return unary_union([shape(f["geometry"]) for f in json.loads((HERE / name).read_text(encoding="utf-8"))["features"]])


def jersey():
    """New Jersey at its true size over the six counties."""
    r, nj = area("region.geojson"), area("new_jersey.geojson")
    y = moved(nj, r.centroid.x, r.centroid.y)
    print(f"  New Jersey {acres(y) / 640:,.0f} sq mi, the valley's counties {acres(r) / 640:,.0f}")
    write("new_jersey_over.geojson", "New Jersey, same scale", [y], "US Census Bureau (public domain)", tol=0.003, digits=4)


def delaware(lon=-105.95, lat=37.68):
    """Delaware at its true size on the valley floor: the water lost since 1976 would cover it more than a foot deep."""
    import shapefile
    z = zipfile.ZipFile(ROOT / ".cache/geo/cb_2023_us_county_5m.zip")
    s = "cb_2023_us_county_5m"
    r = shapefile.Reader(shp=io.BytesIO(z.read(s + ".shp")), dbf=io.BytesIO(z.read(s + ".dbf")), shx=io.BytesIO(z.read(s + ".shx")), encoding="utf-8")
    g = unary_union([shapely.make_valid(shape(q.shape.__geo_interface__)) for q in r.iterShapeRecords() if q.record["STATEFP"] == "10"])
    d = moved(g, lon, lat)
    print(f"  Delaware {acres(d) / 640:,.0f} sq mi")
    write("delaware_over.geojson", "Delaware, same scale", [d], "US Census Bureau (public domain)", tol=0.003, digits=4)


def park():
    """Great Sand Dunes National Park and Preserve."""
    d = get("https://services1.arcgis.com/fBc8EJBxQRMcHlei/arcgis/rest/services/NPS_Land_Resources_Division_Boundary_and_Tract_Data_Service/"
            "FeatureServer/2/query", "grsa", where="UNIT_CODE='GRSA'", outFields="UNIT_NAME,UNIT_TYPE", outSR=4326, f="geojson", maxAllowableOffset=0.0005)
    gs = [shapely.make_valid(shape(f["geometry"])) for f in d["features"]]
    print("  ", [(f["properties"], round(acres(g))) for f, g in zip(d["features"], gs)])
    write("park.geojson", "Great Sand Dunes National Park", [unary_union(gs)], "National Park Service (public domain)", tol=0.0008)


def ranch():
    """The ranch as it is today: the Baca National Wildlife Refuge, plus the part that went into the national park (Baca Grant No. 4
    was a square of about 100,000 acres)."""
    d = get("https://services.arcgis.com/QVENGdaPbd4LUkLV/arcgis/rest/services/FWSApproved_Authoritative/FeatureServer/0/query", "baca",
            where="ORGNAME LIKE '%BACA%'", outFields="ORGNAME", outSR=4326, f="geojson", maxAllowableOffset=0.0005)
    gs = [shapely.make_valid(shape(f["geometry"])) for f in d["features"]]
    print("  ", [(f["properties"], round(acres(g))) for f, g in zip(d["features"], gs)])
    write("refuge.geojson", "Baca National Wildlife Refuge", [unary_union(gs)], "U.S. Fish and Wildlife Service (public domain)", tol=0.0008)


def names():
    """Where the villages lie: USGS geographic names (populated places)."""
    want = ("San Luis", "San Pablo", "San Francisco", "Chama", "San Acacio", "Los Fuertes", "Crestone", "Mosca", "Center", "Monte Vista",
            "Fort Garland", "Blanca", "Alamosa", "Hooper", "Garcia", "Moffat")
    for layer in (1, 3):
        d = get(f"https://carto.nationalmap.gov/arcgis/rest/services/geonames/MapServer/{layer}/query", f"gnis_{layer}", geometry="-106.7,36.98,-105.0,38.4",
                geometryType="esriGeometryEnvelope", inSR=4326, spatialRel="esriSpatialRelIntersects", where="1=1", outFields="*", outSR=4326, f="geojson")
        for f in d["features"]:
            n = next((v for k, v in f["properties"].items() if k.lower() in ("gaz_name", "name", "featurename")), "")
            if n in want or n.replace("City of ", "").replace("Town of ", "") in want:
                x, y = shape(f["geometry"]).centroid.coords[0]
                print("  ", layer, n, round(x, 4), round(y, 4))


if __name__ == "__main__":
    parts = {f.__name__: f for f in (jersey, delaware, park, ranch, names)}
    for k in sys.argv[1:] or list(parts):
        try:
            parts[k]()
        except Exception as e:
            print(f"{k}: {type(e).__name__} {str(e)[:200]}")
