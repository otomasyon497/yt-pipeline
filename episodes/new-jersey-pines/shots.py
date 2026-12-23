"""STAGE 2 of new-jersey-pines: every picture placed by hand on the narrator's words (plan: drafts/shot-plan.md, pictures: drafts/pictures.md).

Order the user asked for: text (locked) -> voice (recorded) -> pictures on their words -> one render. Every shot shows what is being said at
that moment; a caption says the true place and year of a picture. Views stay under 25 degrees; lines start and end inside the frame; a night map
is followed by a picture that is not a map. Shapes: geo/make_*.py; numbers: research.md, factcheck.md. Pictures: media/picks.json.
"""
import json
from pathlib import Path

from helpers import P, chart, m, near, photo, place, stat, step, v

HERE = Path(__file__).parent
STAGE = 2
PICKS = json.loads((HERE / "media" / "picks.json").read_text(encoding="utf-8"))
LIV = json.loads((HERE / "geo" / "living.json").read_text(encoding="utf-8"))
MISSING = []


# ------------------------------------------------------------------ helpers (as san-luis-valley)
def ph(at, key, text=None, **kw):
    q = PICKS.get(key)
    if not q:
        MISSING.append(key)
        return photo(at, "File:MISSING " + key, text, **kw)
    return photo(at, q["file"], text, crop=q.get("crop"), **({"photo_restore": True} if q.get("restore") else {}),
                 **({"photo_unfade": True} if q.get("unfade") else {}), **({"photo_wide": q["wide"]} if "wide" in q else {}), **({"photo_framed": True} if q.get("framed") else {}),
                 **({"photo_drawing": True} if q.get("drawing") else {}), **kw)


def board(at, *panels, leave=None):
    """panels: (key, label) or (key, label, word it appears on)."""
    out = []
    for key, label, *word in panels:
        q = PICKS.get(key) or MISSING.append(key) or {"file": "File:MISSING " + key}
        crop = q.get("panel") or q.get("crop")
        out.append({"photo": q["file"], "label": label, **({"photo_crop": crop} if crop else {}), **({"at": word[0]} if word else {}),
                    **{f"photo_{k}": True for k in ("restore", "unfade") if q.get(k)}})
    return {"type": "board", "at": at, "board": {"panels": out, **({"leave": leave} if leave else {})}}


def quote(at, text, author):
    return {"type": "quote", "at": at, "quote": text, "author": author}


def clip(at, text, highlight, source, title=None):
    return {"type": "document", "at": at, "document": {"text": text, "highlight": highlight, "source": source, **({"title": title} if title else {})}}


def film(at, name, start, year=None, **kw):
    return {"type": "film", "at": at, "film": name, "film_start": start, **({"film_year": year} if year else {}), **kw}


def over(card, key, crop=None):
    """The card on top of a photograph (pipeline/backdrop.py): a portrait stands at the right, any other picture fills the screen, dark and soft."""
    q = PICKS.get(key) or MISSING.append(key) or {"file": "File:MISSING " + key}
    crop = crop or q.get("crop")
    return {**card, "backdrop": q["file"], **({"backdrop_crop": crop} if crop else {})}


def sg(icon, label, **kw):
    return {"icon": icon, "label": label, **kw}


def signs(at, row, title=None, open=0):
    return {"type": "signs", "at": at, "signs": {"signs": row, "open": open, **({"title": title} if title else {})}}


def call(lon, lat, value, label=None, color="white", **kw):
    return {"where": [lon, lat], "value": value, "color": color, **({"label": label} if label else {}), **kw}


def arrow(a, b, color="blue", label=None, bend=0.2):
    return {"from": list(a), "to": list(b), "color": color, "bend": bend, **({"label": label} if label else {})}


def satm(at, *steps, names=False, **kw):
    """Satellite map; names=False: without the quiet names of states and towns in the background."""
    s = m(at, *steps, **kw)
    s["map"]["satellite"] = True
    if not names:
        s["map"]["names"] = False
    return s


def way(points, label="", color="accent", seconds=3.0):
    q = [[round(x, 4), round(y, 4)] for x, y in points]
    return {"from": q[0], "via": q[1:-1], "to": q[-1], "mode": "line", "label": label, "color": color, "seconds": seconds}


def pin(name, lon, lat, label=None):
    return place(name, lon, lat, label, "pin")


def word(name, lon, lat, label=None):
    return place(name, lon, lat, label or name.upper(), "label")


def f(name, tint="red", quiet=True):
    return f"file:{name}.geojson@{tint}" + (":quiet" if quiet else "")


def living(y0, y1):
    i, j = LIV["years"].index(y0), LIV["years"].index(y1) + 1
    return {"file": "file:towns_nj.geojson", "key": "area", "look": "lights", "title": "People in New Jersey", "years": LIV["years"][i:j],
            "values": {k: q[i:j] for k, q in LIV["values"].items()}, "total": LIV["total"][i:j]}


A23 = "2023-01-01/2023-12-31"  # the NAIP flight of 20 August 2023 over the pines: 30 cm, clear
ASK = {k: t for k, t in __import__("re").findall(r"^(P\d+):.*\n+\[ASK card: \"(.+?)\"\]", (HERE / "drafts" / "narration.md").read_text(encoding="utf-8"), 8)}

