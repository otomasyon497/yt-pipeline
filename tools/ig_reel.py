#!/usr/bin/env python3
"""Instagram posts in their own look (user, 2026-12-21: "more curiosity, more striking, unlike our YouTube style").

Narrated by default: the channel narrator says one line per scene (~100 credits a reel, cached) and the music ducks
under it. The user, 2026-12-21: the silent reels were scrolled past without being watched (silent mystery reel: 125
views, 0 likes, saves, shares or follows in 6 h). --silent leaves music + effects only. Big centred words on label
boxes, fast cuts, the answer held back to the end.
Four formats, all built here on this PC (light: Pillow frames piped into Remotion's ffmpeg):
  mystery   question on a strange picture -> three clues -> "guess" countdown -> reveal -> end card (15-20 s)
  number    before/after satellite swipe + one big number (8-10 s)
  zoom      from far out down to the place, the old shoreline drawn on (10-12 s)
  carousel  7 slides, 1080x1350, question first, answer last
  story     two frames in louder colours (user, 2026-12-21: "more eye-catching, colourful", every story links to
            our YouTube video): 1) a narrated 9:16 video (flowing neon frame, tilted sticker words, gradient counter,
            "the link is in the next story"); 2) a photo with the episode's YouTube cover as a video card and an
            arrow down to the LINK STICKER (Business Suite puts link stickers on photos only: Düzenle -> Daha fazla
            çıkartma -> Bağlantı)
  daily     one photo story a day for the week's video: a verified fact on its own picture + the link sticker (2026-12-22)
Sound: our own procedural music bed (tools/music_lab.py via pipeline/music.py) + pipeline/sfx.py effects.

    python tools/ig_reel.py <topic: aral-sea | new-mexico-empty | upper-peninsula> [mystery number zoom carousel story daily] [--silent]
                                         ->  %USERPROFILE%/Videos/yt-pipeline/instagram/<topic>/
Topic content lives in TOPICS below: every fact must already be verified/attributed in the episode's factcheck.md,
pictures are the episode's own (licences checked there); credits.txt collects the credit lines for the caption.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import commons  # noqa: E402
import geo  # noqa: E402
import gibs  # noqa: E402
import nasa_media  # noqa: E402

sys.path.insert(0, str(ROOT / "tools"))
VOICE = json.loads((ROOT / "docs/voice-pace.json").read_text(encoding="utf-8"))
SPEAK = "--silent" not in sys.argv  # narrated unless --silent (user, 2026-12-21)

# A full ffmpeg takes raw frames; Remotion's bundled build has no rawvideo demuxer, so it gets JPEG frames instead.
FFMPEG_FULL = shutil.which("ffmpeg")
FFMPEG = FFMPEG_FULL or str(ROOT / "remotion/node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe")
FONT = ROOT / "tools/assets/Anton-Regular.ttf"
LOGO = Path.home() / "Videos/yt-pipeline/channel-art/profile_800.png"
W, H, FPS = 1080, 1920, 30
YELLOW, BLACK, WHITE, RED = (255, 214, 0), (14, 14, 14), (255, 255, 255), (235, 52, 36)
CREDITS: list[str] = []
_fonts: dict[int, ImageFont.FreeTypeFont] = {}
_shades: dict[tuple[int, int], Image.Image] = {}


def font(size: int) -> ImageFont.FreeTypeFont:
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(str(FONT), size)
    return _fonts[size]


def ease(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def cover(img: Image.Image, w: int, h: int, zoom: float = 1.0, cx: float = 0.5, cy: float = 0.5) -> Image.Image:
    """Crop like CSS 'cover' to w x h, pushed in by `zoom` around (cx, cy), fractions of the picture."""
    iw, ih = img.size
    s = max(w / iw, h / ih) * zoom
    cw, ch = w / s, h / s
    x0 = max(0.0, min(cx * iw - cw / 2, iw - cw))  # 0 last: rounding can leave iw - cw a hair below it
    y0 = max(0.0, min(cy * ih - ch / 2, ih - ch))
    return img.resize((w, h), Image.BICUBIC, box=(x0, y0, min(iw, x0 + cw), min(ih, y0 + ch)))


def shade(im: Image.Image) -> Image.Image:
    """Dark gradient at the top and bottom so the words stay readable on bright ground."""
    key = im.size
    if key not in _shades:
        w, h = key
        col = Image.new("L", (1, h))
        for y in range(h):
            t = y / h
            col.putpixel((0, y), int(min(255, 140 * max(0.0, 1 - t / 0.30) ** 1.5 + 175 * max(0.0, (t - 0.60) / 0.40) ** 1.5)))
        _shades[key] = col.resize((w, h))
    return Image.composite(Image.new("RGB", im.size, (0, 0, 0)), im, _shades[key])


def label(im: Image.Image, lines: list[tuple[str, str]], cy: float, size: int = 112, gap: int = 14,
          rise: float = 0.0) -> None:
    """Centred lines around height cy (fraction of the frame). Styles: 'box' black words on a yellow label,
    'dark' white words on a black label, 'plain' white words with a heavy outline. `rise` (0..1) slides them in."""
    d = ImageDraw.Draw(im)
    rows = []
    for text, style in lines:
        s = size
        while True:
            x0, y0, x1, y1 = d.textbbox((0, 0), text, font=font(s))
            if x1 - x0 <= im.width - 120 - int(s * 0.56) or s <= 40:
                break
            s -= 4
        rows.append((text, style, s, x1 - x0, y1 - y0, y0))
    total = sum(r[4] + int(r[2] * 0.36) for r in rows) + gap * (len(rows) - 1)
    y = int(cy * im.height - total / 2 + (1 - ease(rise)) * 40) if rise else int(cy * im.height - total / 2)
    for text, style, s, tw, th, off in rows:
        px, py = int(s * 0.28), int(s * 0.18)
        bw, bh = tw + 2 * px, th + 2 * py
        x = (im.width - bw) // 2
        if style in ("box", "dark"):
            d.rounded_rectangle((x, y, x + bw, y + bh), radius=int(s * 0.12), fill=YELLOW if style == "box" else BLACK)
            d.text((x + px, y + py - off), text, font=font(s), fill=BLACK if style == "box" else WHITE)
        else:
            d.text((x + px, y + py - off), text, font=font(s), fill=WHITE, stroke_width=max(4, s // 13),
                   stroke_fill=BLACK)
        y += bh + gap


def flash(im: Image.Image, sec: float, length: float = 0.12) -> Image.Image:
    """A short white flash at a cut (the clue rhythm)."""
    if sec >= length:
        return im
    return Image.blend(im, Image.new("RGB", im.size, WHITE), 0.65 * (1 - sec / length))


class Reel:
    """Frames piped straight into ffmpeg (no PNG folder on the weak PC's disk)."""

    def __init__(self, out: Path, mood: str | list = "curious"):
        self.out, self.mood, self.cache = out, mood, out.parent / "cache"
        self.t, self.events = 0.0, []  # running time; (second, effect, gain) for the sound pass
        self.raw = bool(FFMPEG_FULL)
        source = (["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}"] if self.raw
                  else ["-f", "image2pipe", "-c:v", "mjpeg"])
        self.p = subprocess.Popen([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *source, "-r", str(FPS),
                                   "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                                   "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
        self.frames = 0
        self.stills: list[Image.Image] = []

    def hit(self, kind: str, at: float | None = None, gain: float = 1.0) -> None:
        """A sound effect (pipeline/sfx.py) at `at` seconds, default: the start of the next scene."""
        self.events.append((self.t if at is None else at, kind, gain, None))

    def scene(self, seconds: float, draw, say: str | None = None) -> None:
        """draw(t 0..1, sec) -> frame. `say`: the narrator's line, the scene lasts until it ends. One still per scene
        is kept for the check sheet."""
        if say and SPEAK:
            clip, sec = say_clip(say, self.cache)
            self.events.append((self.t + 0.12, "voice", 1.0, clip))
            seconds = max(seconds, sec + 0.45)
        n = max(1, round(seconds * FPS))
        for i in range(n):
            im = draw(i / max(1, n - 1), i / FPS).convert("RGB")
            if i == n // 2:
                self.stills.append(im.resize((216, 384)))
            if self.raw:
                self.p.stdin.write(im.tobytes())
            else:
                im.save(self.p.stdin, "JPEG", quality=95)
            self.frames += 1
        self.t += n / FPS

    def close(self) -> float:
        self.p.stdin.close()
        self.p.wait()
        if self.p.returncode:
            raise RuntimeError(f"ffmpeg failed for {self.out}")
        sheet = Image.new("RGB", (216 * len(self.stills), 384))
        for i, s in enumerate(self.stills):
            sheet.paste(s, (216 * i, 0))
        sheet.save(self.out.with_name(self.out.stem + "_sheet.jpg"), quality=85)
        _audio(self.out, self.frames / FPS, self.events, self.mood)
        return self.frames / FPS


def _audio(video: Path, dur: float, events: list, mood: str | list) -> None:
    """Our own procedural music bed (no samples: no licence, nothing for Content ID) plus the pipeline's
    synthetic effects, muxed into the reel (user, 2026-12-21: own music + effects)."""
    import numpy as np
    import soundfile as sf
    import music
    import sfx
    wav = video.with_suffix(".music.wav")
    music.build(mood if isinstance(mood, list) else [(0.0, mood)], dur + 4.0, wav, seed=7)  # list: [(second, mood), ...];
    # 4 s longer than the film: the bed's own ending fell inside it and the last two seconds went flat
    bed, sr = sf.read(wav, always_2d=True)
    assert sr == sfx.SR, (sr, sfx.SR)
    n_all = int(dur * sr)
    bed = bed[:n_all].T
    if bed.shape[1] < n_all:
        bed = np.pad(bed, ((0, 0), (0, n_all - bed.shape[1])))
    duck, voice = np.full(n_all, 0.55), np.zeros(n_all)
    for at, kind, gain, data in events:  # the narrator: music ducks ~9 dB under every line
        if kind != "voice":
            continue
        i0 = int(at * sr)
        m = min(len(data), n_all - i0)
        if m > 0:
            voice[i0:i0 + m] += data[:m] * gain
            duck[max(0, i0 - int(0.15 * sr)):min(n_all, i0 + m + int(0.25 * sr))] = 0.2
    k = int(0.12 * sr)  # smooth the duck ramps (moving average by cumulative sum)
    c = np.cumsum(np.insert(duck, 0, 0.0))
    sm = (c[k:] - c[:-k]) / k
    duck = np.concatenate([np.full(k // 2, sm[0]), sm, np.full(n_all - len(sm) - k // 2, sm[-1])])
    track = bed * duck + voice * (0.8 / max(1e-6, float(np.abs(voice).max())))
    for at, kind, gain, _ in events:
        if kind == "voice":
            continue
        s = np.asarray(sfx.sound(kind), dtype=np.float64)
        s = np.vstack([s, s]) if s.ndim == 1 else (s if s.shape[0] == 2 else s.T)
        i0 = int(at * sr)
        n = min(s.shape[1], track.shape[1] - i0)
        if n > 0:
            track[:, i0:i0 + n] += s[:, :n] * 0.8 * gain
    fade = int(0.8 * sr)
    track[:, -fade:] *= np.linspace(1.0, 0.0, fade)
    peak = float(np.abs(track).max())
    if peak > 0.93:
        track *= 0.93 / peak
    sf.write(wav, track.T.astype(np.float32), sr, subtype="PCM_16")
    # Instagram plays at about -14 LUFS: scaling to the loudest hit left the narrator at -18.8 (channel trailer, 2026-12-22), so
    # the whole mix is raised to -14 and a limiter holds only the hits
    m = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    loud = [float(x.split()[1]) for x in m.splitlines() if x.strip().startswith("I:")]
    gain = min(9.0, max(-6.0, -14.0 - loud[-1])) if loud else 0.0
    tmp = video.with_suffix(".tmp.mp4")
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(video), "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", f"volume={gain:.2f}dB,alimiter=limit=0.82:attack=3:release=80:level=false", "-ar", "48000",
                    "-c:a", "aac", "-b:a", "160k", "-shortest",
                    "-movflags", "+faststart", str(tmp)], check=True)
    wav.unlink()
    import time
    alt = video.with_name(video.stem + "_sound.mp4")
    for k in range(40):  # Windows: a player, Explorer thumbnails or the virus scan can hold a fresh file a moment
        try:
            tmp.replace(video if k < 20 else alt)
            if k >= 20:
                print(f"  {video.name} is open elsewhere: the version with sound is {alt.name}", flush=True)
            return
        except PermissionError:
            time.sleep(0.5)
    raise PermissionError(f"{tmp} could not be moved into place: close the player showing it and run again")


# ---------------------------------------------------------------------------------------------- pictures

def photo(key: str) -> Image.Image:
    """An episode picture: Commons 'File:...' or 'nasa:<id>'; its credit line is kept for the caption."""
    path, credit = (nasa_media.fetch(key) if key.startswith("nasa:") else commons.fetch(key))
    if credit and credit not in CREDITS:
        CREDITS.append(credit)
    return Image.open(path).convert("RGB")


def say_clip(text: str, cache: Path):
    """The channel narrator (voice, model and speed from docs/voice-pace.json): one paid call per line, cached by
    text, so a rebuild costs nothing. Returns (mono 48 kHz samples, seconds)."""
    import hashlib
    import numpy as np
    import eleven_voice
    key = hashlib.sha1(f"{VOICE['voice_id']}|{sorted(VOICE['settings'].items())}|{text}".encode()).hexdigest()[:16]
    f = cache / f"voice_{key}.npy"
    if not f.exists():
        pcm, _, _ = eleven_voice.tts(text, VOICE["voice_id"], dict(VOICE["settings"]))
        a = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0  # 24 kHz -> 48 kHz
        np.save(f, np.interp(np.arange(0, len(a), 0.5), np.arange(len(a)), a).astype(np.float32))
    a = np.load(f)
    return a, len(a) / 48000


def vbox(lon: float, lat: float, lat_span: float, aspect: float = W / H) -> tuple[float, float, float, float]:
    """Unit-Mercator box of the frame's shape centred on (lon, lat) in Mercator (so every zoom level shares the
    centre), as tall as lat_span degrees around that latitude."""
    h = geo.my(lat - lat_span / 2) - geo.my(lat + lat_span / 2)
    x, y = geo.mx(lon), geo.my(lat)
    return x - h * aspect / 2, y - h / 2, x + h * aspect / 2, y + h / 2


def raster(layer: str, box, px: int, cache: Path, when: str | None = None) -> Image.Image:
    """A GIBS layer cut exactly to `box` (the tiles come back a little larger)."""
    out = cache / f"{layer}_{when or 'static'}_{'_'.join(f'{v:.5f}' for v in box)}.webp"
    r = gibs.backdrop(layer, box, px, out, False, None, when=when)
    if not r:
        raise RuntimeError(f"no {layer} image for {box} {when or ''}")
    img = Image.open(out).convert("RGBA")
    bg = Image.new("RGBA", img.size, (8, 14, 30, 255))
    img = Image.alpha_composite(bg, img).convert("RGB")
    sx, sy = img.width / (r["x1"] - r["x0"]), img.height / (r["y1"] - r["y0"])
    crop = ((box[0] - r["x0"]) * sx, (box[1] - r["y0"]) * sy, (box[2] - r["x0"]) * sx, (box[3] - r["y0"]) * sy)
    credit = {"modis": gibs.MODIS_CREDIT, "night": "Night lights: NASA Black Marble (VIIRS), via NASA GIBS"}.get(
        layer, "Map imagery: NASA Blue Marble, via NASA GIBS")
    if credit not in CREDITS:
        CREDITS.append(credit)
    return img.resize((px, round(px * (box[3] - box[1]) / (box[2] - box[0]))), Image.BICUBIC, box=crop)


def outline(img: Image.Image, box, geojson: Path, color=RED, width: int = 7, skip_inner: bool = False) -> Image.Image:
    """Draw a GeoJSON outline (an old shoreline, a county) onto a picture of `box`. skip_inner leaves out the features
    geo/make_regions.py marks role 'inner' (the inside lines of a region)."""
    im = img.copy()
    d = ImageDraw.Draw(im)
    g = json.loads(geojson.read_text(encoding="utf-8"))
    sx, sy = im.width / (box[2] - box[0]), im.height / (box[3] - box[1])

    def rings(geom):
        if geom["type"] == "Polygon":
            yield from geom["coordinates"]
        elif geom["type"] == "MultiPolygon":
            for poly in geom["coordinates"]:
                yield from poly
        elif geom["type"] == "LineString":
            yield geom["coordinates"]
        elif geom["type"] == "MultiLineString":
            yield from geom["coordinates"]

    feats = g["features"] if g.get("type") == "FeatureCollection" else [g]
    for f in feats:
        if skip_inner and (f.get("properties") or {}).get("role") == "inner":
            continue
        geom = f.get("geometry", f)
        closed = geom["type"] in ("Polygon", "MultiPolygon")
        for ring in rings(geom):
            pts = [((geo.mx(lon) - box[0]) * sx, (geo.my(lat) - box[1]) * sy) for lon, lat in ring]
            d.line(pts + pts[:1] if closed else pts, fill=color, width=width, joint="curve")
    return im


def fill(img: Image.Image, box, geojson: Path, color=RED, alpha: int = 120) -> Image.Image:
    """The area of `geojson` in a see-through colour, so it reads at phone size (an outline alone does not)."""
    d = json.loads(geojson.read_text(encoding="utf-8"))
    mask = Image.new("L", img.size, 0)
    dr = ImageDraw.Draw(mask)
    for g in d.get("features", [d]):
        if (g.get("properties") or {}).get("role") == "inner":
            continue
        g = g.get("geometry") or g
        for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            dr.polygon([at(img, box, *q[:2]) for q in poly[0]], fill=alpha)
    out = img.copy()
    out.paste(Image.new("RGB", img.size, color), (0, 0), mask)
    return out


def at(img: Image.Image, box, lon: float, lat: float) -> tuple[float, float]:
    """Pixel position of (lon, lat) on a picture of `box`."""
    return ((geo.mx(lon) - box[0]) * img.width / (box[2] - box[0]),
            (geo.my(lat) - box[1]) * img.height / (box[3] - box[1]))


def tag(im: Image.Image, x: float, y: float, text: str, size: int = 64, style: str = "dark") -> None:
    """A small label centred on pixel (x, y): 'dark' white on black, 'box' black on yellow (a place name on a map)."""
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=font(size))
    px, py = int(size * 0.28), int(size * 0.18)
    bw, bh = x1 - x0 + 2 * px, y1 - y0 + 2 * py
    bx, by = int(x - bw / 2), int(y - bh / 2)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=int(size * 0.12), fill=YELLOW if style == "box" else BLACK)
    d.text((bx + px, by + py - y0), text, font=font(size), fill=BLACK if style == "box" else WHITE)


def ring(img: Image.Image, box, lon: float, lat: float, km: float, color=YELLOW, width: int = 7,
         dot: int = 0) -> tuple[float, float, float]:
    """A circle of `km` radius round (lon, lat), plus a red dot of `dot` px at the centre. Returns (x, y, radius px)."""
    d = ImageDraw.Draw(img)
    x, y = at(img, box, lon, lat)
    dl = km / 111.32
    r = (geo.my(lat - dl) - geo.my(lat + dl)) / 2 * img.height / (box[3] - box[1])
    d.ellipse((x - r, y - r, x + r, y + r), outline=color, width=width)
    if dot:
        d.ellipse((x - dot - 4, y - dot - 4, x + dot + 4, y + dot + 4), fill=WHITE)
        d.ellipse((x - dot, y - dot, x + dot, y + dot), fill=RED)
    return x, y, r


def end_card(bg: Image.Image, line1: str) -> Image.Image:
    im = Image.blend(bg.filter(ImageFilter.GaussianBlur(22)), Image.new("RGB", bg.size, BLACK), 0.55)
    logo = Image.open(LOGO).convert("RGBA").resize((380, 380), Image.LANCZOS)
    mask = Image.new("L", logo.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 379, 379), fill=255)
    im.paste(logo, ((im.width - 380) // 2, int(im.height * 0.25)), mask)
    label(im, [(line1, "plain")], 0.55, 86)
    label(im, [("INK & ORBIT", "box")], 0.635, 124)
    label(im, [("ON YOUTUBE  ·  LINK IN BIO", "dark")], 0.72, 58)
    return im


# ---------------------------------------------------------------------------------------------- formats

# Heights of the words (fractions of the frame). A series may bring its own in t["layout"]; HIGH = the number at the top, so that the map shape in
# 0.46..0.76 stays free, and nothing under Instagram's own caption and buttons (from about 0.84 down).
PLACES = {"low": 0.86, "note": 0.75, "clue": 0.80, "number": 0.42, "caption": 0.62, "story_number": 0.40, "story_caption": (0.545, 0.62), "story_legend": 0.215}
HIGH = {"low": 0.80, "note": 0.725, "clue": 0.71, "number": 0.205, "caption": 0.345, "story_number": 0.262, "story_caption": (0.385, 0.452), "story_legend": 0.80}


def _place(t: dict, key: str):
    return t.get("layout", {}).get(key, PLACES[key])


def make_mystery(t: dict, out: Path) -> float:
    r = Reel(out, "tension")
    first = t["hook_photo"]
    r.scene(2.6, lambda u, s: _hook(first, t, u, s), say=t["say"]["mystery"][0])
    for i, (img, words) in enumerate(t["clues"]):
        r.hit("whoosh")
        r.scene(2.4, lambda u, s, img=img, words=words, i=i: _clue(img, words, i + 1, u, s, _place(t, "clue")),
                say=t["say"]["mystery"][i + 1])
    dark = Image.blend(cover(t["clues"][-1][0], W, H).filter(ImageFilter.GaussianBlur(16)),
                       Image.new("RGB", (W, H), BLACK), 0.5)

    def guess(u, s):
        im = dark.copy()
        label(im, [("GUESS THE PLACE", "box")], 0.34, 118)
        n = 3 - min(2, int(s / 0.6))
        label(im, [(str(n), "plain")], 0.55, 330)
        label(im, [("WRITE IT IN THE COMMENTS", "dark")], 0.76, 58)
        return im
    r.hit("whoosh")
    for k in range(3):
        r.hit("pop", r.t + 0.6 * k)
    r.scene(1.8, guess, say=t["say"]["mystery"][4])
    # the reveal: by default the then-and-now pair; a topic without one gives its own pictures and bottom labels
    before, after = t.get("reveal_before", t["sat_before"]), t.get("reveal_after", t["sat_after_lined"])
    y_before, y_after = t.get("reveal_labels", (t["year_before"], t["year_after"]))

    def reveal(u, s):
        k = ease((s - 1.2) / 1.6)
        im = Image.blend(cover(before, W, H, 1.0 + 0.04 * u), cover(after, W, H, 1.0 + 0.04 * u), k)
        im = shade(flash(im, s))
        label(im, [(t["answer"], "box")], 0.14, 128, rise=min(1.0, s / 0.3))
        label(im, [(y_before if k < 0.5 else y_after, "dark")], _place(t, "low"), 92)
        if k >= 1.0:
            label(im, [(t["outline_note"], "plain")], _place(t, "note"), 60)
        return im
    r.hit("whoosh_long", r.t + 1.0)
    r.scene(4.6, reveal, say=t["say"]["mystery"][5])
    card = end_card(cover(after, W, H), "WHY? THE FULL STORY")
    r.hit("sting")
    r.scene(2.6, lambda u, s: card, say=t["say"]["mystery"][6])
    return r.close()


def _hook(img: Image.Image, t: dict, u: float, s: float) -> Image.Image:
    im = shade(cover(img, W, H, 1.0 + t.get("hook_zoom", 0.10) * u, *t.get("hook_focus", (0.5, 0.5))))
    label(im, [(t["series"], "dark")], 0.10, 56)
    label(im, t["question"], t.get("hook_y", 0.47), 124, rise=min(1.0, s / 0.25))  # a map hook keeps its middle free
    return im


def _clue(img: Image.Image, words: list[str], n: int, u: float, s: float, y: float = 0.80) -> Image.Image:
    im = shade(flash(cover(img, W, H, 1.06 + 0.08 * u), s))
    label(im, [(f"CLUE {n}", "box")], 0.13, 84)
    label(im, [(w, "plain") for w in words], y, 104, rise=min(1.0, s / 0.25))
    return im


def make_number(t: dict, out: Path) -> float:
    r = Reel(out)
    before, after, lined = t["sat_before"], t["sat_after"], t["sat_after_lined"]

    def open_(u, s):
        im = shade(cover(before, W, H, 1.0 + 0.03 * u))
        label(im, [(t["year_before"], "dark")], _place(t, "low"), 96)
        label(im, t["number_hook"], 0.15, 112, rise=min(1.0, s / 0.25))
        return im
    r.scene(1.6, open_, say=t["say"]["number"][0])

    def swipe(u, s):
        edge = int(H * ease(u))
        a, b = cover(before, W, H, 1.03), cover(after, W, H, 1.03)
        im = a.copy()
        im.paste(b.crop((0, 0, W, edge)), (0, 0))
        im = shade(im)
        d = ImageDraw.Draw(im)
        d.rectangle((0, edge - 5, W, edge + 5), fill=YELLOW)
        label(im, [(t["year_after"] if edge > H * 0.5 else t["year_before"], "dark")], _place(t, "low"), 96)
        return im
    r.hit("swoosh")
    r.scene(2.2, swipe, say=t["say"]["number"][1])

    def count(u, s):  # a share counted down from 100 %, or a fixed figure ("2 IN 3") that pops in
        im = shade(cover(lined, W, H, 1.03 + 0.03 * u))
        if t.get("number_text"):
            label(im, [(t["number_text"], "plain")], _place(t, "number"), 300, rise=min(1.0, s / 0.3))
        else:
            v = round(100 + (t["number_to"] - 100) * ease(s / 1.4))
            label(im, [(f"{v}%", "plain")], _place(t, "number"), 300)
        label(im, t["number_caption"], _place(t, "caption"), 84)
        label(im, [(t.get("number_bottom", t["year_after"]), "dark")], _place(t, "low"), 96 if "number_bottom" not in t else 56)
        return im
    r.hit("pop", r.t + (0.05 if t.get("number_text") else 1.4))
    r.scene(3.2, count, say=t["say"]["number"][2])
    card = end_card(cover(after, W, H), t.get("number_card", "WHAT HAPPENED HERE?"))
    r.hit("sting")
    r.scene(2.2, lambda u, s: card, say=t["say"]["number"][3])
    return r.close()


def make_zoom(t: dict, out: Path) -> float:
    """Zoom from far out to the place through three rasters (log-scale widths, cross-faded hand-overs)."""
    r = Reel(out)
    lon, lat = t["center"]
    levels = t["zoom_levels"]  # [(image, box)], coarse first, all centred on (lon, lat)
    cx, cy = geo.mx(lon), geo.my(lat)
    w0, w1 = (levels[0][1][2] - levels[0][1][0]) * 0.97, levels[-1][1][2] - levels[-1][1][0]

    def view(wu: float) -> Image.Image:
        def crop(img, box):
            sx, sy = img.width / (box[2] - box[0]), img.height / (box[3] - box[1])
            hu = wu * H / W
            c = (max(0.0, (cx - wu / 2 - box[0]) * sx), max(0.0, (cy - hu / 2 - box[1]) * sy),
                 min(img.width, (cx + wu / 2 - box[0]) * sx), min(img.height, (cy + hu / 2 - box[1]) * sy))
            return img.resize((W, H), Image.BICUBIC, box=c)
        fit = [i for i, (_, b) in enumerate(levels) if b[2] - b[0] >= wu] or [0]
        k = fit[-1]
        im = crop(*levels[k])
        if k > 0:  # just arrived on a finer level: fade from the coarser one
            fw = levels[k][1][2] - levels[k][1][0]
            a = (fw - wu) / (0.30 * fw)
            if a < 1:
                im = Image.blend(crop(*levels[k - 1]), im, max(0.0, a))
        return im

    steps = []  # [(seconds, [(text, style)]), ...] during the move, each as long as its narrator line
    for k, (sec, words) in enumerate(t["zoom_words"]):
        if not SPEAK:
            steps.append((sec, words))
            continue
        clip, cs = say_clip(t["say"]["zoom"][k], r.cache)
        r.events.append((sum(x for x, _ in steps) + 0.12, "voice", 1.0, clip))
        steps.append((max(sec, cs + 0.4), words))

    def move(u, s):
        wu = w0 * (w1 / w0) ** ease(u)
        im = shade(view(wu))
        acc = 0.0
        for sec, words in steps:
            if acc <= s < acc + sec:
                label(im, words, 0.15, 104, rise=min(1.0, (s - acc) / 0.25))
            acc += sec
        return im
    r.hit("whoosh_long")
    r.scene(sum(sec for sec, _ in steps), move)
    final, lined = levels[-1][0], t["zoom_final_lined"]

    def arrive(u, s):
        a = ease(s / 0.8)
        im = shade(Image.blend(cover(final, W, H), cover(lined, W, H), a))
        label(im, t["zoom_line_words"], 0.15, 100, rise=min(1.0, s / 0.25))
        if s > 1.6:
            label(im, t["zoom_last_words"], 0.80, 96, rise=min(1.0, (s - 1.6) / 0.25))
        return im
    r.hit("air")
    r.scene(4.2, arrive, say=t["say"]["zoom"][2])
    card = end_card(cover(final, W, H), t.get("zoom_card", "HOW DID A SEA DISAPPEAR?"))
    r.hit("sting")
    r.scene(2.2, lambda u, s: card, say=t["say"]["zoom"][3])
    return r.close()


def make_carousel(t: dict, out_dir: Path) -> list[Path]:
    paths = []
    for i, (img, top, bottom) in enumerate(t["slides"], 1):
        im = shade(cover(img, 1080, 1350, 1.04))
        if top:
            label(im, top, 0.15, 96)
        if bottom:
            label(im, bottom, 0.83, 84)
        d = ImageDraw.Draw(im)
        d.text((1040, 1300), f"{i}/{len(t['slides'])}", font=font(40), fill=WHITE, anchor="rs",
               stroke_width=3, stroke_fill=BLACK)
        if i == 1:
            label(im, [("SWIPE  →", "dark")], 0.93, 50)
        p = out_dir / f"carousel_{i:02d}.jpg"
        im.save(p, quality=92)
        paths.append(p)
    sheet = Image.new("RGB", (216 * len(paths), 270))
    for i, p in enumerate(paths):
        sheet.paste(Image.open(p).resize((216, 270)), (216 * i, 0))
    sheet.save(out_dir / "carousel_sheet.jpg", quality=85)
    return paths


# ---------------------------------------------------------------------------------------------- story

PINK, CYAN, ORANGE, PURPLE = (255, 46, 136), (0, 224, 255), (255, 140, 0), (124, 58, 237)
LINK_AT = 0.79  # where the link sticker goes (set by hand in Business Suite); no words on this band
_RING: dict = {}
_LOGO: list = []


def _grad(w: int, h: int, colors: list, phase: float = 0.0, vertical: bool = False,
          cycle: bool = False) -> Image.Image:
    """A linear gradient through `colors`; cycle=True wraps back to the first colour and `phase` makes it flow."""
    import numpy as np
    n = h if vertical else w
    t = np.arange(n) / max(1, n - 1)
    cs = np.array(list(colors) + ([colors[0]] if cycle else []), dtype=np.float32)
    pos = (((t + phase) % 1.0) if cycle else t) * (len(cs) - 1)
    i = np.minimum(pos.astype(int), len(cs) - 2)
    f = (pos - i)[:, None]
    line = (cs[i] * (1 - f) + cs[i + 1] * f).astype(np.uint8)
    arr = np.repeat(line[:, None, :], w, 1) if vertical else np.repeat(line[None, :, :], h, 0)
    return Image.fromarray(np.ascontiguousarray(arr), "RGB")


def _pop(t: float) -> float:
    """0 -> 1 with a small overshoot: a sticker slapped on."""
    t = min(max(t, 0.0), 1.0)
    return 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2


def vivid(img: Image.Image) -> Image.Image:
    from PIL import ImageEnhance
    return ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.35)).enhance(1.08)


def sticker(im: Image.Image, text: str, cy: float, size: int, fill, ink=BLACK, angle: float = 0.0,
            pop: float = 1.0, cx: float = 0.5, play: bool = False) -> None:
    """Words on a tilted label with a white edge and a drop shadow, like a sticker. `fill`: a colour, or a list of
    colours for a gradient; `pop` scales it (slap-on animation); `play` puts a red play button before the words."""
    if pop <= 0.02:
        return
    d = ImageDraw.Draw(im)
    while True:
        x0, y0, x1, y1 = d.textbbox((0, 0), text, font=font(size))
        ih = y1 - y0
        lead = int(ih * 1.42) + int(size * 0.28) if play else 0
        if x1 - x0 + lead + int(size * 0.6) <= W - 180 or size <= 40:
            break
        size -= 4
    px, py, r, m = int(size * 0.30), int(size * 0.20), int(size * 0.22), 26
    bw, bh = x1 - x0 + lead + 2 * px, y1 - y0 + 2 * py
    tile = Image.new("RGBA", (bw + 2 * m, bh + 2 * m), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.rounded_rectangle((m + 10, m + 12, m + bw + 10, m + bh + 12), radius=r, fill=(0, 0, 0, 150))
    if isinstance(fill, list):
        mask = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=r, fill=255)
        tile.paste(_grad(bw, bh, fill), (m, m), mask)
    else:
        td.rounded_rectangle((m, m, m + bw, m + bh), radius=r, fill=fill)
    td.rounded_rectangle((m, m, m + bw, m + bh), radius=r, outline=WHITE, width=6)
    if play:
        iw, ix, iy = int(ih * 1.42), m + px, m + py
        td.rounded_rectangle((ix - 4, iy - 4, ix + iw + 4, iy + ih + 4), radius=int(ih * 0.32), fill=WHITE)
        td.rounded_rectangle((ix, iy, ix + iw, iy + ih), radius=int(ih * 0.28), fill=(255, 0, 0))
        td.polygon([(ix + iw * 0.40, iy + ih * 0.26), (ix + iw * 0.40, iy + ih * 0.74),
                    (ix + iw * 0.68, iy + ih * 0.5)], fill=WHITE)
    td.text((m + px + lead, m + py - y0), text, font=font(size), fill=ink)
    if angle:
        tile = tile.rotate(angle, resample=Image.BICUBIC, expand=True)
    if abs(pop - 1.0) > 0.01:
        tile = tile.resize((max(1, round(tile.width * pop)), max(1, round(tile.height * pop))), Image.BICUBIC)
    im.paste(tile, (round(cx * W - tile.width / 2), round(cy * im.height - tile.height / 2)), tile)


def neon(im: Image.Image, phase: float) -> Image.Image:
    """A glowing frame round the story in flowing cyan, pink and yellow (the channel's neon, louder)."""
    import numpy as np
    if not _RING:
        core = Image.new("L", (W, H), 0)
        ImageDraw.Draw(core).rounded_rectangle((18, 18, W - 19, H - 19), radius=60, outline=255, width=12)
        glow = core.filter(ImageFilter.GaussianBlur(14))
        g = np.maximum(np.asarray(core, np.float32), np.asarray(glow, np.float32) * 2.2).clip(0, 255) / 255
        ys, xs = np.nonzero(g > 0.03)
        _RING.update(ys=ys, xs=xs, a=g[ys, xs][:, None],
                     ang=(np.arctan2(ys - H / 2, (xs - W / 2) * H / W) / (2 * np.pi)) % 1.0)
    cs = np.array([CYAN, PINK, YELLOW, CYAN], dtype=np.float32)
    pos = ((_RING["ang"] + phase) % 1.0) * 3
    i = np.minimum(pos.astype(int), 2)
    f = (pos - i)[:, None]
    rgb = cs[i] * (1 - f) + cs[i + 1] * f
    arr = np.array(im)
    ys, xs, a = _RING["ys"], _RING["xs"], _RING["a"]
    arr[ys, xs] = (arr[ys, xs] * (1 - a) + rgb * a).astype(np.uint8)
    return Image.fromarray(arr)


def arrow(im: Image.Image, cx: float, cy: float, s: float, size: int = 170, right: bool = False) -> None:
    """A fat gradient arrow that bounces: down at the link sticker, or right ('tap for the next story')."""
    import math
    w, h, m = size, int(size * 1.15), 12
    shape = Image.new("L", (w + 2 * m, h + 2 * m), 0)
    d = ImageDraw.Draw(shape)
    sw = int(w * 0.38)
    d.rectangle((m + (w - sw) // 2, m, m + (w + sw) // 2, m + int(h * 0.52)), fill=255)
    d.polygon([(m, m + int(h * 0.46)), (m + w, m + int(h * 0.46)), (m + w // 2, m + h)], fill=255)
    fill = _grad(w + 2 * m, h + 2 * m, [YELLOW, ORANGE, PINK], vertical=True)
    if right:  # PIL turns counter-clockwise: down -> right
        shape, fill = shape.rotate(90, expand=True), fill.rotate(90, expand=True)
    edge = shape.filter(ImageFilter.MaxFilter(11))
    hop = 24 * abs(math.sin(s * math.pi * 1.6))
    x = round(cx * W - shape.width / 2 + (hop if right else 0))
    y = round(cy * H - shape.height / 2 + (0 if right else hop))
    im.paste((14, 14, 14), (x, y, x + shape.width, y + shape.height), edge)
    im.paste(fill, (x, y), shape)


def yt_thumb(video_id: str, cache: Path) -> Image.Image:
    """The episode's live YouTube cover (our own picture), as viewers see it after any A/B test."""
    import urllib.request
    f = cache / f"yt_{video_id}.jpg"
    if not f.exists():
        for name in ("maxresdefault", "hqdefault"):
            try:
                req = urllib.request.Request(f"https://i.ytimg.com/vi/{video_id}/{name}.jpg",
                                             headers={"User-Agent": "Mozilla/5.0"})
                f.write_bytes(urllib.request.urlopen(req, timeout=30).read())
                break
            except OSError:
                continue
    return Image.open(f).convert("RGB")


def sparkles(im: Image.Image, pts: list, s: float) -> None:
    """Twinkling four-point stars: [(x, y, radius px, colour, offset)], x/y as fractions of the frame."""
    import math
    d = ImageDraw.Draw(im)
    for x, y, r, c, o in pts:
        rr = r * (0.35 + 0.65 * abs(math.sin((s * 1.4 + o) * math.pi)))
        star = []
        for j in range(8):
            a = j * math.pi / 4 - math.pi / 2
            q = rr if j % 2 == 0 else rr * 0.26
            star.append((x * W + q * math.cos(a), y * H + q * math.sin(a)))
        d.polygon(star, fill=c, outline=BLACK)


def big_number(im: Image.Image, text: str, cy: float, size: int, colors: list) -> None:
    """A huge number with a gradient fill, a heavy black edge and a drop shadow."""
    d = ImageDraw.Draw(im)
    c = (W // 2, round(cy * H))
    d.text((c[0] + 12, c[1] + 16), text, font=font(size), fill=BLACK, anchor="mm", stroke_width=18,
           stroke_fill=BLACK)
    d.text(c, text, font=font(size), fill=BLACK, anchor="mm", stroke_width=18, stroke_fill=BLACK)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).text(c, text, font=font(size), fill=255, anchor="mm")
    b = mask.getbbox()
    if b:
        im.paste(_grad(b[2] - b[0], b[3] - b[1], colors, vertical=True), b[:2], mask.crop(b))


def logo_ring(im: Image.Image, cy: float, size: int, phase: float) -> None:
    """The channel logo in a flowing gradient ring."""
    if not _LOGO:
        _LOGO.append(Image.open(LOGO).convert("RGB").resize((size, size), Image.LANCZOS))
    o = size + 36
    ring = _grad(o, o, [CYAN, PINK, YELLOW], phase=phase, cycle=True)
    m1 = Image.new("L", (o, o), 0)
    ImageDraw.Draw(m1).ellipse((0, 0, o - 1, o - 1), fill=255)
    x, y = (W - o) // 2, round(cy * H - o / 2)
    im.paste(ring, (x, y), m1)
    m2 = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m2).ellipse((0, 0, size - 1, size - 1), fill=255)
    im.paste(_LOGO[0], (x + 18, y + 18), m2)


def make_story(t: dict, out: Path) -> float:
    """Story 1 of 2: before -> swipe -> counter -> closing card that sends the viewer on to story 2 (the link card:
    Business Suite puts link stickers on photos only, not on videos). The narrator lines are the number reel's
    (already OK'd and cached: no new credits)."""
    st = t["story"]
    lines = t["say"][st.get("say", "number")]
    r = Reel(out)
    before, after, lined = (vivid(t[k]) for k in ("sat_before", "sat_after", "sat_after_lined"))
    glints = [(0.88, 0.235, 34, YELLOW, 0.0), (0.10, 0.47, 30, CYAN, 0.4), (0.90, 0.50, 26, PINK, 0.8),
              (0.13, 0.62, 36, YELLOW, 0.2)]  # clear of the words in every scene

    def top(im: Image.Image, s: float) -> Image.Image:  # every scene: the YouTube badge and the flowing frame
        sticker(im, st["badge"], 0.135, 54, [PINK, ORANGE], WHITE, -2, play=True)
        return neon(im, 0.22 * (r.t + s))

    def open_(u, s):
        im = shade(cover(before, W, H, 1.0 + 0.04 * u))
        sticker(im, t["year_before"], 0.215, 58, CYAN, BLACK, 0, _pop((s - 0.5) / 0.3))
        sticker(im, st["open"][0], 0.31, 100, PURPLE, WHITE, -3, _pop(s / 0.35))
        sticker(im, st["open"][1], 0.395, 116, YELLOW, BLACK, 2, _pop((s - 0.25) / 0.35))
        sparkles(im, glints[:2], s)
        return top(im, s)
    r.hit("pop", r.t + 0.05)
    r.hit("pop", r.t + 0.3)
    r.scene(2.4, open_, say=lines[0])

    def swipe(u, s):
        k = ease(s / 1.6)
        edge = int(H * k)
        im = cover(before, W, H, 1.04)
        im.paste(cover(after, W, H, 1.04).crop((0, 0, W, edge)), (0, 0))
        im = shade(im)
        if 0 < edge < H:
            im.paste(_grad(W, 16, [CYAN, PINK, YELLOW], phase=s, cycle=True), (0, max(0, edge - 8)))
        late = k > 0.5
        sticker(im, t["year_after"] if late else t["year_before"], 0.215, 58, PINK if late else CYAN,
                WHITE if late else BLACK)
        sticker(im, st["later"], 0.31, 110, CYAN, BLACK, -2, _pop(s / 0.35))
        return top(im, s)
    r.hit("swoosh")
    r.scene(2.4, swipe, say=lines[1])

    def count(u, s):
        im = shade(cover(lined, W, H, 1.04 + 0.03 * u))
        sticker(im, st["legend"], _place(t, "story_legend"), 50, RED, WHITE)
        if st.get("number"):  # a fixed figure ("2 IN 3") slapped on like the stickers
            big_number(im, st["number"], _place(t, "story_number"), round(330 * min(1.0, 0.6 + 0.4 * _pop(s / 0.35))), [YELLOW, ORANGE, PINK])
        else:
            big_number(im, f"{round(100 + (st['to'] - 100) * ease(s / 1.4))}%", _place(t, "story_number"), 330, [YELLOW, ORANGE, PINK])
        if s > 1.4:
            sticker(im, st["caption"][0], _place(t, "story_caption")[0], 84, PURPLE, WHITE, -2, _pop((s - 1.4) / 0.3))
            sticker(im, st["caption"][1], _place(t, "story_caption")[1], 100, YELLOW, BLACK, 3, _pop((s - 1.6) / 0.3))
            sparkles(im, glints, s)
        return top(im, s)
    r.hit("pop", r.t + 1.4)
    r.hit("pop", r.t + 1.6)
    r.scene(3.2, count, say=lines[2])

    tint = Image.blend(cover(after, W, H).filter(ImageFilter.GaussianBlur(18)),
                       _grad(W, H, [PURPLE, PINK], vertical=True), 0.55)

    def card(u, s):
        im = tint.copy()
        logo_ring(im, 0.255, 250, 0.3 * (r.t + s))
        sticker(im, st["cta"][0], 0.405, 100, YELLOW, BLACK, -3, _pop(s / 0.35))
        sticker(im, st["cta"][1], 0.49, 92, CYAN, BLACK, 2, _pop((s - 0.3) / 0.35))
        sticker(im, st["next"], 0.61, 70, [PINK, PURPLE], WHITE, -2, _pop((s - 0.9) / 0.35))
        if s > 1.2:
            arrow(im, 0.5, 0.715, s, 150, right=True)
        sparkles(im, [(0.15, 0.21, 34, YELLOW, 0.0), (0.85, 0.30, 30, CYAN, 0.4), (0.14, 0.70, 30, PINK, 0.8),
                      (0.86, 0.80, 36, YELLOW, 0.2)], s)
        return top(im, s)
    r.hit("sting")
    r.hit("pop", r.t + 0.9)
    r.scene(5.0, card, say=lines[3])
    return r.close()


def _link_card(out: Path, bg: Image.Image, badge: str, head: str, pic: Image.Image, lines: list[str], play: bool = True,
               tint: tuple = (PURPLE, PINK), at: tuple[float, float] = (0.5, 0.5), zoom: float = 1.0) -> Path:
    """A photo story that carries a link sticker: badge, headline, one picture as a tilted card, two lines and an arrow
    down to LINK_AT, where the sticker goes by hand (Business Suite: Düzenle -> Daha fazla çıkartma -> Bağlantı)."""
    im = Image.blend(cover(vivid(bg), W, H).filter(ImageFilter.GaussianBlur(18)), _grad(W, H, list(tint), vertical=True), 0.55)
    sticker(im, badge, 0.135, 54, [PINK, ORANGE], WHITE, -2, play=True)
    sticker(im, head, 0.235, 92, YELLOW, BLACK, -3)
    tw = 900
    thumb = cover(pic, tw, round(tw * 9 / 16), zoom, *at)
    card = Image.new("RGBA", (tw + 60, thumb.height + 60), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((22, 26, tw + 50, thumb.height + 54), radius=34, fill=(0, 0, 0, 150))
    cd.rounded_rectangle((12, 12, tw + 47, thumb.height + 47), radius=34, fill=WHITE)
    mask = Image.new("L", thumb.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, thumb.height - 1), radius=24, fill=255)
    card.paste(thumb, (30, 30), mask)
    if play:  # a red play button over the episode's cover
        pw, ph = 150, 106
        px, py = 30 + (tw - pw) // 2, 30 + (thumb.height - ph) // 2
        cd.rounded_rectangle((px - 6, py - 6, px + pw + 6, py + ph + 6), radius=34, fill=WHITE)
        cd.rounded_rectangle((px, py, px + pw, py + ph), radius=30, fill=(255, 0, 0))
        cd.polygon([(px + pw * 0.40, py + ph * 0.27), (px + pw * 0.40, py + ph * 0.73), (px + pw * 0.68, py + ph * 0.5)],
                   fill=WHITE)
    card = card.rotate(2, resample=Image.BICUBIC, expand=True)
    im.paste(card, ((W - card.width) // 2, round(0.43 * H - card.height / 2)), card)
    sticker(im, lines[0], 0.585, 78, CYAN, BLACK, 2)
    sticker(im, lines[1], 0.645, 78, CYAN, BLACK, -1)
    arrow(im, 0.5, LINK_AT - 0.085, 0.0, 120)
    sparkles(im, [(0.09, 0.185, 36, YELLOW, 0.5), (0.91, 0.19, 30, CYAN, 0.5), (0.10, 0.70, 30, PINK, 0.5),
                  (0.90, 0.72, 36, YELLOW, 0.5)], 0.0)
    im = neon(im, 0.1)
    im.save(out, quality=93)
    return out


def make_story_link(t: dict, out: Path, cache: Path) -> Path:
    """Story 2 of 2, a photo so it can carry the link sticker: the episode's live YouTube cover as a video card."""
    st = t["story"]
    src = Image.open(st["thumb_file"]).convert("RGB") if st.get("thumb_file") else yt_thumb(st["video_id"], cache)
    return _link_card(out, t["sat_after"], st["badge"], st["cta"][1], src, st["title"])


def make_daily(t: dict, out_dir: Path) -> list[Path]:
    """One photo story a day for the week's video (docs/social-plan.md; the user, 2026-12-22: "Instagram'a hikâye
    paylaşmayacak mısın?"): t["daily"] = [{day, pic, bg (the picture without labels), head, lines, link, sticker, tint, at, badge, play}]. One verified
    fact on its own picture each. Pictures: public domain, CC0 or our own maps only (a story has no caption for credits)."""
    done = []
    for d in t.get("daily", []):
        if len(d.get("sticker", "")) > 20:  # longer words reach both edges of the frame (seen 2026-12-22)
            raise ValueError(f"{d['day']}: link sticker text over 20 characters: {d['sticker']!r}")
        f = _link_card(out_dir / f"daily_{d['day']}.jpg", d.get("bg", d["pic"]), d.get("badge", "FULL VIDEO ON YOUTUBE"),
                       d["head"], d["pic"], d["lines"], d.get("play", False), d.get("tint", (PURPLE, PINK)),
                       d.get("at", (0.5, 0.5)), d.get("zoom", 1.0))
        print(f"{f.name}: sticker \"{d.get('sticker', 'WATCH THE FULL STORY')}\" -> {d['link']}", flush=True)
        done.append(f)
    return done


# ---------------------------------------------------------------------------------------------- topics

def aral_sea(cache: Path) -> dict:
    """Facts: episodes/aral-sea/factcheck.md rows 6, 7, 12, 21, 23/25 (1960 size, 4th largest, ~7 % left,
    fishing port, ~100 km to the water). Pictures: the episode's own."""
    lon, lat = 59.9, 45.1
    near = vbox(lon, lat, 5.6)
    before = raster("modis", near, 1400, cache, "2000-08-25")
    after = raster("modis", near, 1400, cache, "2026-08-25")
    shore = ROOT / "episodes/aral-sea/geo/aral1960.geojson"
    lined = outline(after, near, shore, width=8)
    far, mid = vbox(lon, lat, 66), vbox(lon, lat, 20)
    ship = photo("File:Aralship1-2.jpg")
    port = photo("File:Moynaq, Aral Sea (6226807306).jpg")
    graves = photo("File:Graveyard of Ships (Aral sea).jpg")
    gw, gh = graves.size  # the ships sit low on a wide horizon: keep that band so a portrait crop shows them
    graves = graves.crop((int(0.30 * gw), int(0.40 * gh), int(0.85 * gw), gh))
    old = photo("File:Aral Sea, 1964 NASA space image.jpg")
    north = photo("nasa:iss067e090063")
    return {
        "series": "MAP MYSTERY #1",
        "hook_photo": ship,
        "question": [("WHY IS THERE A SHIP", "plain"), ("IN THE DESERT?", "box")],
        "clues": [(port, ["THIS TOWN WAS", "A FISHING PORT"]),
                  (graves, ["THE WATER IS NOW", "ABOUT 100 KM AWAY"]),
                  (old, ["IN 1960 IT WAS THE", "4TH LARGEST LAKE", "ON EARTH"])],
        "answer": "THE ARAL SEA",
        "sat_before": before, "sat_after": after, "sat_after_lined": lined,
        "year_before": "AUGUST 2000", "year_after": "AUGUST 2026",
        "outline_note": "RED LINE: THE SHORE IN 1960",
        "number_hook": [("ONCE THE 4TH LARGEST", "plain"), ("LAKE ON EARTH", "box")],
        "number_to": 7,
        "number_caption": [("OF THE 1960 SEA", "plain"), ("IS LEFT", "box")],
        "center": (lon, lat),
        "zoom_levels": [(raster("day", far, 1400, cache), far), (raster("day", mid, 1400, cache), mid),
                        (after, near)],
        "zoom_words": [(2.4, [("SOMETHING IS", "plain"), ("MISSING HERE", "box")]),
                       (2.6, [("KAZAKHSTAN", "dark"), ("UZBEKISTAN", "dark")])],
        "zoom_final_lined": lined,
        "zoom_line_words": [("THE RED LINE WAS", "plain"), ("THE SHORE IN 1960", "box")],
        "zoom_last_words": [("ABOUT 7% IS LEFT", "box")],
        "say": {  # the user OK'd these lines (Turkish summary) on 2026-12-21
            "mystery": ["Why is there a ship in the middle of a desert?", "Clue one: this town was a fishing port.",
                        "Clue two: the water is now about a hundred kilometres away.",
                        "Clue three: in 1960, this was the fourth largest lake on Earth.", "Can you guess the place?",
                        "It's the Aral Sea. The red line shows where its shore was in 1960.",
                        "How did a sea disappear? The full story is on Ink and Orbit."],
            "number": ["This was once the fourth largest lake on Earth.", "Watch the same place twenty-six years later.",
                       "Only about seven percent of the 1960 sea is left.",
                       "What happened here? The full story is on Ink and Orbit."],
            "zoom": ["Something is missing from this map.", "Right here, between Kazakhstan and Uzbekistan.",
                     "This red line was the shore in 1960. About seven percent of that sea is left.",
                     "How did a sea disappear? The full story is on Ink and Orbit."]},
        "slides": [
            (ship, [("THERE'S A SHIP", "plain"), ("IN THE DESERT", "box")], [("HERE'S WHY", "plain")]),
            (old, [("1964, FROM SPACE", "box")], [("IN 1960: THE 4TH LARGEST", "plain"), ("LAKE ON EARTH, 68,000 KM²", "plain")]),
            (port, [("MUYNAK", "box")], [("ONCE A FISHING PORT", "plain"), ("ON ITS SHORE", "plain")]),
            (before, [("AUGUST 2000", "dark")], None),
            (lined, [("AUGUST 2026", "dark")], [("RED: THE 1960 SHORE", "plain"), ("ABOUT 7% IS LEFT", "box")]),
            (graves, [("MUYNAK TODAY", "box")], [("THE WATER IS ABOUT", "plain"), ("100 KM AWAY", "plain")]),
            (north, [("BUT IN THE NORTH...", "box")], [("THE FULL STORY:", "plain"), ("INK & ORBIT ON YOUTUBE", "box")]),
        ],
        "story": {  # link sticker -> the episode on YouTube
            "video_id": "hrVgUCtEEKo",
            "link": "https://youtu.be/hrVgUCtEEKo",
            "title": ["WHY THIS GIANT SEA", "COMPLETELY DISAPPEARED"],  # its YouTube title
            "next": "THE LINK IS IN THE NEXT STORY",
            "badge": "FULL VIDEO ON YOUTUBE",
            "open": ["ONCE THE 4TH LARGEST", "LAKE ON EARTH"],
            "later": "26 YEARS LATER...",
            "legend": "RED LINE = THE 1960 SHORE",
            "to": 7,
            "caption": ["OF THE 1960 SEA", "IS LEFT"],
            "cta": ["WHAT HAPPENED HERE?", "WATCH THE FULL STORY"]},
        "daily": [
            {"day": "2026-12-26", "pic": graves, "head": "THIS WAS THE SEA FLOOR", "lines": ["WHERE DID ALL", "THE WATER GO?"],
             "link": "https://youtu.be/hrVgUCtEEKo", "tint": ((0, 90, 110), (0, 190, 160)), "at": (0.62, 0.55), "zoom": 1.9},
        ],
    }


def new_mexico(cache: Path) -> dict:
    """Facts: episodes/new-mexico-empty/factcheck-draft.md OK rows with their fixes applied: P0 (5th largest state;
    Catron County has more LAND than Hawaii, about 3,800 people), P2 (about two in three live in the nine Rio Grande
    counties), P4/P55 (Trinity 1945, ranch families about a dozen miles away, nobody warned them), P39 (almost 62 years
    to statehood), P67 (Hermits Peak fire 2022: a planned burn, the largest in state history). Pictures and map layers
    are the episode's own (geo/ from Census and Natural Earth)."""
    g = ROOT / "episodes/new-mexico-empty/geo"
    clear = "2025-06-14"  # a cloud-free MODIS day over southern New Mexico (checked by eye)
    state = vbox(-106.03, 34.17, 10.2)  # the whole state, by day and by night
    day = outline(raster("day", state, 1400, cache), state, g / "nm.geojson", WHITE, 6, skip_inner=True)
    night = outline(raster("night", state, 1400, cache), state, g / "nm.geojson", WHITE, 6, skip_inner=True)
    river = outline(night, state, g / "river9.geojson", YELLOW, 8, skip_inner=True)
    catron = outline(day, state, g / "county_catron.geojson", RED, 9)
    hb = vbox(-106.80, 33.85, 8.6)  # the hook: Catron County and Hawaii's islands at the same scale beside it
    hook = raster("day", hb, 1400, cache)
    hook = outline(hook, hb, g / "county_catron.geojson", RED, 9)
    hook = outline(hook, hb, g / "hawaii_by_catron.geojson", YELLOW, 7)
    tag(hook, *at(hook, hb, -108.38, 35.12), "THIS COUNTY", 60)
    tag(hook, *at(hook, hb, -106.06, 35.12), "HAWAII, SAME SCALE", 52)
    wb = vbox(-106.75, 34.05, 2.75, 16 / 9)  # the same pair as a wide card for the daily story
    rb = vbox(-106.03, 34.17, 6.7, 16 / 9)  # the 22 Dec riddle: the whole state's shape in the card's wide picture
    riddle = fill(raster("night", rb, 1600, cache), rb, g / "nm.geojson", PINK, 70)
    riddle = fill(riddle, rb, g / "river9.geojson", YELLOW, 80)
    riddle = outline(outline(riddle, rb, g / "river9.geojson", YELLOW, 7, skip_inner=True), rb, g / "nm.geojson", WHITE, 12,
                     skip_inner=True)
    wide = raster("day", wb, 1600, cache)
    wide = fill(fill(wide, wb, g / "county_catron.geojson", RED, 150), wb, g / "hawaii_by_catron.geojson", YELLOW, 130)
    wide = outline(wide, wb, g / "county_catron.geojson", RED, 9)
    wide = outline(wide, wb, g / "hawaii_by_catron.geojson", YELLOW, 7)
    tag(wide, *at(wide, wb, -108.38, 35.12), "THIS COUNTY", 60)
    tag(wide, *at(wide, wb, -106.06, 35.12), "HAWAII, SAME SCALE", 52)
    trinity = (-106.4754, 33.6773)  # Trinity Site, ground zero
    near = vbox(*trinity, 2.0)
    near_img = raster("modis", near, 1400, cache, clear)
    ringed = near_img.copy()
    x, y, rad = ring(ringed, near, *trinity, 19.31, YELLOW, 8, dot=16)  # 12 miles
    tag(ringed, x, y + 70, "TRINITY SITE", 56)
    tag(ringed, x, y - rad - 50, "12 MILES", 52, "box")
    far, mid, mid2 = vbox(*trinity, 66), vbox(*trinity, 20), vbox(*trinity, 6.0)
    plain = photo("File:Jornada del Muerto Plain - Flickr - aspidoscelis (3).jpg")
    gorge = photo("File:Rio Grande Gorge and Sangre de Cristos.jpg")
    device = photo("File:Trinity device readied.jpg")
    taft = photo("File:TAFT, WILLIAM HOWARD. SIGNING NEW MEXICO STATEHOOD BILL LCCN2016861538.jpg")
    fire = photo("File:The Hermit’s Peak - Calf Canyon Fire, as pictured from Angel Fire, NM.jpg")
    return {
        "series": "MAP MYSTERY #2",
        "hook_photo": hook, "hook_y": 0.78,
        "question": [("MORE LAND THAN HAWAII", "plain"), ("ABOUT 3,800 PEOPLE", "plain"), ("WHERE IS IT?", "box")],
        "clues": [(plain, ["AMERICA'S 5TH", "LARGEST STATE"]),
                  (gorge, ["ABOUT 2 IN 3 PEOPLE", "LIVE IN THE COUNTIES", "ALONG ONE RIVER"]),
                  (device, ["THE FIRST ATOMIC BOMB", "WENT OFF IN", "ITS DESERT"])],
        "answer": "CATRON COUNTY",
        "reveal_before": day, "reveal_after": catron,
        "reveal_labels": ("NEW MEXICO, USA", "NEW MEXICO, USA"),
        "outline_note": "ABOUT 3,800 PEOPLE LIVE HERE",
        "sat_before": day, "sat_after": night, "sat_after_lined": river,
        "year_before": "BY DAY", "year_after": "BY NIGHT",
        "number_hook": [("AMERICA'S 5TH", "plain"), ("LARGEST STATE", "box")],
        "number_text": "2 IN 3",
        "number_caption": [("LIVE IN THE COUNTIES", "plain"), ("ALONG ONE RIVER", "box")],
        "number_bottom": "YELLOW: THE RIO GRANDE COUNTIES",
        "number_card": "WHY IS THE REST EMPTY?",
        "center": trinity,
        "zoom_levels": [(raster("day", far, 1400, cache), far), (raster("day", mid, 1400, cache), mid),
                        (raster("modis", mid2, 1400, cache, clear), mid2), (near_img, near)],
        "zoom_words": [(2.4, [("FROM SPACE IT", "plain"), ("LOOKS EMPTY", "box")]),
                       (2.6, [("1945: THE FIRST", "plain"), ("ATOMIC BOMB", "box")])],
        "zoom_final_lined": ringed,
        "zoom_line_words": [("RANCH FAMILIES LIVED", "plain"), ("ABOUT 12 MILES AWAY", "box")],
        "zoom_last_words": [("NOBODY WARNED THEM", "box")],
        "zoom_card": "WHAT HAPPENED TO THEM?",
        "say": {  # the user OK'd these lines (Turkish version) on 2026-12-21
            "mystery": ["This county has more land than the whole state of Hawaii. "
                        "Only about thirty-eight hundred people live in it.",
                        "Clue one: it's in America's fifth-largest state.",
                        "Clue two: about two in three people there live in the counties along one river.",
                        "Clue three: the first atomic bomb went off in that state's desert.",
                        "Can you guess the place?",
                        "It's Catron County, New Mexico.",
                        "Why is New Mexico so empty? The full story is on Ink and Orbit."],
            "number": ["New Mexico is America's fifth-largest state.", "Now watch it at night.",
                       "About two in three people live in the counties along one river, the Rio Grande.",
                       "Why is the rest so empty? The full story is on Ink and Orbit."],
            "zoom": ["From space, this desert looks empty.",
                     "But in 1945, the first atomic bomb went off right here.",
                     "Ranch families lived about a dozen miles away. Nobody warned them.",
                     "What happened to them next? The full story is on Ink and Orbit."]},
        "slides": [
            (plain, [("AMERICA'S 5TH", "plain"), ("LARGEST STATE", "box")], [("SO WHERE IS EVERYONE?", "plain")]),
            (river, [("BY NIGHT", "box")], [("ABOUT 2 IN 3 LIVE IN THE", "plain"), ("COUNTIES ALONG ONE RIVER", "plain")]),
            (hook, [("CATRON COUNTY", "box")], [("MORE LAND THAN HAWAII", "plain"), ("ABOUT 3,800 PEOPLE", "box")]),
            (device, [("1945: THE FIRST", "plain"), ("ATOMIC BOMB", "box")],
             [("RANCH FAMILIES ABOUT", "plain"), ("12 MILES AWAY WERE", "plain"), ("NOT WARNED", "box")]),
            (taft, [("FROM 1850 TO 1912", "box")], [("ALMOST 62 YEARS", "plain"), ("TO BECOME A STATE", "box")]),
            (fire, [("2022", "box")], [("THE BIGGEST FIRE IN", "plain"), ("STATE HISTORY BEGAN AS", "plain"),
                                       ("A PLANNED BURN", "box")]),
            (gorge, [("WHY IS IT SO EMPTY?", "box")], [("THE FULL STORY:", "plain"), ("INK & ORBIT ON YOUTUBE", "box")]),
        ],
        "story": {  # link sticker -> the episode on YouTube
            "video_id": "ZWFjF4tT0jM",
            "link": "https://youtu.be/ZWFjF4tT0jM",
            "title": ["WHY ALMOST NOBODY LIVES", "IN NEW MEXICO"],  # its YouTube title
            "next": "THE LINK IS IN THE NEXT STORY",
            "badge": "FULL VIDEO ON YOUTUBE",
            "open": ["AMERICA'S 5TH", "LARGEST STATE"],
            "later": "NOW AT NIGHT...",
            "legend": "YELLOW = THE RIO GRANDE COUNTIES",
            "number": "2 IN 3",
            "caption": ["LIVE IN THE COUNTIES", "ALONG ONE RIVER"],
            "cta": ["WHY IS THE REST EMPTY?", "WATCH THE FULL STORY"]},
        "daily": [  # P39 (almost 62 years), P0 (more LAND than Hawaii, about 3,800 people), P10 (90 miles without water)
            # 22 Dec 18:00: two hours before the mystery reel (its clue two; the state's name stays hidden, the link has the answer)
            {"day": "2026-12-22", "pic": riddle, "head": "CAN YOU NAME THIS STATE?", "lines": ["2 IN 3 PEOPLE LIVE IN THE", "COUNTIES ON ONE RIVER"],
             "link": "https://youtu.be/ZWFjF4tT0jM", "sticker": "SEE THE ANSWER", "tint": (PURPLE, CYAN)},
            {"day": "2026-12-23", "pic": taft, "head": "ALMOST 62 YEARS", "lines": ["NEW MEXICO'S LONG WAIT", "TO BECOME A STATE"],
             "link": "https://youtu.be/ZWFjF4tT0jM", "tint": (PURPLE, PINK), "at": (0.5, 0.35)},
            {"day": "2026-12-24", "pic": wide, "head": "MORE LAND THAN HAWAII", "lines": ["ONLY ABOUT 3,800 PEOPLE", "LIVE IN THIS COUNTY"],
             "link": "https://youtu.be/ZWFjF4tT0jM", "tint": ((0, 70, 170), CYAN)},
            {"day": "2026-12-25", "pic": plain, "head": "JOURNEY OF THE DEAD MAN", "lines": ["90 MILES OF DESERT", "WITHOUT ANY WATER"],
             "link": "https://youtu.be/ZWFjF4tT0jM", "tint": (ORANGE, PINK)},
        ],
    }


def upper_peninsula(cache: Path) -> dict:
    """Facts: episodes/upper-peninsula/factcheck.md rows 2-3 (bigger than nine states; 3 % of Michigan's people), 6
    (nearly a third of the land), 10 (Keweenaw County lost seven in ten people since 1910), 11/37 (Christmas Eve 1913, 73
    died on the Italian Hall stairs), 12 (almost 400 inches of snow in one winter), 29 (1845-1887 the top US copper
    region), 31 (Houghton County ~88,000 in 1910) and narration P7/P9 (got in 1836 as compensation for giving up Toledo;
    cut off from the rest of Michigan by water). The user OK'd the lines (Turkish summary) on 2026-12-22."""
    g = ROOT / "episodes/upper-peninsula/geo"
    clear = "2025-07-07"  # a cloud-free MODIS day over the Keweenaw (checked by eye)
    state = vbox(-86.4, 45.0, 15.5)  # all of Michigan
    day = outline(outline(raster("day", state, 1400, cache), state, g / "up.geojson", WHITE, 5), state,
                  g / "lp.geojson", WHITE, 5)
    night = outline(outline(raster("night", state, 1400, cache), state, g / "up.geojson", WHITE, 5), state,
                    g / "lp.geojson", WHITE, 5)
    up_red = outline(day, state, g / "up.geojson", RED, 9)
    night_red = outline(night, state, g / "up.geojson", RED, 9)
    toledo = outline(up_red, state, g / "toledo_strip.geojson", YELLOW, 9)
    tag(toledo, *at(toledo, state, -83.9, 41.0), "TOLEDO", 56)
    hb = vbox(-86.9, 46.35, 14.0)  # the hook: the peninsula alone, in red
    hook = outline(raster("day", hb, 1400, cache), hb, g / "up.geojson", RED, 9)
    tag(hook, *at(hook, hb, -87.2, 48.25), "THIS PLACE", 60)
    calumet = (-88.4537, 47.2467)  # Italian Hall stood in Calumet, Houghton County
    near = vbox(*calumet, 2.0)
    near_img = raster("modis", near, 1400, cache, clear)
    lined = outline(near_img, near, g / "county_houghton.geojson", RED, 8)
    x, y, _ = ring(lined, near, *calumet, 2.5, YELLOW, 6, dot=14)
    tag(lined, x, y + 60, "CALUMET", 54)
    far, mid, mid2 = vbox(*calumet, 66), vbox(*calumet, 20), vbox(*calumet, 6.0)
    mason = photo("File:Thomas Mickell Burnham - Stevens Thomson Mason - 57.268 - Detroit Institute of Arts.jpg")
    harbor = photo("File:Aerial panorama of Copper Harbor, Michigan 2020-08-31.jpg")
    winter = photo('File:Winter scenery on Keweenaw Point, "Hotel de Flap-Jack." (NYPL NYPG90-F397-G90F397 062F).tiff')
    mine = photo("File:Calumet and hecla no 2.jpg")
    funeral = photo("File:Funeral for victims of the Italian Hall Disaster, Calumet, Michigan, December 24, 1913 "
                    "(NBY 1450).jpg")
    town = photo("File:Copper Harbor Michigan-20251123.jpg")
    bridge = photo("File:Mackinac Bridge 2022.jpg")
    # wide cards for the daily stories (their own framing; vivid first, or the drawn colours turn dull on the dark map)
    tb = vbox(-86.3, 44.75, 8.4, 16 / 9)  # the trade for Toledo
    trade = fill(vivid(raster("day", tb, 1600, cache)), tb, g / "up.geojson", RED, 205)
    trade = outline(outline(trade, tb, g / "up.geojson", WHITE, 5, skip_inner=True), tb, g / "lp.geojson", WHITE, 5,
                    skip_inner=True)
    trade = outline(fill(trade, tb, g / "toledo_strip.geojson", YELLOW, 235), tb, g / "toledo_strip.geojson", YELLOW, 12)
    tag(trade, *at(trade, tb, -80.9, 41.55), "TOLEDO", 84, "box")
    ub = vbox(-86.9, 46.35, 4.3, 16 / 9)  # the peninsula alone
    alone = fill(vivid(raster("day", ub, 1600, cache)), ub, g / "up.geojson", RED, 205)
    alone = outline(outline(alone, ub, g / "lp.geojson", WHITE, 4, skip_inner=True), ub, g / "up.geojson", WHITE, 7,
                    skip_inner=True)
    sb = vbox(-88.15, 47.2, 1.75, 16 / 9)  # the Keweenaw in snow and ice: a cloud-free MODIS day (checked by eye)
    snow_bg = raster("modis", sb, 1600, cache, "2019-03-25")  # without the label, for the blurred background
    snow = snow_bg.copy()
    tag(snow, *at(snow, sb, -87.25, 47.82), "MARCH, FROM SPACE", 72)
    kb = vbox(-88.1, 47.33, 0.88, 16 / 9)  # Keweenaw County: 7,156 people in 1910, 2,046 in 2020 (census)
    gone_bg = vivid(raster("modis", kb, 1600, cache, clear))
    gone = fill(gone_bg, kb, g / "county_keweenaw.geojson", RED, 120)
    gone = outline(gone, kb, g / "county_keweenaw.geojson", RED, 9)
    tag(gone, *at(gone, kb, -88.58, 47.66), "1910: 7,156 PEOPLE", 88)
    tag(gone, *at(gone, kb, -87.60, 47.03), "2020: 2,046 PEOPLE", 88, "box")
    return {
        "series": "MAP MYSTERY #3",
        "hook_photo": hook, "hook_y": 0.80,
        "question": [("BIGGER THAN 9 US STATES", "plain"), ("ONLY 3% OF ITS STATE", "plain"), ("LIVES HERE", "plain"),
                     ("WHERE IS IT?", "box")],
        "clues": [(mason, ["1836: ITS STATE GOT IT", "FOR GIVING UP", "TOLEDO"]),
                  (harbor, ["WATER CUTS IT OFF", "FROM THE REST", "OF ITS STATE"]),
                  (winter, ["ONE WINTER:", "ALMOST 400 INCHES", "OF SNOW"])],
        "answer": "UPPER PENINSULA",
        "reveal_before": day, "reveal_after": up_red,
        "reveal_labels": ("MICHIGAN, USA", "MICHIGAN, USA"),
        "outline_note": "ONLY 3% OF MICHIGAN LIVES HERE",
        "sat_before": day, "sat_after": night, "sat_after_lined": night_red,
        "year_before": "BY DAY", "year_after": "BY NIGHT",
        "number_hook": [("NEARLY 1/3 OF", "plain"), ("MICHIGAN'S LAND", "box")],
        "number_text": "3%",
        "number_caption": [("OF MICHIGAN'S PEOPLE", "plain"), ("LIVE HERE", "box")],
        "number_bottom": "RED: THE UPPER PENINSULA",
        "number_card": "WHY SO FEW?",
        "center": calumet,
        "zoom_levels": [(raster("day", far, 1400, cache), far), (raster("day", mid, 1400, cache), mid),
                        (raster("modis", mid2, 1400, cache, clear), mid2), (near_img, near)],
        "zoom_words": [(2.4, [("FROM SPACE IT", "plain"), ("LOOKS EMPTY", "box")]),
                       (2.6, [("1910: ABOUT 88,000", "plain"), ("PEOPLE IN ONE COUNTY", "box")])],
        "zoom_final_lined": lined,
        "zoom_line_words": [("THEY CAME", "plain"), ("FOR COPPER", "box")],
        "zoom_last_words": [("CHRISTMAS EVE 1913", "box")],
        "zoom_card": "WHAT HAPPENED ON THE STAIRS?",
        "say": {  # the user OK'd these lines (Turkish summary) on 2026-12-22
            "mystery": ["This place is bigger than nine American states. "
                        "Yet only three percent of its state's people live in it.",
                        "Clue one: its state got it in 1836, as compensation for giving up Toledo.",
                        "Clue two: water cuts it off from the rest of its state.",
                        "Clue three: one winter, almost four hundred inches of snow fell there.",
                        "Can you guess the place?",
                        "It's Michigan's Upper Peninsula.",
                        "Why does almost nobody live there? The full story is on Ink and Orbit."],
            "number": ["The Upper Peninsula covers nearly a third of Michigan's land.", "Now watch it at night.",
                       "Only three percent of Michigan's people live up here.",
                       "Why so few? The full story is on Ink and Orbit."],
            "zoom": ["From space, this looks like empty forest.",
                     "But in 1910, about eighty-eight thousand people lived in this one county.",
                     "They came for copper. Then, on Christmas Eve 1913, a party here ended on a staircase.",
                     "What happened on those stairs? The full story is on Ink and Orbit."]},
        "slides": [
            (hook, [("BIGGER THAN", "plain"), ("9 US STATES", "box")], [("SO WHERE IS EVERYONE?", "plain")]),
            (night_red, [("BY NIGHT", "box")], [("NEARLY 1/3 OF THE LAND", "plain"), ("ONLY 3% OF THE PEOPLE", "box")]),
            (toledo, [("1836", "box")], [("MICHIGAN GAVE UP TOLEDO", "plain"), ("AND GOT THIS INSTEAD", "box")]),
            (mine, [("1845-1887", "box")], [("NO REGION IN THE US", "plain"), ("MINED MORE COPPER", "box")]),
            (funeral, [("CHRISTMAS EVE 1913", "box")], [("73 PEOPLE DIED", "plain"), ("ON ONE STAIRCASE", "box")]),
            (town, [("KEWEENAW COUNTY", "box")], [("7 IN 10 PEOPLE", "plain"), ("GONE SINCE 1910", "box")]),
            (harbor, [("WHY IS IT SO EMPTY?", "box")], [("THE FULL STORY:", "plain"), ("INK & ORBIT ON YOUTUBE", "box")]),
        ],
        "story": {  # link sticker -> the episode on YouTube (public 2026-12-28 02:00 TR)
            "video_id": "fHSIFTVqUKg",
            "link": "https://youtu.be/fHSIFTVqUKg",
            "thumb_file": Path.home() / "Videos/yt-pipeline/upper-peninsula/cover.jpg",  # private until release
            "title": ["WHY ALMOST NOBODY LIVES IN", "MICHIGAN'S UPPER PENINSULA"],  # its YouTube title
            "next": "THE LINK IS IN THE NEXT STORY",
            "badge": "FULL VIDEO ON YOUTUBE",
            "open": ["NEARLY 1/3 OF", "MICHIGAN'S LAND"],
            "later": "NOW AT NIGHT...",
            "legend": "RED = THE UPPER PENINSULA",
            "number": "3%",
            "caption": ["OF MICHIGAN'S PEOPLE", "LIVE HERE"],
            "cta": ["WHY SO FEW?", "WATCH THE FULL STORY"]},
        "daily": [  # the evening before the release the link goes to the channel (a private video shows nothing)
            {"day": "2026-12-27", "pic": Image.open(Path.home() / "Videos/yt-pipeline/upper-peninsula/cover.jpg").convert("RGB"),
             "badge": "NEW VIDEO TONIGHT", "head": "WHY IS IT SO EMPTY?", "lines": ["MICHIGAN'S", "UPPER PENINSULA"], "play": True,
             "link": "https://www.youtube.com/@inkandorbitmaps", "sticker": "OUR YOUTUBE CHANNEL", "tint": (PURPLE, CYAN)},
            # factcheck.md rows 14 + narration P7/P9 (Toledo), 69 (a normal Keweenaw winter: over 200 inches), 83/162 (statehood
            # 1837 -> bridge 1957), 10 (Keweenaw County lost 7 in 10 people since 1910), 1/5 (SB 1248, December 2026)
            {"day": "2026-12-29", "pic": trade, "head": "MICHIGAN LOST TOLEDO", "lines": ["AND GOT THIS", "PENINSULA INSTEAD"],
             "link": "https://youtu.be/fHSIFTVqUKg", "tint": ((0, 70, 170), PURPLE)},
            {"day": "2026-12-30", "pic": snow, "bg": snow_bg, "head": "200+ INCHES OF SNOW", "lines": ["A NORMAL WINTER", "ON THE KEWEENAW"],
             "link": "https://youtu.be/fHSIFTVqUKg", "tint": ((0, 110, 190), CYAN)},
            {"day": "2026-12-31", "pic": bridge, "head": "120 YEARS, NO BRIDGE", "lines": ["MICHIGAN'S TWO HALVES", "MET ONLY IN 1957"],
             "link": "https://youtu.be/fHSIFTVqUKg", "tint": (ORANGE, PINK)},
            {"day": "2027-01-01", "pic": gone, "bg": gone_bg, "head": "7 IN 10 PEOPLE GONE", "lines": ["KEWEENAW COUNTY", "SINCE 1910"],
             "link": "https://youtu.be/fHSIFTVqUKg", "tint": ((0, 90, 110), (0, 190, 160))},
            {"day": "2027-01-02", "pic": alone, "head": "THE 51ST STATE?", "lines": ["A DECEMBER 2026 BILL", "WOULD MAKE IT ONE"],
             "link": "https://youtu.be/fHSIFTVqUKg", "tint": (PURPLE, PINK)},
        ],
    }


TOPICS = {"aral-sea": aral_sea, "new-mexico-empty": new_mexico, "upper-peninsula": upper_peninsula}


def main() -> None:
    slug = sys.argv[1] if len(sys.argv) > 1 else "aral-sea"
    out = Path.home() / "Videos/yt-pipeline/instagram" / slug
    cache = out / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    t = TOPICS[slug](cache)
    which = [a for a in sys.argv[2:] if not a.startswith("--")] or ["mystery", "number", "zoom", "carousel", "story"]
    if "mystery" in which:
        print(f"mystery: {make_mystery(t, out / 'reel_mystery.mp4'):.1f} s", flush=True)
    if "number" in which:
        print(f"number: {make_number(t, out / 'reel_number.mp4'):.1f} s", flush=True)
    if "zoom" in which:
        print(f"zoom: {make_zoom(t, out / 'reel_zoom.mp4'):.1f} s", flush=True)
    if "carousel" in which:
        print(f"carousel: {len(make_carousel(t, out))} slides", flush=True)
    if "story" in which:
        print(f"story 1: {make_story(t, out / 'story.mp4'):.1f} s", flush=True)
        print(f"story 2: {make_story_link(t, out / 'story_link.jpg', cache).name} "
              f"(link sticker: {t['story']['link']})", flush=True)
    if "daily" in which:
        make_daily(t, out)
    (out / "credits.txt").write_text("\n".join(CREDITS) + "\n", encoding="utf-8")
    print("credits:", len(CREDITS), "->", out)


if __name__ == "__main__":
    main()
