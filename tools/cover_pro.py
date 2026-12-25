"""Covers in the grammar of the videos that broke out (2026-12-25; the user: "rakip kanalların fotoğraflarını baz alarak
daha dikkat çekici"): strong shaded relief, the region burning red with a white-hot border, a huge arrow, three or four
words in torn paper or black boxes, and, where a free old photograph of that very place exists, its people looking at you.

    %USERPROFILE%\\.yt-pipeline\\venv\\Scripts\\python.exe tools/cover_pro.py <slug> <spec.json> [--out x.jpg]

Everything is ours or free: heights from the AWS terrain tiles (USGS 3DEP and others), colours from NASA's Blue Marble,
borders from Natural Earth, photographs in the public domain. Never a rival's picture, words or layout copied one to one.

spec.json (paths of shapes and cut-outs are relative to episodes/<slug>/):
    {"view": {"lon": -87.0, "lat": 46.0, "span": 12.0},          # span = degrees of longitude across the picture
     "subject": [{"file": "up.geojson"}], "clip": "land",         # as tools/cover_map.py
     "mode": "glow" | "slab",                                     # the region lit on the map, or lifted out of it
     "dim": 0.0,                                                  # 0..1: how far the ground around the region sinks back
     "tilt": {"squeeze": 0.72, "turn": -6, "lift": 120, "at": [0.5, 0.5], "scale": 1.0},   # slab only
     "people": {"file": "covers-new/x.png", "height": 700, "at": [0, 24], "flip": false},   # RGBA cut-out, px at 1280 x 720
     "words": [{"t": "WHO GOT", "c": "white"}, {"t": "RICH?", "c": "red"}],
     "style": "paper" | "box" | "plain", "words_at": [0.5, 0.05], "size": 120, "turn": -3,
     "arrow": {"from": [0.7, 0.36], "to": [0.72, 0.6], "bend": 0.3, "color": "white", "width": 30}}
"""
import argparse
import json
import math
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "tools"))
import cover_map  # noqa: E402
import dem  # noqa: E402
import geo  # noqa: E402
import gibs  # noqa: E402

W, H, SS = 1280, 720, 2
FONT = str(ROOT / "tools" / "assets" / "Anton-Regular.ttf")
INK = (9, 9, 12)
COLOURS = {"white": (255, 255, 255), "red": (235, 22, 18), "yellow": (255, 221, 20), "black": INK, "copper": (255, 150, 60)}
VIDEOS = Path.home() / "Videos" / "yt-pipeline"
CACHE = ROOT / ".cache" / "made" / "cover_pro"


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(shape, cell, seed, octaves=4):
    """Soft fractal noise in 0..1."""
    rng = np.random.default_rng(seed)
    out, amp, total = np.zeros(shape, np.float32), 1.0, 0.0
    for k in range(octaves):
        c = max(2, cell / 2 ** k)
        g = rng.random((int(shape[0] / c) + 3, int(shape[1] / c) + 3)).astype(np.float32)
        big = np.asarray(Image.fromarray(g).resize((shape[1], shape[0]), Image.BICUBIC, box=(1, 1, 1 + shape[1] / c, 1 + shape[0] / c)))
        out += amp * big
        total += amp
        amp *= 0.5
    return np.clip(out / total, 0, 1)


class Frame(cover_map.Frame):
    """cover_map's window, or a larger one ("size": [w, h] in drawing pixels) for a map that is tilted afterwards."""

    def __init__(self, view: dict):
        super().__init__(view)
        if "size" in view:
            self.w, self.h = view["size"]
            cx, cy, half = float(geo.mx(view["lon"])), float(geo.my(view["lat"])), view["span"] / 720
            self.box = (cx - half, cy - half * self.h / self.w, cx + half, cy + half * self.h / self.w)
            lon0, lat1 = geo.unmerc(self.box[0], self.box[1])
            lon1, lat0 = geo.unmerc(self.box[2], self.box[3])
            self.lonlat = shapely.box(lon0 - 0.5, lat0 - 0.5, lon1 + 0.5, lat1 + 0.5)
            self.km_per_px = view["span"] * 111.32 * math.cos(math.radians(view["lat"])) / self.w


