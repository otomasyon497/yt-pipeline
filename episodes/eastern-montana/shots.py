"""STAGE 2 of eastern-montana: every picture placed by hand on the narrator's words (2026-12-22, plan: drafts/shot-plan.md).

Order the user asked for: text (locked) -> voice (recorded) -> pictures on their words -> one render. Every shot shows what is being said at
that moment; a picture of another year or place says so in its caption. Views stay under 25 degrees; the night map is followed by a non-map
shot; lines start and end inside the frame. Shapes: geo/make_regions.py, geo/make_extra.py; numbers: research.md, factcheck.md.
Pictures: media/picks.json (key -> Commons file, public domain / CC0 / CC BY, with the crop).
"""
import json
from pathlib import Path

from helpers import P, m, near, photo, place, stat, step, v

HERE = Path(__file__).parent
STAGE = 2
PICKS = json.loads((HERE / "media" / "picks.json").read_text(encoding="utf-8"))
LINES = json.loads((HERE / "geo" / "lines.json").read_text(encoding="utf-8"))
RAIN = json.loads((HERE / "data" / "rain_years.json").read_text(encoding="utf-8"))
INCHES, SPRING = dict(zip(RAIN["years"], RAIN["inches"])), dict(zip(RAIN["years"], RAIN["april_august_percent"]))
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


def film(at, name, start, year=None, **kw):
    return {"type": "film", "at": at, "film": name, "film_start": start, **({"film_year": year} if year else {}), **kw}


UNCLE = "archive:UncleSamTheGreatestBuilderCirca1937"  # US Works Progress Administration, 1937: Fort Peck from 138 to 214 s
PLOW = "archive:plow_that_broke_the_plains"  # The Plow That Broke the Plains, US Resettlement Administration, 1936


def columns(at, title, unit, data, ref, reveal=None, focus=None, sides=("wetter than normal", "drier"), stress=None):
    c = {"type": "columns", "title": title, "unit": unit, "data": data, "ref": list(ref), "sides": list(sides)}
    if reveal:
        c["reveal"] = reveal
    if focus:
        c["focus"] = list(focus)
    if stress:
        c["stress"] = {"labels": list(stress[0]), "at": stress[1]}
    return {"type": "chart", "at": at, "chart": c}


def bars(at, title, data, reveal=None, highlight=0, unit=""):
    return {"type": "chart", "at": at, "chart": {"type": "bar", "title": title, "unit": unit, "data": data, "highlight": highlight,
                                                 **({"reveal": reveal} if reveal else {})}}


def quote(at, text, author):
    return {"type": "quote", "at": at, "quote": text, "author": author}


def call(lon, lat, value, label=None, color="white", **kw):
    return {"where": [lon, lat], "value": value, "color": color, **({"label": label} if label else {}), **kw}


def arrow(a, b, color="blue", label=None, bend=0.2):
    return {"from": list(a), "to": list(b), "color": color, "bend": bend, **({"label": label} if label else {})}


Y25 = "2025-01-01/2025-12-31"  # the flight of 2025 over St. Marie: sharp, with real shadows (2021 came out pale)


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


# ------------------------------------------------------------------ places (Census, GNIS)
GLASGOW = pin("Glasgow", -106.6367, 48.1970)
JORDAN = pin("Jordan", -106.9099, 47.3211)
MILES = pin("Miles City", -105.8406, 46.4083)
TERRY = pin("Terry", -105.3125, 46.7931)
SCOBEY = pin("Scobey", -105.4208, 48.7925)
WOLF = pin("Wolf Point", -105.6406, 48.0906)
CIRCLE = pin("Circle", -105.5922, 47.4167)
INGOMAR = pin("Ingomar", -107.3742, 46.5758)
HAVRE = pin("Havre", -109.6841, 48.5500)
BILLINGS = pin("Billings", -108.5007, 45.7833)
GREATF = pin("Great Falls", -111.3008, 47.5053)
SIDNEY = pin("Sidney", -104.1563, 47.7167)
COLSTRIP = pin("Colstrip", -106.6281, 45.8943)
STMARIE = pin("St. Marie", -106.5490, 48.4040)   # its streets of houses, west of the runway
FTPECK = pin("Fort Peck Dam", -106.4050, 48.0050)
DESM = pin("Iowa", -93.6091, 41.9)

# ------------------------------------------------------------------ views
EAST = near(-106.4, 47.0, 9.0)          # the eighteen counties
EASTR = near(-107.3, 47.05, 10.2)       # ...moved to the right, room for numbers on the left
MONT = near(-109.6, 46.95, 14.6)        # all of Montana
NORTH = near(-106.3, 48.1, 5.2)         # the Hi-Line, Fort Peck Lake and the reservation
SOUTH = near(-106.9, 45.75, 4.6)        # Crow, Northern Cheyenne, Colstrip, Miles City
GARF = near(-107.0, 47.25, 3.3)         # Garfield County
DAMV = near(-106.44, 48.035, 0.30)
LAKE = near(-107.25, 47.78, 2.9)        # the whole of Fort Peck Lake
BASE = near(-106.515, 48.412, 0.095)    # the old air base and St. Marie
HOMES = near(-106.7095, 47.1420, 0.20)  # thirty homesteads in Garfield County
ING = near(-107.2, 46.6, 3.0)

REG = "file:region.geojson@red"
REGQ = f("region")

