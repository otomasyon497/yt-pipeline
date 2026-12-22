"""The channel trailer for Instagram stories (user, 2026-12-22: "a link to the YouTube channel, with a video made for that link, visibly
professional"; no 15-second limit).

  python tools/ig_channel.py 39            # 39 = the channel's public long videos, counted the same day (yt_upload.service())
  python tools/ig_channel.py 39 --sheet    # only a sheet of frames to look at (seconds, not minutes)

-> Videos/yt-pipeline/instagram/channel/channel_story.mp4 (story 1) and channel_link.jpg (story 2; link sticker "OUR YOUTUBE CHANNEL"
   -> https://www.youtube.com/@inkandorbitmaps, placed by hand in Business Suite: link stickers work on photos only)

Story: space -> the empty desert -> the first atomic bomb -> the lost Aral Sea -> that map shrinks into a wall of our covers -> logo.
Narration: only lines the user already OK'd for the Aral Sea and New Mexico reels, read from their cache; a missing line stops the build, so
this file can never spend a credit. Pictures: own maps, NASA, public domain and CC0 only, because a story has no caption for credits
(FREE_COVERS: covers whose photo is public domain or CC0, checked on Commons 2026-12-22).
"""
import hashlib
import math
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent.parent / "pipeline")]
import geo  # noqa: E402
import ig_reel as g  # noqa: E402
from ig_reel import CYAN, FPS, H, ORANGE, PINK, PURPLE, RED, W, WHITE, YELLOW, BLACK, cover, ease, label, sticker  # noqa: E402

VIDEOS = Path.home() / "Videos/yt-pipeline"
OUT = VIDEOS / "instagram/channel"
FREE_COVERS = """new-mexico-empty netherlands-below-sea florida-keys great-salt-lake mongolia-empty permian-basin green-sahara
outer-banks wyoming-empty caspian-sea nevada-placeholder northern-maine-empty uruguay-empty venice-sinking colorado-river
gerd-nile northern-idaho eastern-oregon mississippi-old-river russia-far-east dubai-islands texas-panhandle
mediterranean-dried olympic-peninsula neom-the-line ogallala-aquifer indus-waters florida-big-bend""".split()
FREE_COVERS.remove("nevada-placeholder")  # Nevada's photo is CC BY: it needs a credit, a story has no place for one
NIGHT = (9, 11, 30)

# ---------------------------------------------------------------------------------------------- narration (cached, OK'd lines)
LINES = {
    "space": "From space, this desert looks empty.",
    "bomb": "But in 1945, the first atomic bomb went off right here.",
    "ranch": "Ranch families lived about a dozen miles away. Nobody warned them.",
    "lake": "This was once the fourth largest lake on Earth.",
    "later": "Watch the same place twenty-six years later.",
    "seven": "Only about seven percent of the 1960 sea is left.",
    "how": "How did a sea disappear? The full story is on Ink and Orbit.",
}
START = {"space": 0.35, "bomb": 3.25, "ranch": 8.2, "lake": 13.0, "later": 16.7, "seven": 20.1, "how": 24.5, "full": 30.6}
SPLIT = 1.92  # seconds into "how": the pause between its two sentences
SEA_WORDS = [("HOW DID A SEA", "plain"), ("DISAPPEAR?", "box")]
BOOM, HERE, RING, WARN = 5.0, 6.95, 8.1, 11.1   # picture changes on the narrator's words
ARAL, SWIPE, COUNT, SEA = 12.8, 16.5, 20.0, 24.4
WALL, WORDS, LOGO, END = 26.35, 27.7, 31.75, 38.0


def cached(text: str) -> np.ndarray:
    v = g.VOICE
    key = hashlib.sha1(f"{v['voice_id']}|{sorted(v['settings'].items())}|{text}".encode()).hexdigest()[:16]
    for topic in ("aral-sea", "new-mexico-empty"):
        f = VIDEOS / "instagram" / topic / "cache" / f"voice_{key}.npy"
        if f.exists():
            return np.load(f)
    sys.exit(f"not voiced yet: {text!r} (this tool never buys a new line)")


