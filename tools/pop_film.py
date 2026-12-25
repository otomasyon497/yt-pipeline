"""A picture that says its words when they are spoken: the ground moves slowly, words, arrows and cut-outs pop in on top of it and
stand still (Michigan's opening, 2026-12-25: words painted into a zoomed picture ran out of the frame at the left).

    venv python tools/pop_film.py <slug> <spec.json> [--frame 0.5 --frame 2.0] [--out dir]     # stills first, then without --frame

spec: {"seconds": 3.6, "zoom": [1.0, 1.05], "focus": [0.5, 0.45], "layers": [...], one ground:
  "map": {a cover's spec, tools/cover_pro.py, without words}, "then": {another map spec}, "then_at": 2.1   (cross-fades to the second)
  "picture": "media/x.jpg"  (16:9)      "stage": {"at": [0.4, 0.5], "colour": [210, 105, 40]}  (dark, a warm light behind the object)
layers, drawn in order, "t" = second of the pop (0 or missing: there from the start):
  {"t": 0.8, "words": [...], "words_at": [x, y], "size": 200, "style": "plain"}        {"t": 1.0, "arrow": {...}}   as on a cover
  {"image": "media/x.png", "at": [cx, cy], "width": 0.5, "glow": [230, 120, 50], "grow": 0.02}   a cut-out with a light round it that
                                                                                       comes nearer by so much of its size a second
  {"t": 2.1, "stamp": "NOT WANTED", "at": [cx, cy], "size": 150, "turn": -8}           {"snow": 500}   falling flakes
  {"t": 0.4, "line": "geo/river.geojson", "seconds": 1.3, "colour": [120, 215, 255]}   a line of the map that lights up along its way
Every word must stand inside the safe margin and clear of the other words, otherwise nothing is made.
Writes episodes/<slug>/media/<spec name>.mp4, .json (licence) and .flac (a soft thump under every pop).
"""
import argparse
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cover_pro as cp  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FPS, SIZE = 24, (1920, 1080)
BIG = (2880, 1620)  # the ground is kept larger than the frame: a slow zoom stays sharp and smooth
SAFE = (0.035, 0.045)  # of the frame's width and height: no word nearer to the edge
STATE: dict = {}


def pop(x: float) -> float:
    """0 -> 1 with a small overshoot."""
    x = min(1.0, max(0.0, x))
    return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


def on_both(draw) -> tuple[np.ndarray, np.ndarray]:
    """What `draw(img)` paints, as colour times cover and cover (0-1), found by painting once on black and once on white."""
    both = []
    for shade in (0, 255):
        img = Image.new("RGB", (cp.W * cp.SS, cp.H * cp.SS), (shade,) * 3)
        draw(img)
        both.append(np.asarray(img.resize(SIZE, Image.LANCZOS), np.float32))
    return both[0], np.clip(1 - (both[1] - both[0]).mean(-1) / 255, 0, 1)


