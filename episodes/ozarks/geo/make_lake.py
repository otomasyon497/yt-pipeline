"""The lake that never came: how far the water of the planned dam at Blair Creek (107 feet, Corps of Engineers) would have reached up the Current River.
Own calculation from the heights of the USGS (3DEP, about 25 m): everything above the dam that lies lower than the river at the dam plus 98 feet (a dam is
never filled to its top) and is joined to the river there. Writes blair_lake.geojson, blair_dam.geojson and says how large it is.

    python episodes/ozarks/geo/make_lake.py   (venv python: numpy, scipy, shapely)
"""
import io
import json
from pathlib import Path

import numpy as np
import requests
from PIL import Image
from scipy import ndimage
from shapely.geometry import LineString, Point, box, mapping, shape
from shapely.ops import linemerge, unary_union

HERE = Path(__file__).parent
RAW = HERE.parents[2] / ".cache/geo/ozarks"
RAW.mkdir(parents=True, exist_ok=True)
H = {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
W, S, E, N = -91.80, 37.02, -91.06, 37.50
NX, NY = 2960, 1920  # the window in square degrees (the server widens it otherwise), about 25 m
FEET, POOL = 0.3048, 98


def heights():
    f = RAW / "current_3dep.tif"
    if not f.exists():
        r = requests.get("https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage",
                         params={"bbox": f"{W},{S},{E},{N}", "bboxSR": "4326", "imageSR": "4326", "size": f"{NX},{NY}", "format": "tiff", "pixelType": "F32",
                                 "interpolation": "RSP_BilinearInterpolation", "adjustAspectRatio": "false", "f": "image"}, headers=H, timeout=110)
        r.raise_for_status()
        f.write_bytes(r.content)
    return np.array(Image.open(io.BytesIO(f.read_bytes())), dtype="float32")


def creek():
    f = RAW / "blair.json"
    if not f.exists():
        r = requests.get("https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6/query",
                         params={"where": "gnis_name='Blair Creek'", "outFields": "gnis_name", "geometry": f"{W},{S},{E},{N}", "geometryType": "esriGeometryEnvelope", "inSR": "4326",
                                 "f": "geojson", "outSR": "4326"}, headers=H, timeout=60)
        r.raise_for_status()
        f.write_text(r.text, encoding="utf-8")
    return linemerge(unary_union([shape(x["geometry"]) for x in json.loads(f.read_text(encoding="utf-8"))["features"]]))


def main():
    z = heights()
    river = shape(json.loads((HERE / "current_river.geojson").read_text(encoding="utf-8"))["features"][0]["geometry"])
    b = creek()
    ends = [Point(c) for g in (getattr(b, "geoms", [b])) for c in (g.coords[0], g.coords[-1])]
    mouth = min(ends, key=river.distance)
    d = river.project(mouth)
    here, before, after = river.interpolate(d), river.interpolate(d - 0.004), river.interpolate(d + 0.004)
    px = lambda x, y: (int((x - W) / (E - W) * NX), int((N - y) / (N - S) * NY))
    low = lambda p, r=6: float(np.min(z[max(0, px(p.x, p.y)[1] - r):px(p.x, p.y)[1] + r, max(0, px(p.x, p.y)[0] - r):px(p.x, p.y)[0] + r]))
    a, c = low(river.interpolate(max(0, d - 0.08))), low(river.interpolate(d + 0.08))
    up = -1 if a > c else 1  # which way along the line is upstream
    level = low(here)
    pool = level + POOL * FEET
    # the dam: a wall across the valley, square to the river
    vx, vy = after.x - before.x, (after.y - before.y)
    k = np.cos(np.radians(here.y))
    nx, ny = -vy / k, vx * k
    ln = np.hypot(nx * k, ny)
    nx, ny = nx / ln, ny / ln
    wall = [(here.x + nx * t, here.y + ny * t) for t in np.linspace(-0.03, 0.03, 1500)]
    wet = z < pool
    for x, y in wall:
        i, j = px(x, y)
        wet[max(0, j - 1):j + 2, max(0, i - 1):i + 2] = False
    lab, _ = ndimage.label(wet)
    seed = river.interpolate(d + up * 0.012)
    i, j = px(seed.x, seed.y)
    win = lab[j - 6:j + 7, i - 6:i + 7]
    n = np.bincount(win[win > 0]).argmax()
    lake = lab == n
    assert not (lake[0].any() or lake[-1].any() or lake[:, 0].any() or lake[:, -1].any()), "the lake runs out of the window: the wall leaks"
    dx, dy = (E - W) / NX, (N - S) / NY
    rows = []
    for r in np.where(lake.any(axis=1))[0]:
        e = np.flatnonzero(np.diff(np.concatenate(([0], lake[r].astype(int), [0]))))
        rows += [box(W + s * dx, N - (r + 1) * dy, W + t * dx, N - r * dy) for s, t in zip(e[::2], e[1::2])]
    g = unary_union(rows).buffer(dx * 0.6).buffer(-dx * 0.6).simplify(dx * 0.9)
    acres = lake.sum() * dx * 111320 * np.cos(np.radians(37.25)) * dy * 110950 / 4046.86
    wet_river = river.intersection(g).length
    put = lambda name, geom, label: (HERE / f"{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {
        "name": label, "credit": "own calculation from USGS 3DEP heights"}, "geometry": mapping(geom)}]}), encoding="utf-8", newline="\n")
    put("blair_lake", g, "The planned lake")
    dry = [z[px(*p)[1], px(*p)[0]] >= pool for p in wall]  # from the river outwards to the first dry ground on both sides
    mid = len(wall) // 2
    left = next(i for i in range(mid, -1, -1) if dry[i])
    right = next(i for i in range(mid, len(wall)) if dry[i])
    dam = LineString([wall[left], wall[right]])
    put("blair_dam", dam, "The planned dam")
    print(f"mouth of Blair Creek {mouth.x:.4f},{mouth.y:.4f}; river there {level / FEET:.0f} ft, pool {pool / FEET:.0f} ft; upstream {a / FEET:.0f} ft, downstream {c / FEET:.0f} ft")
    print(f"lake: {acres:,.0f} acres = {acres / 640:.1f} sq mi, bounds {[round(x, 3) for x in g.bounds]}, {g.geom_type}, dam {dam.length * 111 * 0.62:.2f} mi wide (about)")


if __name__ == "__main__":
    main()
