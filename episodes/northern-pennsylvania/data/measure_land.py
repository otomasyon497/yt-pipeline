"""Flat land and public land in the 12 counties of the Pennsylvania Wilds: our own measurements.
Slope: USGS 3DEP at 0.001 deg (same grid as the West Virginia and N. California measurements). Public: USGS PAD-US 4.1 Fee layer."""
import json, sys, time, zipfile
from pathlib import Path
import numpy as np, requests, shapely
from shapely.geometry import shape
from shapely.ops import unary_union, transform
from pyproj import Transformer
ROOT = Path(__file__).resolve().parents[3]; G = ROOT / ".cache/geo"
sys.path.insert(0, str(ROOT / "pipeline")); import dem  # noqa: E402
import shapefile  # noqa: E402  (pyshp)
CORE = {"023": "Cameron", "031": "Clarion", "033": "Clearfield", "035": "Clinton", "047": "Elk", "053": "Forest", "065": "Jefferson",
        "081": "Lycoming", "083": "McKean", "105": "Potter", "117": "Tioga", "123": "Warren"}
EXTRA = {"113": "Sullivan", "071": "Lancaster"}  # Sullivan: next door; Lancaster: the farm county, for scale
z = zipfile.ZipFile(G / "cb_2023_us_county_5m.zip"); n = [x for x in z.namelist() if x.endswith(".shp")][0][:-4]
rd = shapefile.Reader(shp=z.open(n + ".shp"), dbf=z.open(n + ".dbf"), shx=z.open(n + ".shx"))
cty = {r.record["COUNTYFP"]: shapely.make_valid(shape(r.shape.__geo_interface__)) for r in rd.iterShapeRecords() if r.record["STATEFP"] == "42"}
region = unary_union([cty[c] for c in CORE]); w, s, e, nn = region.bounds; print("bounds", region.bounds, flush=True)
alb = Transformer.from_crs(4326, 5070, always_xy=True).transform
km2 = lambda g: transform(alb, g).area / 1e6
what = sys.argv[1] if len(sys.argv) > 1 else "all"
if what in ("all", "slope"):
    res = 0.001
    for label, geoms in (("wilds", [("REGION", region)] + [(CORE[c], cty[c]) for c in CORE] + [("Sullivan", cty["113"])]),
                         ("lancaster", [("Lancaster", cty["071"])])):
        b = unary_union([g for _, g in geoms]).bounds; bb = (b[0] - .01, b[1] - .01, b[2] + .01, b[3] + .01)
        el = dem.fetch(bb, res); sl = dem.slope_deg(el, bb, res)
        lat = np.broadcast_to(np.cos(np.radians(dem.pixel_lats(el, bb, res)))[:, None], el.shape)
        for name, g in geoms:
            m = dem.rasterize(g, el.shape, bb, res) & np.isfinite(el) & np.isfinite(sl); ww = lat[m]; v = sl[m]
            print(f"slope {name}: under 5 deg {100*ww[v<5].sum()/ww.sum():.1f} % | under 2 {100*ww[v<2].sum()/ww.sum():.1f} % | mean {np.average(v,weights=ww):.1f} deg | median elev {np.median(el[m]):.0f} m", flush=True)
if what in ("all", "public"):
    out = G / "padus41_fee_pa_wilds.geojson"
    if not out.exists():
        url = "https://edits.nationalmap.gov/arcgis/rest/services/PAD-US/PAD_US_4_1/MapServer/0"; feats = []; off = 0
        while True:
            q = dict(where="State_Nm='PA'", geometry=f"{w},{s},{e},{nn}", geometryType="esriGeometryEnvelope", inSR=4326, outSR=4326,
                     spatialRel="esriSpatialRelIntersects", outFields="Mang_Type,Mang_Name,Own_Type,Unit_Nm,Des_Tp,GIS_Acres",
                     maxAllowableOffset=0.0003, geometryPrecision=5, resultOffset=off, resultRecordCount=500, f="geojson")
            for k in range(5):
                try:
                    r = requests.get(url + "/query", params=q, timeout=240, headers={"User-Agent": "yt-pipeline research script"}); j = r.json(); j["features"]; break
                except Exception as x: print("retry", type(x).__name__, flush=True); time.sleep(10 * (k + 1))
            else: sys.exit("PAD-US server failed")
            feats += j["features"]; print(len(feats), flush=True)
            if len(j["features"]) < 500: break
            off += 500
        out.write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    fs = json.loads(out.read_text(encoding="utf-8"))["features"]; by = {}
    for f in fs:
        if f["geometry"]:
            p = f["properties"]; k = (p.get("Mang_Type"), p.get("Des_Tp"), p.get("Mang_Name"))
            by.setdefault(k, []).append(shapely.make_valid(shape(f["geometry"])).buffer(0))
    A = km2(region); u = {k: unary_union(v).intersection(region) for k, v in by.items()}
    for k, g in sorted(u.items(), key=lambda t: -km2(t[1]))[:15]: print("padus", k, f"{100*km2(g)/A:.2f} %  {km2(g)*247.105:,.0f} acres")
    pub = unary_union([g for k, g in u.items() if k[0] in ("FED", "STAT", "LOC")])
    print(f"PUBLIC (fed + state + local) REGION {100*km2(pub)/A:.1f} % of {A*0.386102:,.0f} sq mi")
    for c in CORE: print("public", CORE[c], f"{100*km2(pub.intersection(cty[c]))/km2(cty[c]):.1f} %")