# ------------------------------------------------------------------ places
NY_N, PH_N = word("New York", -73.38, 40.47), word("Philadelphia", -75.62, 40.22)  # beside the lights, not on them
PHILA = pin("Philadelphia", -75.1635, 39.9526)
BATSTO, ATSION = pin("Batsto", -74.6478, 39.6433), pin("Atsion", -74.726, 39.7426)
REG, WH = f("region"), f("wharton", "accent")
OUT, INN = f("pines_outer", "accent"), f("pines_inner")
VR = near(-74.25, 39.655, 2.72)  # the whole Pinelands left of the middle, room for a number over the sea
VL = near(-74.95, 39.655, 2.72)  # the same to the right, room over Pennsylvania and Delaware
HOUSE = (-74.5295, 39.8221)  # house lots cut into the forest north of Chatsworth

# ------------------------------------------------------------------ the suspects (a row that fills up through the film)
T = "Who left the lights off?"
SAND = dict(icon="sand", label="The sand")
RICH = dict(icon="hat", label="The rich man")
FOLK = dict(icon="people", label="The people", tint="teal")
ARMY = dict(icon="military", label="The military")
GOV = dict(icon="government", label="Governor and lawmakers")
FIRE = dict(icon="fire", label="The fire")

# ================================================================== The Dark Hole
P("P0",
  satm(0, {"view": near(-74.2, 40.13, 3.7), "layer": "night"},
       step("New York to Philadelphia", places=[NY_N]),
       step("Philadelphia almost without a", places=[NY_N, PH_N]),
       step("but right beside them", view=near(-74.35, 39.86, 2.4)),
       step("there is a dark", highlight=[f("hole_ring", "neutral")]),
       step("This is the most", highlight=[f("hole_ring", "neutral")], callouts=[call(-73.62, 40.0, "NO. 1", "MOST CROWDED STATE")]),
       step("three townships in that", clear=True, view=near(-74.35, 39.78, 1.7), highlight=[REG]),
       step("thirty-seven hundred people", highlight=[REG], callouts=[call(-73.95, 39.86, "3,700", "PEOPLE", "red")])),
  ph("So who left the", "trail1", None))
P("P1",
  satm(0, {"view": near(-74.4, 39.74, 1.5), "layer": "day", "highlight": [f(f"town_{k}", "red", False) for k in ("washington", "woodland", "bass_river")]},
       step("And New York City", clear=True, view=near(-74.2, 39.68, 1.9), highlight=[REG, f("nyc_side", "blue")]),
       step("has more than eight", highlight=[REG, f("nyc_side", "blue")],
            callouts=[call(-74.56, 39.425, "3,700", "THREE TOWNSHIPS", "red"), call(-73.93, 39.425, "8.6 MILLION", "NEW YORK CITY, SAME SCALE", "blue")])))
P("P2",
  board(0, ("wharton", "A RICH MAN"), ("bomarc_pad", "THE MILITARY", "and there is"), ("fire_floor", "A FIRE", "one suspect")),
  satm("Today on Ink &", v(near(*HOUSE, 0.05), date=A23), step("the few people who", view=near(*HOUSE, 0.0135), date=A23)),
  ph("But the first suspect", "sandroad", None))
# ================================================================== 1. A Floor Made of Sand
P("P3",
  ph(0, "trail2", None),
  ph("you will find sand", "dike", None),
  ph("It rains plenty here", "creek", None),
  over(quote("A lesson that New", "more like a sieve than a sponge", "The soil of the pines, in a lesson for New Jersey's schools"), "sandroad2"))
P("P4",
  ph(0, "nj1777", "New Jersey on a map of 1777"),
  ph("of them did badly", "pines1914", "Pines near Lakehurst, 1914"),
  over(stat("like a warning sign", "PINE BARRENS", "barren: soil where crops do not grow", ""), "pines1900"),
  satm("The better soil lay", v(near(-75.0, 39.908, 3.06), highlight=[f("better_soil", "alt")]),
       step("on the way to", highlight=[f("better_soil", "alt")], places=[pin("Philadelphia", -75.1635, 39.9526)]),
       step("and that is where", highlight=[f("better_soil", "alt")], places=[pin("Philadelphia", -75.1635, 39.9526)],
            callouts=[call(-73.95, 39.62, "PINE BARRENS", "SAND"), call(-76.02, 39.62, "BETTER SOIL", "FARMS AND TOWNS", "teal")])))
P("P5",
  ph(0, "flooded", None),
  satm("more than seventeen trillion", v(VR, highlight=[f("pines_outer", "blue")], callouts=[call(-73.50, 39.90, "17 TRILLION", "GALLONS OF WATER", "blue")]),
       step("and all of New", highlight=[f("pines_outer", "blue")],
            callouts=[call(-73.50, 39.90, "17 TRILLION", "GALLONS OF WATER", "blue"), call(-73.50, 39.42, "40+ YEARS", "OF WATER FOR NEW YORK CITY")])),
  ph("Keep that water in", "river_dusk", None))
