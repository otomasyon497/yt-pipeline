"""Road, rail and river lines for the maps -> lines.json {key: [[lon, lat], ...]}. Roads and rail: US Census Bureau TIGERweb; rivers: USGS
NHD. Each is the shortest path through the published segments between its two end points, simplified. python make_lines.py"""
import heapq, json, sys, time
from pathlib import Path
import requests
from shapely.geometry import LineString
OUT = Path(__file__).with_name("lines.json")
TW = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Transportation/MapServer/{}/query"
NHD = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/{}/query"
#       layers, where, box, start, end, simplify
L = {
 "hwy1": (TW, (4, 3, 8), "BASENAME='1' OR NAME LIKE '%Hwy 1' OR NAME LIKE '%Rte 1'", (-123.90, 39.40, -123.65, 39.90), (-123.805, 39.445), (-123.716, 39.866), .0012),
 "us101": (TW, (3, 2), "BASENAME='101' OR NAME LIKE '%101%'", (-124.35, 39.35, -123.2, 42.05), (-123.35, 39.41), (-124.207, 41.998), .004),
 "lcg": (TW, (3, 2), "BASENAME='101' OR NAME LIKE '%101%'", (-124.2, 41.55, -124.0, 41.78), (-124.085, 41.60), (-124.196, 41.755), .0005),
 "us199": (TW, (3, 2), "BASENAME='199' OR NAME LIKE '%199%'", (-124.2, 41.75, -123.25, 42.46), (-124.14, 41.80), (-123.33, 42.43), .004),
 "i5": (TW, (2, 3), "BASENAME='5' OR NAME LIKE '%I- 5%' OR NAME LIKE 'I-5%'", (-123.5, 40.5, -122.2, 42.46), (-123.33, 42.43), (-122.36, 40.59), .004),
 "sr299": (TW, (4, 3), "BASENAME='299' OR NAME LIKE '%299%'", (-124.15, 40.55, -122.3, 40.98), (-122.39, 40.585), (-124.08, 40.90), .004),
 "nwp": (TW, (9,), "1=1", (-124.35, 39.38, -123.25, 40.83), (-123.35, 39.41), (-124.165, 40.80), .004),
 "klamath": (NHD, (4, 5, 6), "gnis_name='Klamath River'", (-124.1, 41.2, -121.7, 42.3), (-121.95, 42.06), (-124.08, 41.547), .004),
 "trinity": (NHD, (4, 5, 6), "gnis_name='Trinity River'", (-123.75, 40.5, -122.5, 41.25), (-122.76, 40.80), (-123.71, 41.185), .004),
 "eel": (NHD, (4, 5, 6), "gnis_name='Eel River'", (-124.35, 39.3, -122.9, 40.7), (-123.1, 39.4), (-124.31, 40.64), .004),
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
for key, (url, lays, where, box, a, b, tol) in ((k, v) for k, v in L.items() if k not in ("us101", "nwp")):
    if key in done or (len(sys.argv) > 1 and key not in sys.argv[1:]): continue
    for lay in lays * 2:
        try:
            parts = fetch(url, lay, where, box); pts, ea, eb = path(parts, a, b, .12 if key in ("us101", "sr299", "nwp", "klamath") else .02)
            if ea > .06 or eb > .06: print(key, lay, f"ends off {ea:.3f} {eb:.3f}", flush=True); continue
        except Exception as x: print(key, lay, type(x).__name__, str(x)[:110], flush=True); time.sleep(4); continue
        s = LineString(pts).simplify(tol); done[key] = [[round(x, 4), round(y, 4)] for x, y in s.coords]; OUT.write_text(json.dumps(done)); print(key, lay, "ok", len(pts), "->", len(done[key]), flush=True); break
# US 101: its freeway parts sit in the Primary layer, the rest in the Secondary one, so both are joined first.
if "us101" not in done:
    url, _, where, box, a, b, tol = L["us101"]
    parts = fetch(url, 3, where, box) + fetch(url, 2, where, box); pts, ea, eb = path(parts, a, b, .2)
    done["us101"] = [[round(x, 4), round(y, 4)] for x, y in LineString(pts).simplify(tol).coords]; print("us101", len(done["us101"]), ea, eb)
# The railroad down the Eel: the rails are gone from the Census map in the canyon, so the line follows the river it ran beside (approximate), with
# Willits and Outlet Creek at the south end and Loleta and Eureka at the north end.
if "nwp" not in done:
    e = done["eel"]; near = lambda x, y: min(range(len(e)), key=lambda i: (e[i][0] - x) ** 2 + (e[i][1] - y) ** 2)
    i, j = near(-123.35, 39.62), near(-124.14, 40.58)
    done["nwp"] = [[-123.3553, 39.4096], [-123.402, 39.52]] + e[i:j + 1] + [[-124.22, 40.645], [-124.195, 40.73], [-124.163, 40.802]]; print("nwp", len(done["nwp"]))
OUT.write_text(json.dumps(done))
