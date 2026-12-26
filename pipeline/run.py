"""Pipeline orchestrator (long-form, script.json v2).

  python pipeline/run.py prepare    <slug>  # TTS, word timings, media, audio mix, timeline.json, youtube.txt
  (remotion render happens as a separate workflow step)
  python pipeline/run.py thumbnails <slug>  # 3 thumbnail variants (needs the Remotion deps)
  python pipeline/run.py names      <slug>  # before a render: do the maps' names stand still? (1-2 min, no downloads)
  python pipeline/run.py finalize   <slug>  # mux audio, collect final.mp4 + youtube.txt + thumbnails in out/<slug>/
"""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

# The format (16:9 long / 9:16 short) sets frame size and pacing in config.py, which every module below reads at
# import time, so take it from the episode's script.json first. An explicit YTP_FORMAT wins; prepare() checks both agree.
if __name__ == "__main__" and len(sys.argv) > 2:
    _script = Path(__file__).resolve().parent.parent / "episodes" / sys.argv[2] / "script.json"
    if _script.exists():
        os.environ.setdefault("YTP_FORMAT", json.loads(_script.read_text(encoding="utf-8")).get("format", "long"))

import numpy as np
import soundfile as sf

import captions
import cf_images
import commons
import credits
import detail
import devices
import documents
import endcard
import landsat
import locator
LOCATOR_CLOSE = 1.0  # map shots narrower than this (degrees) get a locator inset
LOCATOR_MIN_RUN = 36  # frames: a shorter close stretch gets no inset (it would only blink)
LOCATOR_GAP = 24  # frames: close stretches nearer than this share one inset
import maps
import mapworkers
import media
import music
import archive_media
import backdrop
import moving
import nasa_media
import nps_media
import pexels
import pixabay
import pronounce
import sentinel
import sfx
import thumbnails
import timeline as tl
import tts
import youtube_meta
from config import (BUILD_DIR, DEFAULT_VOICE, FORMAT, FPS, HEIGHT, MAP_STYLE, MAP_STYLES, MUSIC_DIR, OUT_DIR,
                    PACE_SAMPLE_SECONDS, PACE_SPEEDS, PUBLIC_MEDIA, ROOT, SAMPLE_MIN_SECONDS, SAMPLE_VOICES, SHORT,
                    SHORT_MAX_SEC, TTS_SAMPLE_RATE, TTS_SPEED, LONG_MIN_SEC, LONG_MAX_SEC, WIDTH, WIPE_CLEAR_SEC)
from schema import load_script

_timings: dict[str, float] = {}


def _locator_windows(cams: list[dict], frames: int) -> list[tuple[int, int, float, float]]:
    """Stretches of a map block where its camera (as the renderer moves it) is narrower than LOCATOR_CLOSE degrees:
    (from, to, lon, lat of the view in the middle), at least LOCATOR_MIN_RUN frames long, near ones joined."""
    runs: list[list[int]] = []
    start = None
    for f in range(0, frames + 2, 2):
        close = f < frames and maps.camera_at(cams, f)["w"] * 360 <= LOCATOR_CLOSE
        if close and start is None:
            start = f
        elif not close and start is not None:
            if runs and start - runs[-1][1] < LOCATOR_GAP:
                runs[-1][1] = min(f, frames)
            else:
                runs.append([start, min(f, frames)])
            start = None
    out = []
    for a, b in runs:
        if b - a < LOCATOR_MIN_RUN:
            continue
        c = maps.camera_at(cams, (a + b) / 2)
        lon, lat = maps.geo.unmerc(c["x"], c["y"])
        out.append((a, b, lon, lat))
    return out


@contextmanager
def step(name: str):
    print(f"\n=== {name} ===", flush=True)
    t0 = time.time()
    yield
    _timings[name] = round(time.time() - t0, 1)
    print(f"--- {name}: {_timings[name]}s", flush=True)


def pick_music(setting: str, slug: str) -> Path | None:
    """A track from /music ("auto" picks one if any exist, or name a file); None -> procedural or silence."""
    if setting in ("none", "procedural", "library"):
        return None
    tracks = sorted(p for p in MUSIC_DIR.glob("*") if p.suffix.lower() in {".mp3", ".wav", ".m4a", ".ogg", ".flac"})
    if setting != "auto":
        named = MUSIC_DIR / setting
        return named if named.exists() else None
    if not tracks:
        print("  no tracks in /music -> narration only")
        return None
    return tracks[int(hashlib.sha1(slug.encode()).hexdigest(), 16) % len(tracks)]


def stock_clip(src, seconds: float, used_ids: set) -> dict:
    """Pexels first (or as requested); Pixabay as the second source when its key is set."""
    # The requested source first, then the other one if it has nothing relevant (a missing clip should not stop a render).
    order = {"pexels": ["pexels", "pixabay"], "pixabay": ["pixabay", "pexels"], "auto": ["pexels", "pixabay"]}[src.source]
    if "pixabay" in order and not os.environ.get("PIXABAY_API_KEY", "").strip():
        order = [o for o in order if o != "pixabay"] or ["pexels"]
    last_error = None
    for name in order:
        try:
            clip = (pexels if name == "pexels" else pixabay).get_clip(src.query, seconds, used_ids)
            clip.setdefault("source", name)
            return clip
        except RuntimeError as exc:
            last_error = exc
    raise last_error


def reading_order(script) -> list[tuple[int, int, object]]:
    """(chapter index, paragraph index, Paragraph) for every paragraph, in narration order."""
    return [(ci, pi, p) for ci, ch in enumerate(script.chapters) for pi, p in enumerate(ch.paragraphs)]