# ---------------------------------------------------------------- the ground

def _tile(t: tuple[int, int, int]) -> np.ndarray:
    """One height tile, kept on disk: a slow evening costs its download only once."""
    path = CACHE / "tiles" / ("%d_%d_%d.npy" % t)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        np.save(path, dem._terrarium_tile(*t).astype(np.float32))
    return np.load(path)


def heights(frame) -> np.ndarray:
    """Heights on the picture's grid, from the zoom nearest to it (the tiles are Web Mercator too), twelve tiles at a time."""
    x0, y0, x1, y1 = frame.box
    zoom = max(0, round(math.log2(frame.w / 256 / (x1 - x0))))
    n = 2 ** zoom
    xs, ys = range(int(x0 * n), int(x1 * n) + 1), range(int(y0 * n), int(y1 * n) + 1)
    with ThreadPoolExecutor(12) as pool:
        parts = list(pool.map(_tile, [(zoom, x, y) for y in ys for x in xs]))
    big = np.vstack([np.hstack(parts[k * len(xs):(k + 1) * len(xs)]) for k in range(len(ys))])
    box = tuple(v * 256 for v in (x0 * n - xs[0], y0 * n - ys[0], x1 * n - xs[0], y1 * n - ys[0]))
    return np.asarray(Image.fromarray(big).resize((frame.w, frame.h), Image.BICUBIC, box=box), np.float32).copy()


def ground(view: dict) -> dict:
    """Height light, satellite colour and masks for one view (cached: the network part takes a minute)."""
    frame = Frame(view)
    CACHE.mkdir(parents=True, exist_ok=True)
    key = f"{view['lon']:.3f}_{view['lat']:.3f}_{view['span']:.3f}_{frame.w}x{frame.h}"
    path = CACHE / f"{key}.npz"
    if path.exists():
        d = np.load(path)
        z, sat = d["z"], d["sat"]
    else:
        z = heights(frame)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "day.webp"
            gibs.backdrop("day", frame.box, frame.w, out, feather=False)
            sat = np.asarray(Image.open(out).convert("RGB").resize((frame.w, frame.h), Image.LANCZOS), np.uint8)
        np.savez_compressed(path, z=z, sat=sat)
    land = shapely.union_all([g for _, g in geo.ne_geoms("ne_10m_land")]).intersection(frame.lonlat)
    lakes = shapely.union_all([g for p, g in geo.ne_geoms("ne_10m_lakes") if g.intersects(frame.lonlat)
                               and g.area > (frame.km_per_px * 9 / 111.32) ** 2])
    land = land.difference(lakes)
    return {"frame": frame, "z": z, "sat": sat, "land": land, "land_mask": np.asarray(frame.mask(land), np.float32) / 255}


def light(z: np.ndarray, land: np.ndarray, strength: float = 1.0) -> np.ndarray:
    """Relief that reads at feed size: hillshade from two suns plus the local texture of the ground, both scaled to the
    view's own relief (the Upper Peninsula rises 400 m, the Rockies 3,000: both have to look like mountains)."""
    z = ndi.gaussian_filter(np.nan_to_num(z), 1.2)
    out = np.zeros_like(z)
    for sigma, weight in ((0.0, 0.55), (4.0, 0.45)):
        s = ndi.gaussian_filter(z, sigma) if sigma else z
        gy, gx = np.gradient(s)
        scale = np.percentile(np.hypot(gx, gy)[land > 0.5], 90) + 1e-6
        gx, gy = gx / scale * 0.9, gy / scale * 0.9
        n = np.sqrt(gx * gx + gy * gy + 1)
        for az, w in ((315, 0.75), (20, 0.25)):
            a, alt = math.radians(az), math.radians(38)
            d = (-gx * math.cos(alt) * math.sin(a) + gy * math.cos(alt) * math.cos(a) + math.sin(alt)) / n
            out += weight * w * np.clip(d, 0, None) / math.sin(alt)
    hp = z - ndi.gaussian_filter(z, 9)
    std = np.sqrt(ndi.gaussian_filter(hp * hp, 40)) + 0.6
    return np.clip(1 + ((out - 1) * 0.85 + np.clip(hp / std, -2, 2) * 0.10) * strength, 0.18, 2.1)