# ================================================================== Hook
P("P0",
  ph(0, "road", None),
  m("and the map led", v(near(-104.5, 46.2, 21.0), places=[GLASGOW]),
    step("a small town in", view=EAST, places=[GLASGOW]),
    step("in a region bigger", view=EAST, places=[GLASGOW], highlight=[f("england_over", "blue"), f("region", "neutral")],
         callouts=[call(-109.7, 46.6, "ENGLAND", "LAID OVER THE REGION, SAME SCALE", "blue")])),
  film("But a hundred years", PLOW, 374.4, 1936),
  film("whole trains full of", PLOW, 896.2, 1936),
  m("So why does almost", v(MONT, highlight=[REGQ]),
    step("live in eastern Montana?", view=EAST, highlight=[REGQ])))
P("P1",
  m(0, v(near(-109.6, 46.95, 15.2), highlight=[REGQ]),
    step("Everyone who lives in", highlight=[REGQ], callouts=[call(-106.2, 47.1, "91,702", "PEOPLE, 2025", "red")])),
  satm("into a single football", v(near(-83.7487, 42.2658, 0.0190)),
       step("with empty seats left", view=near(-83.7487, 42.2658, 0.0135),
            callouts=[call(-83.7487, 42.2640, "107,601 SEATS", "MICHIGAN STADIUM", "gold")])),
  m("It has fewer people", v(near(-109.5, 46.9, 14.2), highlight=[REGQ],
                             callouts=[call(-106.2, 47.1, "91,702", "121,265 IN 1920", "red", count_from=121265)]),
    step("while the rest of", highlight=[REGQ, f("rest", "blue")],
         callouts=[call(-106.2, 47.1, "91,702", "121,265 IN 1920", "red"),
                   call(-111.6, 46.7, "1,052,992", "427,624 IN 1920", "blue", count_from=427624)])))
P("P2",
  ph(0, "crow_village", "A camp of the Crow people, about 1898"),
  {"type": "film", "at": "But the first reason",
   "made": {"kind": "storm", "view": near(-106.5, 46.6, 25), "start": "2026-11-17T15:00", "hours": 7, "outline": "file:region.geojson"}})

# ================================================================== 1. The Rain That Lied
P("P3",
  m(0, v(near(-111.8, 45.9, 24.0), layer="rain"),
    step("The clouds that come", layer="rain", arrows=[arrow((-123.2, 46.2), (-115.4, 47.3), "blue", "WET AIR FROM THE PACIFIC", 0.12)]),
    step("and arrive out here", layer="rain", highlight=[f("region", "neutral")])),
  m("Glasgow gets about thirteen", v(near(-101.4, 45.6, 25.0), layer="rain", highlight=[f("region", "neutral")], places=[town(GLASGOW)],
                                     callouts=[call(-105.9, 46.45, "13 INCHES", "A YEAR IN GLASGOW", "white")]),
    step("while a corn field", layer="rain", highlight=[f("region", "neutral")], places=[town(GLASGOW)],
         callouts=[call(-105.9, 46.45, "13 INCHES", "A YEAR IN GLASGOW", "white"),
                   call(-93.6, 42.0, "36 INCHES", "A YEAR IN CENTRAL IOWA", "white")])))
P("P4",
  ph(0, "grass", "The prairie in Garfield County"),
  film("with buffalo on it,", "nps:25C528B1-0A72-453B-B608-4C8423A3E3DE", 3.0),
  ph("the Assiniboine and the", "bodmer", "Assiniboine on the upper Missouri, painted by Karl Bodmer in the 1830s"),
  ph("By the early 1880s", "skulls", "Buffalo skulls at a factory in Michigan, 1892"),
  m("the tribes had been", v(near(-106.6, 47.0, 8.4), highlight=[f("res_fort_peck", "accent"), f("res_crow", "accent"), f("res_northern_cheyenne", "accent")]),
    step("where there was not", callouts=[call(-109.6, 47.0, "RESERVATIONS", "FORT PECK, CROW, NORTHERN CHEYENNE", "gold")])),
  m("At Wolf Point, by", v(near(-105.7, 48.25, 3.4), highlight=[f("res_fort_peck", "accent")], places=[WOLF]),
    step("more than three hundred", highlight=[f("res_fort_peck", "accent")], places=[WOLF],
         callouts=[call(-106.75, 47.75, "OVER 300", "STARVED TO DEATH BY 1884", "red")])))
P("P5",
  ph(0, "storm_photo", "A thunderstorm over Garfield County"),
  columns("1909 and 1916, six", "Eight years of rain", "inches a year, eastern Montana",
          [[str(y), round(INCHES[y], 1)] for y in range(1909, 1917)], (13.6, "normal 13.6"), stress=(["1912", "1915"], "in the best of")),
  film("fell on land that", PLOW, 462, 1936),
  satm("In the first of", v(near(-105.6173, 48.8601, 0.030), highlight=[f("acres160", "accent")],
                            callouts=[call(-105.6285, 48.8568, "160 ACRES", "A HOMESTEAD BEFORE 1909", "gold")]),
       step("to three hundred and", view=near(-105.6173, 48.8601, 0.030), clear=True, highlight=[f("acres320", "accent")],
            callouts=[call(-105.6285, 48.8568, "320 ACRES", "AFTER 1909", "gold")])),
  ph("The railroads had empty", "poster", "A railroad's advertisement for free land in Wyoming, 1906"),
  film("They gave prizes for", PLOW, 486, 1936))