def voice_samples(script, out_dir: Path) -> None:
    """Render ~10 s of the opening narration with each candidate voice (whole paragraphs, no cut-off words)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    texts = [p.text for _, _, p in reading_order(script)]
    for voice in SAMPLE_VOICES:
        parts, total = [], 0.0
        for k, text in enumerate(texts):
            tmp = out_dir / f"_{voice}_{k}.wav"
            total += tts.synth(text, voice, tmp)[0]
            parts.append(sf.read(tmp, dtype="float32")[0])
            tmp.unlink()
            if total >= SAMPLE_MIN_SECONDS:
                break
        sf.write(out_dir / f"voice_{voice}.wav", np.concatenate(parts), TTS_SAMPLE_RATE, subtype="PCM_16")
        print(f"  sample {voice}: {total:.1f}s")


def pace_samples(script, voice: str, table: dict, out_dir: Path) -> None:
    """The opening narration (whole paragraphs, about PACE_SAMPLE_SECONDS at 1.0) at each speed in PACE_SPEEDS,
    with the episode's paragraph pause, so the pace can be chosen by ear. Words per minute in the file names."""
    from config import PARA_PAUSE
    out_dir.mkdir(parents=True, exist_ok=True)
    texts, total = [], 0.0
    for _, _, p in reading_order(script):
        texts.append(pronounce.apply(p.text, table)[0])
        total += len(p.text.split()) / 2.3  # ~2.3 words/s at 1.0
        if total >= PACE_SAMPLE_SECONDS:
            break
    words = sum(len(t.split()) for t in texts)
    gap = np.zeros(int(PARA_PAUSE * TTS_SAMPLE_RATE), dtype=np.float32)
    for speed in PACE_SPEEDS:
        parts, seconds = [], 0.0
        for k, text in enumerate(texts):
            tmp = out_dir / f"_{k}.wav"
            seconds += tts.synth(text, voice, tmp, speed=speed)[0] + PARA_PAUSE
            parts += [sf.read(tmp, dtype="float32")[0], gap]
            tmp.unlink()
        wpm = words / (seconds / 60)
        sf.write(out_dir / f"pace_{speed:.2f}_{wpm:.0f}wpm.wav", np.concatenate(parts), TTS_SAMPLE_RATE, subtype="PCM_16")
        print(f"  pace {speed:.2f}: {seconds:.1f}s, {wpm:.0f} words/min")


def photos_first(script, units: list[dict]) -> tuple[dict, dict]:
    """Every photo of the episode, prepared before the first map is drawn: ({unit id: "cover" or "contain"}, {unit id: credits}).
    A refused photo used to stop the run after 97 minutes, when the maps were done (Eastern Montana, 2026-12-22); now it does
    in the first minutes, and the message lists them all."""
    fits, credits, refused = {}, {}, []

    def fetch(ref: str):
        return (nasa_media.fetch if ref.lower().startswith("nasa:") else commons.fetch)(ref)

    for u in units:
        src, uid = u["subs"][0]["src"], u["id"]
        if src is not None and src.backdrop:  # the picture behind a text card
            if src.type not in ("stat", "quote", "document", "chart"):
                raise ValueError(f"{uid}: backdrop is for stat, quote and document cards and charts, not for {src.type}")
            path, credit = fetch(src.backdrop)
            fits[uid], credits[uid] = backdrop.make(path, PUBLIC_MEDIA / f"{uid}_back.jpg", src.backdrop_crop), [f"{credit} (cropped, darkened)"]
            if src.type == "chart" and fits[uid] == "side":
                raise ValueError(f"{uid}: a chart needs the whole width: take a landscape picture as its backdrop, or crop it")
            continue
        if src is None or u["kind"] == "map" or src.type not in ("photo", "board"):
            continue
        if src.type == "photo":
            path, credit = fetch(src.photo)
            credits[uid] = [f"{credit} (cropped)" if src.photo_crop else credit]
            try:
                fits[uid] = commons.prepare(path, PUBLIC_MEDIA / f"{uid}.jpg", PUBLIC_MEDIA / f"{uid}_bg.jpg", src.photo,
                                            strict=not script.legacy_length, **commons.options(src, script.photo_upscale))
            except ValueError as exc:
                refused.append(f"{uid}: {exc}")
            continue
        sizes = board_sizes(src.board.panels)
        for k, p in enumerate(src.board.panels):
            path, credit = fetch(p.photo)
            credits.setdefault(uid, []).append(f"{credit} (cropped)")
            try:
                commons.panel(path, PUBLIC_MEDIA / f"{uid}_p{k + 1}.jpg", sizes[k], ref=p.photo, **commons.options(p, script.photo_upscale))
            except ValueError as exc:
                refused.append(f"{uid} panel {k + 1}: {exc}")
    if refused:
        raise ValueError(f"{len(refused)} photo(s) refused: " + " | ".join(refused))
    return fits, credits


def board_sizes(panels) -> list[tuple[int, int]]:
    """The px of every picture on a board: the same for all, or by their own shapes at one height when they have an `aspect` (a fish seen whole).
    Here and not in commons.py: maps.py imports that one, and its code is part of the key of every kept map."""
    if not any(p.aspect for p in panels):
        return [commons.BOARD_PANEL[len(panels)]] * len(panels)
    shapes = [p.aspect or 1.2 for p in panels]
    h = min(680.0, (1920 - 2 * 92 - 46 * (len(panels) - 1)) / sum(shapes))
    return [(round(h * a), round(h)) for a in shapes]


