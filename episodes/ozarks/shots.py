"""The Ozarks: every picture placed by hand on the narrator's words (plan and rules: visuals.md; pictures: media/picks.json; outlines: geo/make_*.py).

Text (locked) -> voice (recorded) -> pictures on their words -> one render. The first 40 seconds stand on ONE map. A caption says the true place and
year of a picture. Views stay under 25 degrees; lines start and end inside the frame. A row of signs ("Who emptied the middle?") fills up through the film.
"""
import json

from helpers import HERE, P, PICKS, arrow, board, call, chart, clip, f, near, over, ph, pin, place, quote, satm, sg, signs, stat, step, v, way, word

CENSUS = json.loads((HERE / "geo" / "county_population.json").read_text(encoding="utf-8"))
CORE11 = json.loads((HERE / "geo" / "core.json").read_text(encoding="utf-8"))
YEARS, PEOPLE = CENSUS["years"], CENSUS["values"]
TOTAL = [sum(PEOPLE[k][i] for k in CORE11) for i in range(len(YEARS))]
one = lambda area, year: PEOPLE[area][YEARS.index(year)]
some = lambda areas, year: sum(one(a, year) for a in areas)
RIVER5 = ["Carter, MO", "Oregon, MO", "Reynolds, MO", "Ripley, MO", "Shannon, MO"]  # around the Current River


def living(y0=1900, y1=2025, **kw):
    i, j = YEARS.index(y0), YEARS.index(y1) + 1
    return {"file": "file:ozark_counties.geojson", "key": "area", "years": YEARS[i:j], "values": {k: q[i:j] for k, q in PEOPLE.items()}, "title": "The 11 counties in the middle", "total": TOTAL[i:j], **kw}


def card(key, at, where, width, caption):
    q = PICKS[key]
    return {"photo": q["file"], "at": list(at), "where": list(where), "width": width, "caption": caption, "keep": True, **({"crop": q["crop"]} if q.get("crop") else {})}


A22 = "2022-01-01/2022-12-31"  # aerial photographs (USDA NAIP)
CEN, HRS = "US Census Bureau", "National Park Service, A Homeland and a Hinterland, 1991"
# ------------------------------------------------------------------ places
GR, WE, EM, DO, VB = (-90.8232, 36.8292), (-91.3746, 37.1403), (-91.3576, 37.1506), (-90.8235, 36.6209), (-91.0146, 36.9956)
STL, KC, BRANSON, ROGERS, BLAIR = (-90.1994, 38.627), (-94.5786, 39.0997), (-93.2185, 36.6437), (-94.1185, 36.332), (-91.2061, 37.18)
LAKE, NORFORK, TABLE = (-92.72, 38.12), (-92.2385, 36.2489), (-93.3103, 36.5953)
GRANDIN, WEST_EM, EMINENCE, DONIPHAN, VAN_BUREN = pin("Grandin", *GR), pin("West Eminence", *WE), pin("Eminence", *EM), pin("Doniphan", *DO), pin("Van Buren", *VB)
SAINT_LOUIS = pin("St. Louis", *STL)
# names on the close aerial views (USGS place names): green hills without a name say nothing
FOREST_NAME, OWLS, CURRENT = word("Irish Wilderness", -91.170, 36.728), pin("Owls Bend", -91.1868, 37.187), word("Current River", -91.1585, 37.1745)
BUFFALO, BOXLEY, BOXLEY_S = word("Buffalo River", -93.385, 35.9655), pin("Boxley Valley", -93.4021, 35.9768), word("Boxley Valley", -93.3847, 35.9505)
REG, REGQ, CORE = f("ozark_region", "accent", False), f("ozark_region", "accent"), f("ozark_core")
IRISH, IRISHQ = f("irish_wilderness", "accent", False), f("irish_wilderness", "accent")
RIVER_LINE = [p for p in json.loads((HERE / "geo" / "river_all.json").read_text(encoding="utf-8")) if p[1] < 37.05]  # its part beside the wilderness: both ends inside the frame
LAKES, NORF, LOZ = f("ozark_lakes", "blue"), f("lake_norfork", "blue"), f("lake_ozarks", "blue")  # made by dams: on the height relief a lake is only there when it is drawn
MOVED = [GR, (-90.90, 36.93), (-91.02, 37.0), (-91.18, 37.08), WE]  # from the old mill to the new one
ic = lambda name, lon, lat, icon, tint: place(name, lon, lat, "", "site", icon, tint)
T = "Who emptied the middle?"
WAR, MILL = dict(icon="conflict", label="A war"), dict(icon="factory", label="A sawmill")
FIRES, FOREST, WATER = dict(icon="fire", label="Fires and herds"), dict(icon="government", label="A national forest"), dict(icon="water", label="The water")

