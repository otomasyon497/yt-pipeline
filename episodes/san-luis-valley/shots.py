"""STAGE 2 of san-luis-valley: every picture placed by hand on the narrator's words (plan: drafts/shot-plan.md, pictures: drafts/pictures.md).

Order the user asked for: text (locked) -> voice (recorded) -> pictures on their words -> one render. Every shot shows what is being said at
that moment; a caption says the true place of a picture. Views stay under 25 degrees; lines start and end inside the frame.
Shapes: geo/make_regions.py, geo/make_extra.py; numbers: research.md, factcheck.md. Pictures: media/picks.json.
"""
import json
from pathlib import Path

from helpers import P, m, near, photo, place, stat, step, v

HERE = Path(__file__).parent
STAGE = 2
PICKS = json.loads((HERE / "media" / "picks.json").read_text(encoding="utf-8"))
LINES = json.loads((HERE / "geo" / "lines.json").read_text(encoding="utf-8"))
POP = json.loads((HERE / "geo" / "county_population.json").read_text(encoding="utf-8"))
MISSING = []


# ------------------------------------------------------------------ helpers
def ph(at, key, text=None, **kw):
    q = PICKS.get(key)
    if not q:
        MISSING.append(key)
        return photo(at, "File:MISSING " + key, text, **kw)
    return photo(at, q["file"], text, crop=q.get("crop"), **({"photo_restore": True} if q.get("restore") else {}),
                 **({"photo_unfade": True} if q.get("unfade") else {}), **({"photo_negative": True} if q.get("negative") else {}),
                 **({"photo_wide": q["wide"]} if "wide" in q else {}), **kw)


def board(at, *panels, leave=None):
    """panels: (key, label) or (key, label, word it appears on)."""
    out = []
    for key, label, *word in panels:
        q = PICKS.get(key) or MISSING.append(key) or {"file": "File:MISSING " + key}
        out.append({"photo": q["file"], "label": label, **({"photo_crop": q["crop"]} if q.get("crop") else {}), **({"at": word[0]} if word else {}),
                    **{f"photo_{k}": True for k in ("restore", "unfade", "negative") if q.get(k)}})
    return {"type": "board", "at": at, "board": {"panels": out, **({"leave": leave} if leave else {})}}


def quote(at, text, author):
    return {"type": "quote", "at": at, "quote": text, "author": author}


def call(lon, lat, value, label=None, color="white", **kw):
    return {"where": [lon, lat], "value": value, "color": color, **({"label": label} if label else {}), **kw}


def arrow(a, b, color="blue", label=None, bend=0.2):
    return {"from": list(a), "to": list(b), "color": color, "bend": bend, **({"label": label} if label else {})}


def satm(at, *steps, **kw):
    s = m(at, *steps, **kw)
    s["map"]["satellite"] = True
    return s


def way(points, label="", color="accent", seconds=3.0, mode="line"):
    q = [[round(x, 4), round(y, 4)] for x, y in points]
    return {"from": q[0], "via": q[1:-1], "to": q[-1], "mode": mode, "label": label, "color": color, "seconds": seconds}


def pin(name, lon, lat, label=None):
    return place(name, lon, lat, label, "pin")


def town(p):
    """The same place with its name on a free side instead of above its point."""
    return {**p, "kind": "city"}


def f(name, tint="red", quiet=True):
    return f"file:{name}.geojson@{tint}" + (":quiet" if quiet else "")


def profile(at, a, b, title, marks, **kw):
    return {"type": "profile", "at": at, "profile": {"from": list(a), "to": list(b), "title": title, "marks": marks, **kw}}


A23 = "2023-01-01/2023-12-31"  # the NAIP flight of 2023 over the valley: clear everywhere
JULY = "2025-07-01/2025-08-10"  # the circles are green

# ------------------------------------------------------------------ places (USGS names, OpenStreetMap)
ALAMOSA = pin("Alamosa", -105.877, 37.4681)
DENVER = pin("Denver", -104.985, 39.739)
PHOENIX = pin("Phoenix", -112.074, 33.448)
FTG = pin("Fort Garland", -105.4339, 37.4289)
CENTER = pin("Center", -106.1088, 37.7508)
SANLUIS = pin("San Luis", -105.4239, 37.2009)
CRESTONE = pin("Crestone", -105.6997, 37.9964)
MONTEV = pin("Monte Vista", -106.1481, 37.5792)
FARM = place("Alligators", -105.8709, 37.7052, "The alligator farm", "site")
WATER_L = place("Water", -106.08, 37.72, "THE WATER", "label")
LAND_L = place("Land", -105.62, 37.26, "THE LAND", "label")
MOUNT_L = place("Mountain", -105.19, 37.12, "THE MOUNTAIN", "label")