P("P6",
  m(0, v(near(-105.9, 48.1, 10.4), places=[HAVRE]),
    step("One spring evening, two", places=[HAVRE], routes=[way(LINES["hiline"], "Great Northern Railway", "accent", 3.4)]),
    step("train in the town", places=[HAVRE], callouts=[call(-109.6, 47.7, "250 FAMILIES", "OFF ONE TRAIN, ONE EVENING", "gold")])),
  ph("In ten years, more", "homestead1910", "A homestead at Sun River, Montana, 1910", year=1910),
  m("all together an area", v(near(-74.0, 41.55, 27.2)),
    step("bigger than Massachusetts, Vermont,", highlight=["Massachusetts@accent"]),
    step("Vermont, New Hampshire, Maryland,", highlight=["Vermont@accent"]),
    step("New Hampshire, Maryland, Delaware", highlight=["New Hampshire@accent"]),
    step("Maryland, Delaware and Rhode", highlight=["Maryland@accent"]),
    step("Delaware and Rhode Island", highlight=["Delaware@accent", "Rhode Island@accent"])),
  ph("They built shacks from", "shack2", "A homesteader's shack near Billings, Montana, old postcard"),
  ph("In the good years,", "harvest_old", "A Montana harvest, from a state booklet of 1919"),
  ph("Half a square mile", "train_old", "The Oriental Limited of the Great Northern Railway, 1907"),
  ask=("Would you have stepped", "Free land in Montana: would you step off the train?"))
P("P7",
  m(0, v(near(-106.4, 47.05, 8.8), highlight=[f("counties18", "neutral")]),
    step("fourteen were created between", highlight=[f("counties18", "neutral"), f("new14", "accent")],
         callouts=[call(-110.1, 47.2, "14 NEW", "COUNTIES, 1913 TO 1920", "gold")])),
  ph("each with its own", "courthouse", "The courthouse of Richland County, created in 1914", from_map=[-104.1563, 47.7167]),
  m("The rush did not", v(near(-106.6, 48.15, 5.6), places=[WOLF]),
    step("In 1913, more than", highlight=[f("res_fort_peck", "accent")], places=[WOLF],
         callouts=[call(-107.9, 47.5, "1,348,408", "ACRES OPENED IN 1913", "gold")]),
    step("Remember that land, because", view=near(-105.6, 48.4, 3.6), highlight=[f("res_fort_peck", "accent")]), year=1913))
P("P8",
  ph(0, "plow_photo", "Breaking the first sod of a homestead, Sun River, Montana, 1908"),
  ph("Few people listened, because", "threshing", "Montana farmers, from a state booklet of 1919"),
  film("Then, in the spring", PLOW, 695, 1936),
  ph("The government told farmers", "foodposter", None),
  film("and the banks lent", PLOW, 722, 1936),
  m("What the new farmers", v(near(-107.0, 47.0, 10.0), highlight=[f("region", "blue")],
                              callouts=[call(-106.4, 46.9, "6 OF 8 YEARS", "WETTER THAN NORMAL, 1909 TO 1916", "blue")]),
    step("and that same summer", highlight=[f("region", "red")], callouts=[call(-106.4, 46.9, "SUMMER 1917", "THE DRY YEARS BEGIN", "red")])))

# ================================================================== 2. Nineteen Nineteen
P("P9",
  ph(0, "habs_house", "An empty homestead near Colstrip, Montana"),
  columns("In 1917, eastern Montana", "Spring and summer rain", "% of normal, April to August",
          [[str(y), SPRING[y]] for y in range(1915, 1920)], (100, "normal"), reveal=["got only about", "The next year was", "1919, when the rain"]),
  ph("The same acre that", "withered", "A field near Terry in the next great drought, July 1936"),
  stat("now gave, on average,", "2.4 bushels", "of wheat from an acre in 1919. In the good years it was 25.", None))
P("P9b",
  film(0, PLOW, 1273, 1936),
  ph("Prairie fires burned the", "prairie_fire", "Prairie on Fire, painted by Charles Deas, 1847"),
  quote("One homesteader, William Alexander,", "People are just walking around to save funeral expenses.", "William Alexander, homesteader, in his diary"))
P("P10",
  ph(0, "barren", "A failed wheat field near Malta, Montana, July 2021"),
  stat("two hundred and fourteen", "214 banks", "closed for good in Montana, 1919 to 1925", None),
  ph("Back then, the government", "bankrun", "Outside the failed Bank of United States, New York, 1931"),
  film("Eleven thousand farms were", PLOW, 1379, 1936),
  ph("and half of Montana's", "abandoned2", None),
  m("When the census counted", v(near(-107.0, 45.6, 23.5),  # the neighbours grew: numbers only, so that Montana is the one coloured state
                                 callouts=[call(-100.4, 47.4, "+5 %", "NORTH DAKOTA", "blue"), call(-100.3, 44.4, "+9 %", "SOUTH DAKOTA", "blue"),
                                           call(-107.5, 43.0, "+16 %", "WYOMING", "blue"), call(-114.6, 43.6, "+3 %", "IDAHO", "blue")]),
    step("Montana was the only", highlight=["Montana@red:quiet"],
         callouts=[call(-109.6, 47.0, "-2 %", "MONTANA, 1920 TO 1930", "red")])))
P("P11",
  ph(0, "cameron_flower", "Photo: Evelyn Cameron, 1898"),
  m("Evelyn Cameron was an", v(near(-105.6, 46.9, 4.6), places=[TERRY]),
    step("on the Yellowstone River,", view=near(-105.35, 46.82, 1.4), places=[TERRY])),
  ph("and for more than", "cameron_ranch", "Photo: Evelyn Cameron, 1912", from_map=[-105.3125, 46.7931]),
  ph("When she died in", "negative1", "A Cameron photo, shown as its glass negative"),
  ph("ended up in a", "negative2", None))