P("P6",
  ph(0, "manor_old", "The manor house in Batsto, old print"),
  ph("The water carries iron", "bog_iron", "Bog iron ore"),
  satm("From 1765 on, furnaces", v(near(-74.62, 39.69, 0.62), places=[place(k, *q, "", "site", "fire", "gold") for k, q in
       {"Batsto": (-74.648, 39.643), "Atsion": (-74.726, 39.743), "Martha": (-74.500, 39.690), "Hampton": (-74.680, 39.770), "Weymouth": (-74.780, 39.515), "Speedwell": (-74.540, 39.780)}.items()]),
       step("and the most famous", clear=True, view=near(-74.62, 39.66, 0.3), places=[place("Batsto", -74.648, 39.643, "Batsto", "site", "fire", "gold")]), year=1765),
  ph("Batsto, made cannon", "cannon", "The Battle of Monmouth, New Jersey, 1778"),
  satm("In its best years", v(near(-74.6478, 39.6433, 0.018), date=A23), step("a thousand people worked", view=near(-74.6478, 39.6433, 0.0135), date=A23)))
P("P7",
  ph(0, "ironworks", "Iron works in Allentown, Pennsylvania, 1860"),
  satm("and the fires went", v(near(-74.62, 39.69, 0.62), places=[place(k, *q, "", "site", "fire", "gold") for k, q in
       {"Batsto": (-74.648, 39.643), "Atsion": (-74.726, 39.743), "Hampton": (-74.680, 39.770), "Weymouth": (-74.780, 39.515)}.items()]),
       step("one after another", clear=True, places=[place(k, *q, "", "site", "fire", "gold") for k, q in {"Atsion": (-74.726, 39.743), "Weymouth": (-74.780, 39.515)}.items()]),
       step("the last of them", clear=True, callouts=[call(-74.62, 39.69, "1869", "THE LAST FIRE GOES OUT", "white")])),
  ph("When the state bought", "workman37", "A workman's house in Batsto, 1937"),
  ph("it let the last", "batsto_store", None),
  ph("You can still walk", "batsto_row", None))
P("P8",
  signs(0, [sg(**SAND, stamp="In part", stamp_at="is guilty but only")], T, 5),
  satm("Much of Florida stands", v(near(-83.0, 27.85, 16.8), highlight=[f("florida", "accent")])),
  ph("When that last fire", "phila_air", "Philadelphia, 1875"),
  satm("and it was only", {"view": near(-74.86, 39.8, 1.6), "places": [PHILA], "measures": [{"from": [-74.69, 39.70], "to": [-75.1635, 39.9526], "label": "about 30 miles"}]},
       step("The next thing to", clear=True, places=[PHILA], arrows=[arrow((-75.06, 39.93), (-74.72, 39.77), "red", "HOUSES?", -0.15)])),
  ph("What came was one", "wharton", None))
# ================================================================== 2. The Man With the Pipe
P("P9",
  satm(0, v(near(-74.52, 39.74, 1.45)),
       step("is Wharton State Forest", highlight=[WH]),
       step("with more than a", highlight=[WH], callouts=[call(-74.13, 39.60, "120,000 ACRES", "WHARTON STATE FOREST", "gold")])),
  ph("It is named after", "batsto_mansion", "His house in Batsto", from_map=[-74.6478, 39.6433]),
  ph("He wanted the water", "clean_water", None))
P("P10",
  ph(0, "phila_wharf", "Philadelphia, 1876"),
  ph("It drank from the", "waterworks", "Philadelphia's waterworks on the Schuylkill, 1834"),
  ph("and typhoid took more", "fairmount", "The river and the city, 1897"),
  ph("And out in the", "batsto_lake", None),
  satm("So from 1873 on", v(near(-74.62, 39.72, 1.0), places=[BATSTO]),
       step("dead iron towns and", places=[BATSTO, ATSION]),
       step("until he owned about", view=near(-74.60, 39.74, 1.3), places=[BATSTO, ATSION], highlight=[WH], callouts=[call(-74.27, 39.86, "150 SQ MI", "BOUGHT PIECE BY PIECE", "gold")])))
PIPE = [(-74.6478, 39.6433), (-74.726, 39.7426), (-74.86, 39.82), (-75.00, 39.90), (-75.118, 39.943), (-75.1635, 39.9526)]
BORDER = [(-74.74, 40.13), (-74.87, 40.085), (-75.03, 40.01), (-75.115, 39.965), (-75.133, 39.92), (-75.16, 39.885), (-75.27, 39.855), (-75.40, 39.80)]
P("P11",
  satm(0, v(near(-74.92, 39.84, 1.3), places=[BATSTO, PHILA]),
       step("and a pipe that", places=[BATSTO, PHILA], routes=[way(PIPE, "HIS PIPE", "blue", 3.2)]),
       step("with only one mistake", places=[BATSTO, PHILA], routes=[way(PIPE, "HIS PIPE", "blue", 3.2)], callouts=[call(-75.30, 40.12, "1 MISTAKE", None, "red")]),
       step("because the water belonged", places=[BATSTO, PHILA], routes=[way(PIPE, "HIS PIPE", "blue", 3.2)], callouts=[call(-74.60, 40.02, "NEW JERSEY'S", "WATER", "blue")]),
       step("In 1884, the state", clear=True, places=[PHILA], routes=[way(BORDER, "", "red", 2.4)], callouts=[call(-74.72, 39.93, "1884", "NO WATER ACROSS THE BORDER", "red")])))