# ------------------------------------------------------------------ views
VAL = near(-106.15, 37.68, 4.6)          # the whole valley, six counties
VALR = near(-106.55, 37.68, 5.4)         # ...moved to the right, room for numbers on the left
COLO = near(-105.7, 38.7, 10.5)          # Colorado around it
FIELDS = near(-106.05, 37.72, 0.75)      # the green circles
LOOPS = near(-105.503, 37.253, 0.045)    # streets without houses: Eleventh Street
GRID = near(-105.735, 37.06, 0.06)
HILLS = near(-105.365, 37.355, 0.05)     # the streets of Forbes' lots
COST = near(-105.42, 37.28, 2.0)         # Costilla County
REG, REGQ = "file:region.geojson@red", f("region", "neutral")
RIO = [way(LINES["rio_valley"], "RIO GRANDE", "blue", 3.2)]

ASK = {k: t for k, t in __import__("re").findall(r"^(P\d+):.*\n+\[ASK card: \"(.+?)\"\]", (HERE / "drafts" / "narration.md").read_text(encoding="utf-8"), 8)}

# ================================================================== Hook
P("P0",
  satm(0, v(near(-105.503, 37.254, 0.075), date=A23, streets={"file": "file:loop_streets.geojson", "seconds": 2.6}),
       step("and you would think", view=LOOPS, date=A23),
       step("There are straight streets", view=near(-105.5035, 37.2515, 0.032), date=A23),
       step("and even an Eleventh", view=near(-105.5035, 37.2515, 0.032), date=A23, places=[place("Eleventh", -105.5064, 37.2509, "Eleventh Street", "site")]),
       step("but the houses are", view=near(-105.5035, 37.2515, 0.032), date=A23, clear=True, callouts=[call(-105.5035, 37.2515, "NO HOUSES", None, "red")])),
  ph("This valley has more", "road_blanca", None),
  satm("and the plots along", v(near(-105.735, 37.055, 0.15), date=A23, streets={"file": "file:grid_streets.geojson", "seconds": 2.4}),
       step("and most of the", view=near(-105.735, 37.055, 0.13), date=A23, clear=True)),
  m("So why does almost", v(COLO, highlight=[f("colorado", "neutral")]),
    step("nobody live in the", view=VAL, highlight=[REG])))
P("P1",
  m(0, v(VALR, highlight=[REGQ]),
    step("and the Rio Grande", highlight=[REGQ], routes=RIO),
    step("New Jersey has nine", highlight=[f("new_jersey_over", "accent"), REGQ], callouts=[call(-109.15, 38.25, "9.5 MILLION", "PEOPLE IN NEW JERSEY", "gold")]),
    step("and this valley has", highlight=[f("new_jersey_over", "accent"), REGQ],
         callouts=[call(-109.15, 38.25, "9.5 MILLION", "PEOPLE IN NEW JERSEY", "gold"), call(-109.15, 37.35, "47,000", "PEOPLE IN THE VALLEY", "red")])),
  m("That is fewer than", v(COLO, highlight=[f("colorado", "neutral"), f("region", "red")], callouts=[call(-110.6, 37.75, "FEWER", "THAN IN 1940", "red")]),
    step("while the rest of", highlight=[f("colorado", "neutral"), f("region", "red")],
         callouts=[call(-110.6, 37.75, "FEWER", "THAN IN 1940", "red"), call(-104.6, 39.6, "OVER 5 TIMES", "AS MANY AS IN 1940", "teal")])))
P("P2",
  ph(0, "creek_range", None),
  board("for the water, for", ("river_bend", "WATER"), ("jaroso", "LAND", "for the land and"), ("culebra", "A MOUNTAIN", "for a mountain, and")),
  m("Today on Ink &", v(VAL, highlight=[REGQ], places=[WATER_L, LAND_L, MOUNT_L])),
  ph("The first piece is", "center_snow", "Center, in the middle of the valley"))
# ================================================================== 1. The cold
P("P3",
  m(0, v(near(-105.9, 37.55, 1.7), places=[ALAMOSA]),
    step("On two hundred and", callouts=[call(-105.35, 37.75, "226 NIGHTS", "FREEZING OR COLDER", "blue")])),
  ph("the biggest town in", "alamosa_air", "Alamosa", from_map=[-105.877, 37.4681]),
  m("That is seventy nights", v(near(-105.6, 38.65, 5.6), places=[ALAMOSA, DENVER],
                                callouts=[call(-107.0, 37.75, "226 NIGHTS", None, "blue"), call(-103.9, 39.95, "156 NIGHTS", None, "white")]),
    step("and on forty-four of", places=[ALAMOSA, DENVER], callouts=[call(-107.0, 37.75, "44 NIGHTS", "ZERO OR COLDER", "blue")])))
