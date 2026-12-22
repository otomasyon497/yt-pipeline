"""More map shapes of eastern-montana (venv python; recipes in drafts/shot-plan.md). Everything is made from public data:
Natural Earth, US Census, BLM survey squares, National Park Service, OSRM road distances, NCES schools, FRA rail lines.

    python episodes/eastern-montana/geo/make_extra.py            all parts
    python episodes/eastern-montana/geo/make_extra.py drive rail  only these
"""
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import shapely
from pyproj import Transformer
from rasterio import features
from rasterio.transform import from_bounds
from shapely.geometry import LineString, Point, box, mapping, shape
from shapely.ops import linemerge, unary_union

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
CACHE = ROOT / ".cache/geo/mt_extra"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "yt-pipeline/1.0 (https://github.com/otomasyon497/yt-pipeline)"}
ACRE = 4046.8564224
REGION = ("Big Horn,Carter,Custer,Daniels,Dawson,Fallon,Garfield,McCone,Phillips,Powder River,Prairie,Richland,Roosevelt,Rosebud,Sheridan,"
          "Treasure,Valley,Wibaux").split(",")


def get(url, name, **params):
    """JSON answer of a public service, kept in .cache/geo/mt_extra."""
    f = CACHE / f"{name}.json"
    if not f.exists():
        q = url + ("?" + urllib.parse.urlencode(params) if params else "")
        with urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=240) as r:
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


def england():
    d = json.loads((ROOT / ".cache/geo/ne/ne_10m_admin_0_map_units.geojson").read_text(encoding="utf-8"))
    g = next(shape(f["geometry"]) for f in d["features"] if f["properties"].get("GEOUNIT") == "England")
    g = unary_union([p for p in getattr(g, "geoms", [g]) if p.area > 0.01])  # the mainland and Wight; the Scillies would be specks
    r = unary_union([shape(f["geometry"]) for f in json.loads((HERE / "region.geojson").read_text(encoding="utf-8"))["features"]])
    e = moved(g, r.centroid.x, r.centroid.y)
    print(f"  England {acres(e) / 640:,.0f} sq mi, the region {acres(r) / 640:,.0f}")
    write("england_over.geojson", "England, same scale", [e], "Natural Earth (public domain)", tol=0.01, digits=4)


def yellowstone(lon=-107.55, lat=48.25):
    d = get("https://services1.arcgis.com/fBc8EJBxQRMcHlei/arcgis/rest/services/NPS_Land_Resources_Division_Boundary_and_Tract_Data_Service/"
            "FeatureServer/2/query", "yellowstone", where="UNIT_CODE='YELL'", outFields="UNIT_NAME", outSR=4326, f="geojson", maxAllowableOffset=0.003)
    g = unary_union([shapely.make_valid(shape(f["geometry"])) for f in d["features"]])
    y = moved(g, lon, lat)
    print(f"  Yellowstone {acres(y):,.0f} acres (the park says 2,219,791)")
    write("yellowstone_over.geojson", "Yellowstone, same scale", [y], "National Park Service (public domain)", tol=0.004, digits=4)


def states6():
    import io
    import zipfile

    import shapefile
    z = zipfile.ZipFile(ROOT / ".cache/geo/cb_2023_us_county_5m.zip")
    s = "cb_2023_us_county_5m"
    r = shapefile.Reader(shp=io.BytesIO(z.read(s + ".shp")), dbf=io.BytesIO(z.read(s + ".dbf")), shx=io.BytesIO(z.read(s + ".shx")), encoding="utf-8")
    six = {c: [] for c in ("25", "50", "33", "24", "10", "44")}
    for q in r.iterShapeRecords():
        if q.record["STATEFP"] in six:
            six[q.record["STATEFP"]].append(shapely.make_valid(shape(q.shape.__geo_interface__)))
    write("states6.geojson", "Six states", [unary_union(v) for v in six.values()], "US Census Bureau (public domain)", tol=0.004, digits=4)


def ranch():
    side = math.sqrt(9770 * ACRE) / 2
    t = Transformer.from_crs("+proj=laea +lat_0=40.7685 +lon_0=-73.976 +units=m +ellps=GRS80", 4326, always_xy=True)
    ring = [t.transform(x, y) for x, y in ((-side, -side), (side, -side), (side, side), (-side, side), (-side, -side))]
    g = shapely.Polygon(ring)
    print(f"  ranch over Manhattan: {acres(g):,.0f} acres, {2 * side / 1609.344:.2f} miles a side")
    write("ranch_manhattan.geojson", "One average ranch", [g], "own drawing, true size")