def stamp(img: Image.Image, layer: dict) -> None:
    """A rubber stamp: red letters in a red frame, a little worn."""
    k = img.width / 1920
    f = ImageFont.truetype(cp.FONT, round(layer.get("size", 150) * k))
    l, t, r, b = f.getbbox(layer["stamp"])
    pad, line = round(layer.get("size", 150) * 0.26 * k), max(3, round(layer.get("size", 150) * 0.075 * k))
    m = Image.new("L", (r - l + 2 * pad + 2 * line, b - t + 2 * pad + 2 * line), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((line // 2, line // 2, m.width - line // 2 - 1, m.height - line // 2 - 1), radius=pad // 2, outline=255, width=line)
    d.text((pad + line - l, pad + line - t), layer["stamp"], font=f, fill=255)
    worn = np.clip((cp.noise((m.height, m.width), 5 * k, 3, 3) - 0.18) * 9, 0, 1)
    m = Image.fromarray((np.asarray(m, np.float32) * (0.25 + 0.75 * worn)).astype(np.uint8)).rotate(layer.get("turn", -8), Image.BICUBIC, expand=True)
    x, y = round(layer["at"][0] * img.width - m.width / 2), round(layer["at"][1] * img.height - m.height / 2)
    dark = m.filter(ImageFilter.MaxFilter(2 * round(3 * k) + 1)).filter(ImageFilter.GaussianBlur(5 * k))
    img.paste(Image.new("RGB", m.size, (12, 4, 4)), (x + round(3 * k), y + round(5 * k)), dark.point(lambda v: round(v * 0.5)))
    img.paste(Image.new("RGB", m.size, tuple(layer.get("colour", (255, 62, 46)))), (x, y), m)


def cutout(img: Image.Image, layer: dict, folder: Path) -> None:
    """A cut-out with a warm light round it and a shadow under it."""
    pic = Image.open(folder / layer["image"]).convert("RGBA")
    w = round(layer["width"] * img.width)
    pic = pic.resize((w, round(pic.height * w / pic.width)), Image.LANCZOS)
    x, y = round(layer["at"][0] * img.width - pic.width / 2), round(layer["at"][1] * img.height - pic.height / 2)
    k = img.width / 1920
    if layer.get("glow"):
        a = Image.new("L", img.size, 0)
        a.paste(pic.getchannel("A"), (x, y))
        for blur, power in ((46 * k, 0.75), (12 * k, 0.85)):
            img.paste(Image.new("RGB", img.size, tuple(layer["glow"])), (0, 0), a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v, p=power: round(v * p)))
    img.paste(pic.convert("RGB"), (x, y), pic.getchannel("A"))


def flakes(count: int, seed: int = 11) -> dict:
    rng = np.random.default_rng(seed)
    near = rng.random(count) ** 2.2  # 0 far .. 1 near
    return {"x": rng.random(count) * 1.2 - 0.1, "y": rng.random(count), "near": near, "fall": 0.16 + 0.42 * near + rng.random(count) * 0.05,
            "drift": -0.05 - 0.10 * near, "sway": rng.random(count) * 6.28, "size": 2.0 + 13.0 * near ** 1.5}


def snow(img: np.ndarray, f: dict, t: float) -> None:
    h, w = img.shape[:2]
    for x, y, near, fall, drift, sway, size in zip(f["x"], f["y"], f["near"], f["fall"], f["drift"], f["sway"], f["size"]):
        px, py = (x + drift * t + 0.006 * math.sin(sway + 2.2 * t)) % 1.2 - 0.1, (y + fall * t) % 1.12 - 0.06
        r = size * (1.0 + 0.5 * (near > 0.8))
        n = int(r * 2 + 3)
        cx, cy = px * w, py * h
        x0, y0 = int(cx) - n, int(cy) - n
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + 2 * n + 1, w), min(y0 + 2 * n + 1, h)
        if xa >= xb or ya >= yb:
            continue
        yy, xx = np.mgrid[ya:yb, xa:xb]
        soft = 0.35 + 0.5 * near
        a = np.clip((r - np.hypot(xx - cx, yy - cy)) / (r * soft + 0.8) + 0.25, 0, 1) * (0.92 - 0.34 * near)
        img[ya:yb, xa:xb] += (np.array([244.0, 249.0, 255.0]) - img[ya:yb, xa:xb]) * a[..., None]


def path_of(slug: str, layer: dict, view: dict) -> np.ndarray:
    """The line of a GeoJSON file in the ground's pixels, longest part first to last point."""
    d = json.loads((ROOT / "episodes" / slug / layer["line"]).read_text(encoding="utf-8"))
    g = d["features"][0]["geometry"] if "features" in d else d.get("geometry", d)
    parts = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
    pts = np.array(max(parts, key=len), float)[:, :2]
    fr = cp.Frame(view)
    xy = np.array([fr.xy(*p) for p in pts], float)
    return xy * (BIG[0] / (cp.W * cp.SS), BIG[1] / (cp.H * cp.SS))


def light_up(img: Image.Image, pts: np.ndarray, u: float, layer: dict) -> Image.Image:
    """The first part of the line (0-1 of its length), glowing."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    end = s[-1] * u
    k = max(1, int(np.searchsorted(s, end)))
    tip = pts[k - 1] + (pts[min(k, len(pts) - 1)] - pts[k - 1]) * ((end - s[k - 1]) / max(1e-6, s[min(k, len(s) - 1)] - s[k - 1]))
    way = [tuple(p) for p in pts[:k]] + [tuple(tip)]
    width = layer.get("width", 9)
    m = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(m)
    d.line(way, fill=255, width=width, joint="curve")
    x0, y0, x1, y1 = pts[:, 0].min() - 120, pts[:, 1].min() - 120, pts[:, 0].max() + 120, pts[:, 1].max() + 120
    box = (max(0, int(x0)), max(0, int(y0)), min(img.width, int(x1)), min(img.height, int(y1)))
    part = m.crop(box)
    colour = Image.new("RGB", part.size, tuple(layer.get("colour", (120, 215, 255))))
    out = img.copy()
    for blur, power in ((26, 2.2), (9, 1.6)):
        out.paste(colour, box[:2], part.filter(ImageFilter.GaussianBlur(blur)).point(lambda v, p=power: min(255, round(v * p))))
    out.paste(Image.new("RGB", part.size, (236, 250, 255)), box[:2], part.filter(ImageFilter.GaussianBlur(1)))
    r = width * (1.5 + 0.35 * math.sin(end / 60))
    ImageDraw.Draw(out).ellipse((tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r), fill=(255, 255, 255))
    return out


def ground(slug: str, spec: dict) -> list[Image.Image]:
    folder = ROOT / "episodes" / slug
    if "map" in spec:
        return [cp.picture(slug, spec[k], layers=False).resize(BIG, Image.LANCZOS) for k in ("map", "then") if k in spec]
    if "picture" in spec:
        return [Image.open(folder / spec["picture"]).convert("RGB").resize(BIG, Image.LANCZOS)]
    st = spec["stage"]
    yy, xx = np.mgrid[0:BIG[1], 0:BIG[0]].astype(np.float32)
    far = np.hypot((xx / BIG[0] - st["at"][0]) * 1.78, yy / BIG[1] - st["at"][1])
    base = np.array([9.0, 13.0, 24.0]) + np.exp(-(far / st.get("reach", 0.42)) ** 2)[..., None] * np.array(st.get("colour", (210, 105, 40)), np.float32) * st.get("power", 0.55)
    base += (cp.noise(BIG[::-1], 3, 5, 2)[..., None] - 0.5) * 5
    return [Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))]


def region_of(slug: str, spec: dict):
    """A map film's coloured region as a function of time (it hardly moves): words and stamps stay off it."""
    if "map" not in spec or not spec["map"].get("subject"):
        return None
    cp.cover_map.GEO_DIR = ROOT / "episodes" / slug / "geo"
    mask, _ = cp.region(cp.ground(spec["map"]["view"]), spec["map"])
    still = np.asarray(Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8)).resize(SIZE, Image.BILINEAR)) > 127
    return lambda t: still