P("P4",
  m(0, v(near(-105.2, 39.0, 20.0), places=[ALAMOSA]),
    step("was the coldest place", places=[ALAMOSA], callouts=[call(-111.2, 36.2, "COLDEST", "PLACE IN THE UNITED STATES", "blue")]),
    step("The thermometer showed", places=[ALAMOSA], callouts=[call(-110.5, 36.6, "-33 °F", "3 JANUARY 2013", "blue")])),
  ph("Older people here had", "adobe_house", "An abandoned house near Monte Vista"),
  stat("it went down to", "-50 °F", "Alamosa, 28 January 1948", "National Weather Service"))
P("P5",
  m(0, v(VAL)),
  ph("The floor of the", "center_sign", "Center: 7,645 feet above the sea"),
  m("which is already two", v(near(-105.75, 38.65, 5.6), places=[DENVER],
                              callouts=[call(-107.2, 38.1, "7,500 FT", "THE VALLEY FLOOR", "white"), call(-103.85, 39.15, "5,280 FT", "DENVER", "white")])),
  ph("and mountains stand around", "snow_space", "The San Luis Valley under snow, from the Space Station"),
  profile("At night the cold", (-107.05, 37.55), (-105.10, 37.55), "West to east across the valley",
          [{"text": "San Juan Mountains", "km": 14}, {"text": "Alamosa", "where": [-105.877, 37.55]}, {"text": "Sangre de Cristo", "where": [-105.485, 37.55]}],
          label_from="WEST", label_to="EAST"))
P("P6",
  m(0, v(near(-109.2, 35.7, 12.0), places=[ALAMOSA], callouts=[call(-104.6, 38.1, "7.4 INCHES", "ALAMOSA, IN A YEAR", "blue")]),
    step("and that is almost", places=[ALAMOSA, PHOENIX],
         callouts=[call(-104.6, 38.1, "7.4 INCHES", "ALAMOSA, IN A YEAR", "blue"), call(-112.3, 34.6, "7.2 INCHES", "PHOENIX", "gold")])),
  ph("So if you had", "dunes_sand", None),
  ph("or the one that", "sanchez", None),
  ask=("So if you had", ASK["P6"]))
P("P7",
  ph(0, "gator1", "At an alligator farm in the San Luis Valley"),
  m("North of Alamosa, a", v(near(-105.87, 37.6, 0.95), places=[ALAMOSA, FARM])),
  ph("brought in a hundred", "gator2", None, from_map=[-105.8709, 37.7052]),
  satm("One winter morning, at", v(near(-105.8709, 37.7052, 0.016), date=A23, callouts=[call(-105.8745, 37.7075, "-18 °F", "THE AIR, THAT MORNING", "blue")]),
       step("The owner says that", view=near(-105.8709, 37.7052, 0.0135), date=A23,
            callouts=[call(-105.8745, 37.7075, "-18 °F", "THE AIR, THAT MORNING", "blue")]),
       step("because the water comes", view=near(-105.8709, 37.7052, 0.0135), date=A23,
            callouts=[call(-105.8745, 37.7072, "87 °F", "THE WATER, ALL YEAR", "red")])))
P("P8",
  ph(0, "lake_blanca", None),
  ph("and over the years", "tower_canal", "An irrigation canal in Center"))
# ================================================================== 2. The water under the desert
P("P9",
  satm(0, v(near(-106.05, 37.74, 1.3), date=JULY),
       step("covered with hundreds of", view=near(-106.05, 37.74, 0.42), date=JULY),
       step("Each circle is a", view=near(-106.05, 37.74, 0.19), date=JULY)),
  ph("and it is round", "pivot", "A sprinkler arm in Colorado"),
  satm("Potatoes need about twenty", v(near(-106.03, 37.80, 0.20), date=JULY, callouts=[call(-106.080, 37.822, "20 INCHES", "WHAT POTATOES NEED", "gold")]),
       step("and a summer here", callouts=[call(-106.080, 37.822, "20 INCHES", "WHAT POTATOES NEED", "gold"),
                                                    call(-105.975, 37.780, "2 TO 3 INCHES", "RAIN IN SUMMER", "blue")])),
  ph("The rest comes from", "rg_canal", "The Rio Grande Canal"),
  m("and it grows so", v(near(-109.8, 40.6, 17.5), highlight=[f("region", "accent")],
                         places=[place("Idaho", -114.5, 43.4, "IDAHO: NO. 1", "label"), place("Valley2", -106.1, 36.6, "THE VALLEY: NO. 2", "label")])))
