"""Moving pictures made from open satellite data, for film shots with `made` (user, 2026-12-22: "40 years from space" and
"the weather from space").

years: one clear Landsat summer picture a year (30 m, 1984 on), colours matched, cloudy years dropped, with a running year.
storm: the GOES-East weather satellite's true colour picture every 10 minutes (about 1 km), moved smoothly between pictures.
streets: every road of a US county grows outward from its main roads as glowing lines, with a running counter of miles.

The pictures are collected on the PC and committed in assets/made/<name>/ (Planetary Computer refuses GitHub's runners, and
the weather archive forgets after about 90 days); the render only turns them into a clip exactly as long as its shot:
    python pipeline/moving.py <slug>      collect every made picture of an episode, print what was dropped, save a sheet
Landsat: public domain (USGS). GOES: public domain (NOAA), served by NASA GIBS.
"""
import hashlib
import json
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from PIL import Image

import geo
from config import CACHE_DIR, FPS, HEIGHT, ROOT, WIDTH

STORE = ROOT / "assets" / "made"
STEP_MIN = 10  # minutes between two weather pictures
GOES = "GOES-East_ABI_GeoColor"
WMS = "https://gibs.earthdata.nasa.gov/wms/epsg3857/best/wms.cgi"
EARTH = 40075016.68557849
CREDIT = {"years": "Satellite time-lapse: Landsat images courtesy of the U.S. Geological Survey (public domain), via Microsoft Planetary Computer.",
          "storm": "Weather satellite pictures: NOAA GOES-East GeoColor (public domain), via NASA's Global Imagery Browse Services (GIBS).",
          "streets": "Road network: U.S. Census Bureau, TIGER/Line Shapefiles 2025 (public domain)."}
HAZY = 1.75  # a year this many times farther from the usual picture than the middle year is hazy, snowy or overcast
CLOUD = 0.0005  # share of the view under white blobs that no neighbouring year shows: clouds
FADE = 4  # frames one year takes to turn into the next
FIRST, LAST = 0.5, 1.2  # extra seconds on the first and the last year


def box_of(view) -> tuple[float, float, float, float]:
    w = view.span / 360
    h = w * HEIGHT / WIDTH
    x, y = float(geo.mx(view.lon)), float(geo.my(view.lat))
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2


def folder(m) -> Path:
    what = [m.kind, m.view.lon, m.view.lat, m.view.span] + {"years": [m.years, list(m.season)], "storm": [m.start, m.hours], "streets": [m.county] + (["public"] if m.public else [])}[m.kind]
    return STORE / f"{m.kind}_{m.view.lat:.2f}_{m.view.lon:.2f}_{hashlib.sha1(json.dumps(what).encode()).hexdigest()[:8]}"


# ---------------------------------------------------------------- collecting (on the PC)

def _landsat_year(args) -> tuple[int, list | None, str]:
    y, box, season, out = args
    import landsat
    try:
        r = landsat.mosaic(box, WIDTH, Path(out), f"{y}-{season[0]}/{y}-{season[1]}")
        return y, (r or {}).get("dates"), "" if r else "no single clear day covers the view"
    except Exception as exc:
        return y, None, f"{type(exc).__name__}: {str(exc)[:120]}"


def odd_ones(raw: np.ndarray, fit: np.ndarray) -> list[int]:
    """Indexes of the pictures to leave out: hazy or snowy ones (unlike the usual picture) and cloudy ones (white blobs that
    only that year shows; a growing mine or town stays white the next year). raw, fit: (n, h, w, 3) at a quarter of the size,
    as downloaded and with matched colours. On the test series (Colstrip mine, 22 years) this finds exactly the two bad ones."""
    from PIL import ImageFilter
    n, light = len(fit), fit.mean(-1)
    dev = np.abs(fit - np.median(fit, 0)).mean((1, 2, 3))
    odd = set(np.flatnonzero(dev > HAZY * np.median(dev)).tolist())
    for i in range(n):
        a, b = (1, 2) if i == 0 else (n - 2, n - 3) if i == n - 1 else (i - 1, i + 1)
        only_now = (np.minimum(light[i] - light[a], light[i] - light[b]) > 45) & (raw[i].min(-1) > 150)
        blobs = Image.fromarray((only_now * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7))
        if (np.asarray(blobs) > 0).mean() > CLOUD:
            odd.add(i)
    return sorted(int(i) for i in odd)