# ================================================================== The Empty Middle (one map)
WIDE = lambda span: near(-92.3, 37.1, span)  # a slow push-in: the first picture never stands still
NAME = [word("The Ozarks", -93.0, 37.6)]
P("P0",
  satm(0, {"view": WIDE(15.9), "highlight": [REGQ], "places": NAME},
       step("middle of the Ozarks", view=WIDE(15.6), highlight=[REGQ, CORE], places=NAME),
       step("for their lakes,", view=WIDE(15.35), highlight=[REGQ, CORE, LAKES], places=NAME, cards=[card("lake_dam", (-92.6247, 38.2036), (-97.3, 39.3), 0.23, "The Lake of the Ozarks, Missouri")]),
       step("their caves and", view=WIDE(15.1), places=NAME, cards=[card("cave_color", (-92.18, 35.96), (-87.6, 35.45), 0.22, "Blanchard Springs Caverns, Arkansas")]),
       step("their music shows.", view=WIDE(14.8), places=NAME, cards=[card("show", BRANSON, (-97.3, 36.32), 0.23, "A show theater in Branson, Missouri")]),
       step("1909, a company here", clear=True, view=near(-91.08, 36.99, 1.75), places=[GRANDIN], callouts=[call(-90.52, 36.94, "1909", "THE TOWN IS PACKED UP")]),
       step("up its sawmill, took", places=[GRANDIN], cards=[card("mill", GR, (-91.655, 36.92), 0.26, "The company's mill in Grandin, 1903")]),
       step("took many of the", places=[GRANDIN, WEST_EM], routes=[way(MOVED, "", "accent", 3.0)], cards=[card("houses", GR, (-90.60, 37.215), 0.23, "Company houses in Grandin, about 1910")]),
       step("Fifty years before that,", clear=True, view=near(-91.13, 36.745, 1.06), highlight=[IRISH], callouts=[call(-90.86, 36.85, "40 FAMILIES", "FROM IRELAND, 1859")]),
       step("every one of them", clear=["callout"], highlight=[IRISH], callouts=[call(-90.86, 36.85, "GONE", "A FEW YEARS LATER", "red")]),
       step("And before one of", clear=True, view=near(-92.13, 36.405, 1.05)),
       step("those pretty lakes could", highlight=[NORF]),
       step("twenty-six cemeteries had to", highlight=[NORF], callouts=[call(-91.85, 36.36, "26 CEMETERIES", "MOVED BEFORE THE WATER CAME")]), names=True, sat=True))
P("P1",
  satm(0, {"clear": True, "view": near(-92.0, 36.95, 11.8), "highlight": [REGQ, CORE]},
       step("The answer is somewhere", highlight=[REGQ, CORE], callouts=[call(-97.0, 38.3, "WHO?", "ONE MAP, MANY ANSWERS")]), cut=False, names=True, sat=True),
  ph("Today on Ink &", "crag", None),
  board("once traded catfish for", ("catfish", "CATFISH"), ("elk_hero", "FOR ELK", "for elk.")))
# ================================================================== 1. The Ring and the Hole
LIVE = near(-90.62, 36.95, 10.2)
RED3 = [f("core_ar", "red"), f("core_mo", "red"), f("core_river", "red")]
P("P2",
  satm(0, {"view": LIVE, "living": living()},  # an even pace: 60 years up to the word "1960", 65 from there to "today" (the user, 27 Dec 2026: it moved, stood, then ran)
       step("and by 1960, it", year=1960),
       step("there are ten times", year=2025, view=near(-91.14, 36.95, 12.7), callouts=[call(-96.28, 36.3, "10 TIMES", "BENTON COUNTY", "teal")]), sat=True, names=True))
P("P3",
  satm(0, {"clear": ["callout"], "view": near(-90.45, 37.0, 10.6), "highlight": [f("core_ar", "red")]},
       step("two more a little", highlight=[f("core_ar", "red"), f("core_mo", "red")]),
       step("and a whole block", highlight=[f("core_ar", "red"), f("core_mo", "red"), f("core_river", "red")]),
       # the same map goes on: the red outlines stay, the camera slides aside and only the new place is drawn (the user, 27 Dec 2026, 1:28-1:31)
       step("Together, those eleven are", view=near(-89.95, 36.75, 9.4), highlight=[*RED3, f("mass_here", "neutral", False)]),
       step("where seven million people", highlight=[*RED3, f("mass_here", "neutral", False)], callouts=[call(-87.7, 38.15, "7 MILLION", "PEOPLE IN MASSACHUSETTS")]),
       step("In here, there are", highlight=[*RED3, f("mass_here", "neutral", False)], callouts=[call(-87.7, 38.15, "7 MILLION", "PEOPLE IN MASSACHUSETTS"), call(-91.2, 35.5, "96,000", "PEOPLE IN ALL ELEVEN", "red")]), cut=False, sat=True, names=True),
  satm("and the biggest town", v(near(-92.6605, 36.952, 0.05), date=A22, callouts=[call(-92.6605, 36.9585, "2,894", "PEOPLE IN AVA, THE BIGGEST TOWN")])))
P("P4",
  {"type": "terrain3d", "at": 0, "terrain3d": {"center": [-93.36, 36.0], "size_km": 20, "exaggerate": 2.0, "orbit_deg": 24, "heading_deg": 200, "tilt_deg": 32}},
  ph("the soil is thin,", "rocky", None),
  over(stat("But those hills were", f"{TOTAL[0] - TOTAL[-1]:,}", "more people lived in the eleven counties in 1900 than today", CEN), "baptism"),
  signs("So somebody must have", [sg(**WAR, at="The first time, it")], T, 4))
