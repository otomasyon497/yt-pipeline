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
Sound: our own procedural music bed (tools/music_lab.py via pipeline/music.py) + pipeline/sfx.py effects.

    python tools/ig_reel.py aral-sea [mystery number zoom carousel] [--silent]
                                         ->  %USERPROFILE%/Videos/yt-pipeline/instagram/aral-sea/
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
    x0 = min(max(cx * iw - cw / 2, 0), iw - cw)
    y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    return img.resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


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

    def __init__(self, out: Path, mood: str = "curious"):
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


def _audio(video: Path, dur: float, events: list, mood: str) -> None:
    """Our own procedural music bed (no samples: no licence, nothing for Content ID) plus the pipeline's
    synthetic effects, muxed into the reel (user, 2026-12-21: own music + effects)."""
    import numpy as np
    import soundfile as sf
    import music
    import sfx
    wav = video.with_suffix(".music.wav")
    music.build([(0.0, mood)], dur + 0.5, wav, seed=7)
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
    tmp = video.with_suffix(".tmp.mp4")
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(video), "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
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
    credit = gibs.MODIS_CREDIT if layer == "modis" else "Map imagery: NASA Blue Marble, via NASA GIBS"
    if credit not in CREDITS:
        CREDITS.append(credit)
    return img.resize((px, round(px * (box[3] - box[1]) / (box[2] - box[0]))), Image.BICUBIC, box=crop)


def outline(img: Image.Image, box, geojson: Path, color=RED, width: int = 7) -> Image.Image:
    """Draw a GeoJSON outline (an old shoreline) onto a picture of `box`."""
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

    feats = g["features"] if g.get("type") == "FeatureCollection" else [g]
    for f in feats:
        for ring in rings(f.get("geometry", f)):
            pts = [((geo.mx(lon) - box[0]) * sx, (geo.my(lat) - box[1]) * sy) for lon, lat in ring]
            d.line(pts + pts[:1], fill=color, width=width, joint="curve")
    return im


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

def make_mystery(t: dict, out: Path) -> float:
    r = Reel(out, "tension")
    first = t["hook_photo"]
    r.scene(2.6, lambda u, s: _hook(first, t, u, s), say=t["say"]["mystery"][0])
    for i, (img, words) in enumerate(t["clues"]):
        r.hit("whoosh")
        r.scene(2.4, lambda u, s, img=img, words=words, i=i: _clue(img, words, i + 1, u, s),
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
    before, after = t["sat_before"], t["sat_after_lined"]

    def reveal(u, s):
        k = ease((s - 1.2) / 1.6)
        im = Image.blend(cover(before, W, H, 1.0 + 0.04 * u), cover(after, W, H, 1.0 + 0.04 * u), k)
        im = shade(flash(im, s))
        label(im, [(t["answer"], "box")], 0.14, 128, rise=min(1.0, s / 0.3))
        label(im, [(t["year_before"] if k < 0.5 else t["year_after"], "dark")], 0.86, 92)
        if k >= 1.0:
            label(im, [(t["outline_note"], "plain")], 0.75, 60)
        return im
    r.hit("whoosh_long", r.t + 1.0)
    r.scene(4.6, reveal, say=t["say"]["mystery"][5])
    card = end_card(cover(after, W, H), "WHY? THE FULL STORY")
    r.hit("sting")
    r.scene(2.6, lambda u, s: card, say=t["say"]["mystery"][6])
    return r.close()


def _hook(img: Image.Image, t: dict, u: float, s: float) -> Image.Image:
    im = shade(cover(img, W, H, 1.0 + 0.10 * u, *t.get("hook_focus", (0.5, 0.5))))
    label(im, [(t["series"], "dark")], 0.10, 56)
    label(im, t["question"], 0.47, 124, rise=min(1.0, s / 0.25))
    return im


def _clue(img: Image.Image, words: list[str], n: int, u: float, s: float) -> Image.Image:
    im = shade(flash(cover(img, W, H, 1.06 + 0.08 * u), s))
    label(im, [(f"CLUE {n}", "box")], 0.13, 84)
    label(im, [(w, "plain") for w in words], 0.80, 104, rise=min(1.0, s / 0.25))
    return im


def make_number(t: dict, out: Path) -> float:
    r = Reel(out)
    before, after, lined = t["sat_before"], t["sat_after"], t["sat_after_lined"]

    def open_(u, s):
        im = shade(cover(before, W, H, 1.0 + 0.03 * u))
        label(im, [(t["year_before"], "dark")], 0.86, 96)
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
        label(im, [(t["year_after"] if edge > H * 0.5 else t["year_before"], "dark")], 0.86, 96)
        return im
    r.hit("swoosh")
    r.scene(2.2, swipe, say=t["say"]["number"][1])

    def count(u, s):
        im = shade(cover(lined, W, H, 1.03 + 0.03 * u))
        v = round(100 + (t["number_to"] - 100) * ease(s / 1.4))
        label(im, [(f"{v}%", "plain")], 0.42, 300)
        label(im, t["number_caption"], 0.62, 84)
        label(im, [(t["year_after"], "dark")], 0.86, 96)
        return im
    r.hit("pop", r.t + 1.4)
    r.scene(3.2, count, say=t["say"]["number"][2])
    card = end_card(cover(after, W, H), "WHAT HAPPENED HERE?")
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
    card = end_card(cover(final, W, H), "HOW DID A SEA DISAPPEAR?")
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
    }


TOPICS = {"aral-sea": aral_sea}


def main() -> None:
    slug = sys.argv[1] if len(sys.argv) > 1 else "aral-sea"
    out = Path.home() / "Videos/yt-pipeline/instagram" / slug
    cache = out / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    t = TOPICS[slug](cache)
    which = [a for a in sys.argv[2:] if not a.startswith("--")] or ["mystery", "number", "zoom", "carousel"]
    if "mystery" in which:
        print(f"mystery: {make_mystery(t, out / 'reel_mystery.mp4'):.1f} s", flush=True)
    if "number" in which:
        print(f"number: {make_number(t, out / 'reel_number.mp4'):.1f} s", flush=True)
    if "zoom" in which:
        print(f"zoom: {make_zoom(t, out / 'reel_zoom.mp4'):.1f} s", flush=True)
    if "carousel" in which:
        print(f"carousel: {len(make_carousel(t, out))} slides", flush=True)
    (out / "credits.txt").write_text("\n".join(CREDITS) + "\n", encoding="utf-8")
    print("credits:", len(CREDITS), "->", out)


if __name__ == "__main__":
    main()