# ---------------------------------------------------------------------------------------------- pictures
def between(s: float, a: float, b: float) -> float:
    return min(1.0, max(0.0, (s - a) / (b - a)))


def words(im: Image.Image, lines: list, cy: float, size: int, k: float) -> Image.Image:
    """The caption `label` fading and sliding in with k (0..1); nothing is drawn before its time."""
    if k <= 0:
        return im
    layer = im.copy()
    label(layer, lines, cy, size, rise=max(k, 0.01))
    return layer if k >= 1 else Image.blend(im, layer, ease(k))


def zoom_view(levels: list, cx: float, cy: float, wu: float) -> Image.Image:
    """One frame of a satellite zoom through rasters that share a centre; hand-overs are cross-faded."""
    def crop(img, box):
        sx, sy, hu = img.width / (box[2] - box[0]), img.height / (box[3] - box[1]), wu * H / W
        c = (max(0.0, (cx - wu / 2 - box[0]) * sx), max(0.0, (cy - hu / 2 - box[1]) * sy),
             min(img.width, (cx + wu / 2 - box[0]) * sx), min(img.height, (cy + hu / 2 - box[1]) * sy))
        return img.resize((W, H), Image.Resampling.BICUBIC, box=c)
    k = ([i for i, (_, b) in enumerate(levels) if b[2] - b[0] >= wu] or [0])[-1]
    im = crop(*levels[k])
    if k > 0:
        fw = levels[k][1][2] - levels[k][1][0]
        a = (fw - wu) / (0.30 * fw)
        if a < 1:
            im = Image.blend(crop(*levels[k - 1]), im, max(0.0, a))
    return im


