"""The Instagram series for the videos of 4 January to 1 March 2027 (docs/social-plan.md; the user, 2026-12-24: "hepsini 1 marta kadar ayarla").

    python tools/ig_series.py <slug> [mystery number zoom carousel story daily] [--silent]
    python tools/ig_series.py lines                 # every narrator line and whether its voice is already in the cache

One function per video returns the same fields as the topics in ig_reel.py. Rules kept here:
- every number comes from episodes/<slug>/factcheck.md (rows named in the docstrings), nothing new is claimed;
- pictures are our own maps, Landsat / NAIP / NASA pictures or public-domain and CC0 photographs only;
- the voice comes through the ElevenLabs MCP (docs/social-plan.md) and is put into the cache by tools/ig_voice.py."""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ig_reel as ig
from ig_reel import CYAN, ORANGE, PINK, PURPLE, RED, ROOT, WHITE, YELLOW, Image

VIDEOS = Path.home() / "Videos/yt-pipeline"
OZARKS_VIDEO = "vOGUWz8hLGA"  # set by the upload of 27 December
SUMMERS = [f"{y}-06-05/{y}-09-20" for y in (2024, 2023, 2022, 2021, 2020, 2019, 2018)]  # green woods; one clear day has to cover the whole box
CHANNEL = "https://www.youtube.com/@inkandorbitmaps"
TINTS = [((0, 70, 170), PURPLE), ((0, 110, 190), CYAN), (ORANGE, PINK), ((0, 90, 110), (0, 190, 160)), (PURPLE, PINK)]


def bright(im: Image.Image, want: float = 0.42) -> Image.Image:
    """Lifts a dark map (forests on NASA's day map are almost black) until its middle tone is `want`; a bright one stays as it is."""
    import numpy as np
    a = np.asarray(im, dtype=np.float32) / 255
    mid = float(np.median(a.max(axis=2)))
    if mid >= want:
        return im
    g = max(0.50, np.log(want) / np.log(max(mid, 0.02)))
    a = a.mean(axis=2, keepdims=True) * 0.28 + a * 0.72  # lifted woods would turn neon green
    top = a.max(axis=2, keepdims=True)  # the brightness alone is lifted: the colours keep their tint
    return Image.fromarray((np.clip(a * np.where(top > 0, np.power(np.maximum(top, 1e-4), g) / np.maximum(top, 1e-4), 1), 0, 1) * 255).astype("uint8"))


def crisp(im: Image.Image, much: float = 0.62) -> Image.Image:
    """Pulls faint lines (empty streets, foundations, old shores) out of a pale air photograph."""
    from PIL import ImageEnhance, ImageFilter, ImageOps
    x = ImageOps.autocontrast(im, cutoff=(1, 1), preserve_tone=True)
    x = x.filter(ImageFilter.UnsharpMask(radius=14, percent=110, threshold=0)).filter(ImageFilter.UnsharpMask(radius=3, percent=80, threshold=2))
    return Image.blend(im, ImageEnhance.Color(x).enhance(0.75 if much < 0.5 else 0.5), much)


def cut(im: Image.Image, cx=0.5, cy=0.5, zoom=1.0, inner=(0.0, 0.0, 1.0, 1.0), shape=4 / 5) -> Image.Image:
    """The part of a photograph that a slide (4/5) or a reel (9/16) shows, chosen by hand. inner = the picture without its printed border."""
    im = im.crop((round(inner[0] * im.width), round(inner[1] * im.height), round(inner[2] * im.width), round(inner[3] * im.height)))
    h = min(im.height, im.width / shape) / zoom
    w = h * shape
    x, y = min(max(cx * im.width - w / 2, 0), im.width - w), min(max(cy * im.height - h / 2, 0), im.height - h)
    return im.crop((round(x), round(y), round(x + w), round(y + h)))


def unfade(im: Image.Image) -> Image.Image:
    """Colour slides of the 1970s have turned red: each colour gets its full range and the same middle again. Other pictures stay as they are."""
    import numpy as np
    a = np.asarray(im, dtype=np.float32)
    r, g, b = (float(a[..., i].mean()) for i in range(3))
    if min(g, b) <= 0 or r / g < 1.18 or r / b < 1.18:
        return im
    lo, hi = np.percentile(a, 0.7, axis=(0, 1)), np.percentile(a, 99.3, axis=(0, 1))
    a = np.clip((a - lo) / np.maximum(hi - lo, 1), 0, 1)
    mids = np.median(a, axis=(0, 1))
    goal = float(mids.mean())
    for i in range(3):  # 70 % of the way to a neutral middle: the evening light of a real picture survives
        g = np.log(max(0.05, 0.3 * mids[i] + 0.7 * goal)) / np.log(min(0.95, max(0.05, float(mids[i]))))
        a[..., i] = np.power(a[..., i], g)
    return Image.fromarray((a * 255).astype("uint8"))


def us_state(name: str) -> Path:
    """The outline of a US state (Natural Earth 10 m) as its own file."""
    out = ROOT / ".cache/geo" / f"ig_{name.lower().replace(' ', '_')}.geojson"
    if not out.exists():
        src = json.loads((ROOT / ".cache/geo/ne/ne_10m_admin_1_states_provinces.geojson").read_text(encoding="utf-8"))
        hit = [f for f in src["features"] if f["properties"].get("name") == name and f["properties"].get("iso_a2") == "US"]
        assert len(hit) == 1, name
        out.write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {}, "geometry": hit[0]["geometry"]}]}),
                       encoding="utf-8")
    return out


class Kit:
    """Pictures of one series: maps, satellite pictures, air photographs, photographs."""

    def __init__(self, slug: str, cache: Path):
        self.g, self.cache = ROOT / "episodes" / slug / "geo", cache
        self.air = 0.35  # how much crisp() works on air photographs: more for pale desert ground
        self.spot = 0.50  # how bright the land around the red place stays on a day map (1 = as it is)

    def spotlight(self, im: Image.Image, b, names) -> Image.Image:
        """The place in full light, everything around it darker: the look of the maps in our videos."""
        from PIL import ImageFilter
        mask = Image.new("RGB", im.size)
        for n in names:
            mask = ig.fill(mask, b, self.shape(n), WHITE, 255)
        return Image.composite(im, Image.blend(Image.new("RGB", im.size, (6, 10, 20)), im, self.spot), mask.convert("L").filter(ImageFilter.GaussianBlur(5)))

    def shape(self, name: str) -> Path:
        return us_state(name[3:]) if name.startswith("us:") else self.g / f"{name}.geojson"

    def box(self, v, wide=False):
        return tuple(v) if len(v) == 4 else ig.vbox(v[0], v[1], v[2], 16 / 9 if wide else ig.W / ig.H)

    def fit(self, names, top=0.20, bottom=0.58, side=0.09, grow=1.0, wide=False):
        """The box in which these shapes fill the band top..bottom of the frame (words stand above and below it)."""
        xs, ys = [], []
        for n in names:
            for f in json.loads(self.shape(n).read_text(encoding="utf-8"))["features"]:
                polys = f["geometry"]["coordinates"] if f["geometry"]["type"].startswith("Multi") else [f["geometry"]["coordinates"]]
                for ring in (r for q in polys for r in (q if f["geometry"]["type"].endswith("Polygon") else [q])):
                    xs += [ig.geo.mx(c[0]) for c in ring]
                    ys += [ig.geo.my(c[1]) for c in ring]
        tall = 9 / 16 if wide else ig.H / ig.W
        w = grow * max((max(xs) - min(xs)) / (1 - 2 * side), (max(ys) - min(ys)) / ((bottom - top) * tall))
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        y0 = cy - (top + bottom) / 2 * w * tall
        return cx - w / 2, y0, cx + w / 2, y0 + w * tall

    def base(self, v, layer="day", wide=False, when=None) -> Image.Image:
        """layer: day / night / modis (GIBS), landsat (one clear day in `when`), air (NAIP photograph)."""
        b, px = self.box(v, wide), 1600 if wide else 1400
        if layer in ("day", "night", "modis"):
            im = ig.raster(layer, b, px, self.cache, when)
            return bright(im) if layer == "day" else im
        sys.path.insert(0, str(ROOT / "pipeline"))
        import landsat
        import naip
        out = self.cache / f"{layer}_{'_'.join(f'{x:.6f}' for x in b)}_{(when or '').replace('/', '-')}.webp"
        if not out.exists():
            if layer == "landsat":  # one clear day has to cover the whole box: other years, then the coarser map of the zoom
                r = next((x for x in (landsat.mosaic(b, px, out, w) for w in ([when] if when else SUMMERS)) if x), None)
                if not r and not when and len(v) == 3 and v[2] >= 1:
                    return bright(ig.raster("day", b, px, self.cache))
            else:
                r = naip.mosaic(b, px, out, window=when)
            if not r:
                raise RuntimeError(f"no {layer} picture for {v} {when or ''}")
        credit = "Landsat imagery: USGS / NASA" if layer == "landsat" else "Aerial photographs: USDA NAIP"
        if credit not in ig.CREDITS:
            ig.CREDITS.append(credit)
        im = Image.open(out).convert("RGB")
        return crisp(im, self.air) if layer == "air" else bright(im, 0.34)

    def map(self, v, layer="day", red=(), white=(), fill=(), yellow=(), tags=(), wide=False, when=None, vivid=False, w=10) -> Image.Image:
        b, im = self.box(v, wide), self.base(v, layer, wide, when)
        if vivid or wide:
            im = ig.vivid(im)
        if vivid and red and layer == "day" and self.spot < 1:
            im = self.spotlight(im, b, red)
        for n in fill:
            im = ig.fill(im, b, self.shape(n), RED, 175 if wide else 120)
        for names, colour, width in ((white, WHITE, 5), (yellow, YELLOW, 8), (red, RED, w)):
            for n in names:
                im = ig.outline(im.copy(), b, self.shape(n), colour, width, skip_inner=True)
        if im is not None and tags:
            im = im.copy()
            for lon, lat, text, size, style in tags:  # a place given as fractions of the frame when both are 0..1
                at = (lon * im.width, lat * im.height) if 0 <= lon <= 1 and 0 <= lat <= 1 else ig.at(im, b, lon, lat)
                ig.tag(im, *at, text, size, style)
        return im

    def pair(self, v, red, white=(), layer="day", when=None) -> dict:
        """The number reel's pictures: by day with the outline, by night, by night with the outline. The number stands at the top (ig.HIGH), so the
        shape belongs into fit(..., NUM): free of words in the reel and in the story."""
        return {"sat_before": self.map(v, layer, red=red, white=white, when=when, vivid=True), "sat_after": self.map(v, "night", white=white),
                "sat_after_lined": self.map(v, "night", red=red, white=white), "year_before": "BY DAY", "year_after": "BY NIGHT"}

    def reveal(self, v, red, white=()) -> dict:
        """The answer of the mystery: the map without and with the red shape."""
        return {"reveal_before": self.map(v, white=white, vivid=True), "reveal_after": self.map(v, red=red, white=white, vivid=True, w=12)}

    def zoom(self, lon, lat, steps, name="", dot=None) -> dict:
        """From space down to one place: steps = [(degrees high, layer, when)], coarse first; the last one gets the name."""
        levels = [(self.base((lon, lat, s), layer, when=when), self.box((lon, lat, s))) for s, layer, when in steps]
        last, b = levels[-1]
        lined = last.copy()
        if dot:  # (lon, lat, km, pixels down to the name), or several of them with their own names at the end
            for d in dot if isinstance(dot, list) else [(*dot, name)]:
                x, y, _ = ig.ring(lined, b, d[0], d[1], d[2], YELLOW, 7)
                ig.tag(lined, x, y + d[3], d[4], 60)
        elif name:
            ig.tag(lined, lined.width * 0.5, lined.height * 0.36, name, 66)
        return {"center": (lon, lat), "zoom_levels": levels, "zoom_final_lined": lined}