def paint_ground(g: dict) -> np.ndarray:
    """Vivid land over deep water that lightens towards the shore."""
    z, land = g["z"], g["land_mask"]
    lit = light(z, land)
    sat = (g["sat"].astype(np.float32) / 255) ** 0.55
    grey = sat.mean(-1, keepdims=True)
    sat = np.clip(grey + (sat - grey) * 1.9, 0, 1) * np.asarray((1.02, 1.08, 0.66), np.float32)
    zz = np.where(land > 0.5, z, np.nan)
    lo, hi = np.nanpercentile(zz, 3), np.nanpercentile(zz, 98)
    t = np.clip((z - lo) / max(hi - lo, 1), 0, 1)[..., None]
    ramp = np.asarray((0.16, 0.42, 0.10), np.float32) * (1 - t) + np.asarray((0.66, 0.60, 0.26), np.float32) * t
    col = (sat * 0.55 + ramp * 0.45) * lit[..., None]
    col = np.clip(col, 0, 1.2)
    # water
    wet = 1 - land
    d = ndi.distance_transform_edt(land < 0.5) / SS
    shore = np.exp(-d / 9.0)[..., None]
    deep = np.exp(-d / 120.0)[..., None]
    n = noise(z.shape, 260, 5)[..., None]
    water = np.asarray((0.015, 0.075, 0.23), np.float32) * (1 - deep) + np.asarray((0.03, 0.22, 0.52), np.float32) * deep
    water = water * (0.8 + 0.4 * n) + np.asarray((0.25, 0.62, 0.80), np.float32) * shore * 0.55
    m = land[..., None]
    g["lit"] = lit
    return (col * m + water * wet[..., None]).astype(np.float32)


def sink(img: np.ndarray, dim: float) -> np.ndarray:
    """The ground steps back, darker and cooler, so that the region or the people stand in front of it."""
    grey = img.mean(-1, keepdims=True)
    return img * (1 - dim) + (grey * 0.55 + img * 0.45) * np.asarray((0.42, 0.50, 0.66), np.float32) * dim if dim else img


def keep_hue(img: np.ndarray) -> np.ndarray:
    """Light above white stays copper instead of turning yellow: scaled back by its strongest channel, a little white in it."""
    m = np.maximum(img.max(-1, keepdims=True), 1.0)
    return img / m + (1 - 1 / m) * 0.22


def borders(img: np.ndarray, g: dict, alpha=0.75) -> np.ndarray:
    frame = g["frame"]
    line = Image.new("L", (frame.w, frame.h), 0)
    d = ImageDraw.Draw(line)
    for layer, width in (("ne_10m_admin_1_states_provinces", 2), ("ne_10m_admin_0_countries", 3)):
        for p, geom in geo.ne_geoms(layer):
            if geom.intersects(frame.lonlat) and (layer.endswith("countries") or p.get("iso_a2") in ("US", "CA", "MX")):
                frame.lines(d, geom.boundary.intersection(g["land"].buffer(-0.01)), 255, width * SS)
    m = np.asarray(line.filter(ImageFilter.GaussianBlur(0.6)), np.float32)[..., None] / 255 * alpha
    return img * (1 - m) + m