P("P12",
  ph(0, "terry_street", "Terry, Montana, 2009"),
  ph("to look for pictures", "chrisman", "The Chrisman sisters, Nebraska homesteaders, 1886"),
  ph("By then, most of", "terry_empty", None),
  m("The county around Terry", v(near(-105.9, 46.85, 4.4), highlight=[f("county_prairie", "red")], places=[TERRY],
                                 callouts=[call(-107.3, 46.85, "3,941", "PRAIRIE COUNTY, 1930", "white")]),
    step("Today it has eleven", highlight=[f("county_prairie", "red")], places=[TERRY],
         callouts=[call(-107.3, 46.85, "1,112", "PRAIRIE COUNTY, 2025", "red", count_from=3941)]),
    step("and half of them", highlight=[f("county_prairie", "red")], places=[TERRY],
         callouts=[call(-107.3, 46.85, "57.8", "MEDIAN AGE", "gold")])))
P("P13",
  ph(0, "thoeny", "Thoeny, a new town in eastern Montana, July 1919", year=1919),
  ph("with two failed summers", "ranch_old", "A cabin in eastern Montana, around 1900"),
  ph("Would you stay and", "habs_barn", None),
  ask=("Would you stay and", "Plant one more time, or take the train home?"))
P("P14",
  bars(0, "Homesteaders in Montana", [["Came for free land", 82000], ["Gone before 1925", 70000]], ["about seventy thousand were"], highlight=1),
  ph("and they even had", "leaving", "A family from the dry plains on a Montana road, July 1936"),
  m("And yet, twice more,", v(near(-106.4, 47.6, 6.6), highlight=[f("region", "neutral")]),
    step("and both times, somebody", highlight=[f("region", "neutral")], places=[town(FTPECK), town(STMARIE)])))

# ================================================================== 3. Two Cities That Came and Went
P("P15",
  ph(0, "dam_air", "Fort Peck Dam from the air"),
  satm("and the water behind", v(LAKE, callouts=[call(-107.2, 47.35, "134 MILES", "LENGTH OF FORT PECK LAKE", "blue")])),
  satm("In 1933, in the", {"view": near(-106.405, 48.0325, 0.17),
                           "compare": {"before": "topo:MT_Nashua_472866_1914_62500", "after": "2021-01-01/2021-12-31", "source": "naip",
                                       "label_after": "2021", "until": "the government decided to", "seconds": 2.0}},
       step("the government decided to", view=near(-106.405, 48.0325, 0.17))),
  ph("By the summer of", "barge", "Workers and a pump barge at Fort Peck Dam, 1937"),
  m("in a county that", v(near(-107.2, 48.35, 5.0), highlight=[f("county_valley", "neutral")],
                          callouts=[call(-109.0, 48.7, "10,546", "WORKERS ON THE DAM, JULY 1936", "gold"),
                                    call(-109.0, 47.75, "11,181", "PEOPLE IN VALLEY COUNTY, 1930", "white")])))
P("P16",
  ph(0, "camps1935", "The workers' camps beside the dam, February 1935"),
  ph("That November, a photograph", "spillway", "The spillway of Fort Peck Dam, under construction"),
  ph("so for a short", "site1935", "The dam site from the air, February 1935"))
P("P17",
  ph(0, "slide_before", "Fort Peck Dam before the slide, June 1938"),
  satm("the face of the", v(near(-106.400, 48.012, 0.17))),
  ph("A huge piece of", "slide_after", "The dam after the slide, September 1938"),
  satm("Eight of them died,", v(near(-106.395, 48.012, 0.10), callouts=[call(-106.395, 48.030, "8 DIED", "22 SEPTEMBER 1938", "red")]),
       step("and six were never", callouts=[call(-106.395, 48.030, "6 NEVER FOUND", "STILL INSIDE THE DAM", "red")])))
P("P18",
  ph(0, "site1935b", "The camps in February 1935",
     now={"lon": -106.47, "lat": 48.03, "span": 0.08, "at": "work. The jobs were", "then": "1935", "label": "THE CAMPS"}))
P("P19",
  ph(0, "b52_a", None),
  satm("In the 1950s, it", v(near(-106.527, 48.418, 0.075), places=[place("The air base", -106.5278, 48.4211, "The air base", "site")])),
  ph("first for fighter jets", "b52_b", None),
  m("because from here the", v(near(-106.0, 51.0, 23.5), places=[GLASGOW],
                               arrows=[arrow((-106.6, 48.6), (-105.8, 53.4), "red", "TO THE SOVIET UNION", 0.12)])),
  satm("At its peak, more", v(near(-106.512, 48.412, 0.110), callouts=[call(-106.512, 48.392, "OVER 7,000", "PEOPLE AT THE PEAK", "gold")])))
P("P20",
  satm(0, v(near(-106.531, 48.424, 0.055), date=Y25),
       step("opened again for a", view=near(-106.531, 48.418, 0.042), date=Y25),
       step("and in 1976 it", view=near(-106.531, 48.418, 0.042), date=Y25, callouts=[call(-106.531, 48.4105, "1976", "CLOSED FOR GOOD", "red")])),
  satm("Later, a retired officer", v(near(-106.5455, 48.4030, 0.036), date=Y25),
       step("bought twelve hundred and", callouts=[call(-106.5455, 48.3998, "1,225 HOMES", "BOUGHT FROM THE GOVERNMENT", "gold")]),
       step("for five hundred and", callouts=[call(-106.5455, 48.3998, "$520,000", "FOR ALL OF THEM", "gold")]),
       step("which is less than", callouts=[call(-106.5455, 48.3998, "$424", "A HOUSE", "gold")])),
  m("He named the place", v(near(-106.55, 48.31, 1.25), places=[GLASGOW, STMARIE])),
  satm("In ten years, he", v(near(-106.5475, 48.4015, 0.0128), date=Y25, callouts=[call(-106.5475, 48.4004, "UNDER 1 IN 4", "SOLD IN TEN YEARS", "red")])))