def _matched(frames: list[np.ndarray]) -> list[np.ndarray]:
    """One colour balance for all years (each picture's mean and spread per channel set to the series' own)."""
    m, s = np.mean([f.mean((0, 1)) for f in frames], 0), np.mean([f.std((0, 1)) for f in frames], 0)
    return [np.clip((f - f.mean((0, 1))) / np.maximum(f.std((0, 1)), 1) * s * 1.12 + m * 1.08, 0, 255) for f in frames]


def _years(m, dst: Path) -> list[dict]:
    tmp = CACHE_DIR / "made" / dst.name
    tmp.mkdir(parents=True, exist_ok=True)
    jobs = [(y, box_of(m.view), tuple(m.season), str(tmp / f"{y}.webp")) for y in m.years]
    with ProcessPoolExecutor(4) as ex:
        got = [r for r in ex.map(_landsat_year, jobs)]
    for y, dates, why in got:
        if not dates:
            print(f"  made years: {y} left out: {why}")
    ok = [(y, dates[0]) for y, dates, _ in got if dates]
    frames = [np.asarray(Image.open(tmp / f"{y}.webp").convert("RGB"), np.float32) for y, _ in ok]
    while len(frames) >= 6:  # the worst go first: a white picture shifts the colours of all the others
        fit = _matched(frames)
        odd = odd_ones(np.stack([f[::4, ::4] for f in frames]), np.stack([f[::4, ::4] for f in fit]))
        if not odd:
            break
        print("  made years: " + ", ".join(ok[i][1] for i in odd) + " left out: cloudy, hazy or snowy")
        ok = [o for i, o in enumerate(ok) if i not in odd]
        frames = [f for i, f in enumerate(frames) if i not in odd]
    if len(frames) < 6:
        raise RuntimeError(f"made years: only {len(frames)} clear years in this view; widen 'season' or add years")
    for (y, _), f in zip(ok, fit):
        Image.fromarray(f.astype(np.uint8)).save(dst / f"{y}.webp", "WEBP", quality=90, method=5)
    return [{"file": f"{y}.webp", "text": str(y), "day": day} for y, day in ok]


def _storm(m, dst: Path) -> list[dict]:
    import requests
    x0, y0, x1, y1 = box_of(m.view)
    bbox = ",".join(f"{v:.1f}" for v in ((x0 - .5) * EARTH, (.5 - y1) * EARTH, (x1 - .5) * EARTH, (.5 - y0) * EARTH))
    t0 = datetime.fromisoformat(m.start)
    times = [t0 + timedelta(minutes=STEP_MIN * i) for i in range(int(m.hours * 60 / STEP_MIN) + 1)]

    def one(t: datetime):
        q = {"SERVICE": "WMS", "REQUEST": "GetMap", "VERSION": "1.3.0", "LAYERS": GOES, "CRS": "EPSG:3857", "BBOX": bbox, "WIDTH": WIDTH,
             "HEIGHT": HEIGHT, "FORMAT": "image/jpeg", "TIME": t.strftime("%Y-%m-%dT%H:%M:00Z")}
        for attempt in range(4):
            try:
                r = requests.get(WMS, params=q, timeout=90)
                if r.content[:2] == b"\xff\xd8":
                    import io
                    im = Image.open(io.BytesIO(r.content)).convert("RGB")
                    return im if np.asarray(im.resize((96, 54))).std() > 6 else None  # an empty picture is one flat colour
            except requests.RequestException:
                pass
        return None

    with ThreadPoolExecutor(6) as ex:
        ims = list(ex.map(one, times))
    out = []
    for t, im in zip(times, ims):
        if im is not None:
            name = t.strftime("%m%d_%H%M.webp")
            im.save(dst / name, "WEBP", quality=88, method=4)
            out.append({"file": name, "text": t.strftime("%Y-%m-%dT%H:%M"), "day": t.strftime("%Y-%m-%d")})
    if len(out) < 0.85 * len(times):
        raise RuntimeError(f"made storm: only {len(out)} of {len(times)} pictures (the archive holds about 90 days)")
    gap = max((datetime.fromisoformat(b["text"]) - datetime.fromisoformat(a["text"])).seconds / 60 for a, b in zip(out, out[1:]))
    if gap > 3 * STEP_MIN:
        raise RuntimeError(f"made storm: {gap:.0f} minutes without a picture; choose another start")
    return out


TIGER = "https://www2.census.gov/geo/tiger/TIGER2025/ROADS/tl_2025_{}_roads.zip"
MAIN = ("S1100", "S1200")  # interstates, US and state highways: the net grows out of them
PUBLIC = (*MAIN, "S1400", "S1630", "S1640")  # and streets, ramps; not S1500 tracks, S1740 private roads, S1780 car parks


