"""Road, rail, river and aqueduct lines for the mojave-desert maps -> lines.json {key: [[lon, lat], ...]}. Roads and rail: US Census
Bureau TIGERweb; rivers and aqueducts: USGS NHD. Each is the shortest path through the published segments between its two end
points, simplified. python make_lines.py [key ...]"""
import heapq, json, sys, time
from pathlib import Path
import requests
from shapely.geometry import LineString
OUT = Path(__file__).with_name("lines.json")
TW = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/{}/query"
NHD = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/{}/query"
#       layers, where, box, start, end, simplify
L = {
 "rail": (TW, (9,), "1=1", (-117.2, 34.3, -114.4, 35.2), (-117.03, 34.905), (-114.615, 34.843), .004),
 "i15": (TW, (2, 3), "BASENAME='15' OR NAME LIKE 'I- 15%' OR NAME LIKE 'I-15%'", (-117.6, 34.2, -115.0, 36.3), (-117.44, 34.30), (-115.17, 36.10), .004),
 "i40": (TW, (2, 3), "BASENAME='40' OR NAME LIKE 'I- 40%' OR NAME LIKE 'I-40%'", (-117.2, 34.6, -114.4, 35.0), (-117.03, 34.90), (-114.63, 34.86), .004),
 "rt66": (TW, (3, 4, 5, 8), "NAME LIKE 'National Trails%' OR NAME LIKE '%Route 66%' OR NAME LIKE '%Rte 66%'", (-116.6, 34.4, -115.3, 34.8), (-116.34, 34.76), (-115.50, 34.48), .004),
 "mojaveriver": (NHD, (4, 5, 6), "gnis_name='Mojave River'", (-117.5, 34.2, -116.0, 35.3), (-117.29, 34.37), (-116.09, 35.13), .004),
 "colorado": (NHD, (4, 5, 6), "gnis_name='Colorado River'", (-114.9, 34.2, -114.0, 36.1), (-114.74, 36.01), (-114.14, 34.30), .004),
 "laaqueduct": (NHD, (4, 5, 6), "gnis_name='Los Angeles Aqueduct'", (-118.6, 34.2, -117.8, 37.0), (-118.21, 36.86), (-118.47, 34.33), .004),
 "cra": (NHD, (4, 5, 6), "gnis_name='Colorado River Aqueduct'", (-117.6, 33.7, -114.0, 34.5), (-114.20, 34.31), (-117.44, 33.86), .004),
 "eastbranch": (NHD, (4, 5, 6), "gnis_name='California Aqueduct' OR gnis_name='East Branch California Aqueduct'", (-118.6, 34.2, -117.2, 34.9), (-118.40, 34.83), (-117.33, 34.30), .004),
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
def path(parts, a, b, gap=0.07):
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
            parts = fetch(url, lay, where, box); pts, ea, eb = path(parts, a, b, .12 if key in ("i15", "i40", "rt66", "laaqueduct", "cra", "eastbranch") else .02)
            if ea > .08 or eb > .08: print(key, lay, f"ends off {ea:.3f} {eb:.3f}", flush=True); continue
        except Exception as x: print(key, lay, type(x).__name__, str(x)[:110], flush=True); time.sleep(4); continue
        s = LineString(pts).simplify(tol); done[key] = [[round(x, 4), round(y, 4)] for x, y in s.coords]; OUT.write_text(json.dumps(done)); print(key, lay, "ok", len(pts), "->", len(done[key]), flush=True); break
OUT.write_text(json.dumps(done))