# ================================================================== 2. Forty Families from Ireland
P("P5",
  satm(0, {"view": near(-91.36, 36.70, 1.3)}, step("southern Missouri is called", highlight=[IRISH])),  # to the right of the chapter's title
  ph("and the name is", "pine_rocky", None),
  ph("a young priest named", "hogan", "John Hogan, in later years"),
  ph("His church was full", "stlouis", "St. Louis, Front Street, an old print"),
  ph("and there were hardly", "docks", "The river front of St. Louis, an early photograph"),
  satm("The men were laying", v(near(-91.0, 38.45, 4.7), places=[SAINT_LOUIS]),
       step("laying railroads, and they", places=[SAINT_LOUIS], routes=[way([STL, (-90.75, 38.47), (-91.01, 38.55), (-91.44, 38.69), (-92.17, 38.58)], "TO JEFFERSON CITY", "accent", 3.0),
                                                                        way([STL, (-90.38, 38.4), (-90.555, 38.14), (-90.64, 37.62)], "TO PILOT KNOB", "accent", 3.0)])))
P("P6",
  satm(0, v(near(-92.1, 38.2, 11.2), places=[SAINT_LOUIS]),
       step("In the north of", callouts=[call(-93.2, 40.05, "TOO EXPENSIVE", "THE NORTH OF MISSOURI")]),
       step("but down here, the", highlight=[IRISHQ], callouts=[call(-93.2, 40.05, "TOO EXPENSIVE", "THE NORTH OF MISSOURI"), call(-91.0, 35.4, "12.5 CENTS", "AN ACRE", "gold")]),
       step("So Hogan rode south,", clear=["callout"], highlight=[IRISHQ], routes=[way([STL, (-90.55, 38.1), (-90.8, 37.55), (-91.05, 37.1), (-91.17, 36.8)], "", "accent", 3.0)]), sat=True, names=True),
  clip("They cut down trees,", "cutting down trees, splitting rails, burning brushwood, making fences, grubbing roots and stumps, building houses, digging wells, opening roads",
       "cutting down trees, splitting rails", "John Hogan, On the Mission in Missouri, 1892"),
  ph("and in the middle", "villines_house", "A log house in Boxley Valley, Arkansas"),
  # the whole neighbourhood instead of one green field: the wilderness with its outline, the towns, the roads and the river beside it (the user, 27 Dec 2026, 3:07)
  satm("By the spring of", v(near(-91.13, 36.79, 1.9), highlight=[IRISH], routes=[way(RIVER_LINE, "CURRENT RIVER", "blue", 2.0)]),
       step("about forty families had", view=near(-91.13, 36.78, 1.55), highlight=[IRISH], callouts=[call(-91.62, 36.66, "40 FAMILIES", "SPRING 1859")]), sat=True, names=True))
P("P7", ph(0, "skyline", None), ph("Would you go, or", "fall_wide", None), ask=("Would you go, or", "Would you go, or stay in the city?"))
P("P8",
  satm(0, v(near(-90.95, 36.9, 3.6), highlight=[IRISHQ]),
       step("and Ripley County, right", highlight=[f("county_ripley", "accent", False), IRISHQ]),
       step("Both armies marched in", highlight=[f("county_ripley", "accent", False), IRISHQ], arrows=[arrow((-90.62, 37.62), (-90.80, 36.90), "blue", "THE NORTH", -0.15), arrow((-91.0, 35.98), (-90.88, 36.43), "red", "THE SOUTH", 0.15)])),
  ph("and behind them came", "jesse", "A Missouri bushwhacker: Jesse James at about 16"),
  satm("In Doniphan, the county", v(near(-90.8237, 36.6205, 0.034), date=A22, places=[DONIPHAN]),
       step("two or three buildings", view=near(-90.8237, 36.6205, 0.022), date=A22, places=[DONIPHAN], callouts=[call(-90.8237, 36.6235, "2 OR 3", "BUILDINGS LEFT IN DONIPHAN")])))
P("P9",
  ph(0, "foggy_woods", None),
  ph("But their priest wrote", "hogan", "John Hogan, the bishop of Kansas City"),
  ph("and as an old", "book_first", "John Hogan's book, 1892"),
  ph("His settlement was", "book_page", None),
  ph("How many of them", "bare_woods", None),
  satm("By the end of", v(near(-91.19, 36.74, 1.3), highlight=[IRISH], callouts=[call(-90.80, 36.80, "1863", "THE SETTLEMENT IS GONE", "red")])))
P("P10",
  ph(0, "fall_pines", None),
  signs("The war had taken", [sg(**WAR, stamp="40 families"), sg(**MILL, at="This one took a", stamp="1 town", stamp_at="and many of its")], T, 3))