def layers(slug: str, spec: dict, region=None) -> list[dict]:
    """Every pop layer once, painted at frame size; words checked against the margin, against each other, against the arrows and
    (`region`: second -> mask) against the region the film is about ("over": true on a layer allows it)."""
    folder, out, boxes, wrong, arrows, said = ROOT / "episodes" / slug, [], [], [], [], []
    for n, layer in enumerate(spec.get("layers", [])):
        if "snow" in layer or "line" in layer:
            out.append({**layer, "flakes": flakes(layer["snow"])} if "snow" in layer else layer)
            continue
        what = ((lambda im, a=layer: cp.words(im, a)) if "words" in layer else (lambda im, a=layer["arrow"]: cp.arrow(im, a)) if "arrow" in layer
                else (lambda im, a=layer: stamp(im, a)) if "stamp" in layer else (lambda im, a=layer: cutout(im, a, folder)))
        colour, cover = on_both(what)
        ys, xs = np.where(cover > 0.02)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        if "words" in layer or "stamp" in layer:
            ys, xs = np.where(cover > 0.93)
            b = (xs.min() / SIZE[0], ys.min() / SIZE[1], xs.max() / SIZE[0], ys.max() / SIZE[1])
            name = layer.get("stamp") or " ".join(p["t"] for ln in layer["words"] for p in (ln if isinstance(ln, list) else [ln]))
            if b[0] < SAFE[0] or b[1] < SAFE[1] or b[2] > 1 - SAFE[0] or b[3] > 1 - SAFE[1]:
                wrong.append(f"\"{name}\" stands at {tuple(round(v, 3) for v in b)}: outside the safe margin {SAFE}")
            wrong += [f"\"{name}\" lies on \"{other}\"" for c, other in boxes if b[0] < c[2] and c[0] < b[2] and b[1] < c[3] and c[1] < b[3]]
            boxes.append((b, name))
            said.append((name, layer, cover > 0.5))
        if "arrow" in layer:
            arrows.append(cover > 0.5)
        out.append({"t": layer.get("t", 0), "leave": layer.get("leave"), "at": (int(x0), int(y0)), "grow": layer.get("grow", 0),
                    "colour": colour[y0:y1, x0:x1], "cover": cover[y0:y1, x0:x1]})
    for name, layer, on in said:
        wrong += [f"an arrow lies on \"{name}\"" for ar in arrows if (ar & on).sum() > 0.003 * on.sum()]
        wrong += off_region(name, on, region, (layer.get("t", 0), layer.get("leave") or spec["seconds"]), layer.get("over"))
    if wrong:
        raise SystemExit("not made: " + "; ".join(wrong))
    return out