P("P21",
  satm(0, v(near(-106.5490, 48.4035, 0.020), date=Y25),
       step("nearly five hundred of", callouts=[call(-106.5490, 48.4017, "NEARLY 500", "HOUSES CLAIMED IN 2012", "red")])),
  m("At the last census,", v(near(-106.5, 48.35, 3.0), places=[STMARIE, GLASGOW],
                             callouts=[call(-105.75, 48.75, "489", "PEOPLE IN ST. MARIE, 2020", "red", count_from=7000)])),
  satm("and from the air", v(near(-106.5326, 48.4055, 0.0128), date=Y25)))  # the two closed loops of duplexes
P("P22",
  ph(0, "wolf1941", "Wolf Point, Montana, 1941"),
  m("The harder question is", v(near(-106.6, 47.1, 8.0), highlight=[f("counties18", "neutral")]),
    step("and to answer that,", view=near(-107.0, 47.25, 4.2), highlight=[f("county_garfield", "accent")])))

# ================================================================== 4. Thirty Homesteads, One Family
P("P23",
  satm(0, v(near(-73.965, 40.765, 0.32), highlight=[f("ranch_manhattan", "red")]),
       step("It covers nine thousand", highlight=[f("ranch_manhattan", "red")],
            callouts=[call(-73.90, 40.70, "9,770 ACRES", "ONE AVERAGE RANCH, SAME SCALE", "red")])),
  ph("and out here a", "ranch", "Cattle near Miles City, Montana"),
  m("In the whole county,", v(near(-107.0, 47.25, 3.5), highlight=[f("county_garfield", "red")], places=[JORDAN],
                              callouts=[call(-107.55, 47.05, "238", "FARMS AND RANCHES", "gold")])))
P("P24",
  satm(0, v(near(-106.7095, 47.1420, 0.10), highlight=[f("grow1", "accent")],
            callouts=[call(-106.7095, 47.1230, "320 ACRES", "ONE HOMESTEAD", "gold")])),
  stat("Divide one number by", "9,770 ÷ 320 = 30", "homesteads inside one average ranch", None),
  satm("The land that was", v(HOMES, highlight=[f("homesteads30", "accent")]),
       step("now supports one.", clear=True, highlight=[f("ranch_garfield", "red")],
            callouts=[call(-106.7095, 47.1420, "1 FAMILY", "WHERE THIRTY WERE", "red")])),
  ph("The grass is so", "cattle_grass", "Pasture near Plevna, Montana, 2013"),
  satm("so the only way", v(near(-106.7130, 47.1400, 0.18), highlight=[f("grow1", "red")]),
       step("your neighbor's place when", highlight=[f("grow2", "red")]),
       step("and then the next", highlight=[f("grow3", "red")]),
       step("and the one after", highlight=[f("grow4", "red")])))
P("P25",
  m(0, v(near(-107.0, 47.27, 3.0), highlight=[f("county_garfield", "neutral")]),
    step("than Delaware and Rhode", highlight=[f("county_garfield", "neutral"), f("delaware_over", "blue"), f("rhode_island_over", "accent")],
         callouts=[call(-107.65, 46.72, "DELAWARE", "SAME SCALE", "blue"), call(-106.35, 46.72, "RHODE ISLAND", "SAME SCALE", "gold")])),
  m("It has about seventy", v(near(-107.55, 47.2, 4.4), highlight=[f("county_garfield", "red")],
                              callouts=[call(-109.0, 47.75, "~70,000", "CATTLE", "gold")]),
    step("and eleven hundred and", highlight=[f("county_garfield", "red")],
         callouts=[call(-109.0, 47.75, "~70,000", "CATTLE", "gold"), call(-109.0, 47.2, "1,148", "PEOPLE", "white")]),
    step("so that is sixty-one", highlight=[f("county_garfield", "red")],
         callouts=[call(-109.0, 47.75, "~70,000", "CATTLE", "gold"), call(-109.0, 47.2, "1,148", "PEOPLE", "white"),
                   call(-109.0, 46.65, "61", "CATTLE FOR EVERY PERSON", "red")])),
  ph("Its most famous resident", "trex_skull", None),
  m("In 1902, in the", v(near(-106.95, 47.45, 1.9), places=[JORDAN]),
    step("in the badlands north", places=[JORDAN, place("Hell Creek", -106.93, 47.60, "Hell Creek", "site")]), year=1902),
  ph("Jordan, a fossil hunter", "brown", "The badlands at Hell Creek", from_map=[-106.93, 47.60]),
  ph("Tyrannosaurus rex its name", "trex_full", None))
P("P26",
  m(0, v(near(-106.7, 46.75, 5.6), highlight=[f("region", "neutral")], places=[MILES]),
    step("and nothing shows it", view=ING, places=[INGOMAR])),
  m("It stood on the", v(near(-109.9, 46.6, 14.6), places=[INGOMAR], routes=[way(LINES["milwaukee"], "Milwaukee Road", "accent", 3.2)])),
  ph("The town had no", "milw_train", "A Milwaukee Road train in the mountains of Montana, 1925"),
  ph("and the same trains", "shearing", "Sheep shearers at Isabel, South Dakota, 1911"),
  ph("Ingomar called itself the", "sheep", "Sheep on a Montana ranch, around 1900"))
P("P27",
  m(0, v(near(-110.2, 46.5, 13.8), places=[INGOMAR, MILES], routes=[way(LINES["milwaukee"], "Milwaukee Road", "accent", 1.6)]),
    step("and in March 1980", clear=True, places=[MILES], routes=[way(LINES["milwaukee"][1:], "No trains since March 1980", "red", 3.2)]),
    step("More than six hundred", places=[MILES], callouts=[call(-109.6, 45.3, "OVER 600 MILES", "OF MAIN LINE GIVEN UP IN MONTANA", "red")]), year=1980),
  satm("In Ingomar, the old", v(near(-107.3742, 46.5772, 0.030), places=[place("Ingomar", -107.3742, 46.5758, "Ingomar", "label")]),
       step("and the tracks that", view=near(-107.3742, 46.5740, 0.060))))