# ================================================================== 3. The Town That Was Packed Up
P("P11",
  satm(0, v(near(*GR, 0.05), date=A22, places=[GRANDIN]),
       step("because there are only", view=near(*GR, 0.026), date=A22, places=[GRANDIN]),
       step("two hundred and twenty-six", date=A22, places=[GRANDIN], callouts=[call(GR[0], GR[1] + 0.0035, "226", "PEOPLE")]),
       step("But around 1900, that", clear=True, view=near(*GR, 0.044), date=A22, cards=[card("mill", (GR[0] - 0.004, GR[1]), (GR[0] + 0.0085, GR[1] + 0.001), 0.27, "The company's mill in Grandin, 1903")]),
       step("The company owned all", clear=["card"], date=A22, cards=[card("houses", (GR[0] + 0.003, GR[1] + 0.002), (GR[0] - 0.0085, GR[1] + 0.001), 0.23, "Company houses in Grandin, about 1910")]),
       step("and it even planted", view=near(GR[0] + 0.002, GR[1] - 0.001, 0.022), date=A22)),

  over(stat("By 1905, fifteen hundred", "1,500", "people on the company's payroll in 1905", HRS), "pines1915"))
P("P12",
  ph(0, "pines1944", "Shortleaf pines in Shannon County, Missouri, 1944"),
  satm("The company had started", v(near(-90.95, 36.95, 1.55), places=[GRANDIN], callouts=[call(-90.52, 36.72, "$1", "AN ACRE OF FOREST", "gold")]),
       step("and it ran fifty", places=[GRANDIN], callouts=[call(-90.52, 36.72, "$1", "AN ACRE OF FOREST", "gold"), call(-91.35, 36.72, "50 MILES", "OF ITS OWN RAILROAD")],
            cards=[card("train", (-91.2, 37.1), (-91.42, 37.22), 0.23, "The company's log train, about 1910")])),
  satm("The boards went west,", v(near(-95.4, 38.3, 16.0), places=[GRANDIN], arrows=[arrow((-91.4, 37.1), (-98.6, 38.3), "accent", "LUMBER", 0.12), arrow((-91.3, 37.3), (-98.2, 40.6), "accent", None, 0.12)])),
  satm("By 1903, it had", v(near(-90.75, 37.04, 1.75), places=[GRANDIN], highlight=[f("nyc_here", "neutral", False)]),
       step("an area larger than", places=[GRANDIN], highlight=[f("nyc_here", "neutral", False)], callouts=[call(-91.28, 36.80, "333 SQ MI", "OF PINE CUT BY 1903", "red")])))
P("P13",
  ph(0, "rings", "A shortleaf pine, 1915"),
  ph("and an empty town", "rush_store", "Rush, Arkansas, an old mining town"),
  satm("In Grandin, it happened", v(near(GR[0] + 0.004, GR[1] + 0.002, 0.052), date=A22, places=[GRANDIN])),
  clip("the company \"literally packed", "In early autumn 1909, the lumber company literally packed up the Grandin mill and moved it to a site one mile west of Eminence",
       "literally packed up the Grandin mill", HRS),
  satm("and set it down", v(near(-91.09, 36.99, 1.3), places=[GRANDIN, WEST_EM], routes=[way(MOVED, "", "accent", 2.6)]),
       step("almost forty miles away,", places=[GRANDIN, WEST_EM], routes=[way(MOVED, "", "accent", 2.6)], callouts=[call(-90.72, 37.12, "38 MILES", "TO THE NEXT FOREST")]),
       step("And then it moved", clear=["callout"], places=[GRANDIN, WEST_EM], routes=[way(MOVED, "", "accent", 2.6)], callouts=[call(-90.72, 37.12, "MANY HOUSES", "WENT ALONG", "gold")])))
P("P14",
  ph(0, "hwy19", "Pines north of Eminence, an old postcard"),
  chart("A few months later,", "People in Carter County", "", [("1900", one("Carter, MO", 1900)), ("1910", one("Carter, MO", 1910))], CEN, reveal=["and they counted almost"], highlight=1),
  ask=("Would you have followed", "Follow your house, or stay?"))
P("P15",
  satm(0, v(near(-91.3690, 37.1460, 0.05), date=A22, places=[WEST_EM, EMINENCE]),
       step("Then the company sold", view=near(-91.3735, 37.1425, 0.032), date=A22, places=[WEST_EM])),
  ph("What stayed behind were", "horses", "Half-wild horses on a Missouri hillside, 1937"),
  ph("And every spring, they", "grass_fire", "A controlled fire on the Buffalo River, 2005"))
# ================================================================== 4. Ten Days Without a Turkey
FIRE = [ic(f"fire{i}", x, y, "fire", "red") for i, (x, y) in enumerate([(-91.33, 37.17), (-90.98, 36.97), (-91.62, 36.93), (-91.10, 37.36), (-90.70, 37.20), (-91.78, 37.28), (-91.38, 36.74), (-90.76, 36.80)])]
P("P16",
  satm(0, v(near(-91.25, 37.08, 1.9), places=FIRE[:1]),
       step("with smoke coming up", places=FIRE[:3]),
       step("one valley after another,", places=FIRE[:5]),
       step("and nobody calling for", places=FIRE)),
  ph("The fire cleared the", "pine_fire", "A controlled fire in Arkansas today"),
  ph("and then everybody's cows", "strickland_pigs", "Hogs on a farm at the Buffalo River"),
  chart("In only twenty years,", "Cattle around the Current River", "", [("1900", 31713), ("1920", 53568)], HRS, reveal=["grew by two thirds."], highlight=1),
  over(stat("And in some of", "1969", "until then, animals ran loose in some of these woods", HRS), "horses"))