def off_region(name: str, on: np.ndarray, region, times, allowed=False) -> list[str]:
    """What is wrong when more than 2 % of a word's ink stands on the region the film is about."""
    if region is None or allowed:
        return []
    share = max((region(t) & on).sum() for t in times) / max(1, on.sum())
    return [f"\"{name}\" lies on the region ({share:.0%}); move one of them, or say \"over\": true"] if share > 0.02 else []


def lay(img: np.ndarray, layer: dict, t: float) -> None:
    """One layer at its state of second t, painted into the frame."""
    age = t - (layer["t"] or 0)
    if layer["t"] and age < 0:
        return
    colour, cover, (x, y) = layer["colour"], layer["cover"], layer["at"]
    alpha = 1.0 if not layer["t"] else min(1.0, (age * FPS + 1) / 3)
    if layer.get("leave") is not None:
        alpha *= float(np.clip((layer["leave"] - t) * FPS / 5, 0, 1))
        if alpha <= 0:
            return
    scale = 1.0 if not layer["t"] or age * FPS >= 8 else 0.62 + 0.38 * pop((age * FPS + 1) / 8)
    if layer["grow"]:  # smooth, in fractions of a pixel
        s = scale * (1 + layer["grow"] * max(0.0, age))
        h, w = cover.shape
        m = round(0.5 * max(0.0, s - 1) * max(h, w)) + 2
        way = ((w + 2 * m, h + 2 * m), Image.AFFINE, (1 / s, 0, w / 2 - (w / 2 + m) / s, 0, 1 / s, h / 2 - (h / 2 + m) / s), Image.BICUBIC)
        out = [np.asarray(Image.fromarray(c).transform(*way)) for c in (*np.moveaxis(colour, -1, 0).astype(np.float32).copy(), cover.astype(np.float32))]  # not in 8 bits: rings in the glow
        colour, cover, x, y = np.stack(out[:3], -1), np.clip(out[3], 0, 1), x - m, y - m
    elif abs(scale - 1) > 1e-3:
        h, w = cover.shape
        nw, nh = max(2, round(w * scale)), max(2, round(h * scale))
        both = np.dstack([colour, cover * 255]).clip(0, 255).astype(np.uint8)
        both = np.asarray(Image.fromarray(both, "RGBA").resize((nw, nh), Image.BICUBIC), np.float32) if scale else both
        colour, cover = both[..., :3], both[..., 3] / 255
        x, y = x + (w - nw) // 2, y + (h - nh) // 2
    xa, ya = max(x, 0), max(y, 0)
    xb, yb = min(x + cover.shape[1], SIZE[0]), min(y + cover.shape[0], SIZE[1])
    c, k = colour[ya - y:yb - y, xa - x:xb - x], cover[ya - y:yb - y, xa - x:xb - x, None] * alpha
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - k) + c * alpha


def begin(state: dict) -> None:
    STATE.update(state)


