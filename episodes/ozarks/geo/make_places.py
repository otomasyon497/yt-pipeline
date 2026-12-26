"""Outlines and rivers of the film, from public services of the US government (public domain). Raw answers stay in .cache/geo/ozarks.

    python episodes/ozarks/geo/make_places.py   (venv python: shapely)
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from shapely.geometry import mapping, shape
from shapely.ops import linemerge, unary_union

HERE = Path(__file__).parent
RAW = HERE.parents[2] / ".cache/geo/ozarks"
RAW.mkdir(parents=True, exist_ok=True)
H = {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
PAD = "https://services.arcgis.com/v01gqwM5QqNysAAi/arcgis/rest/services/"  # USGS PAD-US 4.1
NPS = "https://services1.arcgis.com/fBc8EJBxQRMcHlei/ArcGIS/rest/services/NPS_Land_Resources_Division_Boundary_and_Tract_Data_Service/FeatureServer/2/query"
NHD = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6/query"
JOBS = {
    "forest": (PAD + "Federal_Fee_Managers_Authoritative_PADUS/FeatureServer/0/query", {"where": "Mang_Name='USFS' AND Des_Tp='NF' AND Unit_Nm IN ('Mark Twain National Forest','Ozark National Forest')", "outFields": "Unit_Nm", "maxAllowableOffset": "0.0015"}),
    "wilderness": (PAD + "PADUS_Protected_Areas_National/FeatureServer/0/query", {"where": "Unit_Nm='Irish Wilderness'", "outFields": "Unit_Nm", "maxAllowableOffset": "0.0006"}),
    "parks": (NPS, {"where": "UNIT_CODE IN ('OZAR','BUFF')", "outFields": "UNIT_CODE,UNIT_NAME", "maxAllowableOffset": "0.001"}),
    "current": (NHD, {"where": "gnis_name='Current River'", "outFields": "gnis_name", "maxAllowableOffset": "0.0008", "geometry": "-92.3,36.0,-90.6,37.8", "geometryType": "esriGeometryEnvelope", "inSR": "4326"}),
    "jacks": (NHD, {"where": "gnis_name='Jacks Fork'", "outFields": "gnis_name", "maxAllowableOffset": "0.0008", "geometry": "-92.3,36.6,-90.9,37.5", "geometryType": "esriGeometryEnvelope", "inSR": "4326"}),
    "buffalo": (NHD, {"where": "gnis_name='Buffalo River'", "outFields": "gnis_name", "maxAllowableOffset": "0.0008", "geometry": "-93.6,35.6,-92.2,36.4", "geometryType": "esriGeometryEnvelope", "inSR": "4326"}),
}


def get(name):
    f = RAW / f"{name}.json"
    if not f.exists():
        url, q = JOBS[name]
        feats, off = [], 0
        while True:
            r = requests.get(url, params={**q, "f": "geojson", "outSR": "4326", "geometryPrecision": "5", "resultOffset": off}, headers=H, timeout=90)
            r.raise_for_status()
            d = r.json()
            if "features" not in d:
                return name, None, json.dumps(d)[:200]
            feats += d["features"]
            if not (d.get("exceededTransferLimit") or d.get("properties", {}).get("exceededTransferLimit")) or not d["features"]:
                break
            off += len(d["features"])
        f.write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
    return name, json.loads(f.read_text(encoding="utf-8"))["features"], ""


def write(name, geom, label, credit):
    (HERE / f"{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": label, "credit": credit}, "geometry": mapping(geom)}]}), encoding="utf-8", newline="\n")
    print(f"{name}: {geom.geom_type}, bounds {[round(x, 2) for x in geom.bounds]}, {(HERE / f'{name}.geojson').stat().st_size // 1024} KB")


def main():
    got = {}
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(lambda n: _safe(n), JOBS):
            name, feats, err = r
            print(name, "->", len(feats) if feats is not None else "FAILED " + err)
            got[name] = feats
    if got["forest"]:
        write("national_forest", unary_union([shape(f["geometry"]).buffer(0) for f in got["forest"]]).buffer(0.004).buffer(-0.004).simplify(0.003), "National forest", "USGS PAD-US 4.1 (public domain)")
    for key, unit in (("forest_mo", "Mark Twain National Forest"), ("forest_ar", "Ozark National Forest")):
        g = [shape(f["geometry"]).buffer(0) for f in got["forest"] or [] if f["properties"]["Unit_Nm"] == unit]
        if g:
            write(key, unary_union(g).buffer(0.004).buffer(-0.004).simplify(0.003), unit, "USGS PAD-US 4.1 (public domain)")
    if got["wilderness"]:
        write("irish_wilderness", unary_union([shape(f["geometry"]).buffer(0) for f in got["wilderness"]]), "Irish Wilderness", "USGS PAD-US 4.1 (public domain)")
    for f in got["parks"] or []:
        c = f["properties"]["UNIT_CODE"]
        write({"OZAR": "riverways", "BUFF": "buffalo_park"}[c], shape(f["geometry"]).buffer(0), f["properties"]["UNIT_NAME"], "National Park Service (public domain)")
    for k, label in (("current", "Current River"), ("jacks", "Jacks Fork"), ("buffalo", "Buffalo River")):
        if got[k]:
            g = linemerge(unary_union([shape(f["geometry"]) for f in got[k]]))
            write(f"{k}_river", g.simplify(0.0008), label, "USGS National Hydrography (public domain)")
    d = json.loads((HERE / "ozark_counties.geojson").read_text(encoding="utf-8"))["features"]
    for area, label in (("Carter, MO", "Carter County"), ("Shannon, MO", "Shannon County"), ("Reynolds, MO", "Reynolds County"), ("Ripley, MO", "Ripley County"), ("Oregon, MO", "Oregon County"), ("Ozark, MO", "Ozark County"), ("Camden, MO", "Camden County"),
                        ("Baxter, AR", "Baxter County"), ("Benton, AR", "Benton County"), ("Newton, AR", "Newton County"), ("Taney, MO", "Taney County")):
        g = [shape(f["geometry"]) for f in d if f["properties"]["area"] == area]
        write("county_" + area.split(",")[0].lower(), g[0], label, "US Census Bureau (public domain)")


def _safe(n):
    try:
        return get(n)
    except Exception as e:  # noqa: BLE001 - reported, the run goes on with the other sources
        return n, None, str(e)[:160]


if __name__ == "__main__":
    sys.exit(main())