def sections(lon, lat, name, half_deg):
    """Survey sections (about a mile square) around a point, as polygons sorted west to east, south to north."""
    d = get("https://gis.blm.gov/arcgis/rest/services/Cadastral/BLM_Natl_PLSS_CadNSDI/MapServer/2/query", name,
            geometry=f"{lon - half_deg},{lat - half_deg * 0.7},{lon + half_deg},{lat + half_deg * 0.7}", geometryType="esriGeometryEnvelope",
            inSR=4326, outSR=4326, spatialRel="esriSpatialRelIntersects", outFields="FRSTDIVID,FRSTDIVNO", f="geojson")
    out = []
    for f in d["features"]:
        g = shapely.make_valid(shape(f["geometry"]))
        if 600 < acres(g) < 680 and g.minimum_rotated_rectangle.area < g.area * 1.03:  # whole, regular sections only
            out.append(g)
    return out


def halves(g):
    """West and east half of a section: 320 acres each, a homestead after 1909."""
    x0, y0, x1, y1 = g.bounds
    m = (x0 + x1) / 2
    return [g.intersection(box(x0 - 1, y0 - 1, m, y1 + 1)), g.intersection(box(m, y0 - 1, x1 + 1, y1 + 1))]


def homesteads(lon=-106.75, lat=47.13):
    s = sections(lon, lat, "sections_garfield", 0.10)
    best = None
    for a in s:  # the south-west corner of a full block of 5 x 3 sections
        w, h = a.bounds[2] - a.bounds[0], a.bounds[3] - a.bounds[1]
        block = []
        for i in range(5):
            for j in range(3):
                p = Point(a.centroid.x + i * w, a.centroid.y + j * h)
                hit = [g for g in s if g.contains(p)]
                if hit:
                    block.append(hit[0])
        if len(block) == 15 and (best is None or a.centroid.distance(Point(lon, lat)) < best[0]):
            best = (a.centroid.distance(Point(lon, lat)), block)
    if not best:
        raise SystemExit("no full block of 5 x 3 sections: move the point")
    block = best[1]
    thirty = [h for g in block for h in halves(g)]
    one = unary_union([g.buffer(1e-5) for g in block]).buffer(-1e-5)
    print(f"  {len(thirty)} homesteads, {sum(acres(h) for h in thirty):,.0f} acres (one average ranch: 9,770); middle {one.centroid.x:.4f}, {one.centroid.y:.4f}")
    write("homesteads30.geojson", "Thirty homesteads", thirty, "BLM survey (public domain)", digits=6)
    write("ranch_garfield.geojson", "One ranch", [one], "BLM survey (public domain)", digits=6)


def field(lon=-105.62, lat=48.86):
    s = sections(lon, lat, "sections_scobey", 0.04)
    g = min(s, key=lambda q: q.centroid.distance(Point(lon, lat)))
    w, _ = halves(g)
    x0, y0, x1, y1 = w.bounds
    q = w.intersection(box(x0 - 1, y0 - 1, x1 + 1, (y0 + y1) / 2))
    print(f"  field near Scobey: {acres(q):.0f} and {acres(w):.0f} acres at {g.centroid.x:.4f}, {g.centroid.y:.4f}")
    write("acres160.geojson", "160 acres", [q], "BLM survey (public domain)", digits=6)
    write("acres320.geojson", "320 acres", [w], "BLM survey (public domain)", digits=6)


GLASGOW = (-106.6367, 48.1970)


