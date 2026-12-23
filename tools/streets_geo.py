"""The streets around a close view, cut out of the Census road file: lines for a map step's `streets` (schema.Streets).

    venv python tools/streets_geo.py <county FIPS> <lon,lat,span> episodes/<slug>/geo/<name>.geojson [--seen 2023-01-01/2023-12-31]

--seen keeps only the streets that the aerial photograph of those dates shows: the file also lists roads that were drawn on a plan
and never graded, and a line of light over untouched ground is a false one (San Luis Valley, 2026-12-23).

Every street once (the file lists a road again for each of its names), joined into long lines, out to 1.6 times the view so that
the net runs past the frame's edge like the roads on the photograph. U.S. Census Bureau, TIGER/Line 2025: public domain.
"""
import json
import math
import sys
from pathlib import Path

import shapefile
from shapely.geometry import LineString, box, mapping
from shapely.ops import linemerge, unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import moving  # noqa: E402

GROW = 1.6
SEEN = 5.0  # a dirt road is this much lighter than the ground beside it (0-255), in the middle of its length


def seen(lines: list, frame, window: str) -> list:
    """The lines that lie on a light strip of the photograph (looked for up to about 8 m to either side)."""
    import numpy as np
    from PIL import Image

    import geo
    import naip
    Image.MAX_IMAGE_PIXELS = None
    lon0, lat0, lon1, lat1 = frame.bounds
    bx = (float(geo.mx(lon0)), float(geo.my(lat1)), float(geo.mx(lon1)), float(geo.my(lat0)))
    pic = ROOT / "build" / "streets_seen.webp"
    pic.parent.mkdir(exist_ok=True)
    if not naip.mosaic(bx, 6000, pic, None, window=window):
        raise SystemExit("no aerial photograph of these dates")
    a = np.asarray(Image.open(pic).convert("L"), dtype=np.float32)
    h, w = a.shape
    metre = (lon1 - lon0) * 111320 * math.cos(math.radians((lat0 + lat1) / 2)) / w  # metres a pixel
    keep, scores = [], []
    for g in lines:
        n = max(6, int(g.length * 111320 / 6))
        at = [g.interpolate(k / n, normalized=True) for k in range(n + 1)]
        x = (geo.mx(np.array([p.x for p in at])) - bx[0]) / (bx[2] - bx[0]) * w
        y = (geo.my(np.array([p.y for p in at])) - bx[1]) / (bx[3] - bx[1]) * h
        dx, dy = np.gradient(x), np.gradient(y)
        size = np.maximum(np.hypot(dx, dy), 1e-6)
        off = np.arange(-26, 26.5, 1.0) / metre  # metres to the side
        sx = np.clip(np.round(x[:, None] - dy[:, None] / size[:, None] * off), 0, w - 1).astype(int)
        sy = np.clip(np.round(y[:, None] + dx[:, None] / size[:, None] * off), 0, h - 1).astype(int)
        strip = np.median(a[sy, sx], axis=0)  # the middle value along the road at every distance to the side
        near = np.abs(np.arange(-26, 26.5, 1.0)) <= 8
        score = float(strip[near].max() - np.median(strip[~near]))
        scores.append(score)
        if score >= SEEN:
            keep.append(g)
    print(f"seen on the photograph: {len(keep)} of {len(lines)}; lightness " + " ".join(f"{v:.0f}" for v in np.percentile(scores, [5, 25, 50, 75, 95])))
    return keep


def main(county: str, view: str, out: str, window: str | None = None) -> None:
    lon, lat, span = (float(v) for v in view.split(","))
    w, h = span * GROW / 2, span * GROW / 2 * 9 / 16 * math.cos(math.radians(lat))
    frame = box(lon - w, lat - h, lon + w, lat + h)
    pieces = []
    for s in shapefile.Reader(str(moving.roads_zip(county))).iterShapes():
        x0, y0, x1, y1 = s.bbox
        if x1 < frame.bounds[0] or x0 > frame.bounds[2] or y1 < frame.bounds[1] or y0 > frame.bounds[3]:
            continue
        for i, j in zip(s.parts, [*s.parts[1:], len(s.points)]):
            if j - i > 1:
                pieces.append(LineString([(round(x, 6), round(y, 6)) for x, y in s.points[i:j]]).intersection(frame))
    net = unary_union([p for p in pieces if not p.is_empty])
    net = linemerge(net) if net.geom_type == "MultiLineString" else net
    lines = [g.simplify(0.000004) for g in getattr(net, "geoms", [net]) if g.length > span / 400]
    if window:
        lines = seen(lines, frame, window)
    Path(out).write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {}, "geometry": {"type": "LineString", "coordinates": [[round(x, 6), round(y, 6)] for x, y in g.coords]}}
        for g in lines]}), encoding="utf-8")
    print(f"{len(lines)} streets, {sum(len(g.coords) for g in lines)} points -> {out}")


if __name__ == "__main__":
    if len(sys.argv) not in (4, 6) or (len(sys.argv) == 6 and sys.argv[4] != "--seen"):
        raise SystemExit(__doc__)
    main(*sys.argv[1:4], *sys.argv[5:])