RIVER = json.loads((HERE / "geo" / "river_all.json").read_text(encoding="utf-8"))  # the Current River from its springs to Doniphan
P("P17",
  satm(0, v(near(-91.25, 37.05, 2.3), routes=[way(RIVER, "CURRENT RIVER", "blue", 3.0)]),
       step("in the autumn of", routes=[way(RIVER, "CURRENT RIVER", "blue", 3.0)], callouts=[call(-90.55, 37.35, "1926", "A VISITOR ON THE RIVER")])),
  ph("His name was Aldo", "leopold_mexico", "Aldo Leopold on a later trip to Mexico"),
  satm("He came with his", v(near(-90.93, 36.81, 0.95), places=[VAN_BUREN, DONIPHAN]),
       step("they floated down the", places=[VAN_BUREN, DONIPHAN], routes=[way(json.loads((HERE / "geo" / "float.json").read_text(encoding="utf-8")), "TEN DAYS", "blue", 2.2)])),  # the river is drawn to its end before the photograph comes (the user, 27 Dec 2026, 7:15)
  ph("they hunted for quail", "camp", "Breaking camp on the Current River, 1937"),
  ph("a fair number of", "turkey", "A wild turkey"),
  ph("and they did not", "foggy_woods", None),
  over(stat("in the whole state", "ABOUT 400", "deer left in all of Missouri, 1925", "Missouri Department of Conservation"), "deer"))
P("P18",
  ph(0, "gravel", "A gravel bar in the Current River park"),
  ph("It sounds right, and", "current", None),
  signs("But when a government", [sg(icon="factory", label="The loggers", stamp="Only a part", stamp_at="most of the damage"), sg(icon="farm", label="Cows and hogs", at="come from the cows", stamp="Most of it", stamp_at="walking up and down")], "Who filled the river with gravel?"))
P("P19",
  satm(0, v(near(-92.2, 38.0, 8.8), highlight=[f("core_river")]),
       step("had so many people", highlight=[f("core_river")], callouts=[call(-93.9, 37.0, "1933", "MOST RELIEF IN RURAL MISSOURI", "red")])),
  ph("Two years later, the", "shahn_family", None),
  ph("through the Ozarks for", "shahn_sam", "A tenant farmer, Boone County, Arkansas, 1935"),
  ph("tell you more about", "shahn_kids", "Children in the Ozarks, Arkansas, 1935"),
  signs("That was the moment", [sg(**WAR), sg(**MILL), sg(**FIRES), sg(**FOREST, at="This one had more")], T, 1))
# ================================================================== 5. The Forest That Moved the Neighbors
FMO, FAR = f("forest_mo", "green"), f("forest_ar", "green")
P("P20",
  satm(0, v(near(-92.0, 37.0, 7.6), highlight=[FMO, FAR])),
  satm("In the early thirties,", {"view": near(-91.7, 37.35, 6.9), "highlight": [FAR]},
       step("By the end of", highlight=[FMO, FAR], callouts=[call(-93.6, 38.35, "3 MILLION", "ACRES IN MISSOURI, BY 1935", "gold")]),
       step("and almost half of", clear=True, view=near(-90.75, 36.97, 1.45), highlight=[f("county_carter", "accent", False), f("forest_carter", "green")], callouts=[call(-90.36, 37.0, "44%", "OF CARTER COUNTY, 1935")]), cut=False),
  ph("The government bought up", "firemen", "A fire crew of the national forest, Missouri, 1937"),
  ph("and put men into", "tower", "A lookout tower at Winona, Missouri, 1937"),
  chart("Before that, a third", "Forest that burned in a year", "%", [("Before the national forest", 33), ("After", 1)], HRS, reveal=["Soon, it was one"], highlight=0))
P("P21",
  satm(0, v(near(-90.9, 37.03, 2.9), highlight=[f("core_river"), f("forest_river", "green")])),
  over(clip("and it says so", "Moreover, the U.S. Forest Service moved many people, as the rate of population decline was fastest in those townships within the new national forests.",
            "moved many people", HRS), "bare_woods"),
  ph("and no places emptied", "foundation", "An old foundation in the Mark Twain National Forest"))
P("P22",
  satm(0, v(near(-92.1, 38.0, 7.4), places=[SAINT_LOUIS, pin("Kansas City", *KC)]),
       step("the cities were calling", places=[SAINT_LOUIS, pin("Kansas City", *KC)], arrows=[arrow((-91.1, 37.25), (-90.3, 38.42), "red", None, 0.15), arrow((-91.5, 37.3), (-94.25, 38.95), "red", None, -0.15)]),
       step("there was good money", places=[SAINT_LOUIS, pin("Kansas City", *KC)], callouts=[call(-92.0, 39.55, "WAR WORK", "GOOD MONEY IN THE FACTORIES")])),
  ph("and many who left", "turners", "Turner's Mill on the Eleven Point River, 1941"),
  chart("from 1940 to 1960,", "Five counties around the Current River", "", [("1940", some(RIVER5, 1940)), ("1960", some(RIVER5, 1960))], CEN, reveal=["lost one person in"], highlight=1),
  satm("Shannon County, which covers", v(near(-91.05, 37.15, 1.95), highlight=[f("county_shannon", "red", False)]),
       step("was down to seven", highlight=[f("county_shannon", "red", False)], callouts=[call(-90.55, 37.15, f"{one('Shannon, MO', 1960):,}", "PEOPLE IN 1960", "red")])))