def frame(n: int) -> bytes:
    spec, t = STATE["spec"], n / FPS
    base = STATE["ground"][0]
    if len(STATE["ground"]) > 1:
        u = float(np.clip((t - spec["then_at"]) / spec.get("then_for", 0.25), 0, 1))
        base = Image.blend(base, STATE["ground"][1], u) if u else base
    for layer, pts in STATE["lines"]:
        u = cp.smooth(0, 1, np.array((t - layer.get("t", 0)) / layer.get("seconds", 1.2))) if t > layer.get("t", 0) else 0
        base = light_up(base, pts, float(u), layer) if u > 0.004 else base
    a, b = spec.get("zoom", [1.0, 1.05])
    z = (a + (b - a) * t / spec["seconds"]) * SIZE[0] / BIG[0]
    fx, fy = spec.get("focus", [0.5, 0.5])
    # the focus point keeps its place in the frame while the ground grows round it
    k = 1 / z
    base = base.transform(SIZE, Image.AFFINE, (k, 0, fx * BIG[0] - fx * SIZE[0] * k, 0, k, fy * BIG[1] - fy * SIZE[1] * k), Image.BICUBIC)
    img = np.asarray(base, np.float32).copy()
    for layer in STATE["layers"]:
        if "flakes" in layer:
            snow(img, layer["flakes"], t)
        elif "line" not in layer:
            lay(img, layer, t)
    return np.clip(img, 0, 255).astype(np.uint8).tobytes()


def thumps(spec: dict, rate: int = 48000) -> np.ndarray:
    """A soft low thump under every pop, with a little air before it; the pipeline sets it well under the voice."""
    n = round(spec["seconds"] * rate)
    x, rng = np.zeros(n), np.random.default_rng(5)
    for layer in spec.get("layers", []):
        t0 = layer.get("t", 0)
        if not t0 or "line" in layer or "arrow" in layer:
            continue
        i = round((t0 + 0.05) * rate)
        s = np.arange(min(n - i, round(0.45 * rate))) / rate
        hard = 1.5 if "stamp" in layer else 1.0
        hit = np.sin(2 * math.pi * 62 * s * (1 + 0.6 * np.exp(-s / 0.02))) * np.exp(-s / 0.11) + rng.normal(0, 0.22, len(s)) * np.exp(-s / 0.012)
        x[i:i + len(s)] += hit * hard
    if np.abs(x).max() > 0:
        x *= 0.7 / np.abs(x).max()
    return np.stack([x, x], 1).astype(np.float32)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("spec")
    ap.add_argument("--frame", type=float, action="append", help="a still at this second, for a look before the film")
    ap.add_argument("--out", help="folder for the stills")
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args()
    folder = ROOT / "episodes" / a.slug
    path = folder / a.spec
    spec = json.loads(path.read_text(encoding="utf-8"))
    state = {"spec": spec, "ground": ground(a.slug, spec), "layers": layers(a.slug, spec, region_of(a.slug, spec)),
             "lines": [(y, path_of(a.slug, y, spec["map"]["view"])) for y in spec.get("layers", []) if "line" in y]}
    if a.frame:
        begin(state)
        for t in a.frame:
            out = Path(a.out or ".") / f"{path.stem}_{t:.2f}.jpg"
            Image.frombytes("RGB", SIZE, frame(round(t * FPS))).save(out, quality=90)
            print(out)
        return
    out = folder / "media" / f"{path.stem}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    if any(y.get("t") for y in spec.get("layers", [])):
        sf.write(out.with_suffix(".flac"), thumps(spec), 48000)
    count = round(spec["seconds"] * FPS)
    ff = subprocess.Popen([os.environ.get("FFMPEG", "ffmpeg"), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % SIZE, "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "13", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-vf", "scale=out_color_matrix=bt709", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(a.workers, initializer=begin, initargs=(state,)) as pool:
        for data in pool.map(frame, range(count), chunksize=4):
            ff.stdin.write(data)
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    credit = spec.get("credit", "Relief: AWS Terrain Tiles; colours: NASA Blue Marble; drawn by Ink & Orbit")
    out.with_suffix(".json").write_text(json.dumps({"licence": spec.get("licence", "Public domain"), "credit": credit}), encoding="utf-8")
    print(f"film: {out} ({out.stat().st_size // 1024} KB, {count} frames)")


if __name__ == "__main__":
    main()