def drive(miles=270):
    """Outline of what lies within 270 road miles of Glasgow (4.5 hours at 60 mph; Great Falls 271, Billings 277)."""
    xs, ys = np.arange(-114.0, -98.9, 0.5), np.arange(43.6, 52.9, 0.35)
    f = CACHE / "drive.json"
    if not f.exists():
        pts, out = [(x, y) for y in ys for x in xs], []
        for i in range(0, len(pts), 95):
            q = ";".join(f"{x:.3f},{y:.3f}" for x, y in [GLASGOW, *pts[i:i + 95]])
            u = f"https://router.project-osrm.org/table/v1/driving/{q}?sources=0&annotations=distance"
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r:
                d = json.load(r)
            for (x, y), m, w in zip(pts[i:i + 95], d["distances"][0][1:], d["destinations"][1:]):
                # the last bit from the nearest road to the point itself counts as well
                out.append(None if m is None else (m + w["distance"]) / 1609.344)
            time.sleep(1.2)
        f.write_text(json.dumps(out), encoding="utf-8")
    z = np.array([1e4 if v is None else v for v in json.loads(f.read_text(encoding="utf-8"))], float).reshape(len(ys), len(xs))
    n = 12  # finer grid between the points
    fx, fy = np.linspace(0, len(xs) - 1, (len(xs) - 1) * n + 1), np.linspace(0, len(ys) - 1, (len(ys) - 1) * n + 1)
    rows = np.array([np.interp(fx, np.arange(len(xs)), r) for r in z])
    fine = np.array([np.interp(fy, np.arange(len(ys)), rows[:, c]) for c in range(rows.shape[1])]).T
    k = np.hanning(9)[1:-1]
    k /= k.sum()
    for ax in (0, 1):
        fine = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 3, mode="edge"), k, "valid"), ax, fine)
    mask = (fine <= miles)[::-1].astype(np.uint8)
    t = from_bounds(xs[0], ys[0], xs[-1], ys[-1], mask.shape[1], mask.shape[0])
    g = max((shape(s) for s, v in features.shapes(mask, transform=t) if v == 1), key=lambda q: q.area)
    g = shapely.Polygon(g.exterior).buffer(0.12).buffer(-0.24).buffer(0.12).simplify(0.02)
    for name, p in {"Great Falls": (-111.3008, 47.5053), "Billings": (-108.5007, 45.7833), "Regina": (-104.6189, 50.4452), "Scobey": (-105.4208, 48.7925),
                    "Minot": (-101.2923, 48.2330)}.items():
        print(f"  {name}: {'inside' if g.contains(Point(p)) else 'outside'} ({g.boundary.distance(Point(p)) * 69:.0f} mi from the edge)")
    write("drive45.geojson", "4.5 hours by car", [g], "OSRM road distances", digits=3)


def schools():
    rows, u, n = [], "https://educationdata.urban.org/api/v1/schools/ccd/directory/2023/?fips=30", 0
    while u:
        d = get(u, f"schools_{n}")
        rows += d["results"]
        u, n = d.get("next"), n + 1
    c = {shape(f["geometry"]): f["properties"]["area"] for f in json.loads((HERE / "counties18.geojson").read_text(encoding="utf-8"))["features"]}
    small = []
    for r in rows:
        e = r.get("enrollment")
        if e is None or e < 1 or e >= 20 or not r.get("latitude"):
            continue
        p = Point(float(r["longitude"]), float(r["latitude"]))
        county = next((v for g, v in c.items() if g.contains(p)), None)
        if county:
            small.append((r["school_name"], county, int(e), p))
    print(f"  {len(small)} schools under 20 pupils (narration: 42)")
    k = 1 / math.cos(math.radians(47.2))
    discs = [shapely.affinity.scale(s[3].buffer(0.052, 10), k, 1.0) for s in small]
    write("schools42.geojson", "Schools under 20 pupils", discs, "NCES (public domain)", digits=3)


def road(a, b, name, label):
    d = get(f"https://router.project-osrm.org/route/v1/driving/{a[0]},{a[1]};{b[0]},{b[1]}", f"road_{name}", overview="full", geometries="geojson")
    r = d["routes"][0]
    ln = LineString(r["geometry"]["coordinates"]).simplify(0.004)
    print(f"  {label}: {r['distance'] / 1609.344:.1f} miles, {len(ln.coords)} points")
    return [[round(x, 4), round(y, 4)] for x, y in ln.coords]


def lines():
    p = HERE / "lines.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    old["circle"] = road((-106.9100, 47.3209), (-105.5922, 47.4167), "circle", "Jordan to Circle")
    p.write_text(json.dumps(old), encoding="utf-8")


# The Milwaukee Road west of Terry was torn up after 1980 and is in no federal rail file: its line runs through its own station towns
# (Census / GNIS coordinates), exact enough for maps 5 degrees wide and more. Never use it on a closer map.
# Town by town (Census gazetteer 2025; the vanished sidings Vananda, Sumatra, Two Dot, Ringling, Maudlow and Lombard from GNIS).
MILWAUKEE = [("Terry", -105.3125, 46.7922), ("Miles City", -105.8406, 46.4083), ("Rosebud", -106.4541, 46.2698), ("Forsyth", -106.6778, 46.2664), ("Vananda", -107.0028, 46.3939),
             ("Ingomar", -107.3742, 46.5758), ("Sumatra", -107.5508, 46.6186), ("Melstone", -107.8683, 46.5987), ("Musselshell", -108.0963, 46.5100), ("Roundup", -108.5397, 46.4453),
             ("Lavina", -108.9388, 46.2950), ("Ryegate", -109.2537, 46.2984), ("Shawmut", -109.5122, 46.3447), ("Harlowton", -109.8351, 46.4355), ("Two Dot", -110.0717, 46.4247),
             ("Martinsdale", -110.3120, 46.4547), ("Ringling", -110.8152, 46.2672), ("Maudlow", -111.1703, 46.1097), ("Lombard", -111.4061, 46.1047), ("Three Forks", -111.5527, 45.8924),
             ("Cardwell", -111.9642, 45.8651), ("Whitehall", -112.0976, 45.8640), ("Butte", -112.5348, 45.9900), ("Deer Lodge", -112.7332, 46.3983), ("Garrison", -112.8168, 46.5300),
             ("Drummond", -113.1470, 46.6666), ("Clinton", -113.7205, 46.7718), ("Missoula", -114.0100, 46.8650), ("Frenchtown", -114.2462, 47.0150), ("Alberton", -114.4853, 47.0044),
             ("Superior", -114.9014, 47.1951), ("St. Regis", -115.1039, 47.2991), ("De Borgia", -115.3210, 47.3701), ("Saltese", -115.5121, 47.4114), ("Idaho border", -115.6900, 47.4040)]