SOD = (-92.769, 35.9865)
P("P23",
  ph(0, "collier_cabin", None),
  ph("you can still visit", "collier_homestead", "Sod and Ida Mae Collier at their cabin"),
  satm("They had come from", v(near(-89.2, 36.8, 11.0), places=[pin("Buffalo River", *SOD)], arrows=[arrow((-85.4, 37.4), (-92.3, 36.1), "accent", "FROM KENTUCKY", 0.12)])),
  ph("They grew corn and", "collier_beans", "Beans on the Collier farm"),
  ph("from their roof, because", "collier_gutter", None),
  ph("After about thirty years,", "collier_winter", None))
P("P24", signs(0, [sg(**WAR, at="There was a war,"), sg(**MILL, at="a sawmill, the fires,"), sg(**FIRES, at="the fires, and then"), sg(**FOREST, at="the government with its"), sg(**WATER, at="wanted the valleys, and")], T, 0),
  ph("they were going to", "fog_lake", None))
# ================================================================== 6. The Roll Call
OSAGE = json.loads((HERE / "geo" / "osage.json").read_text(encoding="utf-8"))  # as it runs under the lake
OLD, NEWLC, CAMDENTON = pin("Old Linn Creek", -92.745, 38.065), pin("Linn Creek", -92.7113, 38.0378), pin("Camdenton", -92.7446, 38.0081)
P("P25",
  ph(0, "lake_iss", "Seen from the International Space Station, 2021"),
  satm("It is called the", {"view": near(-92.93, 38.16, 1.35), "highlight": [LOZ]},
       step("because until 1931, there", clear=["highlight"], routes=[way(OSAGE, "OSAGE RIVER", "blue", 2.6)], callouts=[call(-92.68, 37.95, "UNTIL 1931", "NO LAKE HERE AT ALL")])),
  satm("Down at the bottom", v(near(-92.74, 38.075, 0.4), places=[OLD])),
  ph("When a power company", "dam1930", "Bagnell Dam, October 1930", now={"lon": -92.6247, "lat": 38.2036, "span": 0.09, "then": "1930", "label": "THE DAM TODAY", "at": "the town was cleared"}),
  # 4.5 seconds instead of 1.8: it runs on through "You would think that a town is forgotten after that" (the user, 27 Dec 2026, 10:42)
  satm("up on dry land.", v(near(-92.72, 38.04, 0.31), places=[OLD, NEWLC, CAMDENTON])))
P("P26",
  satm(0, v(near(-92.72, 38.04, 0.28), places=[OLD, NEWLC, CAMDENTON]), cut=False),
  ph("But in June of", "sailboat", None, year=1973),
  ph("the people of old", "foodline", "The reunion of old Linn Creek"),
  board("they hugged each other,", ("embrace", "OLD FRIENDS"), ("wall", "OLD PHOTOGRAPHS", "and they looked at")),
  over(clip("with the names of", "A roll was called off all those who had been natives of the town and who had died since the last reunion. There were 83", "There were 83", "US National Archives, June 1973"), "two_men"),
  ph("For each one of", "candles", None))
P("P27",
  satm(0, {"view": near(-92.2, 36.43, 1.4)},
       step("even the dead had", view=near(-92.2, 36.41, 1.0), highlight=[NORF]),
       step("about four hundred landowners", highlight=[NORF], callouts=[call(-92.54, 36.30, "400", "LANDOWNERS")]),
       step("and some twenty-six cemeteries", highlight=[NORF], callouts=[call(-92.54, 36.30, "400", "LANDOWNERS"), call(-91.93, 36.43, "26", "CEMETERIES", "red")])),
  ph("If they had wanted", "norfork", None),
  ask=("would you have taken", "Take the money, or stay?"))
P("P28",
  satm(0, v(near(-92.6, 36.95, 11.4), highlight=[REGQ, CORE, LAKES]),
       step("The Arkansas county around", highlight=[CORE, LAKES, f("county_baxter", "alt")], callouts=[call(-96.6, 36.2, "4.6 TIMES", "BAXTER COUNTY", "teal")], arrows=[arrow((-95.1, 36.2), (-92.7, 36.25), "alt", None, -0.08)]),
       step("and Camden County, with", highlight=[CORE, LAKES, f("county_baxter", "alt"), f("county_camden", "alt")],
            callouts=[call(-96.6, 36.2, "4.6 TIMES", "BAXTER COUNTY", "teal"), call(-96.6, 38.3, "3.4 TIMES", "CAMDEN COUNTY", "teal")], arrows=[arrow((-95.1, 38.3), (-93.2, 38.05), "alt", None, 0.08)])),
  ph("The water drove out", "sailboat", "The Lake of the Ozarks, 1973"))