P("P28",
  ph(0, "elevator", None),
  ph("a small town has", "smalltown", "Main Street in Wibaux, Montana, 2010"),
  ph("One of them is", "school1", None))

# ================================================================== 5. Four and a Half Hours
P("P29",
  m(0, v(near(-106.4, 47.9, 17.5), places=[GLASGOW]),
    step("and draw everything you", places=[GLASGOW], highlight=[f("drive45", "accent")]),
    step("There is no American", highlight=[f("drive45", "accent")],
         places=[GLASGOW, town(GREATF), town(BILLINGS), place("Bismarck", -100.7837, 46.8083, "Bismarck", "city")])),
  satm("That is how the", v(near(-106.6367, 48.1970, 0.040)),  # today's Glasgow, then the camera backs off: fields on every side
       step("found the middle of", view=near(-106.6367, 48.1970, 0.20), places=[town(GLASGOW)])),
  m("and the next two", v(near(-105.6, 48.4, 3.9), places=[GLASGOW]),
    step("Scobey and Wolf Point,", places=[GLASGOW, SCOBEY, WOLF])))
P("P30",
  ph(0, "road1973", "A ranch road near Colstrip, 1973"),
  m("In 1936, the high", v(near(-107.0, 47.3, 3.3), highlight=[f("county_garfield", "neutral")], places=[JORDAN]),
    step("because so many ranches", view=near(-107.0, 47.3, 2.7), highlight=[f("county_garfield", "neutral")], places=[JORDAN])),
  m("Today, all of Garfield", v(near(-107.0, 47.25, 3.6), highlight=[f("county_garfield", "red")], places=[JORDAN]),
    step("a hundred and eighty-five", highlight=[f("county_garfield", "red")], places=[JORDAN],
         callouts=[call(-107.55, 47.0, "185 PUPILS", "IN 7 PUBLIC SCHOOLS", "gold")])),
  ph("and some of those", "school2", "Thornwood, an old one-room school in eastern Montana"),
  m("Across the eighteen counties,", v(near(-106.9, 47.0, 9.8), highlight=[f("counties18", "neutral")]),
    step("forty-two schools have fewer", highlight=[f("counties18", "neutral"), f("schools42", "accent")],
         callouts=[call(-110.8, 47.2, "42 SCHOOLS", "UNDER 20 PUPILS EACH", "gold")])))
P("P31",
  ph(0, "snow_terry", "Winter in Terry, 2009"),
  stat("and in Jordan the", "-58 °F", "the coldest ever measured in Jordan", None),
  ph("If something goes wrong", "snow_sunset", None),
  m("Three of these eighteen", v(near(-107.1, 46.9, 9.6), highlight=[f("counties18", "neutral"), f("nohosp", "red")],
                                 callouts=[call(-110.8, 46.6, "3 COUNTIES", "WITHOUT A HOSPITAL", "red")])),
  satm("And in January 2026,", v(near(-106.911, 47.320, 0.030), places=[JORDAN]),
       step("The emergency room is", view=near(-106.911, 47.320, 0.022),
            callouts=[call(-106.911, 47.3155, "ER ONLY", "SINCE JANUARY 2026", "red")])),
  m("and the nearest hospital", v(near(-106.25, 47.40, 2.5), places=[JORDAN]),
    step("sixty-six miles down the", places=[JORDAN, CIRCLE], routes=[way(LINES["circle"], "66 miles", "red", 1.8)])),
  ask=("Could you live with", "66 miles to a hospital bed: could you live there?"))
P("P31b",
  ph(0, "plane", "A Cessna 402 of Cape Air, the airline of these flights"),
  m("pays an airline nearly", v(near(-107.6, 47.0, 6.4), places=[GLASGOW, BILLINGS]),
    step("Glasgow to Billings, under", places=[GLASGOW, BILLINGS], routes=[way([(-106.6367, 48.1970), (-108.5007, 45.7833)], "", "accent", 2.0, "air")],
         callouts=[call(-109.3, 47.3, "$2.86 MILLION", "FEDERAL MONEY A YEAR", "gold")])),
  stat("In the first three", "13 people", "a day on the Glasgow flights, January to March 2026", None))
P("P32",
  m(0, v(near(-105.0, 45.3, 21.0), layer="night"),
    step("country that is dying.", layer="night", highlight=[f("region", "red")])),
  film("But there are people", "nps:25C528B1-0A72-453B-B608-4C8423A3E3DE", 14.0))

# ================================================================== 6. Who Wants It Empty
AMP = place("American Prairie", -107.95, 47.83, "American Prairie", "site")
P("P33",
  m(0, v(near(-107.6, 47.85, 5.0), places=[AMP]),
    step("American Prairie, a private", view=near(-107.8, 47.85, 3.4), places=[AMP])),
  ph("that has been buying", "cmr_land", "Hills above Fort Peck Lake"),
  m("It holds about six", v(near(-108.1, 47.95, 4.6), places=[AMP],
                            callouts=[call(-109.6, 47.35, "603,657", "ACRES, OWNED AND LEASED", "gold")]),
    step("and it wants to", places=[AMP], callouts=[call(-109.6, 47.35, "3.2 MILLION", "ACRES IS THE GOAL", "gold")]),
    step("That is larger than", places=[AMP], highlight=[f("yellowstone_over", "blue")],
         callouts=[call(-109.6, 47.35, "3.2 MILLION", "ACRES IS THE GOAL", "gold"),
                   call(-107.55, 48.75, "YELLOWSTONE", "2.2 MILLION ACRES, SAME SCALE", "blue")])),
  ph("and the plan is", "bison_family", None))