P("P12",
  satm(0, v(near(-74.733, 39.742, 0.036), date=A23), step("and he could not", view=near(-74.733, 39.742, 0.03), date=A23)),
  ph("After he died in", "capitol1900", "New Jersey's State House, 1889"),
  over(stat("for a million dollars", "$1,000,000", "for the whole forest", "", "about ten dollars an acre"), "pinelands"),
  ph("and in 1915 the", "vote1915", "A vote in Chicago, 1916"),
  satm("So how would you", v(near(-74.62, 39.72, 0.09), date=A23)),
  ask=("So how would you", ASK["P12"]))
P("P13",
  over(stat(0, "NO", "New Jersey's voters, November 1915", ""), "vote1915"),
  satm("The family held on", {"view": near(-74.94, 39.912, 0.055),
                              "compare": {"before": "topo:NJ_Moorestown_254592_1953_24000", "after": A23, "source": "naip", "label_after": "2023", "until": "for almost forty years", "seconds": 2.6}},
       step("for almost forty years", view=near(-74.94, 39.912, 0.055))),
  satm("In the 1950s New", v(near(-74.6, 39.74, 1.2), highlight=[f("wharton", "alt")]),
       step("it paid about three", highlight=[f("wharton", "alt")], callouts=[call(-74.18, 39.90, "$3 MILLION", "THE STATE BUYS THE FOREST", "teal")])))
P("P14",
  signs(0, [sg(**SAND, stamp="In part"), sg(**RICH, at="second suspect", stamp="Guilty", stamp_at="guilty as well")], T, 4),
  satm("He had come for", v(near(-74.55, 39.76, 1.95)),
       step("he had kept the", highlight=[WH]),
       step("about a hundred thousand", highlight=[WH], callouts=[call(-73.95, 39.85, "100,000 ACRES", "IN ONE BLOCK", "gold")])),
  ph("But it was never", "wb_street", "Whitesbog, a village in the pines"),
  ph("and in those same", "trenton_air", "Trenton, the capital"))
# ================================================================== 3. The People New Jersey Was Ashamed Of
P("P15",
  ph(0, "pine_forest", None),
  board("They gathered moss in", ("moss", "MOSS"), ("blue_wild", "BERRIES", "and berries in the"), ("charcoal", "CHARCOAL", "they cut wood and")),
  satm("The towns around the", v(near(-74.52, 39.80, 1.5), places=[pin(*q) for q in (("Mount Holly", -74.7877, 39.9929), ("Toms River", -74.1979, 39.9537), ("Hammonton", -74.8024, 39.6365),
                                                                                    ("Medford", -74.8236, 39.9009), ("Tuckerton", -74.3402, 39.6032))]),
       step("and it was not", places=[pin(*q) for q in (("Mount Holly", -74.7877, 39.9929), ("Toms River", -74.1979, 39.9537), ("Hammonton", -74.8024, 39.6365),
                                                       ("Medford", -74.8236, 39.9009), ("Tuckerton", -74.3402, 39.6032))], callouts=[call(-74.53, 39.80, "\"PINEYS\"", None, "red")])))
P("P16",
  ph(0, "vineland", "The school in Vineland where he worked, 1907"),
  over(clip("published a book about", "The Kallikak Family: A Study in the Heredity of Feeble-Mindedness", "The Kallikak Family", "Henry Herbert Goddard, 1912"), "vineland"),
  ph("His idea was that", "family_chart", "A family chart from the school in Vineland"),
  ph("One of his assistants", "pines1900", None),
  ph("And in 1913 the", "fielder2", "James Fielder"))
P("P17",
  over(quote(0, "a serious menace to the State of New Jersey", "James Fielder, acting governor, 1913"), "fielder2"),
  ph("According to a local", "fielder", None),
  ph("and that November, he", "statehouse_old", None),
  ph("The science behind all", "kallikak_tree", "The family tree of the \"Kallikaks\""),
  over(stat("the main story in", "WRONG", "the main story of the book", ""), "kallikak_tree"))
P("P18",
  ph(0, "wb_store", "Whitesbog, New Jersey"),
  ph("In those days, you", "blue_branch", None),
  satm("At the northern edge", v(near(-74.5, 39.88, 1.1), places=[pin("Whitesbog", -74.5082, 39.9573)]),
       step("on a cranberry farm", view=near(-74.5035, 39.955, 0.033), date=A23)),
  ph("Elizabeth White wanted to", "suningive", "Elizabeth White's house in Whitesbog", from_map=[-74.5082, 39.9573]),
  ph("She asked the people", "wb_cottages", None))
P("P19",
  ph(0, "blue_hands", None),
  ph("She paid for every", "blue_bush", None),
  signs("Then she named each", [sg("person", "Harding", at="one was called Harding"), sg("person", "Sam", at="one was called Sam", tint="teal"),
                                sg("person", "Rube Leek", at="a man named", tint="blue")], "Bushes named after their finders"),
  over(stat("since nobody wants a", "RUBE + L = RUBEL", "a name for the best blueberry", ""), "blue_branch"))
P("P20",
  ph(0, "old_store", "The old store in Whitesbog"),
  ph("is still being grown", "blue_pile", None),
  ph("So the next time", "blue_bowl", None))