P("P29",
  satm(0, {"view": near(-90.55, 36.9, 10.5), "living": living(1950, 1980)}, step("That was around 1960,", year=1962), step("within about three years.", year=1980)),
  ph("Next to Branson, another", "tablerock", None),
  ph("and the town got", "show", "A Branson dinner show in 2014"),
  satm("that western edge, in", v(near(-93.95, 36.3, 1.5), highlight=[f("county_benton", "alt", False)]),
       step("two brothers opened a", highlight=[f("county_benton", "alt", False)], places=[pin("Rogers", *ROGERS)], callouts=[call(-93.48, 36.3, "1962", "THE FIRST WALMART", "gold")])),
  ph("Their name was Walton,", "walton", "The Walton family's old store in Bentonville"),
  stat("No company on Earth", "2.1 MILLION", "people work for Walmart, more than for any other company", "Walmart"),
  satm("So that is what", v(near(-91.7, 37.05, 11.4), highlight=[REG]), step("The middle got some", highlight=[REG, CORE])))
P("P30", ph(0, "norfork_dam", None), ph("why did nobody ever", "ferry", "Powder Mill Ferry on the Current River, an old postcard"), ask=("why did nobody ever", "Why did nobody build a lake here?"))
# ================================================================== 7. The Lake That Never Came
RIV = json.loads((HERE / "geo" / "river_dam.json").read_text(encoding="utf-8"))
DAM = pin("Blair Creek", *BLAIR)
LAKEB = f("blair_lake", "blue")
P("P31",
  satm(0, v(near(-91.3, 37.21, 0.66), routes=[way(RIV, "CURRENT RIVER", "blue", 2.4)]),
       step("and right here, at", places=[DAM], routes=[way(RIV, "CURRENT RIVER", "blue", 2.4)]),
       step("a hundred and seven", places=[DAM], routes=[way(RIV, "CURRENT RIVER", "blue", 2.4)], callouts=[call(-91.08, 37.27, "107 FEET", "THE PLANNED DAM", "red")]),
       step("An even bigger one", clear=True, view=near(-91.15, 37.03, 2.05), places=[DAM, DONIPHAN], routes=[way(RIVER, "", "blue", 1.4)])),
  satm("Everything that you see", {"view": near(-91.31, 37.205, 0.54)},
       step("along these banks would", highlight=[LAKEB]),
       step("on the bottom of", highlight=[LAKEB], callouts=[call(-91.16, 37.30, "THE LAKE", "OUR CALCULATION, USGS HEIGHTS", "blue")])),
  ph("Then the Second World", "onsr_creek", None))
P("P32",
  satm(0, v(near(-84.2, 38.2, 15.5), places=[pin("Washington", -77.0369, 38.9072)]),
       step("and he spoke out", places=[pin("Washington", -77.0369, 38.9072)], arrows=[arrow((-77.9, 38.85), (-90.7, 37.3), "red", "AGAINST THE DAM", 0.12)])),
  ph("He knew what would", "onsr_boats", None),
  satm("In 1950, the plan", {"view": near(-91.22, 37.16, 1.1), "highlight": [LAKEB]},
       step("was dropped, and in", clear=True, routes=[way(RIV, "", "blue", 1.4)], callouts=[call(-90.96, 37.33, "DROPPED", "1950", "red")]),
       step("Congress put the river", clear=True, view=near(-91.15, 37.12, 1.5), highlight=[f("riverways", "accent")], callouts=[call(-90.68, 37.33, "1964", "UNDER PROTECTION")])),
  ph("Eight years later, the", "bigbluff", "The Buffalo River, Arkansas"))
P("P33",
  ph(0, "junction", "Where the Jacks Fork meets the Current River", now={"lon": -91.2775, "lat": 37.19, "span": 0.08, "then": "POSTCARD", "label": "STILL A RIVER", "at": "and it is true,"}),
  satm("and many of the", v(near(-91.1735, 37.1815, 0.075), date=A22, places=[OWLS, CURRENT])),
  ph("Along the Buffalo, families", "erbie_before", "The old church of Erbie, on the Buffalo River"),
  over(stat("were allowed to stay", "25 YEARS", "how long some families could stay on", "Encyclopedia of Arkansas"), "erbie_after"))
P("P34",
  satm(0, v(near(-93.403, 35.978, 0.13), date=A22, places=[BUFFALO]),
       step("Boxley Valley was full", view=near(-93.403, 35.968, 0.085), date=A22, places=[BUFFALO, BOXLEY])),
  ph("and with so many", "boxley_mill_1959", "The mill of Boxley Valley, 1959"),
  satm("So from 1983 on,", v(near(-93.396, 35.951, 0.075), date=A22, places=[BOXLEY_S]),
       step("It began to sell", view=near(-93.396, 35.949, 0.05), date=A22, places=[BOXLEY_S], callouts=[call(-93.396, 35.9585, "SOLD BACK", "FROM 1983 ON", "gold")])),
  ph("If you drive through", "boxley_mill", "The same mill today"),
  ph("something much bigger comes", "elk_field", None))
