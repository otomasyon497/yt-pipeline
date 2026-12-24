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
CHANNEL = "https://www.youtube.com/@inkandorbitmaps"
TINTS = [((0, 70, 170), PURPLE), ((0, 110, 190), CYAN), (ORANGE, PINK), ((0, 90, 110), (0, 190, 160)), (PURPLE, PINK)]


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
            return ig.raster(layer, b, px, self.cache, when)
        sys.path.insert(0, str(ROOT / "pipeline"))
        import landsat
        import naip
        out = self.cache / f"{layer}_{'_'.join(f'{x:.6f}' for x in b)}_{(when or '').replace('/', '-')}.webp"
        if not out.exists():
            if layer == "landsat":  # one clear day has to cover the whole box: other years, then the coarser map of the zoom
                r = next((x for x in (landsat.mosaic(b, px, out, w) for w in ([when] if when else ["2023-05-01/2025-10-31", "2019-05-01/2022-10-31", "2014-05-01/2018-10-31"])) if x), None)
                if not r and not when and len(v) == 3 and v[2] >= 1:
                    return ig.raster("day", b, px, self.cache)
            else:
                r = naip.mosaic(b, px, out, window=when)
            if not r:
                raise RuntimeError(f"no {layer} picture for {v} {when or ''}")
        credit = "Landsat imagery: USGS / NASA" if layer == "landsat" else "Aerial photographs: USDA NAIP"
        if credit not in ig.CREDITS:
            ig.CREDITS.append(credit)
        return Image.open(out).convert("RGB")

    def map(self, v, layer="day", red=(), white=(), fill=(), yellow=(), tags=(), wide=False, when=None, vivid=False, w=9) -> Image.Image:
        b, im = self.box(v, wide), self.base(v, layer, wide, when)
        if vivid or wide:
            im = ig.vivid(im)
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
        """The number reel's pictures: by day with the outline, by night, by night with the outline. v = where the outline is NOT under the number
        (words: 0.33 to 0.62 of the height): fit(..., top=0.66, bottom=0.82) for a small shape, a shape wider than the number anywhere."""
        return {"sat_before": self.map(v, layer, red=red, white=white, when=when, vivid=True), "sat_after": self.map(v, "night", white=white),
                "sat_after_lined": self.map(v, "night", red=red, white=white), "year_before": "BY DAY", "year_after": "BY NIGHT"}

    def reveal(self, v, red, white=()) -> dict:
        """The answer of the mystery: the map without and with the red shape."""
        return {"reveal_before": self.map(v, white=white, vivid=True), "reveal_after": self.map(v, red=red, white=white, vivid=True, w=11)}

    def zoom(self, lon, lat, steps, name="", dot=None) -> dict:
        """From space down to one place: steps = [(degrees high, layer, when)], coarse first; the last one gets the name."""
        levels = [(self.base((lon, lat, s), layer, when=when), self.box((lon, lat, s))) for s, layer, when in steps]
        last, b = levels[-1]
        lined = last.copy()
        if dot:
            x, y, _ = ig.ring(lined, b, *dot[:2], dot[2], YELLOW, 7)
            ig.tag(lined, x, y + dot[3], name, 60)
        elif name:
            ig.tag(lined, lined.width * 0.5, lined.height * 0.36, name, 66)
        return {"center": (lon, lat), "zoom_levels": levels, "zoom_final_lined": lined}


def free(slug: str):
    """Finds one of the video's own Commons pictures by the first words of its name; only public domain and CC0 ones are given out."""
    import re
    ep = ROOT / "episodes" / slug
    text = "".join((ep / n).read_text(encoding="utf-8") for n in ("script.json", "cover_photo.json", "cover.json") if (ep / n).exists())
    keys = list(dict.fromkeys(json.loads('"' + x + '"') for x in re.findall(r'"((?:File:|repo:)(?:[^"\\\\]|\\\\.)+)"', text)))

    def pick(start: str) -> Image.Image:
        hit = [x for x in keys if x.split(":", 1)[1].startswith(start) or x.endswith("/" + start)]
        assert hit, f"{slug}: no picture {start!r}"
        path, credit = ig.commons.fetch(hit[0])
        meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        assert re.search(r"public domain|CC0|PDM|no restrictions", f"{meta.get('licence', '')} {credit}", re.I), f"{hit[0]}: {credit}"
        return ig.photo(hit[0])
    return pick


