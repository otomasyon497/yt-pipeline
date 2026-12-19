"""BLM Surface Management Agency (national dataset, public domain) inside the Mojave envelope, generalised ~200 m.
Writes .cache/geo/blm_sma_mojave_<layer>.geojson for DOD, BLM, NPS, USFS, USFWS, USBR, other federal, BIA, state."""
import json, sys, time
from pathlib import Path
import requests
ROOT = Path(__file__).resolve().parents[3]; G = ROOT / ".cache/geo"
U = "https://gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_LimitedScale/MapServer/{}/query"
LAYERS = {21: "dod", 22: "blm", 23: "nps", 24: "usfs", 25: "usfw", 26: "usbr", 28: "otherfed", 27: "bia", 29: "state"}
TILES = [f"{x},{y},{x+0.5},{y+0.5}" for x in [i/2 for i in range(-238, -226)] for y in [j/2 for j in range(67, 76)]]
for lid, name in LAYERS.items():
    out = G / f"blm_sma_mojave_{name}.geojson"
    if out.exists() and out.stat().st_size > 1000: print("have", out.name); continue
    feats = []
    for env in TILES:
     off = 0
     while True:
        p = {"where": "1=1", "geometry": env, "geometryType": "esriGeometryEnvelope", "inSR": 4326, "spatialRel": "esriSpatialRelIntersects",
             "outFields": "OBJECTID", "outSR": 4326, "maxAllowableOffset": 0.002, "f": "geojson", "resultOffset": off, "resultRecordCount": 500}
        for t in range(4):
            try:
                r = requests.get(U.format(lid), params=p, timeout=180, headers={"User-Agent": "yt-pipeline map script"}); d = r.json(); break
            except Exception as e:
                print(name, "retry", type(e).__name__); time.sleep(10)
        else: sys.exit(f"{name}: failed")
        if "error" in d: print(name, env, "error", d["error"].get("message")); break
        fs = d.get("features", []); feats += fs; off += len(fs)
        if not fs or not d.get("exceededTransferLimit", d.get("properties", {}).get("exceededTransferLimit", False)) and len(fs) < 500: break
    out.write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    print(name, len(feats), "features", f"{out.stat().st_size/1e6:.1f} MB", flush=True)