P("P21",
  signs(0, [sg(**SAND, stamp="In part"), sg(**RICH, stamp="Guilty"), sg(**FOLK, stamp="Cleared", stamp_at="cross these people off")], T, 3),
  satm("But for everybody outside", v(near(-74.5, 39.8, 1.5)),
       step("this was bad soil", callouts=[call(-74.72, 39.92, "BAD SOIL")]),
       step("strange people on it", callouts=[call(-74.72, 39.92, "BAD SOIL"), call(-74.42, 39.68, "STRANGE PEOPLE")])),
  satm("And a place like", v(near(-74.3257, 40.0304, 0.075), date=A23), step("when you have a", view=near(-74.3300, 40.0300, 0.035), date=A23)))
# ================================================================== 4. The Jobs Nobody Wants Next Door
P("P22",
  ph(0, "pine_sky", None),
  ph("It is this one", "hind2", "Lakehurst, New Jersey, May 6, 1937"),
  film("was about to land", "File:Hindenburg Explodes.webm", 195.8, 1937),
  ph("Little more than half", "wreck", None),
  ph("The Navy had its", "akron_hangar", "The Navy's airship Akron in Lakehurst, 1931"))
CRASH, BOMARC = (-74.3257, 40.0304), (-74.4408, 40.0333)
P("P23",
  satm(0, v(near(-74.385, 40.02, 0.26), places=[pin("Lakehurst", *CRASH, "Hindenburg, 1937")]),
       step("the Air Force put", places=[pin("Lakehurst", *CRASH, "Hindenburg, 1937"), pin("Missiles", *BOMARC, "Missiles, 1959")], measures=[{"from": list(BOMARC), "to": list(CRASH), "label": "under 5 miles"}])),
  ph("There were fifty-six missiles", "bomarc_battery", "The missiles in the pines", from_map=[-74.4408, 40.0333]),
  satm("in its own concrete", v(near(*BOMARC, 0.016), date=A23),
       step("On the seventh of", view=near(-74.4405, 40.0345, 0.0125), date=A23, callouts=[call(-74.4365, 40.0365, "SHELTER 204", "JUNE 7, 1960", "red")])))
TIMES = (-73.9855, 40.758)
P("P24",
  satm(0, v(near(-74.6, 40.1, 1.9), places=[pin("Missiles", *BOMARC, "Shelter 204"), PHILA, pin("New York", -74.006, 40.7128)]),
       step("a nuclear warhead had", places=[pin("Missiles", *BOMARC, "Shelter 204"), PHILA, pin("New York", -74.006, 40.7128)], callouts=[call(-74.02, 39.93, "ATOMIC BLAST?", "STATE POLICE, JUNE 7, 1960", "red")])),
  ph("It had not, but", "bomarc_pad", "A missile of the same kind"),
  satm("The Air Force covered", v(near(-74.4402, 40.0362, 0.0122), date=A23)),
  over(stat("about twenty-two thousand cubic", "22,000", "cubic yards of soil and rubble, taken to Utah", ""), "bomarc_battery"),
  satm("All of this happened", {"view": near(-74.2, 40.4, 2.2), "measures": [{"from": list(BOMARC), "to": list(TIMES), "label": "{d}", "unit": "mi"}], "places": [pin("Missiles", *BOMARC, "Shelter 204"), pin("Times Square", *TIMES)]}))
P("P25",
  ph(0, "a10_c", None),
  satm("One of our three", v(near(-74.42, 39.68, 1.0), highlight=[f("town_bass_river", "red", False)], places=[pin("Range", -74.4002, 39.697, "Warren Grove range")]),
       step("where pilots train to", clear=True, view=near(-74.4002, 39.697, 0.05), date=A23)),
  ph("One night in November", "f16_night", "Pilots of the 177th Fighter Wing, Atlantic City"),
  satm("was alone in the", v(near(-74.3277, 39.6296, 0.02), date=A23), step("or at least it", view=near(-74.3277, 39.6296, 0.0125), date=A23)),
  ph("It was the gun", "f16_day", "An F-16 from Atlantic City, 2015"))
P("P26",
  ph(0, "f16_flare", "An F-16 drops a flare, Georgia, 2016"),
  satm("over the same range", {"view": near(-74.26, 39.715, 0.60), "compare": {"before": "2002-05-05/2002-05-15", "after": "2007-05-24/2007-06-10", "source": "landsat", "label_before": "2002",
                                                                                 "label_after": "2007", "until": "and more than seventeen", "seconds": 1.8}},
       step("and more than seventeen", view=near(-74.26, 39.715, 0.60))),
  ph("with four homes in", "fema2007", "Near Warren Grove, May 2007"),
  ph("than a year, and", "a10_b", None),
  ph("Would you want to", "a10_a", None),
  ask=("Would you want to", ASK["P26"]))
P("P27",
  signs(0, [sg(**SAND, stamp="In part"), sg(**RICH, stamp="Guilty"), sg(**FOLK, stamp="Cleared"), sg(**ARMY, at="the military goes on", stamp="Guilty", stamp_at="it needs the dark")], T, 2),
  satm("But in the 1960s", {"view": near(-74.6, 39.73, 0.72), "compare": {"before": "topo:DE_Wilmington_463183_1966_250000", "after": "2024-06-01/2024-10-10", "source": "landsat", "label_after": "2024",
                                                                        "until": "and these people did", "seconds": 1.8}},
       step("and these people did", view=near(-74.6, 39.73, 0.72))))  # one Landsat day covers 1.5 x this view, no wider