P("P10",
  ph(0, "pivot_drops", None),
  m("Since 1976, the upper", v(near(-106.15, 37.72, 3.2)),
    step("has lost about one", view=near(-106.15, 37.72, 2.7), callouts=[call(-106.75, 38.15, "-1.4 MILLION", "ACRE-FEET SINCE 1976", "red")]),
    step("If you could pour", clear=True, highlight=[f("delaware_over", "blue")], callouts=[call(-105.05, 38.12, "DELAWARE", "AT THE SAME SCALE", "blue")]),
    step("all of it would", highlight=[f("delaware_over", "blue")], callouts=[call(-105.05, 38.12, "OVER 1 FOOT", "DEEP, EVERYWHERE", "blue")]),
    step("In September 2026, the", clear=True, callouts=[call(-106.75, 38.15, "LOWEST EVER", "SEPTEMBER 2026", "red")])))
P("P11",
  ph(0, "center_hall", "The town hall in Center"),
  satm("and within a few", v(near(-106.12, 37.66, 0.17), date=JULY, callouts=[call(-106.165, 37.685, "A THIRD LESS", "WATER PUMPED", "teal")])),
  satm("Some fields were not", v(near(-105.965, 37.705, 0.05), date=A23)),
  ph("It helped for a", "dry_plain", None))
P("P12",
  m(0, v(near(-106.05, 37.62, 1.9), callouts=[call(-106.05, 37.90, "2031", "THE DEADLINE", "red")]),
    step("the state can shut", callouts=[call(-106.05, 37.90, "BY FORCE", "WELLS SHUT DOWN", "red")]),
    step("and a hundred and", callouts=[call(-106.05, 37.90, "160,000 ACRES", "DEPEND ON THE WELLS", "gold")])),
  ph("In the summer of", "court_alamosa", "The county courthouse in Alamosa", from_map=[-105.8705, 37.4690]),
  ph("over a plan that", "river_town", "The Rio Grande in Alamosa"))
P("P13",
  satm(0, v(near(-105.8705, 37.4705, 0.030), date=A23)),
  quote("and that we need", "We need to change the things we've been doing.", "The judge, July 2026"),
  satm("When we finished this", v(near(-106.03, 37.62, 0.30), date=JULY)),
  satm("If you were that", v(near(-106.14, 37.64, 0.085), date=A23)),
  ph("or the water that", "wetland", None),
  ask=("If you were that", ASK["P13"]))
P("P14",
  ph(0, "river_head", "The Rio Grande near its source"),
  m("The Rio Grande begins", v(near(-106.55, 37.62, 3.4), routes=RIO),
    step("and it flows right", view=near(-106.15, 37.62, 2.3), places=[CENTER, ALAMOSA])),
  m("But in 1938 Colorado", v(near(-106.0, 34.9, 14.5), routes=[way(LINES["rio_full"], "RIO GRANDE", "blue", 3.4)],
                              callouts=[call(-110.4, 38.3, "1938", "THE CONTRACT", "gold")]),
    step("Ever since, a share", callouts=[call(-111.7, 34.6, "A SHARE", "HAS TO FLOW ON", "blue")]),
    step("and in a very", callouts=[call(-111.7, 34.6, "UP TO 60 %", "HAS TO FLOW ON", "blue")])))
P("P15",
  ph(0, "ditch_gate", "An irrigation ditch in Conejos County"),
  m("Then, in 1986, a", v(near(-105.75, 37.88, 1.6), highlight=[f("refuge", "accent")], callouts=[call(-106.2, 38.05, "1986", "A MAN WITH A PLAN", "gold")])))
# ================================================================== 3. The ranch and the water companies
SANPABLO = pin("San Pablo", -105.397, 37.1492)
CHAMA = pin("Chama", -105.3749, 37.1629)
SIERRA = place("La Sierra", -105.185, 37.13, "LA SIERRA", "label")
RANCH = [f("refuge", "accent")]
P("P16",
  m(0, v(near(-105.75, 37.62, 2.7)),
    step("There was a ranch", view=near(-105.72, 37.92, 1.25), highlight=RANCH, callouts=[call(-106.1, 38.12, "100,000 ACRES", "THE RANCH", "gold")])),
  ph("and a Canadian businessman", "baca", "The land of the ranch, today a wildlife refuge"),
  ph("He talked about growing", "quinoa", "Quinoa, here in Peru"),
  ph("That sounded harmless, until", "smith_res", "Smith Reservoir and Blanca Peak"))