class Pictures:
    def __init__(self, cache: Path):
        nm = (-106.4754, 33.6773)  # Trinity Site, ground zero
        self.nm = geo.mx(nm[0]), geo.my(nm[1])
        boxes = [g.vbox(*nm, s) for s in (66, 20, 6.0, 2.0)]
        layers = [("day", None), ("day", None), ("modis", "2025-06-14"), ("modis", "2025-06-14")]
        self.levels = [(g.raster(n, b, 1400, cache, d), b) for b, (n, d) in zip(boxes, layers)]
        self.fireball = g.photo("File:Trinity Test Fireball 16ms.jpg")
        self.cloud = g.photo("File:Trinity shot color.jpg")
        lon, lat, span = 59.9, 45.1, 5.6
        shore = g.ROOT / "episodes/aral-sea/geo/aral1960.geojson"
        near, wide = g.vbox(lon, lat, span), g.vbox(lon, lat, span, 16 / 9)
        self.before = g.outline(g.raster("modis", near, 1400, cache, "2000-08-25"), near, shore, width=6)
        self.after = g.raster("modis", near, 1400, cache, "2026-08-25")
        self.lined = g.outline(self.after, near, shore, width=9)
        # the same place, the same height, but wide: in the wall this frame is one more video
        self.sea_tile = g.outline(g.raster("modis", wide, 1920, cache, "2026-08-25"), wide, shore, width=7)
        big = self.sea_tile.resize((round(H * 16 / 9), H), Image.Resampling.LANCZOS)
        x0 = (big.width - W) // 2
        self.sea_frame = big.crop((x0, 0, x0 + W, H))  # exactly what the portrait frame shows
        label(self.sea_frame, SEA_WORDS, 0.30, 150)
        big.paste(self.sea_frame, (x0, 0))
        self.sea_big, self.sea_tile = big, big.resize((1920, 1080), Image.Resampling.LANCZOS)
        extra = [g.raster("modis", wide, 960, cache, "2000-08-25"), self.fireball, self.cloud,
                 g.photo("File:Jornada del Muerto Plain - Flickr - aspidoscelis (3).jpg"),
                 g.photo("File:TAFT, WILLIAM HOWARD. SIGNING NEW MEXICO STATEHOOD BILL LCCN2016861538.jpg"),
                 g.photo("File:Trinity device readied.jpg"),
                 g.raster("night", g.vbox(-106.03, 34.17, 7.4, 16 / 9), 960, cache)]
        self.wall(extra)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.hypot((xx - W / 2) / (0.95 * W), (yy - 0.46 * H) / (0.72 * H))
        self.vignette = Image.fromarray((255 * np.clip(1.12 - 0.72 * d ** 2, 0.16, 1.0)).astype(np.uint8)).convert("RGB")
        self.tint = g._grad(W, H, [PURPLE, (12, 20, 60)], vertical=True)

    TW, TH, GAP, COLS, ROWS = 540, 304, 26, 5, 7

    def wall(self, extra: list) -> None:
        """Five endless columns of covers; the middle slot of the middle column stays free for the sea tile."""
        tw, th, gap = self.TW, self.TH, self.GAP
        m = Image.new("L", (tw * 2, th * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, 2 * tw - 1, 2 * th - 1), 44, fill=255)
        self.tile_mask = m.resize((tw, th), Image.Resampling.LANCZOS)
        pics = [Image.open(VIDEOS / s / "cover.jpg").convert("RGB") for s in FREE_COVERS]
        # own pictures without words are spread between the covers, never side by side
        slots, extra = [None] * (self.COLS * self.ROWS), list(extra)
        for i in (1, 8, 14, 20, 27, 28, 34):
            slots[i] = extra.pop(0)
        for i in range(len(slots)):
            if i != 17 and slots[i] is None:
                slots[i] = pics.pop(0) if pics else None
        assert not pics, f"{len(pics)} covers without a slot"
        self.strips = []
        for c in range(self.COLS):
            strip = Image.new("RGB", (tw + gap, self.ROWS * (th + gap)), NIGHT)
            for r in range(self.ROWS):
                p = slots[r * self.COLS + c]
                if p is not None:
                    strip.paste(cover(p, tw, th), (gap // 2, r * (th + gap) + gap // 2), self.tile_mask)
            self.strips.append(strip)
        self.sea_mask = self.tile_mask.resize((1920, 1080), Image.Resampling.LANCZOS)

    def wall_frame(self, s: float) -> Image.Image:
        """s seconds after the sea map starts to shrink: it becomes one tile of a tilted, moving wall."""
        tw, th, gap = self.TW + self.GAP, self.TH + self.GAP, self.GAP
        k = ease(between(s, 0.0, 1.55))
        z = (H / self.TH) ** (1 - k) * 0.98 ** k * (1 + 0.020 * max(0.0, s - 1.55))
        yaw, pitch, roll = (math.radians(a) * ease(between(s, 0.25, 2.1)) for a in (-23 + 1.6 * s, 17, -13 + 0.8 * s))
        drift = 58 * max(0.0, s - 0.5) ** 1.15
        tall = 11 * th
        tex = Image.new("RGB", (self.COLS * tw, tall), NIGHT)
        for c, strip in enumerate(self.strips):
            off = drift * (1 if c % 2 == 0 else -1.25)
            y = (tall / 2 - 3.5 * th - off) % strip.height - strip.height
            while y < tall:
                tex.paste(strip, (c * tw, round(y)))
                y += strip.height
        cy, sy = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pitch), math.sin(pitch)
        cr, sr = math.cos(roll), math.sin(roll)
        R = (np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
             @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]))
        f = 2300.0
        K = np.array([[f * z, 0, W / 2], [0, f * z, H / 2], [0, 0, 1.0]])
        P = K @ np.column_stack([R[:, 0], R[:, 1], [0, 0, f]])  # wall plane (origin = the sea tile's home) -> screen

        def warp(img, m, mode=Image.Resampling.BICUBIC, fill=0):
            i = np.linalg.inv(m)
            i /= i[2, 2]
            return img.transform((W, H), Image.Transform.PERSPECTIVE, tuple(i.ravel()[:8]), mode, fillcolor=fill)
        im = warp(tex, P @ np.array([[1, 0, -self.COLS * tw / 2], [0, 1, -tall / 2], [0, 0, 1.0]]), fill=NIGHT)
        q = self.TW / 1920
        for home in (0, -7 * th, 7 * th):  # the column is endless: the sea tile comes round with it
            M = P @ np.array([[q, 0, -self.TW / 2], [0, q, -self.TH / 2 - drift + home], [0, 0, 1.0]])
            if home and s < 2.5:
                continue
            tile = self.sea_big if k < 0.25 else self.sea_tile if k < 0.7 else self.sea_small  # sharp at every size
            M = M @ np.diag([1920 / tile.width, 1080 / tile.height, 1.0])
            mask = self.sea_mask.resize(tile.size) if tile.size != self.sea_mask.size else self.sea_mask
            im.paste(warp(tile, M), (0, 0), warp(mask, M, Image.Resampling.BILINEAR))
        return Image.blend(im, ImageChops.multiply(im, self.vignette), k)