# ================================================================== 8. Catfish for Elk
WEST = near(-99.4, 37.6, 18.0)
BUFFALO = pin("Buffalo River", -93.15, 36.0)
P("P35",
  ph(0, "elk_hero", None),
  ph("The last wild ones", "buffalo_fall", None),
  satm("But a man named", v(WEST, places=[BUFFALO]),
       step("he liked to hunt", places=[BUFFALO], arrows=[arrow((-94.2, 36.25), (-105.5, 38.7), "accent", "ELK HUNTS", -0.12)])),
  board("So in 1981, a", ("elk_colorado", "COLORADO SENDS ELK"), ("harvest", "ARKANSAS PAYS IN FISH", "and Arkansas would pay")),
  satm("Jones and his friends", v(near(-99.3, 37.7, 18.6), places=[BUFFALO], routes=[way([(-93.15, 36.0), (-97.3, 37.4), (-101.5, 38.1), (-106.3, 38.9)], "", "accent", 3.4)]),
       step("a hundred and twelve", places=[BUFFALO], callouts=[call(-97.2, 35.0, "112 ELK", "1981 TO 1985", "gold")])),
  over(stat("Now there are about", "ABOUT 450", "elk in Arkansas", "Arkansas Game and Fish Commission"), "elk_winter"),
  ph("evenings, the cars line", "sunrise", None))
P("P36",
  satm(0, {"layer": "night", "view": near(-87.4, 37.2, 11.5)}, step("from Kentucky, after a", layer="night", routes=[way([(-83.7, 36.8), (-86.6, 36.95), (-88.9, 36.95), (-91.15, 37.06)], "TWELVE HOURS", "accent", 4.0)])),
  satm("And when the state", {"layer": "day", "view": near(-91.1, 37.1, 3.1), "highlight": [CORE]},
       step("it chose a piece", highlight=[f("county_shannon", "accent", False), f("county_carter", "accent", False), f("county_reynolds", "accent", False)])),
  ph("The forest has closed", "lake_forest", None),
  over(stat("deer in Missouri have", "1,000,000+", "deer in Missouri today", "Missouri Department of Conservation"), "deer_fog"),
  board("So the woods are", ("pine_rocky", "THE WOODS"), ("deer", "THE DEER", "the deer are back,"), ("boxley_elk", "THE ELK", "and now even the"), leave=None),
  satm("Most of the people", v(near(-91.9, 36.75, 6.8), highlight=[CORE], callouts=[call(-94.3, 37.6, "40,701", "FEWER THAN IN 1900", "red")])))
P("P37",
  over(stat(0, "1 MILLION+", "visits a year to the park on the Current River", "National Park Service"), "onsr_creek"),
  board("People rent a canoe,", ("onsr_boats", "A CANOE"), ("echo", "A GRAVEL BAR", "they sleep on a")),
  satm("under more stars than", {"layer": "night", "view": near(-91.6, 37.2, 7.4)},
       step("and on Sunday evening,", layer="night", arrows=[arrow((-91.2, 37.3), (-90.5, 38.4), "accent", None, 0.12), arrow((-91.6, 37.15), (-93.1, 37.2), "accent", None, 0.12), arrow((-91.6, 36.95), (-93.9, 36.35), "accent", None, 0.12)])))
M1, M2, M3 = ic("war", -91.19, 36.74, "conflict", "red"), ic("mill", -90.82, 36.83, "factory", "red"), ic("fire", -91.45, 37.25, "fire", "red")
W1, W2, W3 = ic("Rogers", *ROGERS, "money", "gold"), ic("Branson", *BRANSON, "money", "gold"), ic("Lake", *LAKE, "money", "gold")
P("P38",
  satm(0, v(near(-92.0, 36.9, 9.9), highlight=[REGQ, CORE]),
       step("A war took the", places=[M1]),
       step("and a company took", places=[M1, M2]),
       step("The fires and the", places=[M1, M2, M3]),
       step("and then the government", highlight=[FMO, FAR]),
       step("the work was waiting", clear=["highlight"], highlight=[REGQ], places=[W1, W2, W3], callouts=[call(-96.0, 37.6, "THE WORK", "OUT AT THE EDGE", "gold")])),
  ph("Any one of them", "crag", None))
P("P39",
  chart(0, "People in the eleven counties", "", [(str(y), t) for y, t in zip(YEARS, TOTAL) if y >= 1970], CEN, highlight=4, kind="line",
        reveal=["After 1970, people were", "coming back, and by", "by 2010, the middle", "had almost thirty thousand", "it lost eighteen thousand", "of them again."]),
  satm("So if you had", v(near(-91.9, 36.85, 9.3), highlight=[REG]),
       step("with the lakes and", highlight=[REG], places=[W1, W2, W3]),
       step("or in here, with", highlight=[REG, CORE], places=[W1, W2, W3])),
  ask=("So if you had", "Out at the edge, or in the middle?"))
P("P40",
  satm(0, v(near(-106.1, 34.4, 9.5), highlight=["New Mexico@red"])),
  ph("it was done with", "catron", "Thomas Benton Catron, lawyer and landowner"),
  satm("And next Sunday, we", v(near(-80.7, 38.8, 10.0), highlight=["West Virginia@accent"])))
if __import__("helpers").MISSING:
    raise SystemExit(f"pictures without an entry in picks.json: {sorted(set(__import__('helpers').MISSING))}")