def born_from_map(prev: dict, u: dict, src, block: Path, photo: Path, fit: str) -> tuple[dict | None, str | None]:
    """The card of a photo born from the map shot before it (renderer: BornFromMap), or why it cannot be."""
    from PIL import Image
    if src.from_map is True:  # the last place that map shot marks
        places = [p for s in prev["subs"] for st in s["src"].map.steps for p in st.places if p.kind not in ("sea", "label")]
        if not places:
            return None, "from_map is true but the map shot before marks no place"
        p = places[-1]
        lon, lat = (p.lon, p.lat) if p.lon is not None else maps.resolve_point(p.name)[:2]
    else:
        lon, lat = maps.resolve_point(src.from_map)[:2]
    x, y = maps.unit_pt(lon, lat)
    offset = u["startFrame"] - prev["startFrame"]
    cams = sorted(json.loads(block.read_text(encoding="utf-8"))["cams"], key=lambda c: c["start"])
    cam = ([c for c in cams if c["start"] <= offset + devices.BORN_FRAMES // 2] or cams[:1])[-1]
    k = WIDTH / cam["w"]
    sx, sy = (x - cam["x"]) * k + WIDTH / 2, (y - cam["y"]) * k + HEIGHT / 2
    if not (90 <= sx <= WIDTH - 90 and 90 <= sy <= HEIGHT - 170):
        return None, f"the place ({lon:.3f}, {lat:.3f}) is off the map's frame ({sx:.0f}, {sy:.0f} px)"
    with Image.open(photo) as im:
        size = im.size
    return {"block": block.name, "offset": offset, "x": x, "y": y, "aspect": round(size[0] / size[1], 4), "px": size[0],
            "fit": fit}, None


def now_view(uid: str, now) -> tuple[dict | None, str | None]:
    """Today's satellite view of a then-and-now photo's spot (16:9 around lon/lat, `span` degrees wide): the aerial
    photograph on close US views (Sentinel-2's 10 m pixels were a blur at 0.05 degrees: Bombay Beach, 2026-12-22)."""
    import naip
    cx, cy = maps.unit_pt(now.lon, now.lat)
    w = now.span / 360.0
    h = w * HEIGHT / WIDTH
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    if now.span < maps.NAIP_MAX_SPAN and maps._season_or_recent(now.date):
        try:
            r = naip.mosaic(box, 2048, PUBLIC_MEDIA / f"{uid}_now.webp")
        except Exception as exc:  # Sentinel-2 below instead
            print(f"  now view {uid}: NAIP failed ({type(exc).__name__}: {exc}); Sentinel-2 instead")
            r = None
        if r:
            maps._match_file(r, PUBLIC_MEDIA)
            if maps.bright():
                maps._daylight_file(r, PUBLIC_MEDIA)
            return {"src": r["src"], "year": str(max(r["years"])), "credit": naip.CREDIT}, None
    r = sentinel.clear_mosaic(box, 2048, PUBLIC_MEDIA / f"{uid}_now.webp", now.date)
    if r is None:
        return None, f"no clear Sentinel-2 view for 'now' at {now.lon}, {now.lat}"
    if maps.bright():
        maps._daylight_file(r, PUBLIC_MEDIA)
    years = sorted({d[:4] for d in r.get("dates", [])})
    label = years[-1] if len(years) < 2 else f"{years[0]}-{years[-1][2:]}"
    return {"src": r["src"], "year": label}, None


PROFILE_POINTS = 700  # samples along a cross-section (smooth at 1920 px)


def profile_spec(p, frames: int) -> tuple[dict, str]:
    """The ground along a cross-section line from USGS 3DEP (renderer: ProfileScene), and its credit line."""
    import dem
    a, b = maps.resolve_point(p.from_)[:2], maps.resolve_point(p.to)[:2]
    lat0 = math.radians((a[1] + b[1]) / 2)
    m_x, m_y = (b[0] - a[0]) * dem.M_PER_DEG * math.cos(lat0), (b[1] - a[1]) * dem.M_PER_DEG
    length = math.hypot(m_x, m_y)
    res = min(0.0003, max(0.0001, length / 4000 / dem.M_PER_DEG))  # 3DEP: ~10-30 m cells for a 4-12 km line
    dist, elev = dem.profile(a, b, step_m=max(5.0, length / PROFILE_POINTS), res=res)
    if np.isnan(elev).any():
        raise ValueError(f"profile {a} -> {b}: no 3DEP elevation along part of the line (US only)")
    marks = []
    for mk in p.marks:
        if mk.km is not None:
            km = mk.km
        else:  # the place projected onto the line
            q = maps.resolve_point(mk.where)[:2]
            qx, qy = (q[0] - a[0]) * dem.M_PER_DEG * math.cos(lat0), (q[1] - a[1]) * dem.M_PER_DEG
            t = (qx * m_x + qy * m_y) / (length ** 2)
            off = abs(qx * m_y - qy * m_x) / length
            if not 0 <= t <= 1 or off > 1500:
                raise ValueError(f"profile mark {mk.text!r} is {off:.0f} m off the line or beyond its ends")
            km = t * length / 1000
        k = int(np.argmin(np.abs(dist / 1000 - km)))
        marks.append({"text": mk.text, "km": round(km, 3), "elev": round(float(elev[k]), 1)})
    lo, hi = float(elev.min()), float(elev.max())
    # Heights exaggerated so the relief fills about 40 % of the frame height (renderer: 1640 px for the line length)
    ve = p.exaggerate or max(1.0, min(10.0, round(0.4 * 1080 / max(hi - lo, 1.0) / (1640 / length))))
    spec = {"km": [round(float(d) / 1000, 4) for d in dist], "elev": [round(float(e), 1) for e in elev],
            "lengthKm": round(length / 1000, 3), "min": round(lo, 1), "max": round(hi, 1), "exaggerate": ve,
            "title": p.title, "labelFrom": p.label_from, "labelTo": p.label_to, "marks": marks,
            "draw": min(round(p.seconds * FPS), max(12, frames - 2 * FPS)), "flood": None}
    if p.flood_m:
        # the valley: downhill on both sides from the first mark (else from the lowest ground) to its lowest sample
        k = int(np.argmin(np.abs(dist / 1000 - marks[0]["km"]))) if marks else int(np.argmin(elev))
        w = max(1, round(len(elev) * 0.06))
        k = max(0, k - w) + int(np.argmin(elev[max(0, k - w): k + w + 1]))
        spec["flood"] = {"index": k, "metres": p.flood_m}
    print(f"  profile: {length / 1000:.1f} km, {lo:.0f}-{hi:.0f} m, heights x{ve:g}, marks "
          + ", ".join(f"{m['text']} {m['km']:.2f} km {m['elev']:.0f} m" for m in marks))
    return spec, "Elevation: USGS 3D Elevation Program (public domain)."


T3D_GRID = 512  # height samples per side (the mesh) and the texture's size
T3D_TEX = 2048


def terrain3d_spec(t, uid: str) -> tuple[dict, str]:
    """Heights (16-bit PNG) and a height-coloured texture for a 3D terrain shot (renderer: Terrain3DScene)."""
    import dem
    import terrain
    from PIL import Image
    lon, lat = maps.resolve_point(t.center)[:2]
    cx, cy = maps.unit_pt(lon, lat)
    half = t.size_km * 1000 / 2 / (dem.EARTH * math.cos(math.radians(lat)))  # unit Mercator half-width
    box = (cx - half, cy - half, cx + half, cy + half)
    z = dem.fetch_merc(box, T3D_GRID, T3D_GRID)
    if not np.isfinite(z).all():
        raise ValueError(f"terrain3d at {lon:.3f}, {lat:.3f}: no 3DEP elevation for part of the square (US only)")
    lo, hi = float(z.min()), float(z.max())
    # Heights as JSON (decimetres above the lowest point): a 16-bit PNG would reach the browser as 8 bits (terraces).
    dm = np.round((z - lo) * 10).astype(int)
    (PUBLIC_MEDIA / f"{uid}_h.json").write_text(json.dumps({"n": T3D_GRID, "dm": dm.ravel().tolist()},
                                                           separators=(",", ":")), encoding="utf-8")
    zt = dem.fetch_merc(box, T3D_TEX, T3D_TEX)
    zt = np.where(np.isfinite(zt), zt, lo)
    ground = t.size_km * 1000 / T3D_TEX
    light = terrain.shade(zt, box, terrain.exaggeration(ground))
    rgb = terrain.colour(zt) * (0.62 + 0.38 * light)[..., None]  # softer than the maps: the 3D light adds the rest
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").save(PUBLIC_MEDIA / f"{uid}_tex.jpg", quality=90)
    marks = []
    for mk in t.marks:
        mlon, mlat = maps.resolve_point(mk.where)[:2]
        mx, my = maps.unit_pt(mlon, mlat)
        u, v = (mx - box[0]) / (box[2] - box[0]), (my - box[1]) / (box[3] - box[1])
        if not (0.02 <= u <= 0.98 and 0.02 <= v <= 0.98):
            raise ValueError(f"terrain3d mark {mk.text!r} is outside the square")
        k = z[min(T3D_GRID - 1, int(v * T3D_GRID)), min(T3D_GRID - 1, int(u * T3D_GRID))]
        marks.append({"text": mk.text, "u": round(u, 5), "v": round(v, 5), "elev": round(float(k), 1)})
    print(f"  terrain3d {uid}: {t.size_km:g} km square, {lo:.0f}-{hi:.0f} m, heights x{t.exaggerate:g}")
    return ({"heights": f"{uid}_h.json", "texture": f"{uid}_tex.jpg", "sizeM": t.size_km * 1000, "min": round(lo, 1),
             "max": round(hi, 1), "exaggerate": t.exaggerate, "orbit": t.orbit_deg, "heading": t.heading_deg,
             "tilt": t.tilt_deg, "title": t.title, "marks": marks}, terrain.CREDIT)


def prepare(slug: str, names_only: bool = False) -> None:
    """names_only: the maps without their pictures, in build/<slug>/names (see names()); nothing else is touched."""
    script = load_script(ROOT / "episodes" / slug / "script.json")
    if script.format != FORMAT:
        raise RuntimeError(f"script.json says format {script.format!r} but YTP_FORMAT is {FORMAT!r}")
    if bad := youtube_meta.working_titles(ch.title for ch in script.chapters):
        raise RuntimeError(f"chapter called {', '.join(bad)}: viewers read it in YouTube's chapter list (and on the picture, except the first one). Give it a real name")
    work = BUILD_DIR / slug / "names" if names_only else BUILD_DIR / slug
    pub = work / "public" / "media" if names_only else PUBLIC_MEDIA
    shutil.rmtree(work, ignore_errors=True)
    shutil.rmtree(pub, ignore_errors=True)
    (work / "audio").mkdir(parents=True)
    pub.mkdir(parents=True)
    voice = script.voice or DEFAULT_VOICE
    speed = script.voice_speed or TTS_SPEED
    table = pronounce.load(slug)
    flat = reading_order(script)

    with step("tts"):
        wavs, durs, tts_words = [], [], []
        for ci, pi, para in flat:
            wav = work / "audio" / f"c{ci + 1:02d}p{pi + 1:02d}.wav"
            if script.test_clip:
                used = []
                dur, words, phonemes = tts.guessed(para.text, wav)
            elif voice.startswith("eleven:"):  # stored narration only; the API is never called from a render
                used = []
                dur, words, phonemes = tts.prerecorded(slug, wav.stem, para.text, wav, script.voice_tempo)
            else:
                text, used = pronounce.apply(para.text, table)
                dur, words, phonemes = tts.synth(text, voice, wav, speed=speed)
            wavs.append(wav)
            durs.append(dur)
            tts_words.append(words)
            for key in used:
                ipa = table[key].get("ipa")
                status = "respelled" if ipa is None else "applied" if ipa in phonemes else "NOT applied"
                print(f"  pronunciation {key!r}: {status}")
        n_words = sum(len(p.text.split()) for _, _, p in flat)
        print(f"  {len(flat)} paragraphs, {sum(durs):.1f}s of narration at speed {speed:.2f} "
              f"({n_words / (sum(durs) / 60):.0f} words/min while speaking)")

    with step("word-timings"):
        words, sources = [], {}
        for (_, _, para), wav, tw in zip(flat, wavs, tts_words):
            w, source = captions.word_timings(wav, para.text, tw)
            words.append(w)
            sources[source] = sources.get(source, 0) + 1
        print(f"  word timings from: {sources}")

    def per_chapter(values: list) -> list[list]:
        return [[v for (c, _, _), v in zip(flat, values) if c == ci] for ci in range(len(script.chapters))]

    lay = tl.layout(script, per_chapter(durs), per_chapter(words))
    wipes = tl.wipe_problems(lay, WIPE_CLEAR_SEC)
    if wipes and script.legacy_length:  # episodes made before 2026-11-08 still render, with a note
        print("  note: wipes cut off by the next shot:\n    " + "\n    ".join(wipes))
    elif wipes:
        raise ValueError("before/after wipes cut off by the next shot:\n  " + "\n  ".join(wipes))
    if script.test_clip:  # a silent device / style test (user 2026-12-13): any length
        print(f"  test clip: {lay['total_frames'] / FPS:.1f} s, silent")
    elif not SHORT and not script.legacy_length:
        seconds = lay["total_frames"] / FPS
        if not LONG_MIN_SEC <= seconds <= LONG_MAX_SEC:
            raise ValueError(f"the episode runs {seconds / 60:.1f} min; long form must be "
                             f"{LONG_MIN_SEC // 60}:{LONG_MIN_SEC % 60:02d}-{LONG_MAX_SEC // 60}:{LONG_MAX_SEC % 60:02d} (the user's rule). Change the script (research, chapters), "
                             f"not the pace. tools/episode_check.py estimates it before rendering.")
        print(f"  length: {seconds / 60:.1f} min")
    if SHORT:
        seconds = lay["total_frames"] / FPS
        if seconds > SHORT_MAX_SEC:
            raise ValueError(f"a Short may last {SHORT_MAX_SEC} s at most (longer vertical videos are not Shorts); "
                             f"this one runs {seconds:.1f} s")
        print(f"  short: {seconds:.1f} s")

    style = os.environ.get("MAP_STYLE") or script.map_style or MAP_STYLE  # env wins (style reels)
    if style not in MAP_STYLES:
        raise ValueError(f"unknown map style {style!r} (choose from {MAP_STYLES})")
    clips, media_files, used_ids, used_ai = [], {}, set(), False
    sfx_events, extra_credits, map_warnings = [], {"Map data: Natural Earth (public domain)."}, []
    photo_credits, locs, photo_depth = [], {}, {}
    extra, flights = {}, []  # the devices' media per unit (born cards, today's views); map moves for the whoosh
    docs, doc_credits, film_credits = {}, [], []
    with step("photos"):
        photo_fit, credit_of = photos_first(script, lay["units"]) if not names_only else ({}, {})
    with step("media"):
        now_errors = []
        last_cam = None  # the camera a map unit ends on, while the next unit is a map too
        titled = {c["first_id"]: c["title"] for c in lay["chapters"][1:] if c.get("first_id") and not c.get("card")}

        def map_job(u):
            """(environment, arguments of maps.cached_block) for a map unit."""
            subs = [{"shot": s["src"], "startFrame": s["startFrame"] - u["startFrame"], "frames": s["frames"],
                     "steps": [round(x * FPS) - u["startFrame"] for x in s["steps"]], "title": titled.get(s["id"])}
                    for s in u["subs"]]
            sat = {s["src"].map.satellite for s in u["subs"] if s["src"] is not None and s["src"].map is not None}
            if len(sat) > 1:
                raise ValueError(f"{u['id']}: terrain and satellite maps in one block; give the first shot of each \"cut\"")
            env = {"MAP_RELIEF": "1" if script.map_relief else "0", "MAP_LIGHT": script.map_light,
                   "MAP_TERRAIN": "1" if script.map_terrain and True not in sat else "0"}
            return env, (u["id"], subs, style, script.captions, u["drawFrames"], pub, ROOT / "episodes" / slug)

        if not names_only:  # several at a time on a runner; the loop below takes them from the store in the usual order
            mapworkers.ahead([map_job(u) for u in lay["units"] if u["kind"] == "map"])
        for u in lay["units"]:
            src, seconds = u["subs"][0]["src"], u["drawFrames"] / FPS
            if u["kind"] != "map":
                last_cam = None
                if names_only:
                    continue
            if u["kind"] == "map":
                env, args = map_job(u)
                os.environ.update(env)
                res = maps.cached_block(*args, pictures=not names_only)
                media_files[u["id"]] = res["file"]
                if (more := script.map_details.get(u["subs"][0]["id"])) and not names_only:
                    detail.add(pub / res["file"], more, ROOT / "episodes" / slug, [round(x * FPS) - u["startFrame"] for s in u["subs"] for x in s["steps"]], pub, u["id"],
                               until=u["frames"] - round(endcard.SECONDS * FPS) if u["subs"][0]["id"] == "outro" and script.end_card and not SHORT else None)
                sfx_events += [((u["startFrame"] + f) / FPS, kind, gain) for f, kind, gain in res["events"]]
                flights += [((u["startFrame"] + f) / FPS, size) for f, size in res.get("flights", [])]
                block_cams = sorted(json.loads((pub / res["file"]).read_text(encoding="utf-8")).get("cams") or [],
                                    key=lambda c: c["start"])
                # A cut from one map straight to another is a move as well (a jump in scale or place): it counts for
                # the devices' whoosh like a camera flight of that length.
                if last_cam is not None and block_cams:
                    flights.append((u["startFrame"] / FPS, maps.flight_length(last_cam, block_cams[0])))
                last_cam = block_cams[-1] if block_cams else None
                extra_credits |= res["credits"]
                map_warnings += res["warnings"]
                # A close-up gets a corner map of where it is, in every episode (user, 2026-12-07: a satellite
                # close-up alone was "only a bird's-eye view"): while the camera is narrower than LOCATOR_CLOSE
                # degrees, also inside a shot that zooms in from a wider map (Texas render 5b, 7:33 and 8:38 had
                # none). No 'where' of its own (that one is drawn below).
                if block_cams and not any(getattr(s["src"], "where", None) is not None for s in u["subs"]):
                    wins = _locator_windows(block_cams, u["drawFrames"])
                    if wins:
                        out_w = []
                        for k, (a, b, lon, lat) in enumerate(wins):
                            name = f"{u['id']}_loc.png" if k == 0 else f"{u['id']}_loc{k + 1}.png"
                            locator.make(lon, lat, pub / name)
                            out_w.append({"src": name, "from": a, "to": b})
                        locs[u["id"]] = {"src": out_w[0]["src"], "label": "", "windows": out_w}
            elif src is None:
                continue
            elif src.type == "stock":
                clip = stock_clip(src, seconds, used_ids)
                clips.append(clip)
                media_files[u["id"]] = f"{u['id']}.mp4"
                media.normalize_clip(clip["path"], PUBLIC_MEDIA / media_files[u["id"]], seconds)
            elif src.type == "ai_image":
                used_ai = True
                media_files[u["id"]] = f"{u['id']}.jpg"
                shutil.copyfile(cf_images.generate(src.prompt), PUBLIC_MEDIA / media_files[u["id"]])
            if src.backdrop:  # photos_first() made the file; the card itself is drawn below as always
                photo_credits += credit_of[u["id"]]
                extra.setdefault(u["id"], {})["backdrop"] = {"src": f"{u['id']}_back.jpg", "side": photo_fit.pop(u["id"]) == "side"}
            if src.type == "photo":
                media_files[u["id"]] = f"{u['id']}.jpg"  # photos_first() made the file
                if photo_fit[u["id"]] == "contain":  # the print's pixels: Remotion lays its words out beside it (printLayout)
                    from PIL import Image
                    with Image.open(PUBLIC_MEDIA / f"{u['id']}.jpg") as im:
                        extra.setdefault(u["id"], {})["photoSize"] = list(im.size)
                if script.photo_motion == "parallax":  # full-frame and framed photos alike
                    import photo_enhance
                    photo_enhance.depth(PUBLIC_MEDIA / f"{u['id']}.jpg", PUBLIC_MEDIA / f"{u['id']}_depth.png")
                    photo_depth[u["id"]] = f"{u['id']}_depth.png"
                photo_credits += credit_of[u["id"]]
                if u.get("born"):  # the card at its place on the map shot before (devices: photo born from the map)
                    k = lay["units"].index(u)
                    prev = lay["units"][k - 1]
                    spec, why = born_from_map(prev, u, src, PUBLIC_MEDIA / media_files[prev["id"]],
                                              PUBLIC_MEDIA / f"{u['id']}.jpg", photo_fit[u["id"]])
                    if spec:
                        extra.setdefault(u["id"], {})["born"] = spec
                    else:
                        print(f"  device warning: {u['id']}: not born from the map ({why}); a slow dissolve instead")
                if src.now is not None:  # then and now: today's satellite view of the same spot
                    spec, why = now_view(u["id"], src.now)
                    if spec:
                        if spec.get("credit"):
                            extra_credits.add(spec.pop("credit"))
                        extra.setdefault(u["id"], {})["now"] = spec
                    else:
                        now_errors.append(f"{u['id']}: {why}")
            elif src.type == "board":  # two or three pictures side by side, each on its word (steps: the later panels, then `leave`)
                sizes = board_sizes(src.board.panels)
                steps = [round(x * FPS) - u["startFrame"] for x in u["subs"][0]["steps"]]
                panels = [{"src": f"{u['id']}_p{k + 1}.jpg", "label": p.label, "from": steps[k - 1] if k else 0, **({"size": list(sizes[k])} if p.aspect else {})}
                          for k, p in enumerate(src.board.panels)]
                photo_credits += credit_of[u["id"]]
                extra.setdefault(u["id"], {})["board"] = {"panels": panels, "size": list(sizes[0]),
                                                          "leave": steps[-1] if src.board.leave is not None else None}
            elif src.made:  # a film shot made from satellite pictures (years from space, a storm)
                clip = PUBLIC_MEDIA / f"{u['id']}.mp4"
                media_files[u["id"]] = clip.name
                counter = moving.clip(src.made, seconds, clip)
                extra.setdefault(u["id"], {})["moving"] = moving.overlay(src.made, counter, ROOT / "episodes" / slug)
                extra_credits.add(moving.CREDIT[src.made.kind])
            elif src.type == "film":
                path, credit = (nasa_media.fetch_video if src.film.lower().startswith("nasa:")
                                else archive_media.fetch_video if src.film.lower().startswith("archive:")
                                else nps_media.fetch_video if src.film.lower().startswith("nps:")
                                else commons.fetch_video)(src.film)
                media_files[u["id"]] = f"{u['id']}.mp4"
                own = path.with_suffix(".flac")
                if own.exists():  # drawn by us, with its own sound beside it
                    sfx_events.append((u["startFrame"] / FPS, f"file:{own}", 0.0))
                crop = src.photo_crop
                size = media.film_size(path, crop)  # a 4:3 film: whole, in a frame (user, 2026-12-22)
                if size and not crop:
                    crop = media.film_rim(path, src.film_start, seconds)
                    size = media.film_size(path, crop)  # None: a wide film inside a 4:3 scan (black bars) fills the screen
                clip = PUBLIC_MEDIA / media_files[u["id"]]
                media.normalize_clip(path, clip, seconds, start=src.film_start, crop=crop, size=size)
                if size:
                    media.film_backdrop(clip, PUBLIC_MEDIA / f"{u['id']}_bg.jpg", seconds)
                    photo_fit[u["id"]] = "contain"
                    extra.setdefault(u["id"], {})["photoSize"] = list(size)
                film_credits.append(credit)
            elif src.type == "profile":  # cross-section from 3DEP elevation
                spec, credit = profile_spec(src.profile, u["drawFrames"])
                extra.setdefault(u["id"], {})["profile"] = spec
                extra_credits.add(credit)
            elif src.type == "terrain3d":  # 3D terrain from 3DEP
                spec, credit = terrain3d_spec(src.terrain3d, u["id"])
                extra.setdefault(u["id"], {})["terrain3d"] = spec
                extra_credits.add(credit)
            elif src.type == "document":
                d = src.document
                spec = {"title": d.title, "source": d.source}
                if d.pdf:
                    page = documents.page_with_highlight(d.pdf, d.page, None if d.rects else d.highlight,
                                                         PUBLIC_MEDIA / f"{u['id']}_doc.jpg")
                    spec |= {"src": f"{u['id']}_doc.jpg", "aspect": page["aspect"],
                             "rects": [list(r) for r in d.rects] or page["rects"]}
                    doc_credits.append(f"{d.title or 'Document'}: {d.source}, page {d.page} ({d.pdf})")
                else:
                    spec |= {"text": d.text, "highlight": d.highlight}
                docs[u["id"]] = spec
            if src is not None and src.where is not None:
                lon, lat, label, _ = maps.resolve_point(src.where)
                locs[u["id"]] = {"src": f"{u['id']}_loc.png", "label": src.where_label or label or ""}
                locator.make(lon, lat, pub / locs[u["id"]]["src"])
        if now_errors:
            raise ValueError(f"{len(now_errors)} photo(s) refused: " + " | ".join(now_errors))
        card_bg = {}
        for u, nxt in zip(lay["units"], lay["units"][1:]):  # chapter cards over a blurred look at what comes next
            if names_only or u["kind"] != "chapter_card" or nxt["id"] not in media_files:
                continue
            if nxt["kind"] == "map":
                card_bg[u["id"]] = locator.card_background(json.loads((PUBLIC_MEDIA / media_files[nxt["id"]]).read_text(encoding="utf-8")))
            elif nxt["kind"] in ("photo", "ai_image"):
                card_bg[u["id"]] = {"src": media_files[nxt["id"]], "left": 0, "top": 0, "width": 1920, "height": 1080, "cover": True}
        for w in map_warnings:
            print(f"  map warning: {w}")
        print(f"  map style: {style}")

    with step("timeline+audio"):
        timeline = tl.to_timeline(lay, script, media_files, style, photo_fit, locs, card_bg, docs, photo_depth, extra)
        if not SHORT and script.end_card and script.outro is not None:  # neon frames around YouTube's end screen
            timeline["endCard"] = endcard.spec(timeline["totalFrames"], FPS, WIDTH, HEIGHT, clear=bool((last := script.map_details.get("outro")) and last.nights))
            print(f"  end screen: Studio elements from {endcard.studio_time(timeline['endCard'], FPS)} to the end")
        for pr in devices.problems(lay, script):  # tools/episode_check.py reports these as FIX lines
            print(f"  device note: {pr}")
        (work / "timeline.json").write_text(json.dumps(timeline, indent=1), encoding="utf-8")
        if names_only:
            return
        total_sec = tl.build_narration_track(wavs, lay, work / "narration.wav")
        voice_lufs = media.loudness(work / "narration.wav")
        effects = None
        if os.environ.get("SFX", "1") != "0" and not script.test_clip:
            effects = work / "sfx.wav"
            if script.devices:  # the devices' soft whoosh on large moves only, instead of one on every camera flight
                sfx_events = [e for e in sfx_events if e[1] != "whoosh"]
            events = sfx_events + tl.card_sfx(timeline)
            added, notes = devices.plan_sfx(lay, script, photo_fit, flights, events)
            for note in notes:
                print(f"  {note}")
            n = sfx.build_track(events + added, total_sec, effects, voice_lufs, script.sfx_bank)
            print(f"  sound effects: {n} placed (narration {voice_lufs:.1f} LUFS)")
        track = pick_music(script.music, slug)
        moods = [c["mood"] for c in timeline["chapters"]]
        # library: real tracks from music/library/<mood>/ (YouTube Audio Library, decrypted on the runner); "auto" takes
        # them whenever every mood has one (user 2026-12-11: every future video), else the procedural beds
        if script.music == "library" or (script.music == "auto" and track is None and music.library_ready(moods)):
            track = work / "music.wav"
            music.build_library([(c["startFrame"] / FPS, c["mood"]) for c in timeline["chapters"]], total_sec, track,
                                int(hashlib.sha1(slug.encode()).hexdigest(), 16) % 1000)
        elif track is None and script.music in ("auto", "procedural"):  # own music, one bed per chapter mood
            track = work / "music.wav"
            music.build([(c["startFrame"] / FPS, c["mood"]) for c in timeline["chapters"]], total_sec, track,
                        int(hashlib.sha1(slug.encode()).hexdigest(), 16) % 1000)
        gain = (voice_lufs - music.BED_UNDER_VOICE_DB - media.loudness(track)) if track else 0.0
        print(f"  music: {track.name if track else 'none'}" + (f" ({gain:+.1f} dB, bed {music.BED_UNDER_VOICE_DB} dB under the voice)" if track else ""))
        if script.test_clip:  # silent: the Kokoro read only timed the pictures (user 2026-12-13: no sound in tests)
            media.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                       "-t", f"{total_sec:.3f}", "-c:a", "aac", "-b:a", "64k", work / "audio_mix.m4a"])
            print("  audio: silent (test clip)")
        else:
            media.mix_audio(work / "narration.wav", track, total_sec, work / "audio_mix.m4a", effects, music_gain_db=gain)
        if sentinel.credit():  # once, after all map blocks (per-block lines repeated it with fewer years)
            extra_credits.add(sentinel.credit())
        if landsat.credit():
            extra_credits.add(landsat.credit())
        extra = sorted(extra_credits) if any(u["kind"] == "map" for u in lay["units"]) else []
        if doc_credits:
            extra = ["Documents shown (public domain):", *[f"- {c}" for c in dict.fromkeys(doc_credits)], ""] + extra
        if film_credits:
            extra = ["Archive films:", *[f"- {c}" for c in dict.fromkeys(film_credits)], ""] + extra
        if photo_credits:
            extra = ["Archive images:", *[f"- {c}" for c in dict.fromkeys(photo_credits)], ""] + extra
        credits.write(work / "credits.txt", clips, track, used_ai, extra)
        for warning in youtube_meta.write(work / "youtube.txt", script, timeline):
            print(f"  youtube.txt warning: {warning}")
        print(f"  total video length: {total_sec:.1f}s ({timeline['totalFrames']} frames, "
              f"{len(timeline['shots'])} units from {len(lay['shots'])} shots, {len(timeline['chapters'])} chapters)")

    if voice.startswith("eleven:"):  # samples would need Kokoro voices; ElevenLabs samples come from tools/eleven_voice.py
        pass
    elif os.environ.get("VOICE_SAMPLES") == "1":  # voice is decided (am_michael); samples are opt-in
        with step("voice-samples"):
            voice_samples(script, work / "voice_samples")
    if os.environ.get("PACE_SAMPLES") == "1" and not voice.startswith("eleven:"):  # into out/<slug>/ so the stills / storyboard artifact carries them
        with step("pace-samples"):
            pace_samples(script, voice, table, OUT_DIR / slug / "pace_samples")

    (work / "timings_prepare.json").write_text(json.dumps(_timings), encoding="utf-8")