P("P17",
  m(0, v(near(-105.45, 38.75, 5.0), highlight=RANCH, callouts=[call(-107.1, 38.1, "200,000", "ACRE-FEET A YEAR", "blue")]),
    step("and to send it", highlight=RANCH, places=[DENVER], callouts=[call(-107.1, 38.1, "200,000", "ACRE-FEET A YEAR", "blue")],
         arrows=[arrow((-105.6, 38.08), (-105.05, 39.5), "blue", "TO DENVER", 0.15)])),
  satm("That is as much", v(near(-106.02, 37.70, 0.62), date=JULY, callouts=[call(-106.14, 37.77, "AS MUCH", "AS THESE FARMS PUMP TODAY", "gold")]),
       step("pump today, all of", view=near(-106.02, 37.70, 0.40), date=JULY, callouts=[call(-106.14, 37.77, "AS MUCH", "AS THESE FARMS PUMP TODAY", "gold")])),
  quote("carried the same sticker", "STOP AWDI", "Sticker on cars in the valley"))
P("P18",
  ph(0, "alamosa_east", "Alamosa"),
  m("So people here were", v(VAL, highlight=[REGQ])),
  stat("and ninety-two percent said", "92 %", "voted to pay for the fight themselves", "High Country News"),
  m("The trial began in", v(near(-105.72, 37.9, 1.5), highlight=RANCH, callouts=[call(-106.15, 38.12, "1991", "THE TRIAL", "white")]),
    step("and the company lost", highlight=RANCH, callouts=[call(-106.15, 38.12, "LOST", "NO WATER FOR THE CITIES", "teal")])),
  ph("because its wells would", "creek", "Sangre de Cristo Creek"))
P("P19",
  satm(0, v(near(-105.70, 37.88, 0.34), date=A23),
       step("and the man who", callouts=[call(-105.79, 37.94, "1995", "SOLD AGAIN", "gold")])),
  ph("If the land could", "massif", None))
P("P20",
  m(0, v(near(-105.62, 37.84, 0.95), highlight=RANCH)),
  ph("Beside the ranch stand", "dunes_peaks", "Great Sand Dunes", from_map=[-105.56, 37.76]),
  satm("about seven hundred and", v(near(-105.555, 37.755, 0.15), date=A23, callouts=[call(-105.59, 37.775, "750 FEET", "HIGH", "gold")])),
  m("Congress was willing to", v(near(-105.62, 37.84, 1.0), highlight=[f("park", "alt")]),
    step("and the land it", highlight=[f("park", "alt"), f("refuge", "accent")]),
    step("In September 2004 the", highlight=[f("park", "alt"), f("refuge", "accent")], callouts=[call(-105.95, 38.03, "2004", "A NATIONAL PARK", "teal")])))
P("P21",
  ph(0, "dunes_creek", "Medano Creek, Great Sand Dunes"),
  ph("you are looking out", "dunes_glow", None))
P("P22",
  m(0, v(near(-105.4, 38.65, 5.0), places=[DENVER], callouts=[call(-107.2, 38.2, "2021", "A THIRD COMPANY", "gold")]),
    step("to Douglas County, a", places=[DENVER], arrows=[arrow((-105.85, 37.95), (-105.0, 39.25), "blue", "TO DOUGLAS COUNTY", 0.15)])),
  satm("a fast-growing place just", {"view": near(-104.955, 39.54, 0.05),
                                     "compare": {"before": "topo:CO_Highlands%20Ranch_233289_1965_24000", "after": A23, "source": "naip",
                                                 "label_after": "2023", "until": "place just south of", "seconds": 1.6}},
       step("place just south of", view=near(-104.955, 39.54, 0.05)),
       step("and asked it for", callouts=[call(-104.966, 39.5475, "$20 MILLION", "OF COVID RELIEF MONEY", "red")])),
  m("The county said no", v(VALR, highlight=[REGQ], callouts=[call(-108.4, 38.2, "NO", "DOUGLAS COUNTY, 2022", "red")]),
    step("and a year later", highlight=[REGQ], callouts=[call(-108.4, 38.2, "5 OF 6", "COUNTIES AGAINST IT, 2023", "teal")])),
  ph("As far as we", "herard", None))
P("P23",
  satm(0, v(near(-106.02, 37.80, 0.085), date=A23)),
  ph("Somebody offers you more", "canal_west", None),
  ask=("Would you sell, or", ASK["P23"]))