P("P34",
  ph(0, "rancher", "A round-up on the Big Dry, 1886 (photo: L. A. Huffman)"),
  quote("Along the roads you", "Save the Cowboy. Stop the American Prairie Reserve.", "Signs along the roads of eastern Montana"))
P("P35",
  ph(0, "interior", "The US Department of the Interior, Washington"),
  ph("In May 2026, the", "bison_b", None),
  m("In September, a judge", v(near(-109.4, 47.7, 6.6), places=[GREATF]),
    step("let the animals stay", places=[GREATF, AMP], callouts=[call(-108.0, 46.9, "MAY STAY", "THE BISON, FOR NOW, SEPTEMBER 2026", "gold")])),
  ph("And in December, a", "cattle_blm", None),
  ph("American Prairie answers that", "bison_c", None))
P("P36",
  ph(0, "cattle_b", "Branding near Circle, Montana, 1977"),
  ph("or the bison that", "bison_d", None),
  ask=("So who should have", "The cattle, or the bison?"))
P("P37",
  ph(0, "huffman_camp", "Two Moons, a Northern Cheyenne chief, 1878 (photo: L. A. Huffman)"),
  m("And when you look", v(near(-106.4, 47.05, 8.4), highlight=[f("counties18", "neutral")]),
    step("the map does something", highlight=[f("counties18", "neutral"), f("three", "accent")])))

# ================================================================== 7. The People Who Stayed
POP = json.loads((HERE / "geo" / "county_population.json").read_text(encoding="utf-8"))
P("P38",
  m(0, v(near(-103.45, 47.25, 15.0), living={"file": "file:counties18.geojson", "key": "area", "years": POP["years"], "values": POP["values"],
                                             "title": "People in 18 counties"}),
    step("eastern Montana turns almost", year=POP["years"][-1])),
  m("Only four of the", v(near(-107.2, 47.0, 9.4), highlight=[f("down14", "red"), f("up4", "alt")]),
    step("Custer County has Miles", view=near(-106.0, 46.6, 5.4), highlight=[f("down14", "red"), f("up4", "alt")], places=[MILES]),
    step("and Richland County has", view=near(-104.7, 47.6, 5.4), highlight=[f("down14", "red"), f("up4", "alt")],
         places=[place("Oil", -104.35, 47.85, "Oil", "site", "oil"), SIDNEY])))
P("P38b",
  m(0, v(near(-107.0, 46.0, 5.0), highlight=[f("county_big_horn", "alt"), f("county_rosebud", "alt")],
         places=[place("Big Horn", -107.5, 45.42, "BIG HORN", "label"), place("Rosebud", -106.73, 46.2, "ROSEBUD", "label")])),
  {"type": "film", "at": "Rosebud has a coal",
   "made": {"kind": "years", "view": near(-106.66, 45.875, 0.40), "years": [1984, 1988, 1990, 1994, 1998, 2000, 2002, 2006, 2010, 2013, 2015, 2019, 2022, 2026],
            "marks": [{"text": "Colstrip", "lon": -106.624, "lat": 45.884}]}},
  m("Between them, they hold", v(near(-107.1, 45.75, 4.2), highlight=[f("county_big_horn", "alt"), f("county_rosebud", "alt")]),
    step("the Northern Cheyenne Reservation", highlight=[f("res_northern_cheyenne", "accent")], places=[place("NC", -105.12, 45.55, "Northern Cheyenne", "label")]),
    step("most of the Crow", highlight=[f("res_crow", "accent")],
         places=[place("NC", -105.12, 45.55, "Northern Cheyenne", "label"), place("CR", -107.75, 45.42, "Crow", "label")])),
  m("Add Roosevelt County, where", v(near(-107.6, 47.0, 10.6), highlight=[f("three", "alt")]),
    step("and these three together", highlight=[f("three", "alt")], callouts=[call(-111.2, 47.6, "+18 %", "THREE COUNTIES, SINCE 1930", "teal")]),
    step("The other fifteen have", highlight=[f("three", "alt"), f("other15", "red")],
         callouts=[call(-111.2, 47.6, "+18 %", "THREE COUNTIES, SINCE 1930", "teal"), call(-111.2, 46.3, "-37 %", "THE OTHER FIFTEEN", "red")])))
P("P39",
  ph(0, "crow_1898", "Crow riders on their reservation, about 1898", from_map=[-107.46, 45.60]),
  ph("Today the tribe has", "crow_today", "Members of the Crow Nation at Arlington National Cemetery, 2021"),
  m("and most of them live", v(near(-107.95, 45.55, 3.4), highlight=[f("res_crow", "accent")],
                             callouts=[call(-109.05, 45.85, "7,900", "OF 11,000 MEMBERS LIVE HERE", "gold")])))
