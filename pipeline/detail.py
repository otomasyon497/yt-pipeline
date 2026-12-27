"""What a finished map gets on top: roads and towns, and golden lights at night, one light for every hundred people.

The user, 27 Dec 2026 (Ozarks): a wide map that is one green field says nothing, the maps of the first minutes have to show the towns; and the
golden light of the San Luis road net has to come back. script.json `map_details` names the maps ("c01p01s01": {...}); the data lie in the
episode (tools/map_details.py, tools/census_lights.py), so nothing is fetched here. It stands OUTSIDE maps.py on purpose: that code is part of the
key of every kept map, so a change there makes all of them new."""
from __future__ import annotations

import gzip
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

import geo
from config import FPS, HEIGHT, UI_SCALE, WIDTH

FAR = 24.0  # degrees: wider views (a whole country) get no towns, roads or town names of one region (Detail.tsx fades them out before that)
CLOSE = 4.0  # degrees: narrower views take the close roads and the small towns
STAGES = 14  # the lights come on in so many waves
WIDE_NAMES, CLOSE_NAMES = 130, 105  # px between two names at least


@lru_cache(maxsize=2)
def _data(path: Path) -> dict:
    return json.loads(gzip.decompress(path.read_bytes()))


def _box(cams: list[dict], grow: float) -> tuple[float, float, float, float]:
    b = [(c["x"] - c["w"] * grow / 2, c["y"] - c["w"] * grow * HEIGHT / WIDTH / 2, c["x"] + c["w"] * grow / 2, c["y"] + c["w"] * grow * HEIGHT / WIDTH / 2) for c in cams]
    return min(x[0] for x in b), min(x[1] for x in b), max(x[2] for x in b), max(x[3] for x in b)


def _roads(found: list, cams: list[dict], q: int) -> list[dict]:
    from shapely.geometry import LineString, box
    if not cams:
        return []
    frame, tol, out = box(*_box(cams, 1.12)), min(c["w"] for c in cams) / WIDTH * 0.9, []
    for cls, pts in found:
        a = np.asarray(pts, float)
        ln = LineString(np.column_stack([geo.mx(a[:, 0]), geo.my(a[:, 1])]))
        if not ln.intersects(frame):
            continue
        cut = ln.intersection(frame).simplify(tol)
        for g in getattr(cut, "geoms", [cut]):
            if g.geom_type == "LineString" and g.length > tol * 6:
                out.append({"c": cls, "p": [round(v * q) for xy in g.coords for v in xy]})
    return out


def _dots(towns: list, cams: list[dict], close: bool) -> list[list]:
    if not cams:
        return []
    x0, y0, x1, y1 = _box(cams, 1.04)
    steps = ((10_000, 5.4), (2_000, 4.4), (500, 3.5), (60, 2.7)) if close else ((100_000, 6.0), (25_000, 4.6), (8_000, 3.5), (2_500, 2.6))
    out = []
    for _, _, lon, lat, n in towns:
        x, y, r = float(geo.mx(lon)), float(geo.my(lat)), next((r for least, r in steps if n >= least), None)
        if r and x0 < x < x1 and y0 < y < y1:
            out.append([round(x, 8), round(y, 8), r, int(close)])
    return out


def _names(block: dict, towns: list, spec, times: list[int]) -> list[dict]:
    """The names of the biggest towns of each camera stop, well apart from each other and from everything the story marks."""
    cams, out = block["cams"], []
    first = {n.lower(): i for i, n in enumerate(spec.also)}
    skip = {n.lower() for n in spec.without}
    for i, c in enumerate(cams):
        start = c["start"] + round(c.get("frames", 0) * 0.7)
        end = cams[i + 1]["start"] + 6 if i + 1 < len(cams) else block["frames"] + 1
        if end - start < round(1.2 * FPS) or c["w"] * 360 > FAR:
            continue
        k, close = WIDTH / c["w"], c["w"] * 360 < CLOSE
        x0, y0, x1, y1 = _box([c], 0.86)
        there = [e for e in block["elements"] if e.get("in", 0) < end and e.get("out", 1e9) > start]
        taken = [(e["x"], e["y"]) for e in there if e["kind"] in ("place", "context") and "x" in e]
        said = {str(e.get("label") or e.get("text") or "").split(",")[0].lower() for e in there if e["kind"] in ("place", "context", "highlight")}
        order = sorted(towns, key=lambda t: (first.get(f"{t[0]}, {t[1]}".lower(), 99), -t[4]))
        got = sum(e["kind"] == "context" and e.get("level") == "city" for e in there)
        notes = [(66 if n.note_top else 800, len(n.note) * 19 + 110) for n in spec.nights if n.note and times[n.start] < end and (n.end is None or times[n.end] > start)]
        for name, st, lon, lat, n in order:
            if got >= spec.towns:
                break
            x, y = float(geo.mx(lon)), float(geo.my(lat))
            if not (x0 < x < x1 and y0 < y < y1) or name.lower() in said or f"{name}, {st}".lower() in skip:
                continue
            if any(abs(x - a) * k < (CLOSE_NAMES if close else WIDE_NAMES) * 1.5 * UI_SCALE and abs(y - b) * k < 58 * UI_SCALE for a, b in taken):
                continue
            sx, sy = WIDTH / 2 + (x - c["x"]) * k, HEIGHT / 2 + (y - c["y"]) * k
            if any(top - 40 < sy < top + 84 and sx < right for top, right in notes):  # the words "each light = 100 people" stand there
                continue
            taken.append((x, y)), said.add(name.lower())
            out.append({"kind": "context", "in": start, "out": end, "text": name, "x": round(x, 7), "y": round(y, 7), "level": "city"})
            got += 1
    return out