def free(slug: str):
    """Finds one of the video's own Commons pictures by the first words of its name ("File:..." in full = any other one); only public domain and CC0."""
    import re
    ep = ROOT / "episodes" / slug
    text = "".join((ep / n).read_text(encoding="utf-8") for n in ("script.json", "cover_photo.json", "cover.json") if (ep / n).exists())
    keys = list(dict.fromkeys(json.loads('"' + x + '"') for x in re.findall(r'"((?:File:|repo:)(?:[^"\\]|\\.)+)"', text)))

    def pick(start: str) -> Image.Image:
        hit = [start] if start.startswith("File:") else [x for x in keys if x.split(":", 1)[1].startswith(start) or x.endswith("/" + start)]
        assert hit, f"{slug}: no picture {start!r}"
        path, credit = ig.commons.fetch(hit[0])
        meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        assert re.search(r"public domain|CC0|PDM|no restrictions", f"{meta.get('licence', '')} {credit}", re.I), f"{hit[0]}: {credit}"
        return unfade(ig.photo(hit[0]))
    return pick


NUM, HOOK, REVEAL, SLIDE = (0.475, 0.755), (0.208, 0.468), (0.23, 0.655), (0.345, 0.655)  # bands of the frame that are free of words
DOWN = [(66, "day", None), (20, "day", None), (6, "day", None), (1.5, "landsat", None), (0.42, "landsat", None)]
THE_END = [("THE FULL STORY:", "plain"), ("INK & ORBIT ON YOUTUBE", "box")]


def finish(slug: str, n: int, video: str, monday: str, title: list, t: dict, sunday: tuple, daily: list) -> dict:
    """Adds what is the same in every series: the name, the YouTube story, and the dates of the daily stories."""
    cover = Image.open(VIDEOS / slug / "cover.jpg").convert("RGB")
    link, first = f"https://youtu.be/{video}", date.fromisoformat(monday)
    t = {"series": f"MAP MYSTERY #{n}", "layout": ig.HIGH, "hook_y": 0.66, "hook_zoom": 0.04, "number_card": "WHY SO FEW?", **t}
    t["story"] = {"video_id": video, "link": link, "thumb_file": VIDEOS / slug / "cover.jpg", "title": title, "next": "THE LINK IS IN THE NEXT STORY",
                  "badge": "FULL VIDEO ON YOUTUBE", "later": "NOW AT NIGHT...", **t["story"]}
    rows = [{"day": str(first - timedelta(days=1)), "pic": cover, "badge": "NEW VIDEO TONIGHT", "head": sunday[0], "lines": sunday[1], "play": True,
             "link": CHANNEL, "sticker": "OUR YOUTUBE CHANNEL", "tint": (PURPLE, CYAN)}]
    for i, (pic, head, lines) in enumerate(daily):
        rows.append({"day": str(first + timedelta(days=i + 1)), "pic": pic, "head": head, "lines": lines, "link": link, "tint": TINTS[i % len(TINTS)]})
    return {**t, "daily": rows}