DOWN = [(66, "day", None), (20, "day", None), (6, "day", None), (1.5, "landsat", None), (0.42, "landsat", None)]
THE_END = [("THE FULL STORY:", "plain"), ("INK & ORBIT ON YOUTUBE", "box")]


def finish(slug: str, n: int, video: str, monday: str, title: list, t: dict, sunday: tuple, daily: list) -> dict:
    """Adds what is the same in every series: the name, the YouTube story, and the dates of the daily stories."""
    cover = Image.open(VIDEOS / slug / "cover.jpg").convert("RGB")
    link, first = f"https://youtu.be/{video}", date.fromisoformat(monday)
    t = {"series": f"MAP MYSTERY #{n}", "hook_y": 0.80, "number_card": "WHY SO FEW?", **t}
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
    wv, mc = ["us:West Virginia"], k.fit(["county_mcdowell"], 0.66, 0.80, grow=1.5)
    hook = k.map(k.fit(wv, 0.22, 0.58), red=wv, vivid=True, tags=[(0.5, 0.175, "THIS PLACE", 64, "dark")])
    pics = free(slug)
    mine, logan, house = pics("A coal mine in the distressed"), pics("HOUSES PERCHED"), pics("Typical house. Kingston")
    street, homes, matewan = pics("Saturday afternoon street"), pics("Row of homes along"), pics("Matewan West Virginia aerial")
    camp = pics("VIEW OF MINERS' HOMES")
    slag, tipple = pics("SLAG HEAP ON BUFFALO"), pics("Old mining complex")
    wide_night = k.map((-81.65, 37.42, 1.25), "night", red=["county_mcdowell"], wide=True, tags=[(-81.05, 37.88, "McDOWELL COUNTY AT NIGHT", 66, "dark")])
    hobet = k.map((-81.97, 38.09, 0.14), "landsat", wide=True, when="2014-05-01/2016-10-31")
    t = {**k.pair(mc, ["county_mcdowell"]), **k.reveal(k.fit(wv, 0.26, 0.70), wv), "hook_photo": hook,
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
         "slides": [(k.map(k.fit(wv, 0.30, 0.70), red=wv, vivid=True), [("THE ONLY US STATE", "plain"), ("THAT GOT SMALLER", "box")], [("FEWER PEOPLE THAN IN 1950", "plain")]),
                    (logan, [("ONLY ONE FIFTH", "box")], [("OF THE STATE IS", "plain"), ("ANYWHERE NEAR FLAT", "box")]),
                    (house, [("1922", "box")], [("ALMOST 8 IN 10 MINERS", "plain"), ("LIVED IN COMPANY HOUSES", "box")]),
                    (matewan, [("MATEWAN, MAY 1920", "box")], [("A MINUTE OR TWO OF SHOTS", "plain"), ("TEN PEOPLE DEAD", "box")]),
                    (camp, [("1974", "box")], [("TWO DOZEN OUTSIDE FIRMS OWN", "plain"), ("1/3 OF THE PRIVATE LAND", "box")]),
                    (k.map(k.fit(["county_mcdowell"], 0.32, 0.68, grow=1.3), "night", red=["county_mcdowell"]), [("McDOWELL COUNTY", "box")], [("1950: ALMOST 100,000", "plain"), ("TODAY: ABOUT 17,000", "box")]),
                    (tipple, [("WHY DID THEY LEAVE?", "box")], THE_END)],
         "story": {"open": ["1950: ALMOST", "100,000 PEOPLE"], "legend": "RED = McDOWELL COUNTY", "number": "17,000", "caption": ["PEOPLE ARE LEFT", "IN THIS COUNTY"],
                   "cta": ["WHAT HAPPENED?", "WATCH THE FULL STORY"]}}
    return finish(slug, 4, "iwClMflNnOw", "2027-01-04", ["WHY WEST VIRGINIA", "KEEPS LOSING PEOPLE"], t, ("WHY DID THEY LEAVE?", ["WEST VIRGINIA,", "THE STATE THAT SHRANK"]),
                  [(street, "A TOWN TOO TIGHT", ["IN 1941 IT STARTED", "TO STACK ITS CARS"]), (matewan, "MATEWAN, MAY 1920", ["TEN PEOPLE DIED", "IN A MINUTE OR TWO"]),
                   (wide_night, "WHERE DID THEY GO?", ["1950: ALMOST 100,000", "TODAY: ABOUT 17,000"]), (slag, "FEBRUARY 26, 1972", ["A COAL-WASTE DAM", "BROKE ABOVE A CREEK"]),
                   (hobet, "SEEN FROM SPACE", ["ONE COAL MINE:", "15 SQUARE MILES"])])