P("P24",
  m(0, v(near(-106.05, 37.72, 2.2), places=[WATER_L]),
    step("another sale had already", view=near(-105.6, 37.35, 2.4), places=[LAND_L])))
# ================================================================== 4. Five acres at a time
COSTI = [f("county_costilla", "red", quiet=False)]
P("P25",
  m(0, v(VAL), step("in Costilla County, in", view=near(-105.42, 37.32, 1.9), highlight=COSTI)),
  {"type": "film", "at": "and this is what", "made": {"kind": "streets", "county": "08023", "view": near(-105.452, 37.32, 1.75)}})
P("P26",
  ph(0, "landsale72", "Desert land for sale in California, 1972"),
  m("Malcolm Forbes, the man", v(near(-105.36, 37.42, 1.1), places=[FTG])),
  satm("and he turned a", v(near(-105.345, 37.385, 0.055), date=A23, streets={"file": "file:hills_streets.geojson", "seconds": 2.2}, callouts=[call(-105.357, 37.393, "ALMOST 8,000", "LOTS", "gold")])),
  ph("He advertised them in", "forbes_sign", "The entrance to Forbes' lots today"))
P("P27",
  ph(0, "apartment", "New York City, 1973"),
  ph("with five acres of", "trinchera", "Trinchera Peak, Costilla County"),
  ph("A lot of people", "valley1972", "The San Luis Valley, May 1972"),
  m("In the end, this", v(COST, highlight=COSTI, callouts=[call(-106.05, 37.55, "40,000", "LOTS", "gold")]),
    step("it counted about twenty-four", highlight=COSTI, callouts=[call(-106.05, 37.55, "40,000", "LOTS", "gold"), call(-106.05, 37.25, "2,400", "HOMES IN 2020", "white")]),
    step("and in a third", highlight=COSTI, callouts=[call(-106.05, 37.55, "40,000", "LOTS", "gold"), call(-106.05, 37.25, "1 IN 3", "HOMES STOOD EMPTY", "red")])))
P("P28",
  ph(0, "sage", "Sagebrush in the San Luis Valley"),
  satm("There was no pipe", v(near(-105.495, 37.262, 0.030), date=A23),
       step("You had bought a", view=near(-105.495, 37.262, 0.022), date=A23, highlight=["file:five_acres.geojson@accent"], callouts=[call(-105.4995, 37.2650, "5 ACRES", None, "gold")])),
  ph("and if you wanted", "jaroso_road", None))
P("P29",
  ph(0, "ftc", "The Federal Trade Commission in Washington"),
  quote("The lots, it said,", "...of little or no value to purchasers as investments or homesites.", "Federal Trade Commission"),
  m("Three companies that had", v(near(-105.62, 37.30, 1.5), highlight=COSTI),
       step("had to give seventy", highlight=COSTI, callouts=[call(-106.10, 37.50, "70 %", "OF THE MONEY BACK", "teal")]),
       step("and about seventy-six hundred", highlight=COSTI, callouts=[call(-106.10, 37.50, "7,600", "BUYERS", "white")])))
P("P30",
  satm(0, v(near(-105.60, 37.40, 0.15), date=A23), step("but nobody erased the", view=near(-105.60, 37.40, 0.13), date=A23, streets={"file": "file:dense_streets.geojson", "seconds": 2.4})),
  ph("the county takes it", "court_costilla", "The county courthouse in San Luis"),
  stat("Five acres cost around", "$6,000-10,000", "for five acres today", "landmodo.com listings, 2026"),
  ph("and there is always", "sunflowers", "Sunflowers near the Great Sand Dunes"))
P("P31",
  m(0, v(near(-105.70, 37.45, 3.4), layer="night", places=[ALAMOSA]),
    step("at least eight hundred", view=near(-105.60, 37.40, 2.6), layer="night", highlight=COSTI, places=[ALAMOSA], callouts=[call(-106.35, 37.30, "800 PEOPLE", "NO POWER LINE, NO WATER PIPE", "white")])),
  ph("They bring their water", "poles", None),
  ph("the same winter nights", "moonrise", "Moonrise over Blanca Peak"),
  ph("Others give up after", "white_house", "An abandoned house in the San Luis Valley"))
P("P32",
  ph(0, "pinon", "The Rio Grande and the Piñon Hills"),
  ph("But when the first", "sanluis_motel", "San Luis, Costilla County"),
  ph("To see how they", "culebra_wide", "Culebra Peak"))