DARL, OGAL, ROBI, KEOGH = (-98.01, 35.54), (-101.72, 41.13), (-103.47, 42.67), (-105.89, 46.38)
OKV = near(-101.2, 39.4, 20.5)
P("P40",
  ph(0, "nc_horses", "Horses on the Northern Cheyenne Reservation, 2021"),
  m("1877, the Army sent", v(OKV, places=[place("Fort Robinson", *ROBI, "Fort Robinson, Nebraska", "site")]),
    step("to what is now", places=[place("Fort Robinson", *ROBI, "Fort Robinson, Nebraska", "site"), place("Oklahoma", *DARL, "Oklahoma", "site")],
         routes=[way([ROBI, (-101.0, 40.0), DARL], "1877", "red", 2.4)]),
    step("more than eight hundred", callouts=[call(-104.6, 37.6, "OVER 800 MILES", "FROM HOME", "red")]),
    step("In September 1878, about", clear=True, places=[place("Oklahoma", *DARL, "Oklahoma", "site")],
         routes=[way([DARL, (-100.0, 38.4), OGAL], "September 1878", "accent", 3.6)]), year=1877),
  ph("led by Little Wolf", "little_wolf", "Little Wolf and Morning Star, 1873"),
  ph("Morning Star's group was", "robinson", "Fort Robinson, Nebraska: the rebuilt barracks"),
  m("Little Wolf's group made", v(near(-104.0, 43.9, 17.0), routes=[way([OGAL, (-103.0, 43.4), KEOGH], "Little Wolf's way home", "accent", 2.0)]),
    step("and in 1884, their", view=near(-106.6, 45.7, 3.0), clear=True, highlight=[f("res_northern_cheyenne", "accent")],
         places=[place("NC", -106.60, 45.89, "Northern Cheyenne Reservation", "label")])))
P("P41",
  ph(0, "coal1973", "Coal mining near Colstrip, June 1973", year=1973),
  m("and by the early", v(near(-106.75, 45.65, 2.6), highlight=[f("res_northern_cheyenne", "red")]),
    step("covered more than half", highlight=[f("res_northern_cheyenne", "red")],
         callouts=[call(-107.45, 45.95, "OVER HALF", "UNDER COAL LEASES AND PERMITS", "red")])),
  ph("In March 1973, the", "graffiti", "A protest against strip mining on an old schoolhouse nearby, 1973"),
  stat("eleven to zero to", "11 to 0", "the Northern Cheyenne tribal council against the coal leases, March 1973", None),
  ph("No coal was ever", "nc_hills", "The hills of the Northern Cheyenne Reservation, 2021"),
  m("about ninety-nine percent of", v(near(-106.65, 45.62, 1.9), highlight=[f("res_northern_cheyenne", "accent")],
                                       callouts=[call(-106.67, 45.60, "99 %", "OWNED BY THE TRIBE AND ITS MEMBERS", "gold")])))
P("P42",
  ph(0, "fp_map1934", "The Fort Peck Reservation, map of 1934"),
  ph("In the Depression, many", "abandoned3", None),
  m("In 1975, much of", v(near(-105.6, 48.35, 3.8), highlight=[f("res_fort_peck", "accent")], places=[WOLF])),
  ph("On that part of", "fp_bison", "Bison come back to the Fort Peck Reservation, 2019", from_map=[-105.64, 48.09]))
P("P42b",
  ph(0, "crow_map1921", "The Crow Reservation, map of 1921"),
  ph("three senators wrote bills", "crow_delegation", "Crow leaders in Washington, late 1800s"),
  m("Then, in 1920, the", v(near(-107.6, 45.55, 3.3), highlight=[f("res_crow", "accent")]),
    step("so there was nothing", view=near(-107.6, 45.55, 2.7), highlight=[f("res_crow", "accent")],
         callouts=[call(-107.75, 45.5, "NOTHING LEFT", "FOR OUTSIDE HOMESTEADERS", "gold")])))
P("P43",
  m(0, v(near(-107.5, 46.9, 10.0), highlight=[f("county_roosevelt", "neutral"), f("county_big_horn", "neutral")]),
    step("Roosevelt and Big Horn", highlight=[f("county_roosevelt", "red"), f("county_big_horn", "red")],
         callouts=[call(-110.4, 48.2, "22.8 %", "ROOSEVELT, POVERTY RATE 2024", "red"), call(-110.6, 45.4, "22.2 %", "BIG HORN, POVERTY RATE 2024", "red")])),
  board("But the homesteaders, the", ("homesteaders", "Homesteaders, 1908"), ("dam_workers", "Fort Peck Dam, 1930s", "dam builders and the"),
        ("bomber_crew", "B-52 crew, about 1966", "bomber crews all came"), leave="they went home. The"),
  m("The Crow, the Cheyenne,", v(near(-106.4, 46.95, 8.6), highlight=[f("res_crow", "accent")], places=[place("CR", -107.75, 45.42, "Crow", "label")]),
    step("the Cheyenne, the Assiniboine", highlight=[f("res_northern_cheyenne", "accent")], places=[place("NC", -106.35, 45.90, "Cheyenne", "label")]),
    step("the Assiniboine and the", highlight=[f("res_fort_peck", "accent")], places=[place("FP", -105.4, 47.72, "Assiniboine and Sioux", "label")])))

# ================================================================== Close
P("P44",
  ph(0, "habs_site", None),
  columns("A few wet years", "131 years of rain", "inches a year, eastern Montana", [[str(y), INCHES[y]] for y in RAIN["years"]], (13.6, "normal"), focus=("1909", "1916")),
  satm("thirty farms slowly became", v(near(-106.7060, 47.1440, 0.15), highlight=[f("homesteads30", "neutral")]),
       step("slowly became one, and", clear=True, highlight=[f("ranch_garfield", "red")])),
  ph("and the banks, the", "wibaux_train", "An old rail car in Wibaux, today a museum"))
P("P45",
  ph(0, "cameron_ranch", "Photo: Evelyn Cameron, 1912"),
  ph("faces that look sure", "cameron_flower", "Photo: Evelyn Cameron, 1898"),
  m("So the next time", v(near(-101.5, 44.9, 25.0), layer="night"),
    step("look for the dark", layer="night", highlight=[f("region", "red")])),
  ph("It is easy to", "last", None),
  ph("Eighty-two thousand people came", "last2", None))

if MISSING:
    print(f"pictures still missing ({len(set(MISSING))}):", ", ".join(sorted(set(MISSING))))