# ---------------------------------------------------------------------------------------------- the film
def subscribe(im: Image.Image, cy: float, s: float) -> None:
    """The red button, a pointer that comes in and presses it, then the quiet 'subscribed' state."""
    pressed = s >= 1.25
    k = g._pop(s / 0.35) * (1 - 0.07 * math.sin(math.pi * between(s, 1.15, 1.40)))
    w, h = round(640 * k), round(150 * k)
    if w < 8:
        return
    big = Image.new("RGBA", (2 * w, 2 * h), (0, 0, 0, 0))
    ImageDraw.Draw(big).rounded_rectangle((0, 0, 2 * w - 1, 2 * h - 1), h, fill=(58, 60, 72, 255) if pressed else (226, 30, 24, 255))
    b = big.resize((w, h), Image.Resampling.LANCZOS)
    x, y = (W - w) // 2, round(cy * H - h / 2)
    im.paste(b.convert("RGB"), (x, y), b.getchannel("A"))
    d = ImageDraw.Draw(im)
    d.text((W / 2 + (28 if pressed else 0), cy * H), "SUBSCRIBED" if pressed else "SUBSCRIBE", font=g.font(round(84 * k)), fill=WHITE, anchor="mm")
    if pressed:
        x0, y0 = W / 2 - 232, cy * H
        d.line([(x0 - 24, y0 + 2), (x0 - 6, y0 + 22), (x0 + 30, y0 - 24)], fill=WHITE, width=13, joint="curve")
        a = between(s, 1.25, 1.85)
        if a < 1:
            r = 50 + 190 * ease(a)
            d.ellipse((W / 2 + 120 - r, cy * H + 10 - r, W / 2 + 120 + r, cy * H + 10 + r), outline=WHITE, width=max(1, round(12 * (1 - a))))
    a = ease(between(s, 0.45, 1.15))
    if a > 0 and s < 2.6:
        px, py = W / 2 + 120 + 360 * (1 - a), cy * H + 10 + 420 * (1 - a) + 90 * ease(between(s, 1.9, 2.6))
        q = 1.0 - 0.14 * math.sin(math.pi * between(s, 1.12, 1.40))
        pts = [(0, 0), (0, 118), (28, 92), (48, 138), (70, 128), (50, 84), (88, 82)]
        d.polygon([(px + q * u, py + q * v) for u, v in pts], fill=WHITE, outline=BLACK, width=6)