# ================================================================== 5. The mountain
P("P33",
  m(0, v(near(-105.33, 37.16, 0.80), places=[SANLUIS, SANPABLO, SIERRA]),
    step("Their families came up", view=near(-105.55, 36.75, 2.5), arrows=[arrow((-105.62, 36.3), (-105.45, 37.08), "accent", "FROM NEW MEXICO", 0.12)])),
  m("The land belonged to", v(near(-105.35, 37.1, 2.6), places=[SIERRA], callouts=[call(-106.0, 37.45, "1 MILLION", "ACRES, THE GRANT", "gold")]), year=1844),
  ph("that Mexico had handed", "map1862", "The valley on a map of 1862"))
P("P34",
  satm(0, v(near(-105.400, 37.176, 0.055), date=A23)),
  ph("For everything else, the", "fort1874", "Fort Garland, on the same land grant, 1874",
     now={"lon": -105.4339, "lat": 37.4245, "span": 0.08, "at": "a promise in writing,", "then": "1874", "label": "FORT GARLAND", "date": "2024-06-15/2024-09-15"}),
  quote("All the inhabitants, it", "All the inhabitants will have enjoyment of benefits of pastures, water, firewood and timber.", "A promise in writing, 11 May 1863"),
  satm("always taking care that", v(near(-105.385, 37.137, 0.055), date=A23)),
  ph("another So their sheep", "sheep", "Sheep in the Colorado mountains"),
  ph("firewood came down from", "forest", None))
P("P35",
  m(0, v(near(-105.30, 37.14, 1.1), places=[SANLUIS, SIERRA]),
    step("Then, in 1960, a", places=[SANLUIS, SIERRA], callouts=[call(-105.62, 37.30, "1960", "THE MOUNTAIN IS SOLD", "red")]),
    step("all seventy-seven thousand acres", places=[SANLUIS, SIERRA], callouts=[call(-105.62, 37.30, "77,000 ACRES", "BEHIND A FENCE", "red")])),
  satm("His own deed said", v(near(-105.31, 37.15, 0.14), date=A23)),
  ph("He closed it with", "fence", "A ranch fence"))
P("P36",
  m(0, v(COST, highlight=COSTI),
    step("In 1960, about forty-two", highlight=COSTI, callouts=[call(-106.05, 37.4, "4,219", "PEOPLE IN 1960", "white")]),
    step("and ten years later", highlight=COSTI, callouts=[call(-106.05, 37.4, "3,091", "PEOPLE IN 1970", "red", count_from=4219)])),
  ph("Tractors were sending people", "hay1972", "Haymaking in the San Luis Valley, 1972"),
  m("But an article in", v(COLO, highlight=[f("colorado", "neutral"), f("county_costilla", "red")],
                          callouts=[call(-106.55, 38.45, "HIGHEST", "OUT-MIGRATION IN COLORADO", "red")]),
    step("because people had lost", view=near(-105.42, 37.28, 1.6), highlight=COSTI, places=[SANLUIS, SIERRA])))
P("P37",
  ph(0, "sanluis_street", "San Luis"),
  ph("It took them until", "supreme", "The Colorado Supreme Court"),
  m("and decided that the", v(near(-105.31, 37.15, 0.85), places=[SANLUIS, SANPABLO, SIERRA], callouts=[call(-105.52, 37.28, "2002", "THE PROMISE COUNTS", "teal")]),
    step("The families may graze", view=near(-105.29, 37.15, 0.70), places=[SANLUIS, SANPABLO, SIERRA],
         callouts=[call(-105.50, 37.27, "ANIMALS, WOOD", "ALLOWED ON THE MOUNTAIN", "teal")])))
P("P38",
  satm(0, v(near(-105.28, 37.16, 0.20), date=A23),
       step("Three years later, a", view=near(-105.29, 37.155, 0.13), date=A23, callouts=[call(-105.325, 37.175, "OVER 8 FEET", "IN SOME PLACES", "red")])),
  m("About twenty miles were", v(near(-105.30, 37.15, 1.0), places=[SANLUIS, SIERRA], callouts=[call(-105.58, 37.31, "20 MILES", "WHEN A JUDGE STOPPED IT", "red")])),
  ph("A study that both", "bison", "Bison near the Great Sand Dunes"),
  ph("and that the fence", "elk", "Elk in the San Luis Valley"))
P("P39",
  satm(0, v(near(-105.24, 37.13, 0.30), date=A23)),
  m("Whatever you think, at", v(near(-105.42, 37.22, 1.3), places=[SANLUIS])),
  ask=("So who should have", ASK["P39"]))