# ================================================================== 5. A City for a Quarter of a Million
PLAN = f("airport_plan", "accent")
P("P28",
  satm(0, v(near(-74.45, 39.765, 0.03), date=A23)),
  ph("In 1964, a planning", "sst_model", "A supersonic airliner as a model, NASA, 1973"),
  satm("in the middle of", v(near(-74.22, 39.72, 1.2), highlight=[PLAN], callouts=[call(-74.63, 39.72, "50 SQ MI", "AIRPORT PLAN, 1964", "gold")]),
       step("four times as big", highlight=[PLAN, f("airports3", "neutral")], callouts=[call(-74.63, 39.72, "50 SQ MI", "AIRPORT PLAN, 1964", "gold"),
                                                                                       call(-73.88, 39.565, "3 AIRPORTS", "NEWARK, LAGUARDIA, KENNEDY")]),
       step("Eleven miles away, there", clear=True, highlight=[PLAN], arrows=[arrow((-74.355, 39.757), (-74.262, 39.832), "blue", None, 0.12)]),
       step("a brand-new city for", highlight=[PLAN], arrows=[arrow((-74.355, 39.757), (-74.262, 39.832), "blue", None, 0.12)], callouts=[call(-73.95, 39.87, "250,000", "PEOPLE IN A NEW CITY", "blue")])))
P("P29",
  ph(0, "sst2707", None),
  ph("and the governor who", "cahill", "Governor William Cahill (left), 1973"),
  satm("But land in the", v(near(-74.8700, 40.0290, 0.04), date=A23), step("and the builders had", view=near(-74.8720, 40.0300, 0.018), date=A23)))
P("P30",
  satm(0, v(near(-74.3, 39.838, 2.05)), step("Ocean County, on the", highlight=[f("ocean_county", "accent", False)])),
  chart("approved about forty-one hundred", "New homes approved in Ocean County", "", [["1970", 4100], ["1974", 14700]], None, reveal=["it was fourteen thousand"], highlight=1),
  satm("One single company was", v(near(-74.3741, 39.9488, 0.034), date=A23)),
  satm("And when a council", v(VL, highlight=[OUT]),
       step("room in it for", highlight=[OUT], callouts=[call(-75.72, 39.60, "400,000", "PEOPLE IN THE PLAN OF 1975", "red")])))
NY2, PH2 = word("New York", -73.72, 40.72), word("Philadelphia", -75.24, 40.2)
SIEGE = [arrow((-74.12, 40.58), (-74.40, 40.13), "blue", "SUBURBS", -0.15), arrow((-75.10, 39.97), (-74.86, 39.84), "blue", "SUBURBS", 0.15),
         arrow((-74.40, 39.34), (-74.55, 39.56), "red", "CASINO MONEY", 0.15)]
P("P31",
  ph(0, "resorts", "Atlantic City, 1985", from_map=[-74.4229, 39.3643]),
  ph("City, just beyond the", "ac_air", None),
  satm("Now there were suburbs", v(near(-74.35, 40.02, 3.7), highlight=[OUT], places=[NY2, PH2]),  # not a living map: the road net 14 s later is the scene of this chapter
       step("New York, suburbs coming", highlight=[OUT], places=[NY2, PH2], arrows=SIEGE[:1]),
       step("Philadelphia and gambling", highlight=[OUT], places=[NY2, PH2], arrows=SIEGE[:2]),
       step("money on the coast", highlight=[OUT], places=[NY2, PH2], arrows=SIEGE)),
  satm("Be honest, if you", v(near(-74.27, 39.745, 0.045), date=A23)),
  ask=("Be honest, if you", ASK["P31"]))
P("P32",
  {"type": "film", "at": 0, "on_screen_text": "Ocean County, today",  # the scene the user praised in San Luis Valley: a county's road net grows, the pines stay dark
   "made": {"kind": "streets", "county": "34029", "public": True, "view": near(-74.42, 39.838, 1.75)}},
  satm("and that part of", v(near(-74.6531, 40.3411, 0.024), date=A23), step("on a tennis court", view=near(-74.6531, 40.3411, 0.0125), date=A23)))
# ================================================================== 6. Twelve Minutes Past Three
P("P33",
  ph(0, "byrne", "Brendan Byrne in 2011"),
  ph("Another one was a", "brick", "John McPhee's name in the pavement, Princeton"),
  ph("the people in them", "oak_pine", None),
  over(quote("They seem to be", "They seem to be headed slowly toward extinction.", "John McPhee, The Pine Barrens, 1968"), "pine_tree"))
FROZEN = f("pines_outer", "blue")
P("P34",
  ph(0, "statehouse", "The State House in Trenton"),
  satm("On the eighth of", v(VR),
       step("signed an order that", highlight=[FROZEN]),
       step("froze new building in", highlight=[FROZEN], callouts=[call(-73.50, 39.80, "FROZEN", "FEBRUARY 8, 1979", "blue")])),
  ph("and almost all of", "statehouse_dome", None))