def west_virginia(c: Path) -> dict:
    """factcheck.md rows 4, 9-10, 73 (mystery), 25 and 3 (number), 59-61 (zoom, dam), 1, 21, 28, 48 (carousel), 40-41 (the Hobet mine)."""
    slug = "west-virginia-coal"
    k = Kit(slug, c)
    wv, mc = ["us:West Virginia"], k.fit(["county_mcdowell"], *NUM, grow=1.25)
    hook = k.map(k.fit(wv, *HOOK), red=wv, vivid=True, tags=[(0.5, 0.163, "THIS PLACE", 64, "dark")])
    pics = free(slug)
    mine, logan, house = pics("A coal mine in the distressed"), pics("HOUSES PERCHED"), pics("Typical house. Kingston")
    street, homes, matewan = pics("Saturday afternoon street"), pics("Row of homes along"), pics("Matewan West Virginia aerial")
    camp = pics("VIEW OF MINERS' HOMES")
    slag, tipple = pics("SLAG HEAP ON BUFFALO"), pics("Old mining complex")
    wide_night = k.map((-81.65, 37.42, 1.25), "night", red=["county_mcdowell"], wide=True, tags=[(-81.05, 37.88, "McDOWELL COUNTY AT NIGHT", 66, "dark")])
    hobet = k.map((-81.97, 38.09, 0.14), "landsat", wide=True)
    t = {**k.pair(mc, ["county_mcdowell"]), **k.reveal(k.fit(wv, *REVEAL), wv), "hook_photo": hook,
         "question": [("THE ONLY US STATE", "plain"), ("WITH FEWER PEOPLE", "plain"), ("THAN IN 1950", "plain"), ("WHICH ONE?", "box")],
         "clues": [(mine, ["ONLY WYOMING", "DIGS MORE", "COAL"]), (street, ["1941: ONE TOWN", "STARTED TO STACK", "ITS CARS"]),
                   (homes, ["MORE PEOPLE", "OVER 65 THAN", "UNDER 18"])],
         "answer": "WEST VIRGINIA", "reveal_labels": ("LOOK CLOSER", "FEWER THAN IN 1950"), "outline_note": "MORE THAN 70 YEARS LATER",
         "number_hook": [("1950: ALMOST", "plain"), ("100,000 PEOPLE", "box")], "number_text": "17,000",
         "number_caption": [("PEOPLE ARE LEFT", "plain"), ("IN THIS COUNTY", "box")], "number_bottom": "RED: McDOWELL COUNTY", "number_card": "WHAT HAPPENED?",
         **k.zoom(-81.664, 37.80, DOWN + [(0.12, "air", None)], "BUFFALO CREEK", (-81.6625, 37.7990, 0.45, 80)),
         "zoom_words": [(2.4, [("FROM SPACE IT", "plain"), ("LOOKS EMPTY", "box")]), (2.6, [("BUT 5,000 PEOPLE", "plain"), ("LIVED ON ONE CREEK", "box")])],
         "zoom_line_words": [("A DAM OF", "plain"), ("COAL WASTE", "box")], "zoom_last_words": [("FEBRUARY 26, 1972", "box")], "zoom_card": "WHAT HAPPENED BELOW IT?",
         "say": {"mystery": ["Only one American state has fewer people today than it had in 1950.", "Clue one: only Wyoming digs more coal.",
                             "Clue two: one of its towns is so tight that in 1941 it started to stack its cars.",
                             "Clue three: it has more people over sixty-five than under eighteen.", "Can you guess the state?", "It's West Virginia.",
                             "Why did so many people leave? The full story is on Ink and Orbit."],
                 "number": ["In 1950, almost a hundred thousand people lived in this one county.", "Now watch it at night.",
                            "Today, about seventeen thousand are left.", "What happened here? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like endless green hills.", "But five thousand people lived along one narrow creek here.",
                          "Then, on the morning of February 26, 1972, a dam made of coal waste gave way above them.",
                          "What did the water do? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(wv, *SLIDE), red=wv, vivid=True), [("THE ONLY US STATE", "plain"), ("THAT GOT SMALLER", "box")], [("FEWER PEOPLE THAN IN 1950", "plain")]),
                    (logan, [("ONLY ONE FIFTH", "box")], [("OF THE STATE IS", "plain"), ("ANYWHERE NEAR FLAT", "box")]),
                    (house, [("A COMPANY HOUSE", "box")], [("IN 1922, ALMOST 8 IN 10", "plain"), ("MINERS LIVED IN ONE", "box")]),
                    (matewan, [("MATEWAN, MAY 1920", "box")], [("A MINUTE OR TWO OF SHOTS", "plain"), ("TEN PEOPLE DEAD", "box")]),
                    (camp, [("1974", "box")], [("TWO DOZEN OUTSIDE FIRMS OWN", "plain"), ("1/3 OF THE PRIVATE LAND", "box")]),
                    (k.map(k.fit(["county_mcdowell"], *SLIDE, grow=1.2), "night", red=["county_mcdowell"]), [("McDOWELL COUNTY", "box")], [("1950: ALMOST 100,000", "plain"), ("TODAY: ABOUT 17,000", "box")]),
                    (tipple, [("WHY DID THEY LEAVE?", "box")], THE_END)],
         "story": {"open": ["1950: ALMOST", "100,000 PEOPLE"], "legend": "RED = McDOWELL COUNTY", "number": "17,000", "caption": ["PEOPLE ARE LEFT", "IN THIS COUNTY"],
                   "cta": ["WHAT HAPPENED?", "WATCH THE FULL STORY"]}}
    return finish(slug, 4, "iwClMflNnOw", "2027-01-04", ["WEST VIRGINIA IS HIDING", "WHO REALLY OWNS IT"], t, ("WHY DID THEY LEAVE?", ["WEST VIRGINIA,", "THE STATE THAT SHRANK"]),
                  [(street, "A TOWN TOO TIGHT", ["IN 1941 IT STARTED", "TO STACK ITS CARS"]), (matewan, "MATEWAN, MAY 1920", ["TEN PEOPLE DIED", "IN A MINUTE OR TWO"]),
                   (wide_night, "WHERE DID THEY GO?", ["1950: ALMOST 100,000", "TODAY: ABOUT 17,000"]), (slag, "FEBRUARY 26, 1972", ["A COAL-WASTE DAM", "BROKE ABOVE A CREEK"]),
                   (hobet, "SEEN FROM SPACE", ["ONE COAL MINE:", "15 SQUARE MILES"])])


def northern_california(c: Path) -> dict:
    """The narration's facts (episodes/northern-california/script.json, sources in drafts/narration.md): bigger than West Virginia, 1 % of Californians;
    the tallest tree, 379 ft; autumn 1941 near Yreka; Crescent City 1964 (29 blocks, 172 businesses, 11 dead along the shore); fires; Tule Lake; Klamath."""
    slug = "northern-california"
    k, pics = Kit(slug, c), free(slug)
    reg, ca = ["region7"], ["us:California"]
    hook = k.map(k.fit(reg, *HOOK), red=reg, vivid=True, tags=[(0.5, 0.163, "THIS PLACE", 64, "dark")])
    grove, front, marina = pics("Lady Bird Johnson Grove"), pics("front_street.jpg"), pics("Boat marina in Crescent City")
    coast, bridge, fire = pics("Lost Coast Trail, The King Range National Conservation Area (50212489212)"), cut(pics("REMAINS OF DOUGLAS MEMORIAL"), inner=(0.03, 0.05, 0.97, 0.96)), pics("180723-FS-Shasta-BK-004")
    klamath, salmon, home = pics("Klamath River (27693726054)"), pics("Chinook Salmon"), pics("home_half.jpg")
    shasta = pics("Houseboats on Shasta Lake")
    t = {**k.pair(k.fit(reg, 0.46, 0.63, 0.2), reg), **k.reveal(k.fit(ca, *REVEAL), reg, ca), "hook_photo": hook,
         "question": [("BIGGER THAN", "plain"), ("WEST VIRGINIA", "plain"), ("ONLY 1% OF ITS", "plain"), ("STATE LIVES HERE", "plain"), ("WHERE IS IT?", "box")],
         "clues": [(grove, ["THE TALLEST TREE", "ON EARTH", "GROWS HERE"]), (klamath, ["1941: MEN STOPPED CARS", "TO ANNOUNCE", "A NEW STATE"]),
                   (cut(marina, 0.42, shape=9 / 16), ["1964: THE OCEAN", "HIT 29 BLOCKS", "OF THIS TOWN"])],
         "answer": "NORTHERN CALIFORNIA", "reveal_labels": ("CALIFORNIA, USA", "CALIFORNIA, USA"), "outline_note": "ONLY 1% OF CALIFORNIANS LIVE HERE",
         "number_hook": [("BIGGER THAN", "plain"), ("WEST VIRGINIA", "box")], "number_text": "1%",
         "number_caption": [("OF CALIFORNIANS", "plain"), ("LIVE HERE", "box")], "number_bottom": "RED: THE FAR NORTH",
         **k.zoom(-124.196, 41.752, DOWN + [(0.12, "landsat", None), (0.045, "air", None)], "CRESCENT CITY"),
         "zoom_words": [(2.4, [("A QUIET GREEN", "plain"), ("COAST", "box")]), (2.6, [("MARCH 27, 1964:", "plain"), ("A HUGE QUAKE IN ALASKA", "box")])],
         "zoom_line_words": [("THAT NIGHT THE", "plain"), ("HARBOR WENT DRY", "box")], "zoom_last_words": [("THEN CAME THE WAVE", "box")], "zoom_card": "WHAT WAS LEFT?",
         "say": {"mystery": ["This place is bigger than West Virginia. Yet barely one percent of its state's people live here.",
                             "Clue one: the tallest known tree on Earth grows here.", "Clue two: in 1941, men on the road here stopped cars to announce a brand-new state.",
                             "Clue three: in 1964, ocean waves hit twenty-nine blocks of one of its towns.", "Can you guess the place?", "It's the far north of California.",
                             "Why does almost nobody live there? The full story is on Ink and Orbit."],
                 "number": ["The far north of California is bigger than West Virginia.", "Now watch it at night.", "Only one percent of Californians live up here.",
                            "Why so few? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like a quiet green coast.",
                          "But on March 27, 1964, the strongest earthquake ever recorded in North America struck Alaska.",
                          "That night, this harbor drained until people could see the sea floor in the moonlight.",
                          "What came next? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(reg, *SLIDE), red=reg, vivid=True), [("BIGGER THAN", "plain"), ("WEST VIRGINIA", "box")], [("ONLY 1% OF CALIFORNIANS", "plain")]),
                    (coast, [("KING PEAK", "box")], [("4,000 FEET HIGH, ONLY", "plain"), ("3 MILES FROM THE SURF", "box")]),
                    (grove, [("379 FEET", "box")], [("THE TALLEST KNOWN TREE", "plain"), ("ON THE PLANET", "box")]),
                    (front, [("CRESCENT CITY, 1964", "box")], [("ONE NIGHT, 172 BUSINESSES", "plain"), ("DAMAGED OR DESTROYED", "box")]),
                    (fire, [("SINCE THE YEAR 2000", "box")], [("ALMOST 28% OF THE REGION", "plain"), ("HAS BURNED", "box")]),
                    (salmon, [("CHINOOK SALMON", "box")], [("4 KLAMATH DAMS CAME OUT,", "plain"), ("OVER 20,000 CAME BACK", "box")]),
                    (bridge, [("WHY IS IT SO EMPTY?", "box")], THE_END)],
         "story": {"open": ["BIGGER THAN", "WEST VIRGINIA"], "legend": "RED = THE FAR NORTH", "number": "1%", "caption": ["OF CALIFORNIANS", "LIVE HERE"],
                   "cta": ["WHY SO FEW?", "WATCH THE FULL STORY"]}}
    night = k.map(k.fit(reg, 0.2, 0.8, 0.2, wide=True), "night", red=reg, wide=True)
    return finish(slug, 5, "MJtPXWn3bDU", "2027-01-11", ["FAR NORTHERN CALIFORNIA:", "THE STATE THAT NEVER WAS"], t, ("CALIFORNIA'S EMPTY END", ["ONLY 1% OF", "CALIFORNIANS LIVE HERE"]),
                  [(grove, "379 FEET TALL", ["THE TALLEST KNOWN TREE", "GROWS UP HERE"]), (front, "ONE NIGHT IN 1964", ["THE OCEAN HIT", "29 CITY BLOCKS"]),
                   (night, "1% OF CALIFORNIANS", ["THE FAR NORTH", "AT NIGHT"]), (salmon, "FOUR DAMS CAME OUT", ["20,000 SALMON", "CAME BACK"]),
                   (shasta, "A TOWN UNDER A LAKE", ["KENNETT LIES UNDER", "400 FEET OF WATER"])])


def northern_pennsylvania(c: Path) -> dict:
    """factcheck.md rows 1, 9 (size, people), 12-20 (Titusville, Pithole), 28-30 (Williamsport), 36-40 (Austin), 53, 55-56 (forest, elk), 59-60 (Kinzua Viaduct),
    72 (Forest County), 88 (dark sky)."""
    slug = "northern-pennsylvania"
    k, pics = Kit(slug, c), free(slug)
    reg, pa = ["region12"], ["us:Pennsylvania"]
    dam, well = pics("Austin Dam Disaster"), pics("File:First Oil Well.jpg")  # Drake (right) in front of his well at Titusville
    pithole = cut(pics("File:McLaurin(1902) pic.104 View of Pithole, PA, in the Fall of 1865.jpg"), inner=(0.02, 0.02, 0.985, 0.885), shape=16 / 9.6)
    elk = cut(pics("File:Bull elk bugling in the gibbon meadow in the yellowstone national park.jpg"), 0.50, shape=9 / 16)
    bridge, gorge = pics("File:Kinzua Bridge, collapsed.jpg"), pics("File:Pennsylvania’s Grand Canyon (1506532 - pinecreekgorge pho 20091011).jpg")
    hook = k.map(k.fit(reg, *HOOK), red=reg, vivid=True, tags=[(0.5, 0.163, "THIS PLACE", 64, "dark")])
    t = {**k.pair(k.fit(pa, *NUM, 0.05), reg, pa), **k.reveal(k.fit(pa, *REVEAL, 0.05), reg, pa), "hook_photo": hook,
         "question": [("ITS STATE DOUBLED", "plain"), ("THIS CORNER HAS FEWER", "plain"), ("PEOPLE THAN IN 1900", "plain"), ("WHERE IS IT?", "box")],
         "clues": [(well, ["THE OIL AGE", "BEGAN HERE"]), (pithole, ["A BOOM TOWN HERE", "WAS SOLD", "FOR $4.37"]), (elk, ["ITS WILD ELK", "CAME BY TRAIN", "FROM YELLOWSTONE"])],
         "answer": "NORTHERN PENNSYLVANIA", "reveal_labels": ("PENNSYLVANIA, USA", "PENNSYLVANIA, USA"), "outline_note": "FEWER PEOPLE THAN IN 1900",
         "number_hook": [("ALMOST 1/4 OF", "plain"), ("PENNSYLVANIA", "box")], "number_text": "<4%",
         "number_caption": [("OF PENNSYLVANIANS", "plain"), ("LIVE HERE", "box")], "number_bottom": "RED: THE NORTHERN TWELVE COUNTIES",
         **k.zoom(-78.0905, 41.6432, DOWN + [(0.13, "air", "2010-01-01/2018-12-31"), (0.056, "air", "2010-01-01/2018-12-31")], "", [(-78.0925, 41.6550, 0.20, 95, "THE DAM"), (-78.0894, 41.6328, 0.35, 125, "AUSTIN")]),
         "zoom_words": [(2.4, [("FROM SPACE:", "plain"), ("ENDLESS FOREST", "box")]), (2.6, [("1911: A MILL TOWN", "plain"), ("BELOW A CONCRETE DAM", "box")])],
         "zoom_line_words": [("HALF AN INCH", "plain"), ("FROM THE TOP", "box")], "zoom_last_words": [("SEPTEMBER 30, 1911", "box")], "zoom_card": "WHAT HAPPENED THAT DAY?",
         "say": {"mystery": ["This state has doubled since 1900. But this corner of it has fewer people than back then.",
                             "Clue one: the oil age began here.", "Clue two: one of its boom towns was sold for four dollars and thirty-seven cents.",
                             "Clue three: its wild elk came back by train, from Yellowstone.", "Can you guess the place?", "It's northern Pennsylvania.",
                             "Where did everyone go? The full story is on Ink and Orbit."],
                 "number": ["These twelve counties cover almost a quarter of Pennsylvania.", "Now watch them at night.",
                            "Fewer than four in every hundred Pennsylvanians live here.", "Why so few? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like endless forest.", "But in 1911, a few thousand people lived in this narrow valley, below a concrete dam.",
                          "On September 30, a sunny Saturday, the water stood within half an inch of the top.",
                          "What happened that afternoon? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(reg, *SLIDE), red=reg, vivid=True), [("FEWER PEOPLE", "plain"), ("THAN IN 1900", "box")], [("ALMOST 1/4 OF PENNSYLVANIA", "plain")]),
                    (well, [("THE OIL AGE", "box")], [("IT BEGAN IN THESE HILLS,", "plain"), ("AT TITUSVILLE, IN 1859", "box")]),
                    (pithole, [("PITHOLE, 1865", "box")], [("ABOUT 15,000 PEOPLE CAME", "plain"), ("1870: 280 WERE LEFT", "box")]),
                    (dam, [("AUSTIN, 1911", "box")], [("THE DAM ABOVE THE TOWN", "plain"), ("BROKE ON A SATURDAY", "box")]),
                    (gorge, [("PINE CREEK GORGE", "box")], [("47 MILES LONG", "plain"), ("OVER 800 FEET DEEP", "box")]),
                    (k.map(k.fit(["county_forest"], *SLIDE, grow=1.2), "night", red=["county_forest"]), [("FOREST COUNTY, 2020", "box")],
                     [("MORE THAN 1/3 OF THE PEOPLE", "plain"), ("WERE PRISON INMATES", "box")]),
                    (cut(bridge, 0.40), [("WHERE DID EVERYONE GO?", "box")], THE_END)],
         "story": {"open": ["ALMOST 1/4 OF", "PENNSYLVANIA"], "legend": "RED = TWELVE COUNTIES", "number": "<4%", "caption": ["OF ITS PEOPLE", "LIVE HERE"],
                   "cta": ["WHY SO FEW?", "WATCH THE FULL STORY"]}}
    wide = lambda name, layer, grow=1.0: k.map(k.fit([name], 0.18, 0.82, 0.2, grow, True), layer, red=[name], wide=True)
    return finish(slug, 6, "MIuwAvRDUgc", "2027-01-18", ["WHY NORTHERN PENNSYLVANIA HAS", "FEWER PEOPLE THAN IN 1900"], t, ("WHERE DID THEY GO?", ["NORTHERN", "PENNSYLVANIA"]),
                  [(pithole, "SOLD FOR $4.37", ["PITHOLE, ONCE HOME", "TO ABOUT 15,000"]), (dam, "AUSTIN, 1911", ["A DAM BROKE", "ABOVE THE TOWN"]),
                   (wide("region12", "night"), "ALMOST 1/4 OF THE STATE", ["FEWER THAN 4 IN 100", "OF ITS PEOPLE"]),
                   (bridge, "KINZUA VIADUCT", ["A TORNADO TORE DOWN", "ELEVEN TOWERS IN 2003"]),
                   (wide("county_forest", "night", 1.3), "1 IN 3 WAS AN INMATE", ["FOREST COUNTY", "2020 CENSUS"])])


def far_west_texas(c: Path) -> dict:
    """factcheck.md rows 1-2, 8-10, 33, 36-38, 43-45, 79, 102, 106, 114, 118."""
    slug = "far-west-texas"
    k, pics = Kit(slug, c), free(slug)
    reg, tx = ["region8"], ["us:Texas"]
    hook = k.map(k.fit(reg, *HOOK), red=reg, vivid=True, tags=[(0.5, 0.163, "THIS PLACE", 64, "dark")])
    bend, sky = pics("Big Bend National Park, United States"), pics("Distant view of two facilities")
    shop, view = (-104.51850, 30.60347), (-104.51850, 30.60307, 0.004)  # the fake Prada shop from the air: photographs of the artwork are not free
    prada = k.base(view, "air").copy()
    ig.ring(prada, k.box(view), *shop, 0.024, YELLOW, 7)
    church, court = pics("The community church in tiny Shafter"), pics("Mentone Courthouse")
    refugees = cut(pics("Mexican crossing to U.S."), 0.66, inner=(0.03, 0.10, 0.905, 0.955))
    theater, boq = pics("An abandoned movie theater"), pics("Gfp-mexico-boquillas-del-carmen-crossing")
    night = k.map(k.fit(reg, 0.18, 0.82, 0.2, wide=True), "night", red=reg, wide=True)
    t = {**k.pair(k.fit(tx, 0.45, 0.775, 0.05), reg, tx), **k.reveal(k.fit(tx, *REVEAL, 0.05), reg, tx), "hook_photo": hook,
         "question": [("BIGGER THAN", "plain"), ("SOUTH CAROLINA", "plain"), ("ABOUT 50,000 PEOPLE", "plain"), ("WHERE IS IT?", "box")],
         "clues": [(bend, ["ONE COUNTY HERE:", "3.5 TIMES AS BIG", "AS HOUSTON'S"]), (prada, ["A FAKE PRADA SHOP", "STANDS BESIDE", "AN EMPTY HIGHWAY"]),
                   (sky, ["THE LARGEST", "DARK SKY RESERVE", "IN THE WORLD"])],
         "answer": "FAR WEST TEXAS", "reveal_labels": ("TEXAS, USA", "TEXAS, USA"), "outline_note": "ABOUT 50,000 OF 32 MILLION TEXANS",
         "number_hook": [("TEXAS: ALMOST", "plain"), ("32 MILLION PEOPLE", "box")], "number_text": "50,000",
         "number_caption": [("OF THEM", "plain"), ("LIVE OUT HERE", "box")], "number_bottom": "RED: FAR WEST TEXAS",
         **k.zoom(-104.3047, 29.8213, DOWN + [(0.12, "air", None), (0.03, "air", None)], "SHAFTER"),
         "zoom_words": [(2.4, [("FROM SPACE:", "plain"), ("EMPTY DESERT", "box")]), (2.6, [("31 MILLION OUNCES", "plain"), ("OF SILVER CAME OUT", "box")])],
         "zoom_line_words": [("1942:", "plain"), ("THE MINE CLOSED", "box")], "zoom_last_words": [("2000: ELEVEN PEOPLE", "box")], "zoom_card": "WHAT HAPPENED HERE?",
         "say": {"mystery": ["This place is bigger than South Carolina. Yet only about fifty thousand people live in all of it.",
                             "Clue one: a single county here is three and a half times as big as Houston's.", "Clue two: a fake Prada shop stands beside an empty highway.",
                             "Clue three: it has the largest dark sky reserve in the world.", "Can you guess the place?", "It's Far West Texas.",
                             "Why does almost nobody live there? The full story is on Ink and Orbit."],
                 "number": ["Texas has almost thirty-two million people.", "Now watch its far west at night.", "Only about fifty thousand of them live out here.",
                            "Why so few? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like empty desert.", "But from 1883 to 1940, this one spot gave up about thirty-one million ounces of silver.",
                          "Then the mine closed. In the year 2000, the whole town had eleven people.", "What happened out here? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(reg, *SLIDE), red=reg, vivid=True), [("BIGGER THAN", "plain"), ("SOUTH CAROLINA", "box")], [("ABOUT 50,000 PEOPLE", "plain")]),
                    (bend, [("BREWSTER COUNTY", "box")], [("3.5 TIMES HOUSTON'S COUNTY", "plain"), ("ABOUT 9,500 PEOPLE", "box")]),
                    (refugees, [("JANUARY 1914", "box")], [("ABOUT 2,000 PEOPLE CROSSED", "plain"), ("FROM A WAR IN MEXICO", "box")]),
                    (church, [("SHAFTER", "box")], [("31 MILLION OUNCES OF SILVER", "plain"), ("11 PEOPLE IN 2000", "box")]),
                    (court, [("NEXT DOOR: LOVING COUNTY", "box")], [("64 PEOPLE IN 2020, THE", "plain"), ("FEWEST OF ANY US COUNTY", "box")]),
                    (sky, [("DARK SKY RESERVE", "box")], [("THE LARGEST", "plain"), ("IN THE WORLD", "box")]),
                    (theater, [("WHY IS IT SO EMPTY?", "box")], THE_END)],
         "story": {"open": ["TEXAS: ALMOST", "32 MILLION PEOPLE"], "legend": "RED = FAR WEST TEXAS", "number": "50,000", "caption": ["OF THEM", "LIVE OUT HERE"],
                   "cta": ["WHY SO FEW?", "WATCH THE FULL STORY"]}}
    return finish(slug, 7, "NNiyQ-spd5Q", "2027-01-25", ["WHY ALMOST NOBODY LIVES", "IN FAR WEST TEXAS"], t, ("TEXAS, BUT EMPTY", ["BIGGER THAN", "SOUTH CAROLINA"]),
                  [(church, "31 MILLION OUNCES", ["OF SILVER. IN 2000 THE", "TOWN HAD 11 PEOPLE"]), (court, "64 PEOPLE", ["THE COUNTY NEXT DOOR", "IN THE 2020 CENSUS"]),
                   (night, "50,000 OF 32 MILLION", ["FAR WEST TEXAS", "AT NIGHT"]), (sky, "IT GETS REALLY DARK", ["THE LARGEST DARK SKY", "RESERVE IN THE WORLD"]),
                   (boq, "BOQUILLAS CROSSING", ["CLOSED IN 2002,", "OPEN AGAIN IN 2013"])])


def mojave(c: Path) -> dict:
    """factcheck.md rows 2, 6, 14, 18, 36-37, 83, 93-96, 99-100."""
    slug = "mojave-desert"
    k, pics = Kit(slug, c), free(slug)
    k.air = 0.7
    reg = ["mojave"]
    hook = k.map(k.fit(reg, *HOOK), red=reg, vivid=True, tags=[(0.5, 0.163, "THIS PLACE", 64, "dark")])
    bridge, shuttle, mules = pics("London Bridge, Lake Havasu City"), pics("The Space Shuttle Columbia"), pics('"Twenty mule team"')
    roys, road = pics("Roy's Motel & Cafe at dusk"), pics("A very long and very brown road")
    manly = pics("File:Mountains-reflecting-in-badwater-basin.jpg")  # 13 February 2024
    city = (-117.7980, 35.1870)  # laid-out streets without houses, inside the city limits (Census TIGERweb)
    night = k.map(k.fit(reg, 0.10, 0.90, 0.2, wide=True), "night", red=reg, wide=True)
    t = {**k.pair(k.fit(reg, *NUM, 0.06), reg), **k.reveal(k.fit(reg, *REVEAL, 0.08), reg), "hook_photo": hook,
         "question": [("THE HOTTEST AIR", "plain"), ("ON EARTH WAS", "plain"), ("MEASURED HERE", "plain"), ("WHERE IS IT?", "box")],
         "clues": [(bridge, ["LONDON BRIDGE", "WAS REBUILT HERE"]), (shuttle, ["THE FIRST", "SPACE SHUTTLE", "LANDED HERE"]),
                   (k.base((*city, 0.036), "air"), ["A CITY FOR 400,000", "WAS PLANNED HERE", "15,000 CAME"])],
         "answer": "THE MOJAVE DESERT", "reveal_labels": ("SOUTHWESTERN USA", "SOUTHWESTERN USA"), "outline_note": "134 DEGREES IN JULY 1913",
         "number_hook": [("3.7 MILLION PEOPLE", "plain"), ("LIVE IN THIS DESERT", "box")], "number_text": "90%",
         "number_caption": [("LIVE ON A TINY", "plain"), ("SHARE OF THE LAND", "box")], "number_bottom": "RED: THE MOJAVE DESERT", "number_card": "WHY IS THE REST EMPTY?",
         **k.zoom(*city, DOWN + [(0.13, "air", None), (0.036, "air", None)], "CALIFORNIA CITY"),
         "zoom_words": [(2.4, [("FROM SPACE:", "plain"), ("EMPTY DESERT", "box")]), (2.6, [("LOOK CLOSER:", "plain"), ("THESE ARE STREETS", "box")])],
         "zoom_line_words": [("PLANNED FOR", "plain"), ("400,000 PEOPLE", "box")], "zoom_last_words": [("2020: ABOUT 15,000", "box")], "zoom_card": "WHERE IS EVERYONE?",
         "say": {"mystery": ["The hottest air ever officially measured on Earth was here: a hundred and thirty-four degrees.",
                             "Clue one: London Bridge was taken apart and rebuilt here.", "Clue two: the first space shuttle landed here.",
                             "Clue three: one man planned a city here for four hundred thousand people. About fifteen thousand live in it.", "Can you guess the place?",
                             "It's the Mojave Desert.", "Why is most of it so empty? The full story is on Ink and Orbit."],
                 "number": ["About three point seven million people live in the Mojave Desert.", "Now watch it at night.",
                            "Ninety percent of them live on a tiny share of the land.", "Why is the rest so empty? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like empty desert.", "But look closer. Someone drew streets here.",
                          "In 1958, one man planned a city for about four hundred thousand people. In 2020, it had about fifteen thousand.",
                          "Where is everyone? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(reg, *SLIDE), red=reg, vivid=True), [("THE HOTTEST AIR", "plain"), ("EVER MEASURED", "box")], [("134 DEGREES, JULY 1913", "plain")]),
                    (manly, [("DEATH VALLEY, 2024", "box")], [("A LAKE CAME BACK, AND", "plain"), ("PEOPLE PADDLED KAYAKS", "box")]),
                    (mules, [("THE 1880s", "box")], [("165 MILES TO THE RAILROAD", "plain"), ("TEN DAYS EACH WAY", "box")]),
                    (bridge, [("LONDON BRIDGE", "box")], [("BOUGHT IN 1968, REBUILT", "plain"), ("IN THE DESERT IN 1971", "box")]),
                    (shuttle, [("APRIL 14, 1981", "box")], [("THE FIRST SPACE SHUTTLE", "plain"), ("LANDED HERE", "box")]),
                    (k.map(k.fit(reg, *SLIDE), "night", red=reg), [("3.7 MILLION PEOPLE", "box")], [("90% LIVE ON A TINY", "plain"), ("SHARE OF THE LAND", "box")]),
                    (road, [("WHY IS THE REST EMPTY?", "box")], THE_END)],
         "story": {"open": ["3.7 MILLION PEOPLE", "LIVE IN THIS DESERT"], "legend": "RED = THE MOJAVE DESERT", "number": "90%", "caption": ["LIVE ON A TINY", "SHARE OF THE LAND"],
                   "cta": ["AND THE REST?", "WATCH THE FULL STORY"]}}
    return finish(slug, 8, "yxJe_19hgQ8", "2027-02-01", ["WHY ALMOST NOBODY LIVES", "IN THE MOJAVE DESERT"], t, ("134 DEGREES", ["THE HOTTEST AIR", "EVER MEASURED"]),
                  [(bridge, "LONDON BRIDGE", ["SOLD FOR $2,460,000,", "REBUILT IN THE DESERT"]), (roys, "A TOWN FOR SALE", ["AMBOY: $425,000", "IN CASH, IN 2005"]),
                   (night, "SMALL PATCHES OF LIGHT", ["THE MOJAVE DESERT", "AT NIGHT"]), (shuttle, "APRIL 14, 1981", ["THE FIRST SPACE", "SHUTTLE LANDED HERE"]),
                   (k.base((*city, 0.030), "air", True), "STREETS, NO HOUSES", ["PLANNED FOR 400,000,", "HOME TO 15,000"])])


def salton_sea(c: Path) -> dict:
    """factcheck.md rows 1, 3, 6, 10, 19-23, 37, 44, 53-54, 84, 101, 107."""
    slug = "salton-sea"
    k, pics = Kit(slug, c), free(slug)
    k.spot = 1  # the lake is dark itself: the bright shore makes it stand out
    lake = ["region"]  # the lake itself (Natural Earth)
    hook = k.map(k.fit(lake, *HOOK), red=lake, vivid=True, tags=[(0.5, 0.163, "THIS LAKE", 64, "dark")])
    air, crew, flats = pics("Salton Sea from Air in 2016 02"), pics("File:Crew of the Enola Gay.jpg"), pics("Salton Sea Alkali Flats")
    canal, shore, fema, mud = pics("Canal congested"), pics("Salton Sea National Wildlife Refuge"), pics("FEMA - 43179"), pics("Salton Sea mud volcano")
    night = k.map(k.fit(lake, 0.12, 0.88, 0.2, 1.3, True), "night", red=lake, wide=True)
    t = {**k.pair(k.fit(lake, *NUM, 0.10), lake), **k.reveal(k.fit(lake, *REVEAL, 0.08), lake), "hook_photo": hook,
         "question": [("BIGGER THAN", "plain"), ("LAKE TAHOE, AND", "plain"), ("NOBODY PLANNED IT", "plain"), ("WHICH LAKE?", "box")],
         "clues": [(air, ["OVER 200 FEET", "BELOW THE SEA"]), (cut(crew, 0.47, shape=9 / 16), ["THE FIRST ATOMIC", "BOMB CREW", "PRACTICED HERE"]), (flats, ["MORE THAN TWICE", "AS SALTY AS", "THE OCEAN"])],
         "answer": "THE SALTON SEA", "reveal_labels": ("CALIFORNIA, USA", "CALIFORNIA, USA"), "outline_note": "MADE BY A FLOOD IN 1905",
         "number_hook": [("BIGGER THAN", "plain"), ("LAKE TAHOE", "box")], "number_text": "10,000",
         "number_caption": [("PEOPLE LIVE AROUND", "plain"), ("THE WHOLE LAKE", "box")], "number_bottom": "RED: THE SALTON SEA",
         **k.zoom(-115.7294, 33.3511, DOWN + [(0.13, "air", None), (0.035, "air", None)], "BOMBAY BEACH"),
         "zoom_words": [(2.4, [("A BLUE LAKE", "plain"), ("IN THE DESERT", "box")]), (2.6, [("SEPTEMBER 1976:", "plain"), ("A TOWN UNDER WATER", "box")])],
         "zoom_line_words": [("THEN THE LAKE", "plain"), ("WALKED AWAY", "box")], "zoom_last_words": [("ABOUT 230 PEOPLE LEFT", "box")], "zoom_card": "WHERE DID THE WATER GO?",
         "say": {"mystery": ["This lake is bigger than Lake Tahoe. And nobody planned it.", "Clue one: its water lies more than two hundred feet below the sea.",
                             "Clue two: the crew that dropped the first atomic bomb practiced over it.", "Clue three: it's more than twice as salty as the ocean.",
                             "Can you guess the lake?", "It's the Salton Sea, in California.", "Why does almost nobody live on its shore? The full story is on Ink and Orbit."],
                 "number": ["This lake is bigger than Lake Tahoe.", "Now watch its shore at night.", "Only about ten thousand people live around all of it.",
                            "Why so few? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like a blue lake in the desert.", "But in September 1976, a tropical storm put this whole town under water.",
                          "Then the lake walked away. About two hundred and thirty people are left.", "Where did the water go? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(lake, *SLIDE), red=lake, vivid=True), [("BIGGER THAN", "plain"), ("LAKE TAHOE", "box")], [("AND NOBODY PLANNED IT", "plain")]),
                    (canal, [("THE COLORADO RIVER", "box")], [("BROKE LOOSE IN 1905 AND", "plain"), ("FILLED AN EMPTY VALLEY", "box")]),
                    (crew, [("1944-1945", "box")], [("B-29 CREWS PRACTICED HERE", "plain"), ("FOR THE ATOMIC BOMB", "box")]),
                    (shore, [("ONE AUGUST", "box")], [("ABOUT 7.6 MILLION FISH", "plain"), ("DIED IN THIS LAKE", "box")]),
                    (fema, [("BOMBAY BEACH", "box")], [("FLOODED IN 1976, NOW", "plain"), ("FAR FROM THE WATER", "box")]),
                    (k.map(k.fit(lake, *SLIDE), "night", red=lake), [("ABOUT 10,000 PEOPLE", "box")], [("LIVE AROUND", "plain"), ("THE WHOLE LAKE", "box")]),
                    (flats, [("WHERE DID IT GO?", "box")], THE_END)],
         "story": {"open": ["BIGGER THAN", "LAKE TAHOE"], "legend": "RED = THE SALTON SEA", "number": "10,000", "caption": ["PEOPLE LIVE AROUND", "THE WHOLE LAKE"],
                   "cta": ["WHY SO FEW?", "WATCH THE FULL STORY"]}}
    return finish(slug, 9, "dd_VZPd2UvM", "2027-02-08", ["WHY ALMOST NOBODY LIVES", "AT THE SALTON SEA"], t, ("NOBODY PLANNED IT", ["A LAKE BIGGER", "THAN LAKE TAHOE"]),
                  [(canal, "HOW IT BEGAN", ["IN 1905 A RIVER BROKE", "OUT AND MADE THIS LAKE"]), (crew, "SECRET PRACTICE", ["FOR THE FIRST", "ATOMIC BOMB"]),
                   (night, "ABOUT 10,000 PEOPLE", ["LIVE AROUND", "THE WHOLE LAKE"]), (mud, "THE MUD MOVES", ["A MUD SPRING CREPT", "TOWARD A RAILROAD"]),
                   (flats, "SALTIER THAN THE SEA", ["MORE THAN TWICE AS", "SALTY AS THE OCEAN"])])


def eastern_montana(c: Path) -> dict:
    """factcheck.md rows 2, 56, 58, 67 (mystery), 56 (number), 43, 48 (zoom, St. Marie), 1, 7, 9, 33, 39, s1 (carousel)."""
    slug = "eastern-montana"
    k, pics = Kit(slug, c), free(slug)
    reg, mt, gar = ["region"], ["montana"], ["county_garfield"]
    hook = k.map(k.fit(reg, *HOOK), red=reg, vivid=True, tags=[(0.5, 0.163, "THIS PLACE", 64, "dark")])
    rex, cattle, shack = pics("Tyrannosaurus Rex Skull (cast)"), pics("Cattle.jpg"), cut(pics("Homesteader's Shack"), 0.30, inner=(0, 0.06, 1, 1), shape=9 / 16)
    train, town, bison = pics("Oriental Limited 1907"), pics("Thoeny, Montana July 1919"), pics("American Bison with Rainbow")
    slide = cut(pics("Aerial Fort Peck Dam after"), 0.5, 0.55, inner=(0.03, 0.04, 0.955, 0.955))
    marie = (-106.5432, 48.4040)
    night = k.map(k.fit(reg, 0.14, 0.86, 0.2, wide=True), "night", red=reg, wide=True)
    t = {**k.pair(k.fit(gar, *NUM, grow=1.15), gar), **k.reveal(k.fit(mt, *REVEAL, 0.05), reg, mt), "hook_photo": hook,
         "question": [("THE WASHINGTON POST", "plain"), ("FOUND THE MIDDLE", "plain"), ("OF NOWHERE HERE", "plain"), ("WHERE IS IT?", "box")],
         "clues": [(rex, ["THE BONES THAT", "GAVE T. REX ITS NAME", "CAME FROM HERE"]), (cattle, ["ONE COUNTY HERE:", "61 CATTLE FOR", "EVERY PERSON"]),
                   (shack, ["FEWER PEOPLE", "THAN IN 1920"])],
         "answer": "EASTERN MONTANA", "reveal_labels": ("MONTANA, USA", "MONTANA, USA"), "outline_note": "BIGGER THAN ENGLAND",
         "number_hook": [("ONE COUNTY:", "plain"), ("70,000 CATTLE", "box")], "number_text": "61",
         "number_caption": [("CATTLE FOR", "plain"), ("EVERY PERSON", "box")], "number_bottom": "RED: GARFIELD COUNTY, MONTANA", "number_card": "WHERE DID THE PEOPLE GO?",
         **k.zoom(*marie, DOWN + [(0.12, "air", None), (0.034, "air", None)], "ST. MARIE"),
         "zoom_words": [(2.4, [("FROM SPACE:", "plain"), ("EMPTY FIELDS", "box")]), (2.6, [("LOOK CLOSER:", "plain"), ("ROWS OF HOUSES", "box")])],
         "zoom_line_words": [("ONCE HOME TO", "plain"), ("7,000 PEOPLE", "box")], "zoom_last_words": [("2020: 489 PEOPLE", "box")], "zoom_card": "WHY DID THEY LEAVE?",
         "say": {"mystery": ["In 2018, the Washington Post went looking for the middle of nowhere. It found it here.",
                             "Clue one: the bones that gave T. rex its name were dug up here.", "Clue two: one county here has sixty-one cattle for every person.",
                             "Clue three: it has fewer people today than it had in 1920.", "Can you guess the place?", "It's eastern Montana.",
                             "Where did everyone go? The full story is on Ink and Orbit."],
                 "number": ["Garfield County, Montana, has about seventy thousand cattle.", "Now watch it at night.",
                            "That's sixty-one cattle for every person who lives here.", "Where did the people go? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like endless empty fields.", "But look closer. These are houses, row after row of them.",
                          "More than seven thousand people once lived out here. In 2020, this town had four hundred and eighty-nine.",
                          "Why did they leave? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(reg, *SLIDE), red=reg, vivid=True), [("THE MIDDLE", "plain"), ("OF NOWHERE", "box")], [("BIGGER THAN ENGLAND", "plain")]),
                    (shack, [("1909", "box")], [("320 ACRES OF FREE LAND", "plain"), ("FOR A HOMESTEADER", "box")]),
                    (train, [("82,000 CAME", "box")], [("WHOLE TRAINS FULL", "plain"), ("OF FAMILIES", "box")]),
                    (town, [("THEN THE RAIN STOPPED", "box")], [("ABOUT 70,000 WERE GONE", "plain"), ("BEFORE 1925", "box")]),
                    (slide, [("FORT PECK DAM, 1938", "box")], [("A HUGE PIECE OF IT", "plain"), ("SLID INTO THE LAKE", "box")]),
                    (k.map(k.fit(gar, *SLIDE, grow=1.1), "night", red=gar), [("GARFIELD COUNTY", "box")], [("61 CATTLE", "plain"), ("FOR EVERY PERSON", "box")]),
                    (bison, [("WHO COMES NEXT?", "box")], THE_END)],
         "story": {"open": ["ONE COUNTY:", "70,000 CATTLE"], "legend": "RED = GARFIELD COUNTY", "number": "61", "caption": ["CATTLE FOR", "EVERY PERSON"],
                   "cta": ["WHERE DID THEY GO?", "WATCH THE FULL STORY"]}}
    return finish(slug, 10, "mkJ3FwHjoCY", "2027-02-15", ["WHY ALMOST NOBODY LIVES", "IN EASTERN MONTANA"], t, ("MIDDLE OF NOWHERE", ["EASTERN MONTANA,", "BIGGER THAN ENGLAND"]),
                  [(rex, "DUG UP HERE IN 1902", ["THE BONES THAT GAVE", "T. REX ITS NAME"]), (train, "82,000 CAME", ["FOR FREE LAND. 70,000", "WERE GONE BEFORE 1925"]),
                   (night, "THE MIDDLE OF NOWHERE", ["THE WASHINGTON POST", "FOUND IT HERE IN 2018"]), (cattle, "61 TO 1", ["CATTLE AND PEOPLE", "IN GARFIELD COUNTY"]),
                   (k.base((-106.5455, 48.4040, 0.0145), "air", True), "MOST ARE EMPTY", ["ST. MARIE, MONTANA:", "489 PEOPLE IN 2020"])])


def san_luis_valley(c: Path) -> dict:
    """factcheck.md rows 1, 7, 10, 14, 37 (mystery), 50-51 (number), s2-s3 (zoom), 49, 85 (carousel). No seller's name beside the refund case."""
    slug = "san-luis-valley"
    k, pics = Kit(slug, c), free(slug)
    k.air = 0.7
    reg, co, cos = ["region"], ["colorado"], ["county_costilla"]
    hook = k.map(k.fit(reg, *HOOK), red=reg, vivid=True, tags=[(0.5, 0.163, "THIS PLACE", 64, "dark")])
    dunes, gators, snow = pics("Alpenglow on Dunes"), pics("Co mosca gator farm1"), pics("ISS-64")
    sale, cranes, cafe = pics("landsale72.jpg"), pics("SandHillCranes-6"), pics("What's left of the old Ute")
    street = (-105.5064, 37.2509)
    night = k.map(k.fit(cos, 0.14, 0.86, 0.2, wide=True), "night", red=cos, wide=True)
    t = {**k.pair(k.fit(cos, *NUM, grow=1.15), cos), **k.reveal(k.fit(co, *REVEAL, 0.05), reg, co), "hook_photo": hook,
         "question": [("MORE LAND THAN", "plain"), ("NEW JERSEY, BUT ONLY", "plain"), ("47,000 PEOPLE", "plain"), ("WHERE IS IT?", "box")],
         "clues": [(dunes, ["THE TALLEST", "SAND DUNES IN", "NORTH AMERICA"]), (gators, ["ALLIGATORS LIVE HERE,", "7,500 FEET UP"]),
                   (snow, ["ONE DAY IN 2013:", "THE COLDEST PLACE", "IN THE WHOLE USA"])],
         "answer": "SAN LUIS VALLEY", "reveal_labels": ("COLORADO, USA", "COLORADO, USA"), "outline_note": "MORE LAND THAN NEW JERSEY",
         "number_hook": [("ONE COUNTY, CUT INTO", "plain"), ("40,000 LOTS", "box")], "number_text": "2,400",
         "number_caption": [("HOMES IN 2020,", "plain"), ("1 IN 3 OF THEM EMPTY", "box")], "number_bottom": "RED: COSTILLA COUNTY, COLORADO", "number_card": "WHO BOUGHT IT ALL?",
         **k.zoom(*street, DOWN + [(0.12, "air", None), (0.026, "air", None)], "ELEVENTH STREET"),
         "zoom_words": [(2.4, [("FROM SPACE:", "plain"), ("A BIG, EMPTY VALLEY", "box")]), (2.6, [("LOOK CLOSER:", "plain"), ("THESE ARE STREETS", "box")])],
         "zoom_line_words": [("EVEN AN", "plain"), ("ELEVENTH STREET", "box")], "zoom_last_words": [("BUT NO HOUSES", "box")], "zoom_card": "WHO DREW THEM?",
         "say": {"mystery": ["This place has more land than New Jersey. Yet only about forty-seven thousand people live here.",
                             "Clue one: the tallest sand dunes in North America stand here.", "Clue two: alligators live here, at seven and a half thousand feet.",
                             "Clue three: one day in 2013, it was the coldest place in the whole United States.", "Can you guess the place?",
                             "It's the San Luis Valley, in Colorado.", "Why does almost nobody live there? The full story is on Ink and Orbit."],
                 "number": ["This one county in Colorado was cut into about forty thousand lots.", "Now watch it at night.",
                            "In 2020, the census counted about twenty-four hundred homes. In a third of them, nobody was living.",
                            "Who bought all that land? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like a big, empty valley.", "But look closer. Somebody drew streets here.",
                          "There are straight streets and neat loops, and even an Eleventh Street. But the houses are missing.",
                          "Who drew them? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(reg, *SLIDE), red=reg, vivid=True), [("MORE LAND THAN", "plain"), ("NEW JERSEY", "box")], [("ONLY 47,000 PEOPLE", "plain")]),
                    (dunes, [("750 FEET OF SAND", "box")], [("THE TALLEST DUNES", "plain"), ("IN NORTH AMERICA", "box")]),
                    (gators, [("A FISH FARM, 1987", "box")], [("100 YOUNG ALLIGATORS CAME", "plain"), ("TO EAT THE DEAD FISH", "box")]),
                    (cut(sale, 0.63, inner=(0.02, 0.03, 0.98, 0.97)), [("THE 1970s", "box")], [("LOTS WERE SOLD THROUGH", "plain"), ("MAGAZINE ADS", "box")]),
                    (k.map(k.fit(cos, *SLIDE, grow=1.1), "night", red=cos), [("40,000 LOTS", "box")], [("2020: ABOUT 2,400 HOMES", "plain"), ("IN THE WHOLE COUNTY", "box")]),
                    (cut(cranes, 0.48), [("EVERY MARCH", "box")], [("20,000 SANDHILL CRANES", "plain"), ("LAND IN THESE FIELDS", "box")]),
                    (cafe, [("WHO BOUGHT IT ALL?", "box")], THE_END)],
         "story": {"open": ["ONE COUNTY:", "40,000 LOTS"], "legend": "RED = COSTILLA COUNTY", "number": "2,400", "caption": ["HOMES IN 2020,", "1 IN 3 OF THEM EMPTY"],
                   "cta": ["WHO BOUGHT IT?", "WATCH THE FULL STORY"]}}
    return finish(slug, 11, "BrVYtTEzFZI", "2027-02-22", ["WHY ALMOST NOBODY LIVES", "IN THE SAN LUIS VALLEY"], t, ("STREETS, NO HOUSES", ["MORE LAND THAN", "NEW JERSEY"]),
                  [(dunes, "750 FEET OF SAND", ["THE TALLEST DUNES", "IN NORTH AMERICA"]), (gators, "NOT IN FLORIDA", ["ALLIGATORS IN COLORADO,", "7,500 FEET UP"]),
                   (night, "40,000 LOTS", ["2020: ABOUT 2,400 HOMES", "IN THE WHOLE COUNTY"]), (cranes, "EVERY MARCH", ["20,000 CRANES LAND", "IN THESE FIELDS"]),
                   (k.base((*street, 0.022), "air", True), "WHERE ARE THE HOUSES?", ["EVEN AN ELEVENTH", "STREET IS THERE"])])


def new_jersey(c: Path) -> dict:
    """factcheck.md rows 1 (number), 46, 49-50, 106 (mystery), 55-56 (zoom, the Bomarc site), 10, 101 (carousel), s91 (cranberries)."""
    slug = "new-jersey-pines"
    k, pics = Kit(slug, c), free(slug)
    k.air = 0.45
    ring, towns, nj = ["hole_ring"], ["towns3"], ["new_jersey"]
    hook = k.map(k.fit(ring, 0.225, 0.435), "night", red=ring, w=11, tags=[(0.5, 0.163, "THIS DARK HOLE", 64, "dark")])
    ship, fire, berries = pics("Hindenburg burning, 1937"), pics("Fire Maintains Pitch"), pics("Blueberries (52187526180)")
    missiles, flood = pics("CIM-10 Bomarc missile battery"), pics("Flooded forest in the Pine Barrens")
    plains, bogs = k.base((-74.430, 39.775, 0.024), "air"), k.base((-74.497, 39.7235, 0.034), "air", True)   # the empty West Plains; cranberry bogs south of Chatsworth
    site = (-74.4413, 40.0349)
    night = k.map(k.fit(ring, 0.16, 0.84, 0.2, wide=True), "night", red=ring, wide=True)
    t = {**k.pair(k.fit(towns, 0.48, 0.66), towns), "reveal_before": k.map(k.fit(nj, *REVEAL), "night", white=nj), "reveal_after": k.map(k.fit(nj, *REVEAL), "night", red=ring, white=nj, w=11),
         "hook_photo": hook,
         "question": [("A DARK HOLE", "plain"), ("IN THE MOST CROWDED", "plain"), ("STATE IN AMERICA", "plain"), ("WHAT IS IT?", "box")],
         "clues": [(ship, ["1937: THE HINDENBURG", "BURNED AT ITS EDGE"]), (fire, ["PINE CONES HERE", "WAIT FOR A FIRE", "TO OPEN"]),
                   (berries, ["THE FIRST FARMED", "BLUEBERRIES", "CAME FROM HERE"])],
         "answer": "THE PINE BARRENS", "reveal_labels": ("NEW JERSEY, USA", "NEW JERSEY, USA"), "outline_note": "THE DARK HOLE OF NEW JERSEY",
         "number_hook": [("NEW JERSEY: THE MOST", "plain"), ("CROWDED STATE", "box")], "number_text": "3,700",
         "number_caption": [("PEOPLE ON LAND ALMOST", "plain"), ("AS BIG AS NEW YORK CITY", "box")], "number_bottom": "RED: THREE TOWNSHIPS",
         **k.zoom(*site, DOWN + [(0.12, "air", None), (0.030, "air", None), (0.0105, "air", None)], ""),
         "zoom_words": [(2.4, [("FROM SPACE:", "plain"), ("ENDLESS FOREST", "box")]), (2.6, [("56 SHELTERS FOR", "plain"), ("56 NUCLEAR MISSILES", "box")])],
         "zoom_line_words": [("JUNE 7, 1960:", "plain"), ("ONE CAUGHT FIRE", "box")], "zoom_last_words": [("IN NEW JERSEY", "box")], "zoom_card": "WHAT HAPPENED HERE?",
         "say": {"mystery": ["This dark hole lies in the most crowded state in America.", "Clue one: the airship Hindenburg burned at its edge.",
                             "Clue two: many of the pine cones here wait for a fire to open.", "Clue three: the first farmed blueberries were sold from here.",
                             "Can you guess the place?", "It's the Pine Barrens of New Jersey.", "Why does almost nobody live there? The full story is on Ink and Orbit."],
                 "number": ["New Jersey is the most crowded state in America.", "Now watch it at night.",
                            "In the dark middle, three townships almost as big as New York City have about thirty-seven hundred people.",
                            "Why so few? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like endless forest.", "But look closer. These are fifty-six concrete shelters, each one built for a nuclear missile.",
                          "On June 7, 1960, one of the missiles caught fire.", "What happened out here? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(ring, 0.38, 0.62), "night", red=ring, w=11), [("A DARK HOLE", "box")], [("IN AMERICA'S MOST", "plain"), ("CROWDED STATE", "plain")]),
                    (berries, [("1916", "box")], [("THE FIRST FARMED BLUEBERRIES", "plain"), ("WERE SOLD FROM HERE", "box")]),
                    (ship, [("MAY 6, 1937", "box")], [("THE HINDENBURG BURNED", "plain"), ("AT THE FOREST'S EDGE", "box")]),
                    (missiles, [("JUNE 7, 1960", "box")], [("ONE OF 56 NUCLEAR MISSILES", "plain"), ("CAUGHT FIRE", "box")]),
                    (fire, [("PITCH PINES", "box")], [("MANY CONES STAY SHUT", "plain"), ("UNTIL A FIRE COMES", "box")]),
                    (flood, [("UNDER THE SAND", "box")], [("MORE THAN 17 TRILLION", "plain"), ("GALLONS OF WATER", "box")]),
                    (plains, [("WHY IS IT SO EMPTY?", "box")], THE_END)],
         "story": {"open": ["THE MOST CROWDED", "STATE IN AMERICA"], "legend": "RED = THREE TOWNSHIPS", "number": "3,700", "caption": ["PEOPLE ON LAND ALMOST", "AS BIG AS NEW YORK CITY"],
                   "cta": ["WHY SO FEW?", "WATCH THE FULL STORY"]}}
    return finish(slug, 12, "kdAh1bp8szA", "2027-03-01", ["WHY ALMOST NOBODY LIVES IN", "THE MIDDLE OF NEW JERSEY"], t, ("THE DARK HOLE", ["IN AMERICA'S MOST", "CROWDED STATE"]),
                  [(berries, "THE FIRST ONES", ["FARMED BLUEBERRIES", "STARTED HERE IN 1916"]), (ship, "MAY 6, 1937", ["THE HINDENBURG BURNED", "AT THE FOREST'S EDGE"]),
                   (night, "THE DARK HOLE", ["IN AMERICA'S MOST", "CROWDED STATE"]), (k.base((*site, 0.0088), "air", True), "56 MISSILE SHELTERS", ["HIDDEN IN THE WOODS", "OF NEW JERSEY"]),
                   (bogs, "CRANBERRY BOGS", ["FLOODED FOR THE HARVEST,", "DEEP IN THE PINES"])])


def ozarks(c: Path) -> dict:
    """The video of 28 December (it took Michigan's place on the 26th). Every number is in its narration: chapters 2 (core, Massachusetts, 1900), 3 (Irish
    Wilderness), 4 (Grandin), 5 (Leopold), 6 (forest), 7 (Linn Creek, candles), 9 (elk)."""
    slug = "ozarks"
    k = Kit(slug, c)
    core, region = ["ozark_core"], ["ozark_region"]
    pics = free(slug)
    pine, camp, elk, fish = pics("Timber Management- Types"), pics("Photograph of Current River Float"), pics("elk_winter.jpg"), pics("Harvesting Catfish")
    farmer, tower, candles, dragon = pics("Sam Nichols"), pics("193705XX-FS-Clark-WAW-362232"), pics("AT THE SECOND REUNION OF RESIDENT"), pics("Aerial of the Lake of the Ozarks")
    pine, candles = cut(pine, 0.500, 0.47, 1.0, (0.335, 0.095, 0.655, 0.93)), cut(candles, 0.5, 0.60, 1.0, (0.03, 0.03, 0.97, 0.97))
    grandin = k.map((-90.8232, 36.8292, 0.030), "air", tags=[(0.5, 0.36, "GRANDIN, MISSOURI", 64, "dark")])
    herd, page = pics("boxley_elk.jpg"), pics("book_page.jpg")
    hook = k.map(k.fit(core, *HOOK), red=core, vivid=True, tags=[(0.5, 0.163, "THESE HILLS", 64, "dark")])
    t = {**k.pair(k.fit(core, *NUM, grow=1.12), core), **k.reveal(k.fit(region, *REVEAL), core, region), "hook_photo": hook,
         "question": [("BIGGER THAN", "plain"), ("MASSACHUSETTS,", "plain"), ("ALMOST NOBODY IN IT", "plain"), ("WHERE IS THIS?", "box")],
         "clues": [(pine, ["1909: A COMPANY", "TOOK ITS TOWN", "ALONG"]), (camp, ["1926: TEN DAYS", "OF HUNTING, NOT", "ONE TURKEY"]),
                   (cut(elk, 0.215, 0.80, 2.2, shape=9 / 16), ["1981: CATFISH", "WERE TRADED", "FOR ELK"])],
         "answer": "THE OZARKS", "reveal_labels": ("LOOK CLOSER", "FEWER THAN IN 1900"), "outline_note": "ELEVEN COUNTIES IN THE MIDDLE",
         "number_hook": [("BIGGER THAN", "plain"), ("MASSACHUSETTS", "box")], "number_text": "96,000",
         "number_caption": [("PEOPLE LIVE", "plain"), ("IN THESE HILLS", "box")], "number_bottom": "RED: THE MIDDLE OF THE OZARKS", "number_card": "WHO EMPTIED IT?",
         **k.zoom(-90.8232, 36.8292, DOWN + [(0.030, "air", None)], "GRANDIN, MISSOURI"),
         "zoom_words": [(2.4, [("FROM SPACE IT IS", "plain"), ("JUST A POND", "box")]), (2.6, [("IN 1900, A GIANT", "plain"), ("SAWMILL STOOD HERE", "box")])],
         "zoom_line_words": [("THEN THE COMPANY", "plain"), ("PACKED UP THE TOWN", "box")], "zoom_last_words": [("AUTUMN 1909", "box")], "zoom_card": "WHERE DID IT GO?",
         "say": {"mystery": ["These hills are bigger than Massachusetts, and fewer than a hundred thousand people live in them.",
                             "Clue one: in 1909, a company here packed up its sawmill, and took many of the houses along.",
                             "Clue two: in 1926, a man hunted here for ten days, and never found a single turkey.",
                             "Clue three: elk live here again, because a state paid for them in catfish.", "Can you guess the place?", "It's the middle of the Ozarks.",
                             "So who emptied it? The full story is on Ink and Orbit."],
                 "number": ["These eleven counties in the Ozarks are bigger than Massachusetts.", "Now watch them at night.",
                            "Seven million people live in Massachusetts. In here, about ninety-six thousand.", "So who emptied the middle? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this is just a small town with a pond.", "But around 1900, the sawmill beside that pond was ranked as the largest in the world.",
                          "Then, in the autumn of 1909, the company packed it all up, and took many of the houses along.",
                          "Where did the town go? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(region, *SLIDE), red=core, fill=core, white=region, vivid=True), [("WHO EMPTIED", "plain"), ("THE OZARKS?", "box")], [("BIGGER THAN MASSACHUSETTS,", "plain"), ("ONLY 96,000 PEOPLE", "box")]),
                    (cut(page, 0.5, 0.52, 1.0), [("1. A WAR", "box")], [("ABOUT 40 IRISH FAMILIES", "plain"), ("GONE BY 1863", "box")]),
                    (grandin, [("2. A COMPANY", "box")], [("IN 1909 IT MOVED ON", "plain"), ("AND TOOK HOUSES ALONG", "box")]),
                    (farmer, [("3. THE FIRES", "box")], [("AND THE HERDS USED UP", "plain"), ("WHAT WAS LEFT", "box")]),
                    (tower, [("4. THE GOVERNMENT", "box")], [("IT BOUGHT THE FARMS", "plain"), ("FOR A NEW FOREST", "box")]),
                    (dragon, [("NOT THE LAKES", "box")], [("ONE COVERED A TOWN,", "plain"), ("THEN BROUGHT PEOPLE IN", "box")]),
                    (cut(elk, 0.215, 0.80, 2.5), [("WHO CAME BACK?", "box")], [("ARKANSAS TRADED CATFISH", "plain"), ("FOR 112 ELK", "box")]),
                    (candles, [("83 NAMES, 83 CANDLES", "box")], THE_END)],
         "story": {"open": ["BIGGER THAN", "MASSACHUSETTS"], "legend": "RED = THE MIDDLE OF THE OZARKS", "number": "96,000", "caption": ["PEOPLE LIVE", "IN THESE HILLS"],
                   "cta": ["WHO EMPTIED IT?", "WATCH THE FULL STORY"]}}
    return finish(slug, 3, OZARKS_VIDEO, "2026-12-28", ["THE OZARKS ARE HIDING", "A TOWN TAKEN AWAY"], t, ("WHO EMPTIED IT?", ["THE MIDDLE", "OF THE OZARKS"]),
                  [(candles, "83 NAMES, 83 CANDLES", ["THEIR TOWN WAS", "UNDER A LAKE"]), (camp, "TEN DAYS, NO TURKEY", ["1926: A HUNTER WROTE", "DOWN WHAT WAS LEFT"]),
                   (fish, "CATFISH FOR ELK", ["TWO STATES MADE", "A STRANGE DEAL"]), (dragon, "A TOWN IS DOWN HERE", ["OLD LINN CREEK LIES", "UNDER THIS LAKE"]),
                   (herd, "THEY CAME BACK", ["THE PEOPLE", "DID NOT"])])


SERIES = {"ozarks": ozarks, "west-virginia-coal": west_virginia, "northern-california": northern_california, "northern-pennsylvania": northern_pennsylvania,
          "far-west-texas": far_west_texas, "mojave-desert": mojave, "salton-sea": salton_sea,
          "eastern-montana": eastern_montana, "san-luis-valley": san_luis_valley, "new-jersey-pines": new_jersey}


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    slug, which = args[0], args[1:] or ["mystery", "number", "zoom", "carousel", "story", "daily"]
    out = VIDEOS / "instagram" / slug
    cache = out / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    t = SERIES[slug](cache)
    if "mystery" in which:
        print(f"mystery: {ig.make_mystery(t, out / 'reel_mystery.mp4'):.1f} s", flush=True)
    if "number" in which:
        print(f"number: {ig.make_number(t, out / 'reel_number.mp4'):.1f} s", flush=True)
    if "zoom" in which:
        print(f"zoom: {ig.make_zoom(t, out / 'reel_zoom.mp4'):.1f} s", flush=True)
    if "carousel" in which:
        print(f"carousel: {len(ig.make_carousel(t, out))} slides", flush=True)
    if "story" in which:
        print(f"story 1: {ig.make_story(t, out / 'story.mp4'):.1f} s; story 2: {ig.make_story_link(t, out / 'story_link.jpg', cache).name}", flush=True)
    if "daily" in which:
        ig.make_daily(t, out)
    (out / "credits.txt").write_text("\n".join(ig.CREDITS) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