# ================================================================== 6. The ones who stayed
P("P40",
  satm(0, v(near(-105.425, 37.199, 0.050), date=A23, places=[place("San Luis", -105.4239, 37.2009, "San Luis", "site")]),
       step("The first families came", view=near(-105.425, 37.197, 0.036), date=A23, callouts=[call(-105.4325, 37.2020, "1851", "THE FIRST FAMILIES", "gold")])),
  ph("On the tenth of", "ditch_green", "An irrigation ditch in the San Luis Valley"),
  m("In Colorado the oldest", v(near(-105.75, 37.45, 2.4), places=[SANLUIS], callouts=[call(-105.42, 37.40, "NO. 1", "THE OLDEST CLAIM TO WATER", "blue")]),
    step("Everyone who came later,", places=[SANLUIS], callouts=[call(-105.42, 37.40, "NO. 1", "THE OLDEST CLAIM TO WATER", "blue"),
                                                                     call(-105.97, 37.80, "LATER", "EVERYONE ELSE", "white")])))
P("P41",
  satm(0, v(near(-105.448, 37.2005, 0.080), date=A23, routes=[way(LINES["ditch"], "THE PEOPLE'S DITCH", "blue", 2.4)])),
  ph("A narrow strip of", "meadow", "Near San Luis"),
  ph("The ditch only runs", "culebra3", "Culebra Peak above San Luis"),
  ph("and the mountain also", "aspens", "Aspens in the Sangre de Cristo Mountains"),
  satm("Even a judge who", v(near(-105.20, 37.12, 0.24), date=A23)))
P("P42",
  m(0, v(VAL, places=[WATER_L, LAND_L, MOUNT_L])),
  ph("When one of them", "ute_cafe", "Fort Garland, Costilla County"),
  m("Everybody who came later", v(near(-105.95, 37.65, 3.6)),
    step("The water companies wanted", view=near(-106.02, 37.72, 1.7), places=[WATER_L]),
    step("the land companies sold", view=near(-105.62, 37.28, 1.5), places=[LAND_L]),
    step("and the mountain was", view=near(-105.27, 37.14, 1.0), places=[MOUNT_L, SANLUIS])))
P("P43",
  m(0, v(near(-105.85, 37.9, 1.9), places=[CRESTONE])),
  ph("At the north end", "crestone_old", "Crestone, around 1910", from_map=[-105.6997, 37.9964]),
  satm("company had drawn about", v(near(-105.675, 37.965, 0.055), date=A23, callouts=[call(-105.687, 37.973, "10,000 LOTS", "DRAWN IN 1971", "gold")])),
  ph("Hanne Strong, the wife", "crestone_sign", "Crestone today"),
  ph("Today there are more", "stupa", "A Buddhist stupa in Crestone"),
  ph("and for the people", "range_dusk", None))
P("P44",
  m(0, v(near(-105.05, 37.62, 7.2), living={"file": "file:counties6.geojson", "key": "area", "years": POP["years"], "values": POP["values"], "title": "People in the valley"}),
    step("it has gained about", year=POP["years"][-1])),
  ph("Down in San Luis,", "market", "The market in San Luis"),
  ph("Every spring they walk", "canal_east", None))
P("P45",
  ph(0, "cranes_many", "Sandhill cranes near Monte Vista"),
  ph("in the wet fields", "cranes_snow", None),
  ph("and then they fly", "cranes_fly", None),
  ph("the water and the", "cranes_water", None))
# ================================================================== Close
P("P46",
  m(0, v(VAL, highlight=[REG])),
  ph("The cold is real,", "blanca_red", "Blanca Peak at sunset"),
  satm("But the families in", v(near(-105.405, 37.172, 0.095), date=A23)),
  m("What they could not", v(near(-105.85, 37.55, 3.4)),
    step("the water to one", places=[WATER_L]),
    step("the land to another,", places=[WATER_L, LAND_L]),
    step("and the mountain to", places=[WATER_L, LAND_L, MOUNT_L])))
P("P47",
  satm(0, v(near(-105.503, 37.254, 0.060), date=A23, streets={"file": "file:loop_streets.geojson", "seconds": 2.4}),
       step("Look for the streets", view=near(-105.503, 37.253, 0.045), date=A23, streets={"file": "file:loop_streets.geojson", "seconds": 2.4})),
  ph("and then ask where", "sunset", None),
  m("And if you want", v(near(-106.1, 36.0, 6.4), routes=[way([q for q in LINES["rio_full"] if q[1] > 35.0], "RIO GRANDE", "blue", 3.0)], places=[place("NM", -106.1, 34.7, "NEW MEXICO", "label")])))

if MISSING:
    print("pictures still to find:", sorted(set(MISSING)))