def _glow(x: np.ndarray, y: np.ndarray, w: int, h: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(the points themselves, their halo, the shine over a city): each light a bright point, many of them together become a city. The halos have a
    ceiling: without it a city was a white blot as wide as a county (first look, 2026-12-27)."""
    from scipy.ndimage import gaussian_filter
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy, img = x - xi, y - yi, np.zeros(w * h, "f4")
    for dx, dy, f in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        ok = (xi + dx >= 0) & (xi + dx < w) & (yi + dy >= 0) & (yi + dy < h)
        img += np.bincount((yi[ok] + dy) * w + xi[ok] + dx, weights=f[ok], minlength=w * h).astype("f4")
    img = img.reshape(h, w)
    blur = lambda sigma: gaussian_filter(img, sigma) * (2 * math.pi * sigma * sigma)
    return blur(0.8) * 0.62, 1 - np.exp(-0.05 * blur(2.6)), 1 - np.exp(-0.006 * blur(9.0))


def _picture(glow: tuple, path: Path) -> None:
    core, halo, shine = glow
    alpha, hot = 1 - np.exp(-1.5 * core - 0.75 * halo - 0.34 * shine), (1 - np.exp(-0.75 * core))[..., None]
    rgb = np.array([255, 148, 34], "f4") * (1 - hot) + np.array([255, 224, 142], "f4") * hot  # amber to pale gold
    Image.fromarray(np.dstack([rgb, alpha * 255]).clip(0, 255).astype("u1"), "RGBA").save(path, "WEBP", quality=88, alpha_quality=92, method=4)


def _lights(block: dict, night, times: list[int], geo_dir: Path, out_dir: Path, stem: str) -> dict:
    when = lambda step, lead=0.0: times[step] - round(lead * FPS)
    start = when(night.start, night.lead)
    end = None if night.end is None else when(night.end, night.end_lead)
    cams = block["cams"]
    seen = [c for i, c in enumerate(cams) if (end is None or c["start"] < end + 40) and (i + 1 == len(cams) or cams[i + 1]["start"] > start - 20)]
    whole, sets = _box(seen, 1.05), []
    for name, step in night.lights.items():
        z = np.load(geo_dir / f"lights_{name}.npz")
        x, y, t = geo.mx(z["lon"].astype(float)), geo.my(z["lat"].astype(float)), z["t"].astype(float)
        m = 0.004 * (whole[2] - whole[0])
        bx = max(whole[0], float(x.min()) - m * 6), max(whole[1], float(y.min()) - m * 6), min(whole[2], float(x.max()) + m * 6), min(whole[3], float(y.max()) + m * 6)
        px = min(2700, round(WIDTH * 1.08 * (bx[2] - bx[0]) / min(c["w"] for c in seen)))
        h, k = round(px * (bx[3] - bx[1]) / (bx[2] - bx[0])), px / (bx[2] - bx[0])
        gap = max(1.0, night.seconds * FPS / STAGES)
        src = []
        for i in range(STAGES):
            part = (t * STAGES).astype(int) == i
            file = f"{stem}_{name}_{i}.webp"
            _picture(_glow((x[part] - bx[0]) * k, (y[part] - bx[1]) * k, px, h), out_dir / file)
            src.append(file)
        first = when(step, night.lead) + (0 if step or night.lead < 0 else 0)
        sets.append({"src": src, "box": [round(v, 9) for v in bx], "px": px, "from": first, "step": round(gap, 2)})
    return {"from": start, "to": end, "note": night.note, "noteAt": max(start + 6, 6), "top": night.note_top, "sets": sets}


def _tan(path: Path) -> None:
    """Bare fields of the satellite ground are pink (a year's median of red soil and dry grass): they become the colour of straw. Woods, water and grey
    towns stay as they are."""
    img = Image.open(path)
    alpha = img.getchannel("A") if img.mode == "RGBA" else None
    a = np.asarray(img.convert("RGB"), "f4") / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pink = np.clip((r - g) / np.maximum(r, 0.05) * 5 - 0.35, 0, 1)  # how far red stands above green
    lum = r * 0.3 + g * 0.59 + b * 0.11
    g2, b2 = g + pink * 0.52 * (r - g), b - pink * np.clip(b - 0.66 * g, 0, 1) * 0.8
    out = np.dstack([r, g2, b2])
    out *= (lum / np.maximum(out[..., 0] * 0.3 + out[..., 1] * 0.59 + out[..., 2] * 0.11, 0.02))[..., None] * (1 + 0.06 * pink[..., None])  # the light stays
    done = Image.fromarray((out.clip(0, 1) * 255).astype("u1"))
    if alpha is not None:
        done.putalpha(alpha)
    done.save(path, "WEBP", quality=88, method=4)


def _clear_ground(block: dict) -> None:
    """The pictures of single days (Sentinel-2) lie over the year's clear composite on views up to 2 degrees: pink fields and small clouds (Ozarks 0:09,
    3:07). They go wherever the composite is sharp enough for every view they serve; aerial photographs (naip) stay."""
    clear = [r for r in block["rasters"] if r.get("source") == "worldcover"]
    days = [r for r in block["rasters"] if r["layer"] == "s2" and not r.get("source")]
    covers = lambda r, b: r["x0"] <= b[0] and r["y0"] <= b[1] and r["x1"] >= b[2] and r["y1"] >= b[3]
    for r in days:
        views = [c for c in block["cams"] if covers(r, _box([c], 1.0))]
        if all(any(covers(k, _box([c], 1.0)) and k["px"] / (k["x1"] - k["x0"]) >= 0.65 * WIDTH / c["w"] for k in clear) for c in views):
            block["rasters"].remove(r)
    # The small cuts of Blue Marble under the close views: a bright green blur in the middle of the clear ground, and the whole picture for a second while the
    # camera flies in (Ozarks 0:08, 0:33). The composite is sharper everywhere it reaches.
    fine = lambda k: k["px"] / (k["x1"] - k["x0"])
    for r in [r for r in block["rasters"] if r["layer"] == "day" and not r.get("source") and r["x1"] - r["x0"] < 0.3]:
        if any(covers(k, (r["x0"], r["y0"], r["x1"], r["y1"])) and fine(k) > fine(r) for k in clear):
            block["rasters"].remove(r)


def add(path: Path, spec, episode_dir: Path, times: list[int], out_dir: Path, stem: str, until: int | None = None) -> None:
    """Writes the extras into the block's file. times: the frame of every step of the block, in order. until: the frame with which the neon end card
    comes over the map; names half hidden behind its frames read as clutter, so they go, and the lights stay clear (endcard.spec `clear`)."""
    block = json.loads(path.read_text(encoding="utf-8"))
    cams, detail = block["cams"], {}
    wide, close = [c for c in cams if CLOSE <= c["w"] * 360 <= FAR], [c for c in cams if c["w"] * 360 < CLOSE]
    if spec.roads or spec.towns:
        d = _data(episode_dir / "geo" / "detail.json.gz")
        if spec.roads:
            detail["roads"] = {"wide": _roads(d["wide"], wide, block["q"]), "close": _roads(d["close"], close, block["q"])}
        if spec.towns:
            detail["dots"] = _dots(d["towns"], wide, False) + _dots(d["towns"], close, True)
            block["elements"] += _names(block, d["towns"], spec, times)
    if spec.drawn:
        detail["drawn"] = True  # MapBlock.tsx: the camera starts where the map before it has arrived
        for e in block["elements"]:
            if e["kind"] in ("highlight", "context") and e["in"] <= 2:
                e["in"] = -90
    if until is not None and spec.nights:
        detail["until"] = until
        for e in block["elements"]:
            if e["kind"] in ("context", "place", "callout"):
                e["out"] = max(e["in"] + 1, min(e["out"], until + 4))
    _clear_ground(block)
    for r in block["rasters"]:
        if r.get("source") == "worldcover":
            _tan(out_dir / r["src"])
    detail["nights"] = [_lights(block, n, times, episode_dir / "geo", out_dir, f"{stem}_n{i}") for i, n in enumerate(spec.nights)]
    block["detail"] = detail
    path.write_text(json.dumps(block, separators=(",", ":")), encoding="utf-8")
    print(f"  {stem}: {len(detail.get('dots', []))} towns, {sum(len(v) for v in detail.get('roads', {}).values())} roads, {len(detail['nights'])} night(s)")
