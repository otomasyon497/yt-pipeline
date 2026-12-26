"""Same-scale outlines laid beside our places: Massachusetts next to the eleven counties, New York City next to Grandin's pine land.
An outline moved to another latitude is stretched by the ratio of the cosines, so that it covers the same area on the map.

    python episodes/ozarks/geo/make_sizes.py   (venv python: shapely, requests)
"""
import json
import math
from pathlib import Path

import requests
from shapely.affinity import scale, translate
from shapely.geometry import mapping, shape
from shapely.ops import unary_union

HERE = Path(__file__).parent
RAW = HERE.parents[2] / ".cache/geo/ozarks"
H = {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
STATES = "https://tigerweb.geo.census.gov/arcgis/rest/services/Generalized_ACS2023/State_County/MapServer"


def state(name):
    f = RAW / f"state_{name}.json"
    if not f.exists():
        layers = requests.get(STATES, params={"f": "json"}, headers=H, timeout=40).json()["layers"]
        for la in [x["id"] for x in layers if x["name"].startswith("States") or "State" in x["name"]]:
            d = requests.get(f"{STATES}/{la}/query", params={"where": f"BASENAME='{name}'", "outFields": "BASENAME", "f": "geojson", "outSR": "4326", "geometryPrecision": "4"}, headers=H, timeout=60).json()
            if d.get("features"):
                f.write_text(json.dumps(d), encoding="utf-8")
                break
    return unary_union([shape(x["geometry"]) for x in json.loads(f.read_text(encoding="utf-8"))["features"]])


def move(g, lon, lat):
    c = g.centroid
    g = translate(g, lon - c.x, lat - c.y)
    return scale(g, math.cos(math.radians(c.y)) / math.cos(math.radians(lat)), 1, origin=(lon, lat))


def write(name, g, label, credit):
    parts = sorted(getattr(g, "geoms", [g]), key=lambda x: -x.area)
    g = unary_union([p for p in parts if p.area > parts[0].area * 0.004]).simplify(0.003)
    k = 69.0 * 69.17 * math.cos(math.radians(g.centroid.y))
    (HERE / f"{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"name": label, "credit": credit}, "geometry": mapping(g)}]}), encoding="utf-8", newline="\n")
    print(name, f"{g.area * k:,.0f} sq mi", [round(x, 2) for x in g.bounds])


write("mass_here", move(state("Massachusetts"), -87.75, 36.75), "MASSACHUSETTS, SAME SCALE", "US Census Bureau (public domain)")
nyc = shape(json.loads((HERE.parents[1] / "new-jersey-pines/geo/nyc_land.geojson").read_text(encoding="utf-8"))["features"][0]["geometry"])
write("nyc_here", move(nyc, -90.62, 37.18), "NEW YORK CITY, SAME SCALE", "US Census Bureau (public domain)")