def roads_zip(county: str) -> Path:
    """The Census road file of a county (five-digit FIPS), downloaded once."""
    import urllib.request
    zf = CACHE_DIR / "tiger" / f"tl_2025_{county}_roads.zip"
    if not zf.exists():
        zf.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(TIGER.format(county), timeout=90) as r:
            zf.write_bytes(r.read())
    return zf


def _streets(m, dst: Path) -> list[dict]:
    """Every road of the county once (TIGER lists a road again for each of its names), in the order it is drawn: by the way
    along the roads from the nearest main road. roads.npy holds x0, y0, x1, y1 (0..1 of the frame), miles so far, main or not."""
    import heapq
    import shapefile
    from pyproj import Geod
    seg: dict = {}
    for s in (r for c in m.county.split("+") for r in shapefile.Reader(str(roads_zip(c))).iterShapeRecords()):
        kind = s.record["MTFCC"]
        if m.public and kind not in PUBLIC:
            continue
        main = kind in MAIN
        pts, parts = [(round(x, 6), round(y, 6)) for x, y in s.shape.points], [*s.shape.parts, len(s.shape.points)]
        for i, j in zip(parts, parts[1:]):
            for a, b in zip(pts[i:j], pts[i + 1:j]):
                if a != b:
                    k = (a, b) if a < b else (b, a)
                    seg[k] = seg.get(k, False) or main
    keys = list(seg)
    A = np.array(keys)
    miles = Geod(ellps="WGS84").inv(A[:, 0, 0], A[:, 0, 1], A[:, 1, 0], A[:, 1, 1])[2] / 1609.344
    near: dict = {}
    for (a, b), d in zip(keys, miles):
        near.setdefault(a, []).append((b, d))
        near.setdefault(b, []).append((a, d))
    far = {p: 0.0 for k in keys if seg[k] for p in k}
    todo = [(0.0, p) for p in far]
    done = set()
    while True:
        heapq.heapify(todo)
        while todo:
            d, p = heapq.heappop(todo)
            if p in done:
                continue
            done.add(p)
            for q, w in near[p]:
                if d + w < far.get(q, 1e9):
                    far[q] = d + w
                    heapq.heappush(todo, (d + w, q))
        rest = [p for p in near if p not in done]
        if not rest:
            break
        # A net of its own: it starts where it comes closest to the roads already drawn.
        D = np.array(list(done))
        R = np.array(rest[:: max(1, len(rest) // 400)])
        g = np.hypot((R[:, None, 0] - D[None, :, 0]) * np.cos(np.radians(m.view.lat)), R[:, None, 1] - D[None, :, 1])
        i, j = np.unravel_index(np.argmin(g), g.shape)
        p = tuple(R[i])
        far[p] = far[tuple(D[j])] + g[i, j] * 69
        todo = [(far[p], p)]
    reach = np.array([min(far[a], far[b]) for a, b in keys])
    order = np.argsort(reach, kind="stable")
    x0, y0, x1, y1 = box_of(m.view)
    xy = np.stack([(geo.mx(A[..., 0]) - x0) / (x1 - x0), (geo.my(A[..., 1]) - y0) / (y1 - y0)], -1)
    away = np.array([far[a] > far[b] for a, b in keys])
    xy[away] = xy[away][:, ::-1]  # each piece is drawn away from the main road
    out = np.column_stack([xy.reshape(-1, 4)[order], np.cumsum(miles[order]), np.array([seg[k] for k in keys])[order]])
    np.save(dst / "roads.npy", out.astype(np.float32))
    return [{"file": "roads.npy", "text": f"{round(float(miles.sum())):,} miles", "day": "", "miles": round(float(miles.sum()), 1), "pieces": len(keys)}]


GROUND, ROAD, FRONT = (9, 14, 21), np.array([255, 205, 120], np.float32), np.array([255, 246, 225], np.float32)
GROW = 0.93  # share of the clip in which the net grows; it slows down but never stands still for long


def _draw_streets(src: Path, picture: dict, total: int, enc, last: Path | None = None) -> list[list]:
    """Frames of the growing net; returns the counter steps."""
    from PIL import ImageDraw, ImageFilter
    road = np.load(src / picture["file"])
    S = 2  # drawn at twice the size: fine lines stay clean
    lines, fresh = (Image.new("L", (WIDTH * S, HEIGHT * S)) for _ in range(2))
    pen, new = ImageDraw.Draw(lines), ImageDraw.Draw(fresh)
    P = road[:, :4] * np.array([WIDTH * S, HEIGHT * S] * 2)
    upto, all_miles = road[:, 4], float(road[-1, 4])
    heat, k, counter = np.zeros((HEIGHT, WIDTH), np.float32), 0, []
    ground = np.broadcast_to(np.array(GROUND, np.float32), (HEIGHT, WIDTH, 3))
    for f in range(total):
        u = min(1.0, (f + 1) / (total * GROW))
        u = 0.35 * u + 0.65 * (1 - (1 - u) ** 2)  # fast first, then easing out
        n = int(np.searchsorted(upto, u * all_miles + 1e-3, side="right")) if u < 1 else len(P)
        fresh.paste(0, (0, 0, *fresh.size))
        for a, b, c, d, main in np.column_stack([P[k:n], road[k:n, 5]]):
            w = 7 if main else 3
            pen.line((a, b, c, d), fill=255 if main else 205, width=w)
            new.line((a, b, c, d), fill=255, width=w + 3)
        k = n
        done = float(upto[k - 1]) if k else 0.0
        text = f"{round(done):,}"
        if not counter or counter[-1][1] != text:
            counter.append([f, text])
        heat = np.maximum(heat * 0.87, np.asarray(fresh.reduce(S), np.float32) / 255)
        thin = lines.reduce(S)
        glow = np.asarray(thin.reduce(2).filter(ImageFilter.GaussianBlur(5)).resize((WIDTH, HEIGHT), Image.BILINEAR), np.float32) / 255
        head = np.asarray(Image.fromarray((heat * 255).astype(np.uint8)).reduce(2).filter(ImageFilter.GaussianBlur(4)).resize((WIDTH, HEIGHT), Image.BILINEAR),
                          np.float32) / 255
        a = np.clip(np.asarray(thin, np.float32) / 255, 0, 1)[..., None]
        img = ground * (1 - a) + ROAD * a + ROAD * (glow[..., None] * 0.55) + FRONT * (head[..., None] * 0.9)
        img = np.clip(img, 0, 255).astype(np.uint8)
        if enc is not None:
            enc.stdin.write(img.tobytes())
    if last is not None:
        Image.fromarray(img).save(last, quality=92)
    return counter


def collect(m) -> tuple[Path, list[dict]]:
    """The pictures of a made shot: from assets/made, or fetched now (and to be committed)."""
    dst = folder(m)
    meta = dst / "meta.json"
    if meta.exists():
        return dst, json.loads(meta.read_text(encoding="utf-8"))["pictures"]
    shutil.rmtree(dst, ignore_errors=True)  # a half-finished collection of ours
    dst.mkdir(parents=True)
    pictures = {"years": _years, "storm": _storm, "streets": _streets}[m.kind](m, dst)
    meta.write_text(json.dumps({"kind": m.kind, "view": [m.view.lon, m.view.lat, m.view.span], "credit": CREDIT[m.kind], "pictures": pictures},
                               indent=1), encoding="utf-8")
    size = sum(p.stat().st_size for p in dst.iterdir()) / 1e6
    print(f"  made {m.kind}: {len(pictures)} pictures, {size:.1f} MB in assets/made/{dst.name} (commit them)")
    return dst, pictures


# ---------------------------------------------------------------- the clip

def year_frames(n: int, total: int) -> list[int]:
    """First frame of each of `n` years in a clip of `total` frames: even steps, a little longer on the first and last."""
    a, b = round(FIRST * FPS), round(LAST * FPS)
    if total - a - b < n * (FADE + 1):  # a short shot: no extra hold
        a = b = 0
    step = (total - a - b) / n
    return [0] + [a + round(step * i) for i in range(1, n)]


def _encoder(out: Path):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r",
                             str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", str(out)],
                            stdin=subprocess.PIPE)


def clip(m, seconds: float, out: Path) -> list[list]:
    """Write the clip; returns the running counter as [frame, text] steps (years) or [] (storm)."""
    src, pictures = collect(m)
    total = max(2, round(seconds * FPS))
    out.parent.mkdir(parents=True, exist_ok=True)
    if m.kind == "streets":
        enc = _encoder(out)
        counter = _draw_streets(src, pictures[0], total, enc)
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("made streets: ffmpeg failed")
        return counter
    load = lambda p: np.asarray(Image.open(src / p["file"]).convert("RGB"), np.float32)  # noqa: E731
    if m.kind == "years":
        starts = year_frames(len(pictures), total)
        enc = _encoder(out)
        k, now, after = 0, load(pictures[0]), load(pictures[1])
        for f in range(total):
            while k + 1 < len(starts) and f >= starts[k + 1]:
                k, now = k + 1, after
                after = load(pictures[k + 1]) if k + 1 < len(pictures) else None
            u = (f - (starts[k + 1] - FADE)) / FADE if after is not None else 0  # the last frames of a year turn into the next
            enc.stdin.write((now if u <= 0 else now * (1 - u) + after * u).astype(np.uint8).tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("made years: ffmpeg failed")
        return [[s, p["text"]] for s, p in zip(starts, pictures)]
    # Clouds move between two pictures: ffmpeg follows the motion instead of fading one picture into the next. That takes about
    # ten times the clip's length, so a finished clip is kept in the cache.
    done = CACHE_DIR / "made" / f"{src.name}_{total}.mp4"
    if done.exists():
        shutil.copyfile(done, out)
        return []
    rate = (len(pictures) - 1) / seconds
    listing = out.with_suffix(".txt")
    listing.write_text("".join(f"file '{(src / p['file']).as_posix()}'\nduration {1 / rate:.6f}\n" for p in [*pictures, pictures[-1]]), encoding="utf-8")
    from media import run
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listing, "-vf",
         f"fps={rate:.6f},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,tpad=stop_mode=clone:stop_duration=1,"
         f"format=yuv420p", "-frames:v", total, "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", out])
    listing.unlink()
    done.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(out, done)
    return []


def overlay(m, counter: list[list], episode_dir: Path) -> dict:
    """What Remotion draws over the clip: running counter, outline and marks, in 1920x1080 pixels."""
    x0, y0, x1, y1 = box_of(m.view)
    px = lambda lon, lat: ((float(geo.mx(lon)) - x0) / (x1 - x0) * WIDTH, (float(geo.my(lat)) - y0) / (y1 - y0) * HEIGHT)  # noqa: E731
    paths = []
    if m.outline:
        import maps
        g = maps.prepare_geom(maps.resolve_area(m.outline, episode_dir)[2], None, x1 - x0, True)
        for poly in getattr(g, "geoms", [g]):
            for ring in [poly.exterior, *poly.interiors]:
                pts = [((x - x0) / (x1 - x0) * WIDTH, (y - y0) / (y1 - y0) * HEIGHT) for x, y in np.asarray(ring.coords)[:, :2]]
                paths.append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z")
    marks = [{"text": k.text, "x": round(px(k.lon, k.lat)[0], 1), "y": round(px(k.lon, k.lat)[1], 1)} for k in m.marks]
    for k in marks:
        if not (60 < k["x"] < WIDTH - 60 and 60 < k["y"] < HEIGHT - 60):
            raise ValueError(f"made mark {k['text']!r} lies outside the view")
    return {"counter": counter, "paths": paths, "marks": marks, **({"unit": "MILES OF ROAD"} if m.kind == "streets" else {})}


def sheet(m, out: Path) -> None:
    from PIL import ImageDraw, ImageFont
    src, pictures = collect(m)
    if m.kind == "streets":  # the finished net, large: do the streets read at a glance?
        counter = _draw_streets(src, pictures[0], 48, None, out)
        print(f"  {pictures[0]['pieces']:,} pieces of road, counter ends on {counter[-1][1]} miles")
        return
    if len(pictures) > 24:
        pictures = [pictures[round(i * (len(pictures) - 1) / 23)] for i in range(24)]
    rows = (len(pictures) + 5) // 6
    im = Image.new("RGB", (6 * 320, rows * 180))
    d, font = ImageDraw.Draw(im), ImageFont.truetype(str(ROOT / "tools/assets/BebasNeue-Regular.ttf"), 30)
    for i, p in enumerate(pictures):
        x, y = i % 6 * 320, i // 6 * 180
        im.paste(Image.open(src / p["file"]).convert("RGB").resize((320, 180), Image.LANCZOS), (x, y))
        d.text((x + 8, y + 146), p["day"] if m.kind == "years" else p["text"][5:], font=font, fill="white", stroke_width=3, stroke_fill="black")
    im.save(out, quality=86)


if __name__ == "__main__":
    from schema import Script
    slug = sys.argv[1]
    script = Script.model_validate_json((ROOT / "episodes" / slug / "script.json").read_text(encoding="utf-8"))
    shots = [s for c in script.chapters for p in c.paragraphs for s in p.shots if s.made]
    (ROOT / "build" / slug).mkdir(parents=True, exist_ok=True)
    for i, s in enumerate(shots, 1):
        path = ROOT / "build" / slug / f"made_{i}_{s.made.kind}.jpg"
        sheet(s.made, path)
        print(f"  look at {path}")