def northern_california(c: Path) -> dict:
    """The narration's facts (episodes/northern-california/script.json, sources in drafts/narration.md): bigger than West Virginia, 1 % of Californians;
    the tallest tree, 379 ft; autumn 1941 near Yreka; Crescent City 1964 (29 blocks, 172 businesses, 11 dead along the shore); fires; Tule Lake; Klamath."""
    slug = "northern-california"
    k, pics = Kit(slug, c), free(slug)
    reg, ca = ["region7"], ["us:California"]
    hook = k.map(k.fit(reg, 0.24, 0.56), red=reg, vivid=True, tags=[(0.5, 0.185, "THIS PLACE", 64, "dark")])
    grove, front, marina = pics("Lady Bird Johnson Grove"), pics("front_street.jpg"), pics("Boat marina in Crescent City")
    coast, bridge, fire = pics("Lost Coast Trail, The King Range National Conservation Area (50212489212)"), pics("REMAINS OF DOUGLAS MEMORIAL"), pics("180723-FS-Shasta-BK-004")
    klamath, salmon, home = pics("Klamath River (27693726054)"), pics("Chinook Salmon"), pics("home_half.jpg")
    shasta = pics("Houseboats on Shasta Lake")
    t = {**k.pair(k.fit(ca, 0.18, 0.80), reg, ca), **k.reveal(k.fit(ca, 0.24, 0.72), reg, ca), "hook_photo": hook,
         "question": [("BIGGER THAN", "plain"), ("WEST VIRGINIA", "plain"), ("ONLY 1% OF ITS STATE", "plain"), ("WHERE IS IT?", "box")],
         "clues": [(grove, ["THE TALLEST TREE", "ON EARTH", "GROWS HERE"]), (klamath, ["1941: MEN STOPPED CARS", "TO ANNOUNCE", "A NEW STATE"]),
                   (front, ["1964: THE OCEAN", "HIT 29 BLOCKS", "OF ONE TOWN"])],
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
         "slides": [(k.map(k.fit(reg, 0.32, 0.68), red=reg, vivid=True), [("BIGGER THAN", "plain"), ("WEST VIRGINIA", "box")], [("ONLY 1% OF CALIFORNIANS", "plain")]),
                    (coast, [("KING PEAK", "box")], [("4,000 FEET HIGH, ONLY", "plain"), ("3 MILES FROM THE SURF", "box")]),
                    (grove, [("379 FEET", "box")], [("THE TALLEST KNOWN TREE", "plain"), ("ON THE PLANET", "box")]),
                    (front, [("CRESCENT CITY, 1964", "box")], [("ONE NIGHT, 172 BUSINESSES", "plain"), ("DAMAGED OR DESTROYED", "box")]),
                    (fire, [("SINCE THE YEAR 2000", "box")], [("ALMOST 28% OF THE REGION", "plain"), ("HAS BURNED", "box")]),
                    (salmon, [("KLAMATH RIVER", "box")], [("FOUR DAMS TAKEN OUT", "plain"), ("20,000 SALMON CAME BACK", "box")]),
                    (bridge, [("WHY IS IT SO EMPTY?", "box")], THE_END)],
         "story": {"open": ["BIGGER THAN", "WEST VIRGINIA"], "legend": "RED = THE FAR NORTH", "number": "1%", "caption": ["OF CALIFORNIANS", "LIVE HERE"],
                   "cta": ["WHY SO FEW?", "WATCH THE FULL STORY"]}}
    night = k.map(k.fit(reg, 0.2, 0.8, 0.2, wide=True), "night", red=reg, wide=True)
    return finish(slug, 5, "MJtPXWn3bDU", "2027-01-11", ["WHY ONLY 1% OF CALIFORNIANS", "LIVE IN THE FAR NORTH"], t, ("CALIFORNIA'S EMPTY END", ["ONLY 1% OF", "CALIFORNIANS LIVE HERE"]),
                  [(grove, "379 FEET TALL", ["THE TALLEST KNOWN TREE", "GROWS UP HERE"]), (front, "ONE NIGHT IN 1964", ["THE OCEAN HIT", "29 CITY BLOCKS"]),
                   (night, "1% OF CALIFORNIANS", ["THE FAR NORTH", "AT NIGHT"]), (salmon, "FOUR DAMS CAME OUT", ["20,000 SALMON", "CAME BACK"]),
                   (shasta, "A TOWN UNDER A LAKE", ["KENNETT LIES UNDER", "400 FEET OF WATER"])])