def region(g: dict, spec: dict) -> tuple[np.ndarray, object]:
    frame = g["frame"]
    s = shapely.union_all([cover_map.shape_of(i, frame) for i in spec["subject"]])
    if spec.get("clip") == "land":
        s = s.intersection(g["land"])
    s = s.buffer(0.012).buffer(-0.012)
    if spec.get("main"):  # one block: islands far from it would each become a tower of their own
        s = max(getattr(s, "geoms", [s]), key=lambda p: p.area)
    return np.asarray(frame.mask(s).filter(ImageFilter.GaussianBlur(1.0)), np.float32) / 255, s


def burn(img: np.ndarray, mask: np.ndarray, lit: np.ndarray, border: float = 5.0) -> np.ndarray:
    """The region in burning red: its own relief, a hot rim inside, a white border, red light on the ground around it."""
    solid = mask > 0.5
    inside = ndi.distance_transform_edt(solid) / SS
    outside = ndi.distance_transform_edt(~solid) / SS
    t = np.clip((lit - 0.45) / 1.0, 0, 1)[..., None]
    red = np.asarray((0.46, 0.0, 0.01), np.float32) * (1 - t) + np.asarray((1.0, 0.13, 0.07), np.float32) * t
    hot = np.exp(-inside / 16.0)[..., None]
    red = red + np.asarray((0.35, 0.30, 0.06), np.float32) * hot * 0.75
    halo = (np.exp(-outside / 34.0) * (outside > 0))[..., None]
    near = (np.exp(-outside / 9.0) * (outside > 0))[..., None]
    img = img * (1 - 0.35 * halo) + np.asarray((1.0, 0.16, 0.04), np.float32) * halo * 0.62 + np.asarray((1.0, 0.72, 0.45), np.float32) * near * 0.55
    m = mask[..., None]
    img = img * (1 - m) + red * m
    edge = (smooth(border + 1.2, border - 0.6, outside) * (outside > 0) + smooth(1.8, 0.4, inside) * (inside > 0))[..., None]
    return img * (1 - np.clip(edge, 0, 1)) + np.clip(edge, 0, 1)


# ---------------------------------------------------------------- the lifted slab

def warp(a: np.ndarray, m: np.ndarray, size: tuple[int, int], order=1):
    """Resample a picture through the inverse affine m (2x3, output xy -> input xy)."""
    mat = np.array([[m[1, 1], m[1, 0]], [m[0, 1], m[0, 0]]])
    off = np.array([m[1, 2], m[0, 2]])
    if a.ndim == 2:
        return ndi.affine_transform(a, mat, off, output_shape=size, order=order, mode="constant")
    return np.stack([ndi.affine_transform(a[..., k], mat, off, output_shape=size, order=order, mode="nearest") for k in range(a.shape[2])], -1)


