"""River and canal lines for the salton-sea maps -> lines.json {key: [[lon, lat], ...]}. USGS NHD (public domain), each the shortest
path through the published segments between its two end points, simplified. The rivers' lake ends are carried on to the drawn
shore (the 2020 outline), so a river visibly reaches the lake. venv python make_lines.py [key ...]"""
import heapq, json, sys, time
from pathlib import Path
import requests
from shapely.geometry import LineString, Point, shape
from shapely.ops import nearest_points
HERE = Path(__file__).parent; OUT = HERE / "lines.json"
NHD = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/{}/query"
#       where, box, start, end, simplify, ends at the lake
L = {
 "new": ("gnis_name='New River'", (-116.2, 32.6, -115.2, 33.5), (-115.50, 32.665), (-115.69, 33.13), .004, True),
 "alamo": ("gnis_name='Alamo River'", (-116.2, 32.6, -115.2, 33.5), (-115.37, 32.67), (-115.60, 33.20), .004, True),
 "aac": ("gnis_name='All American Canal' OR gnis_name='All-American Canal'", (-115.9, 32.6, -114.3, 33.0), (-114.47, 32.88), (-115.62, 32.67), .004, False),
 "colorado": ("gnis_name='Colorado River'", (-115.2, 32.4, -114.2, 33.1), (-114.47, 32.92), (-114.80, 32.50), .004, False),
}
def fetch(lay, where, box):
    parts, off = [], 0
    while True:
        r = requests.get(NHD.format(lay), timeout=90, params={"where": where, "geometry": ",".join(map(str, box)), "geometryType": "esriGeometryEnvelope",
            "inSR": 4326, "outSR": 4326, "spatialRel": "esriSpatialRelIntersects", "returnGeometry": "true", "geometryPrecision": 5,
            "outFields": "gnis_name", "resultOffset": off, "f": "json"})
        j = r.json(); fs = j.get("features", [])
        parts += [p for f in fs for p in f["geometry"].get("paths", [])]
        if not j.get("exceededTransferLimit") or not fs: return parts
        off += len(fs)
def path(parts, a, b, gap):
    k = lambda p: (round(p[0], 4), round(p[1], 4)); g = {}
    d = lambda p, q: (((p[0] - q[0]) * .84) ** 2 + (p[1] - q[1]) ** 2) ** .5
    for ps in parts:
        for p, q in zip(ps, ps[1:]):
            g.setdefault(k(p), {})[k(q)] = d(p, q); g.setdefault(k(q), {})[k(p)] = d(p, q)
    ends = sorted({k(p) for ps in parts for p in (ps[0], ps[-1])})
    for i, p in enumerate(ends):  # bridge small holes between segments, at a price
        for q in ends[i + 1:]:
            if q[0] - p[0] > gap * 1.4: break
            if d(p, q) < gap and q not in g[p]: g[p][q] = g[q][p] = d(p, q) * 4 + 1e-4
    s, t = (min(g, key=lambda n: d(n, x)) for x in (a, b)); D, prev, hq = {s: 0}, {}, [(0, s)]
    while hq:
        c, u = heapq.heappop(hq)
        if u == t: break
        if c > D[u]: continue
        for v, w in g[u].items():
            if c + w < D.get(v, 9e9): D[v] = c + w; prev[v] = u; heapq.heappush(hq, (c + w, v))
    if t not in D: raise ValueError(f"no path; start off by {d(s, a):.3f}, end off by {d(t, b):.3f}")
    out = [t]
    while out[-1] != s: out.append(prev[out[-1]])
    return out[::-1], d(s, a), d(t, b)
if __name__ == "__main__":
    done = json.loads(OUT.read_text()) if OUT.exists() else {}
    lake = shape(json.loads((HERE / "region.geojson").read_text(encoding="utf-8"))["features"][0]["geometry"])
    for key, (where, box, a, b, tol, to_lake) in L.items():
        if len(sys.argv) > 1 and key not in sys.argv[1:]: continue
        for lay in (4, 6, 6):
            try:
                pts, ea, eb = path(fetch(lay, where, box), a, b, .06)
                if ea > .06 or eb > .06: print(key, lay, f"ends off {ea:.3f} {eb:.3f}", flush=True); continue
            except Exception as x: print(key, lay, type(x).__name__, str(x)[:110], flush=True); time.sleep(3); continue
            pts = list(LineString(pts).simplify(tol).coords)
            if to_lake:
                inside = [i for i, p in enumerate(pts) if lake.contains(Point(p))]
                if inside: pts = pts[: inside[0]]
                pts.append(nearest_points(lake, Point(pts[-1]))[0].coords[0])
            done[key] = [[round(x, 4), round(y, 4)] for x, y in pts]; print(key, lay, "ok ->", len(done[key]), done[key][0], done[key][-1], flush=True); break
    OUT.write_text(json.dumps(done))