def northern_pennsylvania(c: Path) -> dict:
    """factcheck.md rows 1, 9 (size, people), 12-20 (Titusville, Pithole), 28-30 (Williamsport), 36-40 (Austin), 53, 55-56 (forest, elk), 59-60 (Kinzua Viaduct),
    72 (Forest County), 88 (dark sky)."""
    slug = "northern-pennsylvania"
    k, pics = Kit(slug, c), free(slug)
    reg, pa = ["region12"], ["us:Pennsylvania"]
    dam, kinzua = pics("Austin Dam Disaster"), pics("kinzua_1949.jpg")
    hook = k.map(k.fit(reg, 0.24, 0.56), red=reg, vivid=True, tags=[(0.5, 0.185, "THIS PLACE", 64, "dark")])
    pithole, gorge = (-79.5797, 41.5228), (-77.4450, 41.7000)
    woods, canyon = k.base((*pithole, 0.03), "air"), k.base((*gorge, 0.05), "air")
    forest = k.base((-77.95, 41.45, 0.7), "landsat")
    viaduct = k.base((-78.5880, 41.7610, 0.012), "air")
    t = {**k.pair(k.fit(pa, 0.24, 0.80, 0.05), reg, pa), **k.reveal(k.fit(pa, 0.26, 0.72, 0.05), reg, pa), "hook_photo": hook,
         "question": [("ITS STATE DOUBLED", "plain"), ("THIS CORNER HAS FEWER", "plain"), ("PEOPLE THAN IN 1900", "plain"), ("WHERE IS IT?", "box")],
         "clues": [(kinzua, ["THE OIL AGE", "BEGAN HERE"]), (woods, ["A BOOM TOWN HERE", "WAS SOLD", "FOR $4.37"]), (forest, ["ITS WILD ELK", "CAME BY TRAIN", "FROM YELLOWSTONE"])],
         "answer": "NORTHERN PENNSYLVANIA", "reveal_labels": ("PENNSYLVANIA, USA", "PENNSYLVANIA, USA"), "outline_note": "FEWER PEOPLE THAN IN 1900",
         "number_hook": [("ALMOST 1/4 OF", "plain"), ("PENNSYLVANIA", "box")], "number_text": "<4%",
         "number_caption": [("OF PENNSYLVANIANS", "plain"), ("LIVE HERE", "box")], "number_bottom": "RED: THE NORTHERN TWELVE COUNTIES",
         **k.zoom(-78.0905, 41.6440, DOWN + [(0.13, "air", None), (0.045, "air", None)], "AUSTIN", (-78.0894, 41.6328, 0.35, 90)),
         "zoom_words": [(2.4, [("FROM SPACE:", "plain"), ("ENDLESS FOREST", "box")]), (2.6, [("1911: A MILL TOWN", "plain"), ("BELOW A CONCRETE DAM", "box")])],
         "zoom_line_words": [("HALF AN INCH", "plain"), ("FROM THE TOP", "box")], "zoom_last_words": [("SEPTEMBER 30, 1911", "box")], "zoom_card": "WHAT HAPPENED THAT DAY?",
         "say": {"mystery": ["Pennsylvania has doubled since 1900. But this corner of it has fewer people than back then.".replace("Pennsylvania has", "This state has"),
                             "Clue one: the oil age began here.", "Clue two: one of its boom towns was sold for four dollars and thirty-seven cents.",
                             "Clue three: its wild elk came back by train, from Yellowstone.", "Can you guess the place?", "It's northern Pennsylvania.",
                             "Where did everyone go? The full story is on Ink and Orbit."],
                 "number": ["These twelve counties cover almost a quarter of Pennsylvania.", "Now watch them at night.",
                            "Fewer than four in every hundred Pennsylvanians live here.", "Why so few? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like endless forest.", "But in 1911, a few thousand people lived in this narrow valley, below a concrete dam.",
                          "On September 30, a sunny Saturday, the water stood within half an inch of the top.",
                          "What happened that afternoon? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(reg, 0.32, 0.68), red=reg, vivid=True), [("FEWER PEOPLE", "plain"), ("THAN IN 1900", "box")], [("ALMOST 1/4 OF PENNSYLVANIA", "plain")]),
                    (kinzua, [("1859", "box")], [("AN OIL WELL AT TITUSVILLE", "plain"), ("STARTED IT ALL", "box")]),
                    (woods, [("PITHOLE, 1865", "box")], [("ABOUT 15,000 PEOPLE CAME", "plain"), ("1870: 280 WERE LEFT", "box")]),
                    (dam, [("AUSTIN, 1911", "box")], [("THE DAM ABOVE THE TOWN", "plain"), ("BROKE ON A SATURDAY", "box")]),
                    (canyon, [("PINE CREEK GORGE", "box")], [("47 MILES LONG", "plain"), ("OVER 800 FEET DEEP", "box")]),
                    (k.map(k.fit(["county_forest"], 0.32, 0.68, grow=1.3), "night", red=["county_forest"]), [("FOREST COUNTY, 2020", "box")],
                     [("MORE THAN 1/3 OF THE PEOPLE", "plain"), ("WERE PRISON INMATES", "box")]),
                    (forest, [("WHERE DID EVERYONE GO?", "box")], THE_END)],
         "story": {"open": ["ALMOST 1/4 OF", "PENNSYLVANIA"], "legend": "RED = TWELVE COUNTIES", "number": "<4%", "caption": ["OF ITS PEOPLE", "LIVE HERE"],
                   "cta": ["WHY SO FEW?", "WATCH THE FULL STORY"]}}
    wide = lambda name, layer, grow=1.0: k.map(k.fit([name], 0.18, 0.82, 0.2, grow, True), layer, red=[name], wide=True)
    return finish(slug, 6, "MIuwAvRDUgc", "2027-01-18", ["WHY NORTHERN PENNSYLVANIA HAS", "FEWER PEOPLE THAN IN 1900"], t, ("WHERE DID THEY GO?", ["NORTHERN", "PENNSYLVANIA"]),
                  [(k.base((*pithole, 0.012), "air", True), "SOLD FOR $4.37", ["PITHOLE, ONCE HOME", "TO ABOUT 15,000"]), (dam, "AUSTIN, 1911", ["A DAM BROKE", "ABOVE THE TOWN"]),
                   (wide("region12", "night"), "ALMOST 1/4 OF THE STATE", ["FEWER THAN 4 IN 100", "OF ITS PEOPLE"]),
                   (k.base((-78.5880, 41.7610, 0.007), "air", True), "KINZUA VIADUCT", ["A TORNADO TORE DOWN", "ELEVEN TOWERS IN 2003"]),
                   (wide("county_forest", "night", 1.3), "1 IN 3 WAS AN INMATE", ["FOREST COUNTY", "2020 CENSUS"])])


def far_west_texas(c: Path) -> dict:
    """factcheck.md rows 1-2, 8-10, 33, 36-38, 43-45, 79, 102, 106, 114, 118."""
    slug = "far-west-texas"
    k, pics = Kit(slug, c), free(slug)
    reg, tx = ["region8"], ["us:Texas"]
    hook = k.map(k.fit(reg, 0.24, 0.56), red=reg, vivid=True, tags=[(0.5, 0.185, "THIS PLACE", 64, "dark")])
    bend, art, sky = pics("Big Bend National Park, United States"), pics("An art installation in Marfa"), pics("Distant view of two facilities")
    church, court, refugees = pics("The community church in tiny Shafter"), pics("Mentone Courthouse"), pics("Mexican crossing to U.S.")
    theater, boq = pics("An abandoned movie theater"), pics("Gfp-mexico-boquillas-del-carmen-crossing")
    night = k.map(k.fit(reg, 0.18, 0.82, 0.2, wide=True), "night", red=reg, wide=True)
    t = {**k.pair(k.fit(tx, 0.20, 0.80, 0.05), reg, tx), **k.reveal(k.fit(tx, 0.26, 0.72, 0.05), reg, tx), "hook_photo": hook,
         "question": [("BIGGER THAN", "plain"), ("SOUTH CAROLINA", "plain"), ("ABOUT 50,000 PEOPLE", "plain"), ("WHERE IS IT?", "box")],
         "clues": [(bend, ["ONE COUNTY HERE:", "3.5 TIMES AS BIG", "AS HOUSTON'S"]), (art, ["A FAKE PRADA SHOP", "STANDS BESIDE", "ITS HIGHWAY"]),
                   (sky, ["THE LARGEST", "DARK SKY RESERVE", "IN THE WORLD"])],
         "answer": "FAR WEST TEXAS", "reveal_labels": ("TEXAS, USA", "TEXAS, USA"), "outline_note": "ABOUT 50,000 OF 32 MILLION TEXANS",
         "number_hook": [("TEXAS: ALMOST", "plain"), ("32 MILLION PEOPLE", "box")], "number_text": "50,000",
         "number_caption": [("OF THEM", "plain"), ("LIVE OUT HERE", "box")], "number_bottom": "RED: FAR WEST TEXAS",
         **k.zoom(-104.3047, 29.8213, DOWN + [(0.12, "air", None), (0.03, "air", None)], "SHAFTER"),
         "zoom_words": [(2.4, [("FROM SPACE:", "plain"), ("EMPTY DESERT", "box")]), (2.6, [("31 MILLION OUNCES", "plain"), ("OF SILVER CAME OUT", "box")])],
         "zoom_line_words": [("1942:", "plain"), ("THE MINE CLOSED", "box")], "zoom_last_words": [("2000: ELEVEN PEOPLE", "box")], "zoom_card": "WHAT HAPPENED HERE?",
         "say": {"mystery": ["This place is bigger than South Carolina. Yet only about fifty thousand people live in all of it.",
                             "Clue one: a single county here is three and a half times as big as Houston's.", "Clue two: a fake Prada shop stands beside its empty highway.",
                             "Clue three: it has the largest dark sky reserve in the world.", "Can you guess the place?", "It's Far West Texas.",
                             "Why does almost nobody live there? The full story is on Ink and Orbit."],
                 "number": ["Texas has almost thirty-two million people.", "Now watch its far west at night.", "Only about fifty thousand of them live out here.",
                            "Why so few? The full story is on Ink and Orbit."],
                 "zoom": ["From space, this looks like empty desert.", "But from 1883 to 1940, this one spot gave up about thirty-one million ounces of silver.",
                          "Then the mine closed. In the year 2000, the whole town had eleven people.", "What happened out here? The full story is on Ink and Orbit."]},
         "slides": [(k.map(k.fit(reg, 0.32, 0.68), red=reg, vivid=True), [("BIGGER THAN", "plain"), ("SOUTH CAROLINA", "box")], [("ABOUT 50,000 PEOPLE", "plain")]),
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
    reg = ["mojave"]
    hook = k.map(k.fit(reg, 0.23, 0.57), red=reg, vivid=True, tags=[(0.5, 0.18, "THIS PLACE", 64, "dark")])
    bridge, shuttle, mules = pics("London Bridge, Lake Havasu City"), pics("The Space Shuttle Columbia"), pics('"Twenty mule team"')
    roys, badwater, road = pics("Roy's Motel & Cafe at dusk"), pics("Bad Water and Telescope Peak"), pics("A very long and very brown road")
    city = (-117.8950, 35.1650)
    night = k.map(k.fit(reg, 0.10, 0.90, 0.2, wide=True), "night", red=reg, wide=True)
    t = {**k.pair(k.fit(reg, 0.22, 0.80, 0.06), reg), **k.reveal(k.fit(reg, 0.28, 0.70, 0.08), reg), "hook_photo": hook,
         "question": [("THE HOTTEST AIR", "plain"), ("ON EARTH WAS", "plain"), ("MEASURED HERE", "plain"), ("WHERE IS IT?", "box")],
         "clues": [(bridge, ["LONDON BRIDGE", "WAS REBUILT HERE"]), (shuttle, ["THE FIRST", "SPACE SHUTTLE", "LANDED HERE"]),
                   (k.base((*city, 0.05), "air"), ["A CITY FOR 400,000", "WAS PLANNED HERE", "15,000 CAME"])],
         "answer": "THE MOJAVE DESERT", "reveal_labels": ("SOUTHWESTERN USA", "SOUTHWESTERN USA"), "outline_note": "134 DEGREES IN JULY 1913",
         "number_hook": [("3.7 MILLION PEOPLE", "plain"), ("LIVE IN THIS DESERT", "box")], "number_text": "90%",
         "number_caption": [("LIVE ON A TINY", "plain"), ("SHARE OF THE LAND", "box")], "number_bottom": "RED: THE MOJAVE DESERT", "number_card": "WHY IS THE REST EMPTY?",
         **k.zoom(*city, DOWN + [(0.13, "air", None), (0.05, "air", None)], "CALIFORNIA CITY"),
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
         "slides": [(k.map(k.fit(reg, 0.32, 0.68), red=reg, vivid=True), [("THE HOTTEST AIR", "plain"), ("EVER MEASURED", "box")], [("134 DEGREES, JULY 1913", "plain")]),
                    (badwater, [("DEATH VALLEY, 2024", "box")], [("A LAKE CAME BACK, AND", "plain"), ("PEOPLE PADDLED KAYAKS", "box")]),
                    (mules, [("THE 1880s", "box")], [("165 MILES TO THE RAILROAD", "plain"), ("TEN DAYS EACH WAY", "box")]),
                    (bridge, [("LONDON BRIDGE", "box")], [("BOUGHT IN 1968, REBUILT", "plain"), ("IN THE DESERT IN 1971", "box")]),
                    (shuttle, [("APRIL 14, 1981", "box")], [("THE FIRST SPACE SHUTTLE", "plain"), ("LANDED HERE", "box")]),
                    (k.map(k.fit(reg, 0.32, 0.68), "night", red=reg), [("3.7 MILLION PEOPLE", "box")], [("90% LIVE ON A TINY", "plain"), ("SHARE OF THE LAND", "box")]),
                    (road, [("WHY IS THE REST EMPTY?", "box")], THE_END)],
         "story": {"open": ["3.7 MILLION PEOPLE", "LIVE IN THIS DESERT"], "legend": "RED = THE MOJAVE DESERT", "number": "90%", "caption": ["LIVE ON A TINY", "SHARE OF THE LAND"],
                   "cta": ["AND THE REST?", "WATCH THE FULL STORY"]}}
    return finish(slug, 8, "0hw0LnFYlWY", "2027-02-01", ["WHY ALMOST NOBODY LIVES", "IN THE MOJAVE DESERT"], t, ("134 DEGREES", ["THE HOTTEST AIR", "EVER MEASURED"]),
                  [(bridge, "LONDON BRIDGE", ["SOLD FOR $2,460,000,", "REBUILT IN THE DESERT"]), (roys, "A TOWN FOR SALE", ["AMBOY: $425,000", "IN CASH, IN 2005"]),
                   (night, "SMALL PATCHES OF LIGHT", ["THE MOJAVE DESERT", "AT NIGHT"]), (shuttle, "APRIL 14, 1981", ["THE FIRST SPACE", "SHUTTLE LANDED HERE"]),
                   (k.base((*city, 0.025), "air", True), "STREETS, NO HOUSES", ["PLANNED FOR 400,000,", "HOME TO 15,000"])])


def salton_sea(c: Path) -> dict:
    """factcheck.md rows 1, 3, 6, 10, 19-23, 37, 44, 53-54, 84, 101, 107."""
    slug = "salton-sea"
    k, pics = Kit(slug, c), free(slug)
    lake = ["region"]  # the lake itself (Natural Earth)
    hook = k.map(k.fit(lake, 0.25, 0.55), red=lake, vivid=True, tags=[(0.5, 0.19, "THIS LAKE", 64, "dark")])
    air, sound, flats = pics("Salton Sea from Air in 2016 02"), pics("Sounding in Salton Sea"), pics("Salton Sea Alkali Flats")
    canal, pelicans, fema, mud = pics("Canal congested"), pics("Brown Pelicans at Salton Sea"), pics("FEMA - 43179"), pics("Salton Sea mud volcano")
    night = k.map(k.fit(lake, 0.12, 0.88, 0.2, 1.3, True), "night", red=lake, wide=True)
    t = {**k.pair(k.fit(lake, 0.22, 0.80, 0.10, 1.25), lake), **k.reveal(k.fit(lake, 0.28, 0.70, 0.08), lake), "hook_photo": hook,
         "question": [("BIGGER THAN", "plain"), ("LAKE TAHOE, AND", "plain"), ("NOBODY PLANNED IT", "plain"), ("WHICH LAKE?", "box")],
         "clues": [(air, ["OVER 200 FEET", "BELOW THE SEA"]), (sound, ["THE FIRST ATOMIC", "BOMB CREW", "PRACTICED HERE"]), (flats, ["MORE THAN TWICE", "AS SALTY AS", "THE OCEAN"])],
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
         "slides": [(k.map(k.fit(lake, 0.32, 0.68), red=lake, vivid=True), [("BIGGER THAN", "plain"), ("LAKE TAHOE", "box")], [("AND NOBODY PLANNED IT", "plain")]),
                    (canal, [("1905", "box")], [("THE COLORADO RIVER BROKE", "plain"), ("INTO AN EMPTY VALLEY", "box")]),
                    (sound, [("1944-1945", "box")], [("B-29 CREWS PRACTICED HERE", "plain"), ("FOR THE ATOMIC BOMB", "box")]),
                    (pelicans, [("ONE AUGUST", "box")], [("ABOUT 7.6 MILLION FISH", "plain"), ("DIED IN THIS LAKE", "box")]),
                    (fema, [("BOMBAY BEACH", "box")], [("FLOODED IN 1976, NOW", "plain"), ("FAR FROM THE WATER", "box")]),
                    (k.map(k.fit(lake, 0.32, 0.68, grow=1.2), "night", red=lake), [("ABOUT 10,000 PEOPLE", "box")], [("LIVE AROUND", "plain"), ("THE WHOLE LAKE", "box")]),
                    (flats, [("WHERE DID IT GO?", "box")], THE_END)],
         "story": {"open": ["BIGGER THAN", "LAKE TAHOE"], "legend": "RED = THE SALTON SEA", "number": "10,000", "caption": ["PEOPLE LIVE AROUND", "THE WHOLE LAKE"],
                   "cta": ["WHY SO FEW?", "WATCH THE FULL STORY"]}}
    return finish(slug, 9, "dd_VZPd2UvM", "2027-02-08", ["WHY ALMOST NOBODY LIVES", "AT THE SALTON SEA"], t, ("NOBODY PLANNED IT", ["A LAKE BIGGER", "THAN LAKE TAHOE"]),
                  [(canal, "1905", ["A RIVER BROKE OUT", "AND MADE THIS LAKE"]), (sound, "SECRET PRACTICE", ["FOR THE FIRST", "ATOMIC BOMB"]),
                   (night, "ABOUT 10,000 PEOPLE", ["LIVE AROUND", "THE WHOLE LAKE"]), (mud, "THE MUD MOVES", ["A MUD SPRING CREPT", "TOWARD A RAILROAD"]),
                   (flats, "SALTIER THAN THE SEA", ["MORE THAN TWICE AS", "SALTY AS THE OCEAN"])])


SERIES = {"west-virginia-coal": west_virginia, "northern-california": northern_california, "northern-pennsylvania": northern_pennsylvania,
          "far-west-texas": far_west_texas, "mojave-desert": mojave, "salton-sea": salton_sea}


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
