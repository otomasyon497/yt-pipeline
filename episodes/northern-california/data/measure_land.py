"""Flat land and federal land in the seven northernmost counties of California: our own measurements.
Slope: USGS 3DEP at 0.001 deg (same grid as the West Virginia measurement). Federal: BLM Surface Management Agency."""
import json, sys, time, zipfile
from pathlib import Path
import numpy as np, requests, shapely
from shapely.geometry import shape, box
from shapely.ops import unary_union, transform
from pyproj import Transformer
ROOT = Path(__file__).resolve().parents[3]; G = ROOT / ".cache/geo"
sys.path.insert(0, str(ROOT / "pipeline")); import dem  # noqa: E402
import shapefile  # noqa: E402  (pyshp)
CORE = {"015": "Del Norte", "093": "Siskiyou", "049": "Modoc", "023": "Humboldt", "105": "Trinity", "089": "Shasta", "035": "Lassen"}
z = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip"); n = [x for x in z.namelist() if x.endswith(".shp")][0][:-4]
rd = shapefile.Reader(shp=z.open(n + ".shp"), dbf=z.open(n + ".dbf"), shx=z.open(n + ".shx"))
cty = {r.record["COUNTYFP"]: shapely.make_valid(shape(r.shape.__geo_interface__)) for r in rd.iterShapeRecords() if r.record["STATEFP"] == "06"}
region = unary_union([cty[c] for c in CORE]); w, s, e, nn = region.bounds; print("bounds", region.bounds, flush=True)
alb = Transformer.from_crs(4326, 5070, always_xy=True).transform
km2 = lambda g: transform(alb, g).area / 1e6
what = sys.argv[1] if len(sys.argv) > 1 else "all"
if what in ("all", "slope"):
    res = 0.001; bb = (w - .01, s - .01, e + .01, nn + .01)
    el = dem.fetch(bb, res); sl = dem.slope_deg(el, bb, res)
    lat = np.broadcast_to(np.cos(np.radians(dem.pixel_lats(el, bb, res)))[:, None], el.shape)
    for name, g in [("REGION", region)] + [(CORE[c], cty[c]) for c in CORE]:
        m = dem.rasterize(g, el.shape, bb, res) & np.isfinite(el) & np.isfinite(sl); ww = lat[m]; v = sl[m]
        print(f"slope {name}: under 5 deg {100*ww[v<5].sum()/ww.sum():.1f} % | under 2 {100*ww[v<2].sum()/ww.sum():.1f} % | mean {np.average(v,weights=ww):.1f} deg | median elev {np.median(el[m]):.0f} m", flush=True)
if what in ("all", "federal"):
    out = G / "blm_sma_nca.geojson"
    if not out.exists():
        url = sys.argv[2]; feats = []; off = 0
        while True:
            q = dict(where="1=1", geometry=f"{w},{s},{e},{nn}", geometryType="esriGeometryEnvelope", inSR=4326, outSR=4326, spatialRel="esriSpatialRelIntersects",
                     outFields="*", maxAllowableOffset=0.0005, geometryPrecision=5, resultOffset=off, resultRecordCount=200, f="geojson")
            for k in range(5):
                try:
                    r = requests.get(url + "/query", params=q, timeout=180); j = r.json(); j["features"]; break
                except Exception as x: print("retry", type(x).__name__, flush=True); time.sleep(10 * (k + 1))
            else: sys.exit("BLM server failed")
            feats += j["features"]; print(len(feats), flush=True)
            if len(j["features"]) < 200: break
            off += 200
        out.write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    fs = json.loads(out.read_text(encoding="utf-8"))["features"]; by = {}
    for f in fs:
        if f["geometry"]: by.setdefault(f["properties"].get("ADMIN_AGENCY_CODE"), []).append(shapely.make_valid(shape(f["geometry"])))
    A = km2(region); u = {k: unary_union(v).intersection(region) for k, v in by.items()}
    for k, g in sorted(u.items(), key=lambda t: -km2(t[1])): print("sma", k, f"{100*km2(g)/A:.1f} %")
    fed = unary_union([g for k, g in u.items() if k in {"BLM", "USFS", "NPS", "FWS", "DOD", "USBR", "BOR", "OTHFE", "USACE", "ARS"}])
    print(f"FEDERAL REGION {100*km2(fed)/A:.1f} %")
    for c in CORE: print("federal", CORE[c], f"{100*km2(fed.intersection(cty[c]))/km2(cty[c]):.1f} %")