def slab(img: np.ndarray, mask: np.ndarray, lit: np.ndarray, top: np.ndarray, tilt: dict) -> np.ndarray:
    """The region pulled out of the tilted map as a thick block of rock: strata, and veins of copper that glow in its sides."""
    h, w = H * SS, W * SS
    ys, xs = np.nonzero(mask > 0.5)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    turn, sq, sc = math.radians(tilt.get("turn", 0)), tilt.get("squeeze", 0.72), tilt.get("scale", 1.0)
    ax, ay = tilt.get("at", (0.5, 0.5))
    fwd = np.array([[sc, 0], [0, sc * sq]]) @ np.array([[math.cos(turn), -math.sin(turn)], [math.sin(turn), math.cos(turn)]])
    inv = np.linalg.inv(fwd)
    c = np.array([cx, cy]) - inv @ np.array([ax * w, ay * h])
    m = np.column_stack([inv, c])
    base = warp(img, m, (h, w))
    mk = np.clip(warp(mask, m, (h, w)), 0, 1)
    tp = warp(top, m, (h, w))
    lift = int(tilt.get("lift", 120) * SS)
    # the hole it came from: dark walls and the light of the metal below
    solid = mk > 0.5
    out = ndi.distance_transform_edt(~solid) / SS
    inn = ndi.distance_transform_edt(solid) / SS
    glow = (np.exp(-out / 60.0) * (out > 0))[..., None]
    base = base * (1 - 0.25 * glow) + np.asarray((1.0, 0.42, 0.08), np.float32) * glow * 0.75
    hole = np.asarray((1.0, 0.50, 0.12), np.float32) * (0.35 + 0.65 * np.exp(-inn / 40.0))[..., None]
    base = base * (1 - mk[..., None]) + hole * mk[..., None]
    # strata and veins: a texture over (height in the block, x)
    n1 = noise((lift + 1, w), 150 * SS, 3, 5)
    n2 = noise((lift + 1, w), 60 * SS, 8, 5)
    n3 = noise((lift + 1, w), 14 * SS, 21, 4)
    hh = np.linspace(0, 1, lift + 1)[:, None]
    bands = 0.5 + 0.5 * np.sin((hh * 9 + n1 * 3.2) * math.pi * 2)
    rock = 0.13 + 0.13 * bands + 0.16 * (n3 - 0.5)
    rock = np.stack([rock * 1.05, rock * 0.86, rock * 0.74], -1).astype(np.float32)
    ridge = 1 - np.abs(2 * n2 - 1)
    ridge2 = 1 - np.abs(2 * noise((lift + 1, w), 38 * SS, 33, 4) - 1)
    vein = np.clip(smooth(0.925, 0.99, ridge) + 0.8 * smooth(0.95, 0.995, ridge2), 0, 1) * (0.55 + 0.75 * smooth(0.35, 0.7, n3))
    keep = smooth(0.02, 0.18, hh) * smooth(1.0, 0.80, hh)
    vein = vein * keep
    spark = (smooth(0.975, 0.999, ridge) + smooth(0.985, 1.0, ridge2)) * smooth(0.52, 0.75, n3) * keep
    soft = ndi.gaussian_filter(mk, 5 * SS)
    gy, gx = np.gradient(soft)
    face = np.clip(0.72 + 0.9 * (-gx) / (np.hypot(gx, gy) + 1e-6) * 0.5 + 0.25 * (-gy) / (np.hypot(gx, gy) + 1e-6), 0.35, 1.35)
    base = base.astype(np.float32)
    canvas, emit = base, np.zeros_like(base)
    yy, xx = np.nonzero(mk > 0.01)  # only the rows and columns the block touches
    r0, r1, c0, c1 = yy.min(), yy.max() + 1, xx.min(), xx.max() + 1
    m0, f0 = mk[r0:r1, c0:c1, None].astype(np.float32), face[r0:r1, c0:c1, None].astype(np.float32)
    warm, fire = np.asarray((0.9, 0.32, 0.06), np.float32), np.asarray((1.0, 0.50, 0.20), np.float32)
    for k in range(0, lift + 1, 2):  # layer k lies k pixels above the hole; two pixels a step is not seen at half size
        top_row = r0 - k
        if top_row < 0:
            break
        t = k / lift
        v = vein[lift - k][None, c0:c1, None].astype(np.float32)
        colour = rock[lift - k][None, c0:c1] * (0.75 + 0.55 * t) * 1.5 * f0 + warm * (math.exp(-t * 4.0) * 0.55)
        part = (slice(top_row, r1 - k), slice(c0, c1))
        canvas[part] += (colour * (1 - v) + fire * 1.05 * v - canvas[part]) * m0
        sp = spark[lift - k][None, c0:c1, None].astype(np.float32)
        canvas[part] += sp * m0 * np.asarray((0.5, 0.62, 0.50), np.float32)
        emit[part] += (fire * (v + 0.5 * sp) - emit[part]) * m0
    lift -= lift % 2
    a = np.zeros_like(mk)
    a[:h - lift] = mk[lift:]
    tt = np.zeros_like(tp)
    tt[:h - lift] = tp[lift:]
    canvas = canvas * (1 - a[..., None]) + tt * a[..., None]
    emit *= (1 - a[..., None])
    bloom = sum(ndi.gaussian_filter(emit, (s * SS, s * SS, 0)) * k for s, k in ((2, 0.8), (9, 0.75), (28, 0.6)))
    canvas = keep_hue(canvas + bloom * np.asarray((1.0, 0.86, 0.60), np.float32))
    solid = a > 0.5
    out, inn = ndi.distance_transform_edt(~solid) / SS, ndi.distance_transform_edt(solid) / SS
    edge = (smooth(3.4, 1.8, out) * (out > 0) + smooth(1.8, 0.4, inn) * (inn > 0))[..., None]
    return canvas * (1 - np.clip(edge, 0, 1)) + np.clip(edge, 0, 1)