class Film:
    def __init__(self, count: int, cache: Path):
        self.n, self.p = count, Pictures(cache)
        self.p.sea_small = self.p.sea_tile.resize((640, 360), Image.Resampling.LANCZOS)
        self.p.sea_small_mask = self.p.sea_mask.resize((640, 360), Image.Resampling.LANCZOS)
        rnd = random.Random(4)
        self.shake = [(rnd.uniform(-1, 1), rnd.uniform(-1, 1)) for _ in range(400)]
        w = [b[2] - b[0] for _, b in self.p.levels]
        self.w0, self.w1 = w[0] * 0.97, w[-1] * 0.98
        g.logo_ring(Image.new("RGB", (W, H)), 0.3, 330, 0.0)  # loads the logo once, before the threads start

    def desert(self, t: float) -> Image.Image:
        """One unbroken move from orbit to ground zero, slowing down as it arrives; it never stops completely."""
        return zoom_view(self.p.levels, *self.p.nm, self.width(t))

    def width(self, t: float) -> float:
        return self.w0 * (self.w1 / self.w0) ** ease(between(t, 0.0, HERE + 0.6)) * 0.80 ** (between(t, HERE - 1.0, ARAL) ** 1.2)

    def frame(self, t: float) -> Image.Image:
        if t < BOOM:
            im = g.shade(self.desert(t))
            if t < START["bomb"] - 0.1:
                im = words(im, [("FROM SPACE", "plain"), ("THIS DESERT LOOKS EMPTY", "box")], 0.21, 92, between(t, 0.35, 0.6))
            else:
                im = words(im, [("1945", "box")], 0.21, 190, between(t, START["bomb"] + 0.35, START["bomb"] + 0.6))
            return im
        if t < HERE:
            s = t - BOOM
            first = s < 0.72
            a = 26 * math.exp(-3.2 * (s if first else s - 0.72))
            dx, dy = self.shake[int(t * FPS) % 400]
            pic = self.p.fireball if first else self.p.cloud
            z = 1.30 - 0.12 * ease(s / 0.72) if first else 1.95 + 0.10 * (s - 0.72)
            im = cover(pic, W, H, z, (0.5 if first else 0.56) + dx * a / W, (0.62 if first else 0.97) + dy * a / H)
            im = g.shade(im)
            im = words(im, [("THE FIRST", "plain"), ("ATOMIC BOMB", "box")], 0.21, 118, between(s, 0.05, 0.25))
            return g.flash(im, s if first else s - 0.72, 0.16 if first else 0.10)
        if t < ARAL:
            im = g.shade(self.desert(t))
            d = ImageDraw.Draw(im)
            c = (W / 2, H / 2)
            km = H / (2.0 * 0.98 * 111.2) * self.w1 / self.width(t)  # pixels a kilometre on this frame's view
            grow = ease(between(t, RING, RING + 1.1))
            if grow > 0:
                r = 19.31 * km * grow
                d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=YELLOW, width=9)
                if grow >= 1:
                    g.tag(im, c[0], c[1] + r + 58, "12 MILES", 56, "box")
            for q in (0.0, 0.5):  # the pulse on ground zero
                a = ((t - HERE) * 0.9 + q) % 1.0
                r = 16 + 74 * a
                d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=RED, width=max(1, round(9 * (1 - a))))
            d.ellipse((c[0] - 15, c[1] - 15, c[0] + 15, c[1] + 15), fill=RED, outline=WHITE, width=4)
            if t < RING:
                im = words(im, [("RIGHT HERE", "box"), ("IN NEW MEXICO", "plain")], 0.21, 112, between(t, HERE, HERE + 0.2))
            else:
                im = words(im, [("RANCH FAMILIES LIVED", "plain"), ("ABOUT 12 MILES AWAY", "box")], 0.21, 92, between(t, RING + 0.1, RING + 0.35))
            if t > WARN:
                im = words(im, [("NOBODY WARNED THEM", "box")], 0.75, 112, between(t, WARN, WARN + 0.25))
            return im
        if t < SEA:
            return self.sea(t)
        s = t - WALL
        if s < 0:
            im = g.shade(cover(self.p.lined, W, H, 1.04 - 0.04 * between(t, SEA, WALL)))
            im = words(im, SEA_WORDS, 0.30, 150, between(t, SEA + 0.1, SEA + 0.35))
            return im
        im = self.p.wall_frame(s)
        if s < 0.35:  # the tile starts as exactly the full frame, only its shading fades: no ghosting
            im = Image.blend(g.shade(im), im, between(s, 0.0, 0.35))
        if t < LOGO:
            for i, (a, b) in enumerate((("EMPTY", "STATES"), ("VANISHING", "SEAS"), ("SINKING", "CITIES"))):
                t0 = WORDS + 1.12 * i
                if t0 <= t < t0 + 1.12:
                    im = Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), 0.34)
                    im = words(im, [(a, "plain"), (b, "box")], 0.44, round(210 * min(1.0, 0.82 + 0.18 * g._pop((t - t0) / 0.3))), between(t, t0, t0 + 0.16))
            if t > WORDS:
                sticker(im, "FULL VIDEOS ON YOUTUBE", 0.135, 54, [PINK, ORANGE], WHITE, -2, g._pop((t - WORDS) / 0.35), play=True)
        else:
            im = self.closing(im, t - LOGO)
        return g.neon(im, 0.22 * t) if s > 1.2 else im

    def sea(self, t: float) -> Image.Image:
        if t < SWIPE:
            s = t - ARAL
            im = g.shade(cover(self.p.before, W, H, 1.07 - 0.02 * between(t, ARAL, SWIPE)))
            sticker(im, "ARAL SEA, AUGUST 2000", 0.155, 54, CYAN, BLACK, 0, g._pop((s - 0.3) / 0.3))
            im = words(im, [("ONCE THE 4TH LARGEST", "plain"), ("LAKE ON EARTH", "box")], 0.245, 96, between(s, 0.3, 0.55))
            return g.flash(im, s, 0.10)
        if t < COUNT:
            s = t - SWIPE
            edge = int(H * ease(between(s, 0.35, 2.1)))
            z = 1.05 + 0.04 * between(t, SWIPE, COUNT)  # the maps never stand still (user: a still picture feels frozen)
            im = cover(self.p.before, W, H, z)
            im.paste(cover(self.p.lined, W, H, z).crop((0, 0, W, edge)), (0, 0))
            im = g.shade(im)
            if 0 < edge < H:
                im.paste(g._grad(W, 16, [CYAN, PINK, YELLOW], phase=s, cycle=True), (0, max(0, edge - 8)))
            late = edge > 0.18 * H
            sticker(im, "ARAL SEA, AUGUST 2026" if late else "ARAL SEA, AUGUST 2000", 0.155, 54, PINK if late else CYAN, WHITE if late else BLACK)
            im = words(im, [("26 YEARS LATER", "box")], 0.245, 118, between(s, 0.6, 0.85))
            return im
        s = t - COUNT
        im = g.shade(cover(self.p.lined, W, H, 1.09 - 0.05 * between(t, COUNT, SEA)))
        sticker(im, "RED LINE = THE SHORE IN 1960", 0.155, 50, RED, WHITE)
        g.big_number(im, f"{round(100 - 93 * ease(between(s, 0.2, 1.7)))}%", 0.36, 330, [YELLOW, ORANGE, PINK])
        if s > 1.8:
            im = words(im, [("OF THE SEA IS LEFT", "box")], 0.52, 104, between(s, 1.8, 2.05))
        return im

    def closing(self, im: Image.Image, s: float, still: bool = False) -> Image.Image:
        """The brand frame, over the wall going out of focus. `still`: the same frame for the link card (story 2)."""
        k = ease(between(s, 0.0, 0.55))
        soft = im.resize((W // 4, H // 4), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(3.2)).resize((W, H), Image.Resampling.BICUBIC)
        im = Image.blend(im, Image.blend(soft, self.p.tint, 0.58), k)
        sticker(im, "FULL VIDEOS ON YOUTUBE", 0.135, 54, [PINK, ORANGE], WHITE, -2, play=True)
        a = g._pop(s / 0.4)
        if a > 0.05:
            layer = im.copy()
            g.logo_ring(layer, 0.285, 330, 0.25 * s)
            im = Image.blend(im, layer, min(1.0, a))
        if s > 0.25:
            im = words(im, [("INK & ORBIT", "plain")], 0.445, 190, between(s, 0.25, 0.5))
        sticker(im, f"{self.n} MAP STORIES", 0.545, 100, YELLOW, BLACK, -2, g._pop((s - 0.75) / 0.35))
        sticker(im, "A NEW ONE EVERY SUNDAY", 0.618, 74, CYAN, BLACK, 1.5, g._pop((s - 1.05) / 0.35))
        if still:
            return im
        subscribe(im, 0.712, s - 1.9)
        if s > 4.0:
            sticker(im, "THE LINK IS IN THE NEXT STORY", 0.805, 60, PURPLE, WHITE, 0, g._pop((s - 4.0) / 0.35))
            g.arrow(im, 0.86, 0.862, s, 130, right=True)
        return im


SOUNDS = [("whoosh_long", 0.0, 0.8), ("pop", START["bomb"] + 0.35, 0.7), ("thump", BOOM - 0.02, 1.1), ("hit", BOOM, 1.0), ("whoosh", BOOM + 0.66, 0.8),
          ("thump", BOOM + 0.72, 1.0), ("pop", HERE, 0.8), ("air", RING, 0.9), ("pop", WARN, 0.8), ("whoosh", ARAL - 0.35, 0.9),
          ("swoosh", SWIPE + 0.45, 1.0), ("ticks", COUNT + 0.2, 0.7), ("pop", COUNT + 1.8, 0.8), ("pop", SEA + 0.1, 0.8), ("whoosh_long", WALL - 0.45, 1.1),
          ("thump", WORDS, 0.8), ("thump", WORDS + 1.12, 0.8), ("thump", WORDS + 2.24, 0.8), ("sting", LOGO - 0.05, 1.0), ("pop", LOGO + 0.75, 0.7),
          ("pop", LOGO + 1.05, 0.7), ("pop", LOGO + 1.9, 0.7), ("hit", LOGO + 3.15, 0.5), ("pop", LOGO + 4.0, 0.7)]


def main() -> None:
    count = next((int(a) for a in sys.argv[1:] if a.isdigit()), 0)
    if not count:
        sys.exit("say how many public long videos the channel has today, e.g. python tools/ig_channel.py 39")
    cache = OUT / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    film = Film(count, cache)
    workers = ThreadPoolExecutor(6)  # drawing releases the GIL; six leave the computer usable
    card = g.neon(film.closing(film.p.wall_frame(5.0), 9.0, still=True), 0.3)
    g.arrow(card, 0.5, 0.705, 0.0, 150)  # points at the link sticker (0.79)
    card.save(OUT / "channel_link.jpg", quality=93)
    if "--sheet" in sys.argv:
        times = [float(a) for a in sys.argv[1:] if "." in a] or [1.6, 3.9, 5.12, 5.5, 6.4, 7.5, 9.6, 12.0, 14.6, 17.8, 22.6, 25.6, 26.8, 27.3, 28.2,
                                                                 29.4, 30.5, 32.2, 33.6, 34.6, 35.3, 37.0]
        cols = 11
        sheet = Image.new("RGB", (cols * 246, -(-(len(times) + 1) // cols) * 438), (20, 20, 20))
        for i, im in enumerate([*workers.map(film.frame, times), card]):
            sheet.paste(im.resize((240, 427), Image.Resampling.LANCZOS), ((i % cols) * 246, (i // cols) * 438))
        sheet.save(OUT / "sheet.jpg", quality=88)
        print(OUT / "sheet.jpg")
        return
    r = g.Reel(OUT / "channel_story.mp4", mood=[(0.0, "tension"), (WALL, "curious")])
    for name, text in LINES.items():
        a = cached(text)
        if name == "how":
            cut = int(SPLIT * 48000)
            r.events += [(START["how"], "voice", 1.0, a[:cut]), (START["full"], "voice", 1.0, a[cut:])]
        else:
            r.events.append((START[name], "voice", 1.0, a))
    r.events += [(at, kind, gain, None) for kind, at, gain in SOUNDS]
    total = round(END * FPS)
    for i, im in enumerate(workers.map(film.frame, (k / FPS for k in range(total)))):
        r.p.stdin.write(im.tobytes())
        r.frames += 1
        if i % (2 * FPS) == FPS:
            r.stills.append(im.resize((216, 384)))
    print(f"channel story: {r.close():.1f} s -> {r.out}; link card: channel_link.jpg", flush=True)
    small, log = r.out.with_name("channel_story_upload.mp4"), str(cache / "pass")  # Chrome's upload tool takes at most 10 MB
    rate = ["-c:v", "libx264", "-preset", "slow", "-b:v", "1850k", "-maxrate", "3200k", "-bufsize", "5000k", "-passlogfile", log]
    for tail in (["-pass", "1", "-an", "-f", "null", "-"], ["-pass", "2", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(small)]):
        subprocess.run([g.FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(r.out), *rate, *tail], check=True)
    print(f"upload copy: {small.stat().st_size / 1e6:.1f} MB", flush=True)


if __name__ == "__main__":
    main()