def make_thumbnails(slug: str) -> None:
    script = load_script(ROOT / "episodes" / slug / "script.json")
    with step("thumbnails"):
        if SHORT:  # a vertical cover from our own before | after imagery
            thumbnails.make_short_cover(script, BUILD_DIR / slug / "thumbnails", slug)
        else:
            thumbnails.make(script, BUILD_DIR / slug / "thumbnails", slug)


def finalize(slug: str) -> None:
    work, out = BUILD_DIR / slug, OUT_DIR / slug
    shutil.rmtree(out, ignore_errors=True)
    with step("mux"):
        media.mux(work / "video.mp4", work / "audio_mix.m4a", out / "final.mp4")
    for name in ("youtube.txt", "credits.txt"):
        shutil.copyfile(work / name, out / name)
    tlj = json.loads((work / "timeline.json").read_text(encoding="utf-8"))
    (out / "captions.en.srt").write_text(captions.srt_from_words(tlj["words"], tlj["fps"]), encoding="utf-8")
    for folder in ("thumbnails", "voice_samples"):
        if (work / folder).exists():
            shutil.copytree(work / folder, out / folder)
    print(f"final.mp4: {(out / 'final.mp4').stat().st_size / 1e6:.1f} MB")


def storyboard(slug: str) -> None:
    """Pick one frame per shot (and per map camera stop) for a quick review before the full render."""
    work = BUILD_DIR / slug
    tlj = json.loads((work / "timeline.json").read_text(encoding="utf-8"))
    words = tlj["words"]

    def said(frame: int) -> str:
        near = [w["text"] for w in words if frame - 30 <= w["start"] <= frame + 50]
        return " ".join(near[:10])

    items = []
    for s in tlj["shots"]:
        start, n = s["startFrame"], s["durationFrames"]
        frames = {start + max(s.get("transitionIn", 0) + 4, n // 2 if s["visual"] != "map" else 18)}
        if s["visual"] == "map" and s["media"]:
            block = json.loads((PUBLIC_MEDIA / s["media"]).read_text(encoding="utf-8"))
            frames |= {start + c["start"] + c["frames"] + 6 for c in block["cams"] if c["start"] + c["frames"] + 6 < n}
        if s["visual"] == "chart" and s["chart"] and s["chart"].get("reveal"):  # each revealed item once it has grown
            frames |= {start + f + 32 for f in s["chart"]["reveal"] if f + 32 < n}
        for f in sorted(frames):
            if f < tlj["totalFrames"]:
                t = f / tlj["fps"]
                items.append({"frame": f, "label": f"{int(t // 60):02d}:{t % 60:04.1f}  {s['visual']}  {s['id']}",
                              "words": said(f)})
    (work / "storyboard.json").write_text(json.dumps(items, indent=1), encoding="utf-8")
    (work / "storyboard_frames.txt").write_text(",".join(str(i["frame"]) for i in items), encoding="utf-8")
    print(f"storyboard: {len(items)} frames")


MAPCHECK_SPAN = 1.0  # degrees: satellite stops narrower than this must show real detail (tools/map_sharpness.py)
NATIVE_M = {"naip": 0.6, "s2": 10.0, "ls": 30.0, "wc": 60.0, "modis": 250.0}  # metres per pixel of each close-up source (file suffix)
MAP_LAYER_ORDER = {"day": 0, "modis": 1, "s2": 2, "hypso": 3, "rain": 3.5, "relief": 4, "night": 5}  # as remotion/src/map/MapBlock.tsx


def names(slug: str) -> None:
    """Every map's names, checked in a minute or two without a render or a download: which ones hop or vanish while the
    view stands, never show, or stand inside another area (remotion/labels.mjs; Salton Sea, 2026-12-22)."""
    prepare(slug, names_only=True)
    work = BUILD_DIR / slug / "names"
    site = ROOT / "remotion" / "public"
    for item in site.iterdir():
        if item.is_dir() and item != PUBLIC_MEDIA:
            shutil.copytree(item, work / "public" / item.name, dirs_exist_ok=True)
        elif item.is_file():
            shutil.copy2(item, work / "public" / item.name)
    sys.exit(subprocess.run(["node", "labels.mjs", str(work / "timeline.json"), "--public", str(work / "public"),
                             "--out", str(work / "labels.json")], cwd=ROOT / "remotion").returncode)


def mapcheck(slug: str) -> None:
    """Frames for the pre-render sharpness check: every satellite map stop narrower than MAPCHECK_SPAN, once the camera
    has arrived. New Mexico 5:07 and Texas 10:52 (2026-12-11) showed the ~60 m composite instead of the NAIP photograph
    that was in the block (a renderer sort bug): the user found it, no check did. Rendered stills catch any cause."""
    work = BUILD_DIR / slug
    tlj = json.loads((work / "timeline.json").read_text(encoding="utf-8"))
    if tlj.get("mapStyle") != "satellite":
        items = []
    else:
        items = []
        for s in tlj["shots"]:
            if s["visual"] != "map" or not s["media"]:
                continue
            block = json.loads((PUBLIC_MEDIA / s["media"]).read_text(encoding="utf-8"))
            start, n = s["startFrame"], s["durationFrames"]
            # MapBlock.tsx draw order (layer, then wider under narrower): the last raster under the camera is on top
            rasters = sorted(block.get("rasters") or [], key=lambda r: (MAP_LAYER_ORDER.get(r.get("layer"), 0), r["x0"] - r["x1"]))
            for c in sorted(block.get("cams") or [], key=lambda c: c["start"]):
                span = c["w"] * 360
                f = c["start"] + c["frames"] + 6  # the stop, just after the camera arrives
                if span < MAPCHECK_SPAN and 0 <= f < n - 2:
                    t = (start + f) / tlj["fps"]
                    # MapBlock hides an 's2'-layer image narrower than 1.25 x the camera (s2ImageOpacity: smooth(0.95,
                    # 1.25)): a close-up waiting for a later push-in is not what this stop shows (Texas 11:32, 2026-12-12)
                    top = next((r for r in reversed(rasters)
                                if r["x0"] <= c["x"] <= r["x1"] and r["y0"] <= c["y"] <= r["y1"]
                                and (r.get("layer") != "s2" or (r["x1"] - r["x0"]) / c["w"] >= 1.25)), None)
                    if top is not None and top.get("layer") == "hypso":
                        continue  # our own terrain picture, drawn at the view's size: nothing to compare with
                    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * c["y"]))))
                    mpp = c["w"] * 40075016.686 * math.cos(math.radians(lat)) / 1920  # metres per screen pixel
                    kind = next((k for k in NATIVE_M if top is not None and top["src"].endswith(f"_{k}.webp")), None)
                    for e in block.get("elements") or []:  # a then-and-now wipe covers the map while it runs
                        if e.get("kind") == "compare" and e.get("in", 0) <= f < e.get("out", 10 ** 9):
                            side = "before" if f < e["in"] + e.get("hold", 0) + e.get("wipe", 0) // 2 else "after"
                            if isinstance(e.get(side), dict) and e[side].get("src"):
                                top = e[side]
                                kind = {"landsat": "ls", "modis": "modis", "naip": "naip"}.get(e.get("source"), "s2")
                    # the top image at its own pixel size or wider: a low score can be the source itself (flat Texas
                    # fields in Sentinel-2, 1987 Landsat; 2026-12-12), so map_sharpness compares the frame with the image
                    native = kind is not None and kind != "wc" and mpp >= NATIVE_M[kind] / 1.15
                    items.append({"frame": start + f, "shot": s["id"], "span": round(span, 3),
                                  "source": {"file": str(PUBLIC_MEDIA / top["src"]),
                                             "box": [top["x0"], top["y0"], top["x1"], top["y1"]], "cam": [c["x"], c["y"], c["w"]],
                                             "what": f"{kind} {NATIVE_M[kind]:g} m at {mpp:.0f} m/px"} if native else None,
                                  "label": f"{int(t // 60):02d}:{t % 60:04.1f} {s['id']} ({span:.2f} deg)"})
    (work / "mapcheck.json").write_text(json.dumps(items, indent=1), encoding="utf-8")
    (work / "mapcheck_frames.txt").write_text(",".join(str(i["frame"]) for i in items), encoding="utf-8")
    print(f"mapcheck: {len(items)} close satellite stops")


if __name__ == "__main__":
    cmd, slug = sys.argv[1], sys.argv[2]
    {"prepare": prepare, "thumbnails": make_thumbnails, "finalize": finalize, "storyboard": storyboard,
     "mapcheck": mapcheck, "names": names}[cmd](slug)