P("P35",
  ph(0, "annex", "The State House Annex in Trenton"),
  ph("The attorney general, who", "hughes", None),
  ph("But the lawmakers were", "senate", "The Senate chamber in Trenton"),
  satm("the freeze would stay", v(near(-74.42, 39.755, 0.05), date=A23)),
  satm("So in June, they", v(near(-74.7700, 40.2205, 0.0125), date=A23)))
P("P36",
  ph(0, "assembly", "The Assembly chamber in Trenton"),
  {"type": "clock", "at": "and then it got", "clock": {"start": "20:40", "end": "3:12", "at": "twelve minutes past three", "label": "JUNE 21, 1979"}})
P("P37",
  satm(0, v(VR),
       step("two lines on this", highlight=[OUT, INN]),
       step("In the outer part", clear=True, highlight=[OUT], callouts=[call(-73.50, 39.92, "OUTER PART", "TOWNS MAY GROW IN PLACES", "gold")]),
       step("In the inner part", highlight=[OUT, INN], callouts=[call(-73.50, 39.92, "OUTER PART", "TOWNS MAY GROW IN PLACES", "gold"), call(-73.50, 39.45, "INNER PART", "ALMOST NO NEW HOMES", "red")])),
  signs("Fifteen people watch over", [sg("person", "By the governor", count=7, at="seven chosen by"), sg("person", "By the counties", count=7, at="seven by the counties", tint="teal"),
                                      sg("person", "By Washington", at="and one by", tint="blue")], "The fifteen of the commission"))
P("P38",
  signs(0, [sg(**SAND, stamp="In part"), sg(**RICH, stamp="Guilty"), sg(**FOLK, stamp="Cleared"), sg(**ARMY, stamp="Guilty"), sg(**GOV, at="hand was on the", stamp="3:12 A.M.", stamp_at="know the time")], T, 1),
  ph("But the forest that", "fire_pines", "Pitch pines on fire, Massachusetts, 2012"))
# ================================================================== 7. The Forest That Has to Burn
P("P39",
  ph(0, "fire_night", "The fire at night, April 23, 2025"),
  film("The Jones Road fire", "File:Jones Road Fire Burns Over Multiple Days (CIRA 2025-04-24 - nolabels).webm", 0.0),
  satm("more than fifteen thousand", v(near(-74.27, 39.82, 0.34), date="2025-04-26/2025-05-03", callouts=[call(-74.165, 39.755, "15,000 ACRES", "BURNED IN DAYS", "red")])),
  ph("Thousands of people had", "nasa_fire", "The smoke from space, April 2025"),
  ph("even the Garden State", "parkway_card", "The Garden State Parkway on an old postcard"))
P("P40",
  ph(0, "nasa_fire_wide", "The Jones Road fire, April 2025"),
  chart("In two days, about", "Acres burned", "", [["Jones Road fire, 2025", 15300], ["One weekend in 1963", 183000], ["All of New York City", 192300]], None,
        reveal=["and eighty-three thousand acres", "as much land as"], highlight=1),
  over(stat("Seven people died", "186 homes", "gone in two days, and seven people dead", ""), "fire_night"))
P("P41",
  ph(0, "sprout", None),
  ph("Many of these pines", "cone_closed", None),
  ph("opens them, so that", "cone_open", None),
  satm("In some places the", v(near(-74.385, 39.7235, 0.034), date=A23), step("the forest has stayed", view=near(-74.3872, 39.7215, 0.0135), date=A23),
       step("You can stand there", view=near(-74.3950, 39.7190, 0.0135), date=A23, callouts=[call(-74.3925, 39.7207, "HEAD HIGH", "MANY OF THE FULL-GROWN PINES", "white")])))
P("P42",
  film(0, "File:Time-lapse- Using drip torch for prescribed burn (37896304436).webm", 4.0),
  ph("The state's fire service", "burn_baker", "A controlled fire in Massachusetts, 2012"),
  ph("because a small fire", "burned_floor", None),
  over(stat("In early 2019 they", "22,000 acres", "burned on purpose in early 2019", ""), "fire_pines"),
  satm("in the winter of", v(near(-74.55, 39.85, 0.9), date="2026-01-29/2026-01-30")))
P("P43",
  satm(0, v(near(-74.20, 39.975, 0.045), date=A23), step("with their gardens and", view=near(-74.2010, 39.9720, 0.014), date=A23)),
  ph("It would be very", "burn_shuman", "A controlled fire in Georgia, 2025"),
  ph("So if you lived", "smoke_pines", "Smoke from a controlled fire, Maryland, 2012"),
  film("or one enormous fire", "File:Jones Road Fire Burns Over Multiple Days (CIRA 2025-04-24 - nolabels).webm", 6.0),
  ask=("So if you lived", ASK["P43"]))
P("P44",
  signs(0, [sg(**SAND, stamp="In part"), sg(**RICH, stamp="Guilty"), sg(**FOLK, stamp="Cleared"), sg(**ARMY, stamp="Guilty"), sg(**GOV, stamp="3:12 A.M."), sg(**FIRE, at="is a suspect too", stamp="Comes back", stamp_at="keeps coming back")], T),
  satm("That leaves the key", v(near(-74.6726, 39.832, 0.05), date=A23), step("There are a few", view=near(-74.6726, 39.832, 0.0135), date=A23)))