def rail():
    """The Hi-Line from Williston through Glasgow to Havre (federal rail lines), and the lost Milwaukee Road."""
    base = "https://services.arcgis.com/xOi1kZaI0eWDREZv/arcgis/rest/services/NTAD_North_American_Rail_Network_Lines/FeatureServer/0/query"
    d = get(base, "rail_hiline", where="RROWNER1='BNSF' AND NET='M' AND SUBDIV IN ('GLASGOW','MILK RIVER')", outFields="SUBDIV,MILES", outSR=4326, f="geojson")
    parts = [g for f in d["features"] for g in getattr(shape(f["geometry"]), "geoms", [shape(f["geometry"])])]
    m = linemerge(unary_union(parts))
    ln = max(getattr(m, "geoms", [m]), key=lambda g: g.length).simplify(0.01)
    q = [[round(x, 4), round(y, 4)] for x, y in ln.coords]
    if q[0][0] < q[-1][0]:  # east to west, the way the settlers came
        q.reverse()
    p = HERE / "lines.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    old["hiline"] = q
    old["milwaukee"] = [[x, y] for _, x, y in MILWAUKEE]
    p.write_text(json.dumps(old), encoding="utf-8")
    print(f"  Hi-Line {len(q)} points, {q[0]} to {q[-1]}; Glasgow {ln.distance(Point(GLASGOW)) * 69:.1f} mi from it; Milwaukee Road {len(MILWAUKEE)} towns")


def counties():
    """Groups of counties the narration speaks of (shapes from make_regions.py)."""
    c = {f["properties"]["area"]: shape(f["geometry"]) for f in json.loads((HERE / "counties18.geojson").read_text(encoding="utf-8"))["features"]}
    cen = "US Census Bureau (public domain)"
    write("nohosp.geojson", "No hospital", [c[n] for n in ("Powder River", "Treasure", "Wibaux")], cen, digits=4)  # CMS list, research.md M7
    write("other15.geojson", "Fifteen counties", [g for n, g in c.items() if n not in ("Big Horn", "Roosevelt", "Rosebud")], cen, digits=4)
    m = shape(json.loads((HERE / "montana.geojson").read_text(encoding="utf-8"))["features"][0]["geometry"])
    r = unary_union([g.buffer(0.01) for g in c.values()])
    write("rest.geojson", "The rest of Montana", [max(getattr(m.difference(r), "geoms", [m.difference(r)]), key=lambda g: g.area)], cen, digits=4)


def grow():
    """The thirty homesteads joining one after the other: one, its neighbour, the next seven, the rest."""
    h = [shape(f["geometry"]) for f in json.loads((HERE / "homesteads30.geojson").read_text(encoding="utf-8"))["features"]]
    mid = min(h, key=lambda g: g.centroid.distance(unary_union(h).centroid))
    order = sorted(h, key=lambda g: g.centroid.distance(mid.centroid))
    for name, part in (("grow1", order[:1]), ("grow2", order[1:2]), ("grow3", order[2:9]), ("grow4", order[9:])):
        write(f"{name}.geojson", name, part, "BLM survey (public domain)", digits=6)


PARTS = {f.__name__: f for f in (england, yellowstone, states6, ranch, homesteads, field, drive, schools, lines, rail, counties, grow)}
if __name__ == "__main__":
    for n in sys.argv[1:] or list(PARTS):
        print(f"{n}:", flush=True)
        try:
            PARTS[n]()
        except Exception as e:  # one service down must not stop the others
            print(f"  FAILED {type(e).__name__}: {str(e)[:160]}")