# ---------------------------------------------------------------- arrow, words, people

def shadowed(img: Image.Image, layer: Image.Image, dx=9, dy=11, blur=9, power=0.75) -> None:
    a = layer.getchannel("A")
    sh = Image.new("L", img.size, 0)
    sh.paste(a, (dx * SS, dy * SS))
    sh = sh.filter(ImageFilter.GaussianBlur(blur * SS)).point(lambda v: int(v * power))
    img.paste(Image.new("RGB", img.size, (0, 0, 0)), mask=sh)
    img.paste(layer.convert("RGB"), mask=a)


def arrow(img: Image.Image, a: dict) -> None:
    """A thick arrow that swells towards its head, with a dark rim: the eye goes from the words to the place."""
    w, h = img.size
    p0, p2 = np.array(a["from"]) * (w, h), np.array(a["to"]) * (w, h)
    d = p2 - p0
    p1 = (p0 + p2) / 2 + np.array([-d[1], d[0]]) * a.get("bend", 0.3)
    width = a.get("width", 30) * SS
    t = np.linspace(0, 1, 120)[:, None]
    pts = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2
    tan = 2 * (1 - t) * (p1 - p0) + 2 * t * (p2 - p1)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    nor = np.stack([-tan[:, 1], tan[:, 0]], 1)
    length = np.linalg.norm(np.diff(pts, axis=0), axis=1).sum()
    head = width * 2.0
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    k = int(np.searchsorted(s, length - head * 0.86))
    half = (width / 2 * (0.55 + 0.45 * t[:, 0]))[:, None]
    left, right = pts[:k] + nor[:k] * half[:k], pts[:k] - nor[:k] * half[:k]
    base, dirv, nv = pts[k], (p2 - pts[k]) / (np.linalg.norm(p2 - pts[k]) + 1e-6), None
    nv = np.array([-dirv[1], dirv[0]])
    back = p2 - dirv * head
    wing = head * 0.60
    poly = [*map(tuple, left), tuple(back + nv * width * 0.5), tuple(back + nv * wing - dirv * head * 0.10), tuple(p2),
            tuple(back - nv * wing - dirv * head * 0.10), tuple(back - nv * width * 0.5), *map(tuple, right[::-1])]
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    rim = Image.fromarray(((ndi.distance_transform_edt(np.asarray(m) < 128) < 7.5 * SS) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer.paste(Image.new("RGBA", img.size, (*COLOURS[a.get("rim", "black")], 255)), mask=rim)
    layer.paste(Image.new("RGBA", img.size, (*COLOURS[a.get("color", "white")], 255)), mask=m.filter(ImageFilter.GaussianBlur(1)))
    shadowed(img, layer, 7, 9, 7, 0.6)


def words(img: Image.Image, spec: dict) -> None:
    """Three or four words: on torn paper, in black boxes, or plain with a heavy outline."""
    size = spec.get("size", 120) * SS
    style, turn = spec.get("style", "box"), spec.get("turn", 0)
    f = ImageFont.truetype(FONT, round(size * 1.16))
    rows, big = [], ImageDraw.Draw(Image.new("L", (8, 8)))
    for ln in spec["words"]:
        parts = ln if isinstance(ln, list) else [ln]
        k = max(p.get("k", 1.0) for p in parts)
        ff = f if k == 1.0 else ImageFont.truetype(FONT, round(size * 1.16 * k))
        l, tp, r, b = big.textbbox((0, 0), " ".join(p["t"] for p in parts), font=ff)
        rows.append((parts, ff, l, tp, r - l, b - tp))
    px, py, gap = size * 0.22, size * 0.17, size * (0.10 if style != "paper" else 0.16)
    tw, th = max(r[4] for r in rows), sum(r[5] for r in rows) + gap * (len(rows) - 1)
    pad = int(size * 0.7)
    lay = Image.new("RGBA", (int(tw + 2 * px + 2 * pad), int(th + (2 * py if style == "paper" else 2 * py * len(rows)) + 2 * pad)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if style == "paper":  # one torn sheet behind all lines
        x0, y0, x1, y1 = pad, pad, pad + tw + 2 * px, pad + th + 2 * py
        rng = np.random.default_rng(spec.get("seed", 4))

        def side(a, b, n, axis):
            t = np.linspace(0, 1, n)
            j = np.cumsum(rng.normal(0, 1, n))
            j = (j - np.linspace(j[0], j[-1], n)) * size * 0.012 + rng.normal(0, size * 0.012, n)
            p = np.outer(1 - t, a) + np.outer(t, b)
            p[:, axis] += j
            return [tuple(q) for q in p]
        n = int((x1 - x0) / (7 * SS))
        v = int((y1 - y0) / (7 * SS))
        poly = side((x0, y0), (x1, y0), n, 1) + side((x1, y0), (x1, y1), v, 0) + side((x1, y1), (x0, y1), n, 1) + side((x0, y1), (x0, y0), v, 0)
        d.polygon([(p[0] + 4 * SS, p[1] + 3 * SS) for p in poly], fill=(196, 190, 178, 255))
        d.polygon(poly, fill=(250, 248, 242, 255))
        y = y0 + py
        for parts, ff, l, tp, rw, rh in rows:
            x = (x0 + x1) / 2 - rw / 2 if spec.get("align", "center") == "center" else x0 + px
            for p in parts:
                d.text((x - l, y - tp), p["t"], font=ff, fill=COLOURS[{"white": "black"}.get(p.get("c", "black"), p.get("c", "black"))])
                x += d.textlength(p["t"] + " ", font=ff)
            y += rh + gap
    elif style == "box":
        y = pad
        for parts, ff, l, tp, rw, rh in rows:
            fill = COLOURS[parts[0].get("box", "black")]
            d.rectangle((pad, y, pad + rw + 2 * px, y + rh + 2 * py), fill=(*fill, 255))
            x = pad + px
            for p in parts:
                d.text((x - l, y + py - tp), p["t"], font=ff, fill=COLOURS[p.get("c", "white")])
                x += d.textlength(p["t"] + " ", font=ff)
            y += rh + 2 * py + spec.get("gap", 0.0) * size
    else:
        y = pad
        st = int(size * 0.085)
        for parts, ff, l, tp, rw, rh in rows:
            x = pad + px
            for p in parts:
                d.text((x - l, y + py - tp), p["t"], font=ff, fill=COLOURS[p.get("c", "white")], stroke_width=st, stroke_fill=INK)
                x += d.textlength(p["t"] + " ", font=ff)
            y += rh + size * 0.16
    if turn:
        lay = lay.rotate(turn, Image.BICUBIC, expand=True)
    x, y = spec["words_at"][0] * img.width - pad, spec["words_at"][1] * img.height - pad
    full = Image.new("RGBA", img.size, (0, 0, 0, 0))
    full.paste(lay, (int(x), int(y)))
    shadowed(img, full, 8, 10, 8, 0.7)


def people(img: Image.Image, spec: dict, folder: Path) -> None:
    """A cut-out of an old photograph: grain out, contrast and a little copper light in, a white sticker edge around it."""
    p = Image.open(folder / spec["file"]).convert("RGBA")
    if spec.get("flip"):
        p = p.transpose(Image.FLIP_LEFT_RIGHT)
    k = spec["height"] * SS / p.height
    rgb = p.convert("RGB").filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(spec.get("grain", 1.1)))
    rgb = rgb.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
    al = p.getchannel("A").resize(rgb.size, Image.LANCZOS)
    v = np.asarray(rgb, np.float32) / 255
    v = np.clip((v - 0.04) / 0.80, 0, 1) ** spec.get("gamma", 0.78)
    g = v.mean(-1, keepdims=True)
    v = g + (v - g) * spec.get("colour", 1.35)
    v = np.clip(v + (v - ndi.gaussian_filter(v, (5 * SS, 5 * SS, 0))) * 0.55, 0, 1)
    v = v * v * (3 - 2 * v) * 0.45 + v * 0.55
    if spec.get("warm"):  # the red ground lights the side that faces it
        side = np.linspace(0, 1, v.shape[1], dtype=np.float32)[None, :, None] ** 2.2
        v = v * (1 + side * spec["warm"] * np.asarray((0.9, 0.05, -0.25), np.float32)) + side * spec["warm"] * np.asarray((0.10, 0.015, 0.0), np.float32)
    rgb = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8))
    x, y = int(spec["at"][0] * SS), int(spec["at"][1] * SS)
    a = Image.new("L", img.size, 0)
    a.paste(al, (x, y))
    rim = (ndi.distance_transform_edt(np.asarray(a) < 128) < spec.get("rim", 7) * SS)
    rim = Image.fromarray((rim * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer.paste(Image.new("RGBA", img.size, (255, 255, 255, 255)), mask=rim)
    pic = Image.new("RGB", img.size)
    pic.paste(rgb, (x, y))
    layer.paste(pic, mask=a)
    shadowed(img, layer, 12, 8, 16, 0.85)


# ---------------------------------------------------------------- all together

def picture(slug: str, spec: dict, layers: bool = True) -> Image.Image:
    folder = ROOT / "episodes" / slug
    cover_map.GEO_DIR = folder / "geo"
    g = ground(spec["view"])
    bright = paint_ground(g)
    base = sink(bright, spec.get("dim", 0.0))
    mask, _ = region(g, spec)
    if spec.get("mode", "glow") == "slab":
        full = borders(base, g, 0.4)
        top = burn(bright, mask, g["lit"], 0.1) if spec.get("top", "red") == "red" else np.clip(sink(bright, 0.0) * np.asarray((1.12, 1.06, 1.15), np.float32), 0, 1)
        img = slab(full, mask, g["lit"], top, spec.get("tilt", {}))
    else:
        img = burn(borders(base, g, spec.get("borders", 0.75)), mask, g["lit"], spec.get("border", 5.0))
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - spec.get("vignette", 0.45) * smooth(0.55, 1.05, np.hypot((xx / w - 0.5) * 1.5, (yy / h - 0.5) * 1.35))
    img = np.clip(img * v[..., None], 0, 1)
    img = img * img * (3 - 2 * img) * 0.35 + img * 0.65
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if not layers:
        return out
    if spec.get("people"):
        people(out, spec["people"], folder)
    if spec.get("arrow") and not spec["arrow"].get("over"):
        arrow(out, spec["arrow"])
    if spec.get("words"):
        words(out, spec)
    if spec.get("arrow") and spec["arrow"].get("over"):
        arrow(out, spec["arrow"])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("spec", nargs="+")
    ap.add_argument("--out")
    a = ap.parse_args()
    for one in a.spec:
        spec = json.loads((ROOT / "episodes" / a.slug / one).read_text(encoding="utf-8"))
        out = Path(a.out) if a.out else VIDEOS / a.slug / "yeni" / (Path(one).stem + ".jpg")
        out.parent.mkdir(parents=True, exist_ok=True)
        picture(a.slug, spec).resize((W, H), Image.LANCZOS).save(out, "JPEG", quality=93, optimize=True)
        print(f"cover: {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