# ================================================================== 8. Who Has the Key
CHATS = (-74.5349, 39.8176)
P("P45",
  satm(0, v(near(*CHATS, 0.2), date="2024-06-01/2024-09-15"), step("you want to build", view=near(*CHATS, 0.034), date=A23)),
  over(clip("There is a form", "Cultural Housing Provision: Eligibility Affidavit", "Cultural Housing Provision", "New Jersey Pinelands Commission"), "batsto_houses"),
  over(clip("The land must have", "The parcel was owned continuously by the applicant or a member of the applicant's immediate family since February 7, 1979", "since February 7, 1979", "Condition 1 on the form"), "batsto_houses"),
  over(stat("and that was the", "1 DAY", "before the governor signed his order", ""), "statehouse_dome"),
  signs("You must have lived", [sg("person", "You: 5 years", at="for five years"), sg("people", "Family: 20 years", at="your family for twenty", tint="teal")], "In the pines for at least"),
  satm("If not, apart from", v(near(-74.5335, 39.8165, 0.02), date=A23), step("the answer is no", view=near(-74.5335, 39.8165, 0.0165), date=A23, callouts=[call(-74.5290, 39.8185, "NO", "NO NEW HOUSE", "red")])))
P("P46",
  satm(0, v(near(-74.588, 39.612, 0.024), date=A23), step("Think about that for", view=near(-74.5865, 39.6130, 0.0165), date=A23)),
  board("In 1913, a governor", ("fielder", "1913"), ("forest_house", "TODAY", "Today, the families who")))
EDGE = [((-74.62, 39.86), (-74.86, 39.88)), ((-74.66, 39.74), (-74.90, 39.71)), ((-74.42, 39.76), (-74.27, 39.735)), ((-74.58, 39.66), (-74.62, 39.49))]  # toward Medford, Winslow, Stafford, Galloway
P("P47",
  satm(0, v(VR, highlight=[OUT, INN]),
       step("They can sell the", highlight=[OUT, INN], callouts=[call(-73.50, 39.85, "FOR SALE:", "THE RIGHT TO BUILD", "white")]),
       step("uses it at the", clear=True, highlight=[OUT, INN], arrows=[arrow(a, b, "alt", None, 0.12) for a, b in EDGE]),
       step("to put up more", highlight=[OUT, INN], arrows=[arrow(a, b, "alt", None, 0.12) for a, b in EDGE], callouts=[call(-73.50, 39.85, "MORE HOUSES", "AT THE EDGE", "teal")]),
       step("That has already happened", clear=True, highlight=[OUT, INN], callouts=[call(-73.50, 39.60, "55,000 ACRES", "EMPTY FOR GOOD", "red")])))
GOLF = (-74.2862, 40.0563)
P("P48",
  satm(0, v(near(-74.45, 39.852, 1.95), highlight=[INN]), step("the town of Jackson", highlight=[INN, f("jackson", "accent", False)])),
  satm("wanted to turn a", v(near(*GOLF, 0.045), date=A23), step("into more than fourteen", view=near(*GOLF, 0.032), date=A23, callouts=[call(-74.2790, 40.0600, "1,400+ HOMES", "THE PLAN OF 2026", "red")])),
  over(quote("The answer from the", "cannot reasonably be considered suitable", "New Jersey Pinelands Commission, 2026"), "pine_forest"),
  satm("When we finished this", v(near(-74.29, 40.045, 0.21), date="2026-09-01/2026-11-20", places=[pin("Golf course", *GOLF)])))
P("P49",
  satm(0, {"view": near(-74.05, 39.95, 3.2), "layer": "day", "living": living(1980, 2025)},
       step("and our three townships", highlight=[f("towns3", "red")])),
  ph("But if you come", "harvest", None),
  satm("Around Chatsworth, the farmers", v(near(-74.53, 39.775, 0.205), date="2022-10-22/2022-10-23")),
  ph("and millions of cranberries", "raking", "Cranberry harvest in Massachusetts"),
  ph("because they never needed", "cranberries", None))
# ================================================================== Somebody Chose the Dark
P("P50",
  satm(0, {"view": near(-74.25, 39.95, 3.0), "layer": "night"}),
  signs("The sand sent the", [sg(**SAND, at="sand sent the farmers"), sg(**RICH, at="with a pipe held"), sg("people", "The voters", at="and the voters", tint="teal"), sg("military", "The pilots", at="the pilots"),
                              sg(**FIRE, at="the fires all")], T, 1),
  ph("But the last hand", "capitol_day", None),
  satm("They talked about it", {"view": near(-74.35, 39.86, 2.6), "layer": "night"},
       step("and then they left", view=near(-74.45, 39.80, 1.7))))
P("P51",
  photo(0, "nasa:iss024e016051", "Photographed from the Space Station, 2010", crop=[0.0, 0.05, 1.0, 0.93], photo_restore=True),
  ph("And if you had", "trail_dusk", None),
  satm("And if you want", {"view": near(-76.7, 40.78, 7.4), "layer": "day", "highlight": [REG]}, step("a place right next", highlight=[REG, f("north_pa", "accent")]),
       step("we have told the", highlight=[REG, f("north_pa", "accent")], callouts=[call(-77.4, 40.55, "NEXT DOOR", "NORTHERN PENNSYLVANIA", "gold")])),
  ask=("And if you had", ASK["P51"]))

if MISSING:
    print("pictures still missing:", sorted(set(MISSING)))
