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
        return ig.vbox(v[0], v[1], v[2], 16 / 9 if wide else ig.W / ig.H)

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
            r = landsat.mosaic(b, px, out, when or "2023-05-01/2025-10-31") if layer == "landsat" else naip.mosaic(b, px, out, window=when)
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
            for lon, lat, text, size, style in tags:
                ig.tag(im, *ig.at(im, b, lon, lat), text, size, style)
        return im

    def pair(self, v, red, white=(), layer="day", when=None) -> dict:
        """The then-and-now pictures of the number reel and of the reveal: by day, by night, by night with the outline."""
        day, night = self.map(v, layer, white=white, when=when), self.map(v, "night", white=white)
        b = self.box(v)
        lined, day_red = night, day
        for n in red:
            lined, day_red = (ig.outline(x.copy(), b, self.shape(n), RED, 9, skip_inner=True) for x in (lined, day_red))
        return {"reveal_before": day, "reveal_after": day_red, "sat_before": day, "sat_after": night, "sat_after_lined": lined,
                "year_before": "BY DAY", "year_after": "BY NIGHT"}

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
    text = (ROOT / "episodes" / slug / "script.json").read_text(encoding="utf-8")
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
    state, mc = (-80.2, 38.9, 9.2), (-81.65, 37.38, 2.6)
    hook = k.map((-80.2, 38.9, 9.2), red=["us:West Virginia"], tags=[(-80.6, 41.35, "THIS PLACE", 64, "dark")])
    pics = free(slug)
    mine, logan, house = pics("A coal mine in the distressed"), pics("HOUSES PERCHED"), pics("Typical house. Kingston")
    street, homes, hatfield, matewan = pics("Saturday afternoon street"), pics("Row of homes along"), pics("Sid Hatfield"), pics("Matewan West Virginia aerial")
    slag, tipple = pics("SLAG HEAP ON BUFFALO"), pics("Old mining complex")
    wide_night = k.map((-81.65, 37.42, 1.25), "night", red=["county_mcdowell"], wide=True, tags=[(-81.05, 37.88, "McDOWELL COUNTY AT NIGHT", 66, "dark")])
    hobet = k.map((-81.97, 38.09, 0.20), "landsat", wide=True, when="2014-05-01/2016-10-31")
    t = {**k.pair(mc, ["county_mcdowell"]), "hook_photo": hook,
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
         "slides": [(hook, [("THE ONLY US STATE", "plain"), ("THAT GOT SMALLER", "box")], [("FEWER PEOPLE THAN IN 1950", "plain")]),
                    (logan, [("ONLY ONE FIFTH", "box")], [("OF THE STATE IS", "plain"), ("ANYWHERE NEAR FLAT", "box")]),
                    (house, [("1922", "box")], [("ALMOST 8 IN 10 MINERS", "plain"), ("LIVED IN COMPANY HOUSES", "box")]),
                    (hatfield, [("MATEWAN, MAY 1920", "box")], [("A MINUTE OR TWO OF SHOTS", "plain"), ("TEN PEOPLE DEAD", "box")]),
                    (street, [("1974", "box")], [("TWO DOZEN OUTSIDE FIRMS OWN", "plain"), ("1/3 OF THE PRIVATE LAND", "box")]),
                    (k.map(mc, "night", red=["county_mcdowell"]), [("McDOWELL COUNTY", "box")], [("1950: ALMOST 100,000", "plain"), ("TODAY: ABOUT 17,000", "box")]),
                    (tipple, [("WHY DID THEY LEAVE?", "box")], THE_END)],
         "story": {"open": ["1950: ALMOST", "100,000 PEOPLE"], "legend": "RED = McDOWELL COUNTY", "number": "17,000", "caption": ["PEOPLE ARE LEFT", "IN THIS COUNTY"],
                   "cta": ["WHAT HAPPENED?", "WATCH THE FULL STORY"]}}
    return finish(slug, 4, "iwClMflNnOw", "2027-01-04", ["WHY WEST VIRGINIA", "KEEPS LOSING PEOPLE"], t, ("WHY DID THEY LEAVE?", ["WEST VIRGINIA,", "THE STATE THAT SHRANK"]),
                  [(street, "A TOWN TOO TIGHT", ["IN 1941 IT STARTED", "TO STACK ITS CARS"]), (matewan, "MATEWAN, MAY 1920", ["TEN PEOPLE DIED", "IN A MINUTE OR TWO"]),
                   (wide_night, "WHERE DID THEY GO?", ["1950: ALMOST 100,000", "TODAY: ABOUT 17,000"]), (slag, "FEBRUARY 26, 1972", ["A COAL-WASTE DAM", "BROKE ABOVE A CREEK"]),
                   (hobet, "SEEN FROM SPACE", ["ONE COAL MINE:", "15 SQUARE MILES"])])


SERIES = {"west-virginia-coal": west_virginia}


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
