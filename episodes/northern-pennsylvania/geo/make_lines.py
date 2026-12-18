"""Road and river lines for the northern-pennsylvania maps -> lines.json {key: [[lon, lat], ...]}. Roads: US Census Bureau TIGERweb;
rivers: USGS NHD. Each is the shortest path through the published segments between its two end points, simplified. python make_lines.py"""
import heapq, json, sys, time
from pathlib import Path
import requests
from shapely.geometry import LineString
OUT = Path(__file__).with_name("lines.json")
TW = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/{}/query"
NHD = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/{}/query"
#       layers, where, box, start, end, simplify
L = {
 "i80": (TW, (2, 3), "BASENAME='80' OR NAME LIKE 'I- 80%' OR NAME LIKE 'I-80%'", (-80.6, 40.7, -75.0, 41.45), (-80.515, 41.165), (-75.135, 40.97), .004),
 "us6": (TW, (3, 2, 4), "BASENAME='6' OR NAME LIKE '%US Hwy 6%' OR NAME LIKE 'US Rte 6%'", (-79.3, 41.6, -76.9, 41.95), (-79.145, 41.845), (-77.075, 41.805), .003),
 "allegheny": (NHD, (4, 5, 6), "gnis_name='Allegheny River'", (-80.1, 40.4, -78.85, 41.95), (-79.005, 41.84), (-80.012, 40.443), .003),
 "wbsusq": (NHD, (4, 5, 6), "gnis_name='West Branch Susquehanna River'", (-77.6, 41.05, -76.9, 41.3), (-77.447, 41.137), (-76.995, 41.235), .002),
 "pinecreek": (NHD, (4, 5, 6), "gnis_name='Pine Creek'", (-77.6, 41.15, -77.2, 41.8), (-77.43, 41.735), (-77.275, 41.195), .002),
}
def fetch(url, lay, where, box):
    parts, off = [], 0
    while True:
        r = requests.get(url.format(lay), timeout=120, params={"where": where, "geometry": ",".join(map(str, box)), "geometryType": "esriGeometryEnvelope", "inSR": 4326,
            "outSR": 4326, "spatialRel": "esriSpatialRelIntersects", "returnGeometry": "true", "geometryPrecision": 5, "outFields": "NAME" if "tiger" in url else "gnis_name", "resultOffset": off, "f": "json"})
        j = r.json(); fs = j.get("features", [])
        parts += [p for f in fs for p in f["geometry"].get("paths", [])]
        if not j.get("exceededTransferLimit") or not fs: return parts
        off += len(fs)
def path(parts, a, b, gap=0.02):
    k = lambda p: (round(p[0], 4), round(p[1], 4)); g = {}
    d = lambda p, q: (((p[0] - q[0]) * .76) ** 2 + (p[1] - q[1]) ** 2) ** .5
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
done = json.loads(OUT.read_text()) if OUT.exists() else {}
for key, (url, lays, where, box, a, b, tol) in L.items():
    if key in done or (len(sys.argv) > 1 and key not in sys.argv[1:]): continue
    for lay in lays * 2:
        try:
            parts = fetch(url, lay, where, box); pts, ea, eb = path(parts, a, b, .12 if key in ("i80", "us6", "allegheny", "wbsusq", "pinecreek") else .02)
            if ea > .06 or eb > .06: print(key, lay, f"ends off {ea:.3f} {eb:.3f}", flush=True); continue
        except Exception as x: print(key, lay, type(x).__name__, str(x)[:110], flush=True); time.sleep(4); continue
        s = LineString(pts).simplify(tol); done[key] = [[round(x, 4), round(y, 4)] for x, y in s.coords]; OUT.write_text(json.dumps(done)); print(key, lay, "ok", len(pts), "->", len(done[key]), flush=True); break
OUT.write_text(json.dumps(done))
