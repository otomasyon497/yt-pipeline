"""STAGE 2 of salton-sea: hand-placed shots per paragraph key (written 2026-12-21, as mojave-desert).

Imported by build_script.py. Every shot shows what is being said at that moment; a picture from another year or place says so
in its caption. Lines start AND end inside the frame (line(..., on=VIEW)). Views stay under 25 degrees (render-speed rule);
the night map is followed by a non-map shot. Regions: geo/make_regions.py; numbers: research.md and data/*.py.
Photos: Wikimedia Commons, public domain (NARA, LOC/Highsmith, CHS, FEMA, NASA, USFWS) or CC BY / CC0 (media/picks.md).
"""
import json
import math
import re
from pathlib import Path

from shapely.geometry import LineString, box

from helpers import P, chart, fresh, m, near, photo, place, stat, step, v  # noqa: F401

HERE = Path(__file__).parent

# ------------------------------------------------------------------ photos (media/picks.md holds the full Commons titles)
_PICKS = [ln.split(" | ")[0].strip() for ln in (HERE / "media" / "picks.md").read_text(encoding="utf-8").splitlines()
          if ln.startswith("File:")]


def pick(prefix):
    hits = [t for t in _PICKS if t[5:].startswith(prefix)]
    if len(hits) != 1:
        raise SystemExit(f"pick({prefix!r}): {len(hits)} matches")
    return hits[0]


PH_BOMSUN = pick("Bombay Beach at Sunset")
PH_BOMTRAIL = pick("BombayBeach2008")
PH_BOMBOAT = pick("Bombay boat")
PH_PILLARS = pick("Nature conquers")
PH_BOMMUD = pick("FEMA - 43179")
PH_SCITY1 = pick("Shoreline - panoramio - kallahar")
PH_SCITY5 = pick("Salton Sea pano 1")
PH_SCSHORE = pick("Salton Sea Alkali Flats")
PH_OLDEDGE = pick("Old edge of the prehistoric")
PH_BREAK = pick("Canal congested")
PH_SALTWORKS = pick("The Salt Works on the Salton")
PH_SALTCRUST = pick("View of the Salton Sea showing salt")
PH_FIELDS = pick("California - Imperial Valley & Salton - NARA")
PH_FISH = pick("Brown Pelicans at Salton Sea")
PH_DITCH = pick("Salton Sea ditch")
PH_PEL1910 = pick("Pelicans at the Salton Sea, California, ca.1910")
PH_PELWHITE = pick("Salton Sea National Wildlife Refuge (30845283284)")
PH_SEAPLANE = pick("Sounding in Salton Sea")
PH_SALVATION = pick("Salvation Mountain is an art installation")
PH_YC2018 = pick("North Shore Yacht Club.jpg")
PH_YC2018B = pick("North Shore Yacht Club 1.jpg")
PH_GEO = pick("J.M. Leathers")
PH_MUD = pick("Salton Sea mud volcano.jpg")
PH_DUST = pick("Dust to dust")
PH_LANDSAT = pick("The Imperial Valley as seen by Landsat 8")
PH_CLUB2009 = pick("Salton Sea Yacht Club Ruins")  # 33.5196, -115.9379 = the North Shore yacht club, before its repair
PH_AIR2016 = pick("Salton Sea from Air in 2016 02")
PH_VENT = pick("Carbon dioxide vent at Salton Sea")
PH_EV = pick("Tesla electric car recharging in Los Angeles")

# ------------------------------------------------------------------ views
WIDE = near(-115.85, 33.2, 2.5)          # Palm Springs to Mexicali, the lake in the middle
NIGHT = near(-115.85, 33.2, 2.6)
LAKEV = near(-115.83, 33.32, 0.95)       # the whole lake
STORMV = near(-114.9, 29.85, 20.9)        # Baja California to the lake: Kathleen's way in, 1976
STORML = near(-114.9, 30.6, 15.2)        # ...the part its line is drawn in
TOWNV = near(-115.9, 33.29, 1.78)       # the lake and its two flooded towns
DRAINV = near(-115.72, 33.0, 2.4)      # the lake and the two rivers that bring it farm water
RISEV = near(-115.76, 33.24, 1.95)
DRAINL = near(-115.6, 32.92, 1.45)      # ...the part of the two rivers that is drawn
MUDW = near(-115.555, 33.262, 0.2)       # Niland and the mud spring, from the air
MUDV = near(-115.5776, 33.2846, 0.0128)  # the mud spring, the railroad and State Route 111 (aerial, 2016 and 2024)
MUDL = near(-115.5776, 33.2846, 0.0092)  # ...the part of it the two lines are drawn in (ends well inside the frame)
DESHV = near(-116.0365, 33.4042, 0.045)  # Desert Shores: its dry marina canals and the houses beside them (aerial, 2024)
SHOREV = near(-115.85, 33.38, 0.75)      # the shore towns
GAUGEV = near(-115.75, 33.2, 0.6)        # south end, Westmorland
FLATV = near(-115.66, 33.19, 0.3)        # south-east shore flats, 2019 vs 2025
BASINV = near(-115.9, 33.15, 2.2)        # the basin on the relief
RIVV = near(-115.2, 32.9, 1.9)           # the 1905 break to the lake
MEXV = near(-115.58, 32.9, 1.0)          # Mexicali, the New River, the lake's south end
IVV = near(-115.55, 32.95, 0.95)         # Imperial Valley farms
COACHV = near(-116.15, 33.62, 0.7)       # Coachella Valley
SOCALV = near(-117.0, 33.3, 3.4)         # Los Angeles, San Diego and the lake
WENV = near(-115.3, 37.1, 14.5)          # Wendover, Utah, to the Salton Sea
SLABV = near(-115.47, 33.258, 0.22)      # Slab City and Salvation Mountain
SCV = near(-115.97, 33.3, 0.38)          # Salton City's street grid
NSV = near(-115.925, 33.52, 0.22)        # North Shore
AACV = near(-115.0, 32.75, 1.5)          # the All-American Canal
SCHV = near(-115.69, 33.11, 0.4)         # the new ponds at the south end
GEOV = near(-115.6, 33.17, 0.26)         # the geothermal plants

REG = "file:region.geojson@blue"
REGR = "file:region.geojson@red"
REGN = "file:region.geojson@neutral"
SHORE = [f"file:place_{n}.geojson@red" for n in ("salton_city", "bombay_beach", "desert_shores", "salton_sea_beach",
                                                  "north_shore")]
SHORE4 = [x for x in SHORE if "salton_sea_beach" not in x]  # in wide views its name lay across the lake
NILC = "file:place_niland.geojson@red"
EAST = [f"file:place_{n}.geojson@red" for n in ("bombay_beach", "north_shore")]
WEST = [f"file:place_{n}.geojson@red" for n in ("desert_shores", "salton_sea_beach")]
BOMC = "file:place_bombay_beach.geojson@red"
SCC = "file:place_salton_city.geojson@red"
VALLEY = [f"file:place_{n}.geojson@accent" for n in ("indio", "coachella", "palm_springs", "el_centro", "brawley",
                                                      "calexico", "imperial")]
VALLEY6 = [x for x in VALLEY if "coachella" not in x]  # wide views: Coachella and Indio touch, one name for the two
IMPCO = "file:county_imperial.geojson@neutral"
RIVCO = "file:county_riverside.geojson@neutral"


def pin(name, lon, lat, label=None):
    return place(name, lon, lat, label, "pin")


def town(p):
    """The same place with its name on a free side: a pin's name stands above its point, across whatever line is there."""
    return {**p, "kind": "city"}


# ------------------------------------------------------------------ places (Wikipedia coordinates)
LA = place("Los Angeles", -118.2437, 34.0522, "Los Angeles", "city")
SD = place("San Diego", -117.1611, 32.7157, "San Diego", "city")
MEXICALI = place("Mexicali", -115.4545, 32.6245, "Mexicali", "city")
PALMS = place("Palm Springs", -116.5453, 33.8303, "Palm Springs", "city")
BOMBAY = pin("Bombay Beach", -115.7294, 33.3511)
SALTONC = pin("Salton City", -115.9561, 33.2986)
DSHORES = pin("Desert Shores", -116.0378, 33.4042)
NSHORE = pin("North Shore", -115.9256, 33.5214)
NILAND = pin("Niland", -115.5186, 33.24)
WESTM = pin("Westmorland", -115.6214, 33.0372)
INDIO = pin("Indio", -116.2156, 33.7206)
COACH = pin("Coachella", -116.1739, 33.6803)
IMPERIAL = pin("Imperial", -115.5694, 32.8476)
ELC = pin("El Centro", -115.5631, 32.792)
BRAWLEY = pin("Brawley", -115.5303, 32.9787)
CALEX = pin("Calexico", -115.4989, 32.6789)
YUMA = pin("Yuma", -114.6277, 32.6927)
WENDOVER = pin("Wendover, Utah", -114.0367, 40.7369)
SLAB = pin("Slab City", -115.4664, 33.2592)
SALVM = pin("Salvation Mountain", -115.4729, 33.2542)
GAUGE = pin("Westmorland gauge", -115.6731, 33.1538)  # USGS 10254005 (NWIS site file)
MUDSP = pin("Mud spring", -115.57692, 33.28499)  # Niland Geyser, its place before it moved (Lynch & Hudnut 2008, W9)
MUD16_AT, MUD24_AT = (-115.57693, 33.28494), (-115.57801, 33.28435)  # centre of the mud pool, aerial photos (393 ft apart)
MUD16 = pin("Mud spring, 2016", *MUD16_AT)
MUD24 = pin("2024", *MUD24_AT)
VALI = place("Imperial Valley", -115.5, 32.93, "Imperial Valley", "label")
VALC = place("Coachella Valley", -116.27, 33.72, "Coachella Valley", "label")


def call(lon, lat, value, label=None, **kw):
    return {"where": [lon, lat], "value": value, **({"label": label} if label else {}), **kw}


def arrow(a, b, color="blue", label=None, bend=0.2):
    return {"from": list(a), "to": list(b), "color": color, "bend": bend, **({"label": label} if label else {})}


def satm(at, *steps, **kw):
    s = m(at, *steps, **kw)
    s["map"]["satellite"] = True
    return s


# Rivers and canals: their real courses from USGS NHD (geo/make_lines.py); "new", "alamo", "aac" and "colorado". Hand-traced before
# 2026-12-22: the New River ran 9 km west of Brawley (really 2) and the Alamo through the town (really 6 km east).
RIVERS = json.loads((HERE / "geo" / "lines.json").read_text(encoding="utf-8"))
LINES = {
    **RIVERS,
    # 1905: from the canal cut below Yuma west through Mexico (approximate), then down the New River to the lake. Drawn whole:
    # cut to its view it began in the middle of Mexico, not at the Colorado.
    "flood": [[-114.75, 32.71], [-114.95, 32.56], [-115.3, 32.55], *RIVERS["new"]],
    # Kathleen, Sept 9-11, 1976: NHC best track (HURDAT2, public domain), as far as the lake
    "kathleen": [[-113.3, 23.0], [-114.0, 25.0], [-114.8, 27.5], [-115.5, 30.0], [-115.9, 31.3], [-116.0, 32.5], [-116.03, 33.3]],
    # US Census TIGER/Line (public domain) beside the mud spring near Niland
    # Traced on the 2024 aerial photo (the Census lines run 40 m beside the tracks, and the highway was moved in 2020).
    "rail": [[-115.58009, 33.28754], [-115.57967, 33.28699], [-115.57923, 33.28645], [-115.57875, 33.28591], [-115.57827, 33.28536], [-115.57773, 33.28482], [-115.57755, 33.2846], [-115.57719, 33.2842], [-115.57677, 33.28373], [-115.57638, 33.28318], [-115.57604, 33.28264], [-115.57572, 33.2821], [-115.57541, 33.28168]],
    "sr111": [[-115.58079, 33.28754], [-115.5804, 33.28699], [-115.58006, 33.28645], [-115.57978, 33.28591], [-115.57947, 33.28536], [-115.57908, 33.28482], [-115.5789, 33.2846], [-115.57866, 33.28427], [-115.57823, 33.28373], [-115.57779, 33.28318], [-115.5774, 33.28264], [-115.57699, 33.2821], [-115.57658, 33.28166]],
}


def line(name, label="", color="accent", seconds=3.0, on=None):
    """on = the step's view: the line is cut INSIDE the frame, so both its start and its end show (user, 2026-12-18)."""
    q = LINES[name]
    d = {"mode": "line", "label": label, "color": color, "seconds": seconds}
    if on:
        half = (on["span"] * 0.5 * 0.84, on["span"] * 0.5625 * math.cos(math.radians(on["lat"])) * 0.5 * 0.78)
        safe = box(on["lon"] - half[0], on["lat"] - half[1], on["lon"] + half[0], on["lat"] + half[1])
        if name in ("new", "alamo"):  # these end at the lake, which is always in the frame: only the far end is cut
            safe = safe.union(LineString(q[-2:]).buffer(0.02)).envelope
        cut = LineString(q).intersection(safe)
        part = max(getattr(cut, "geoms", [cut]), key=lambda g: g.length)
        if part.is_empty:
            raise SystemExit(f"line {name}: nothing inside the view")
        q = [[round(x, 4), round(y, 4)] for x, y in part.coords]
    return {"from": q[0], "via": q[1:-1], "to": q[-1], **d}


# USGS gauge 10254005, yearly means (data/level.py -> data/level_out.txt)
LEVEL = {int(a): float(b) for a, b in re.findall(r"^(\d{4}) mean (-?\d+\.\d+)",
                                                 (HERE / "data" / "level_out.txt").read_text(encoding="utf-8"), re.M)}
LEVEL_YEARS = [1995, 2000, 2003, 2006, 2009, 2012, 2015, 2018, 2021, 2025]

_LK = [near(-115.83, 33.32, 1.75), near(-115.9, 33.26, 1.9), near(-115.76, 33.38, 2.0), near(-115.8, 33.22, 2.1),
       near(-115.95, 33.34, 1.85), near(-115.7, 33.3, 2.2), near(-115.86, 33.42, 2.05), near(-115.78, 33.28, 2.3),
       near(-115.92, 33.2, 2.15), near(-115.74, 33.36, 1.95), near(-115.88, 33.3, 2.4), near(-115.81, 33.4, 2.25)]
_BS = [near(-115.9, 33.15, 2.6), near(-115.8, 33.25, 2.8), near(-116.0, 33.2, 3.0), near(-115.85, 33.1, 3.2)]
_n = {"lk": 0, "bs": 0}


def LK():
    _n["lk"] += 1
    return _LK[(_n["lk"] - 1) % len(_LK)]


def BS():
    _n["bs"] += 1
    return _BS[(_n["bs"] - 1) % len(_BS)]


# ================================================================== Hook
P("P0",
  # 2026-12-22, user: a 0.24-degree relief close-up opened the video as a green blur. Now the town itself, then the lake.
  photo(0, PH_BOMTRAIL, "Bombay Beach, 2008", crop=(0.06, 0.0, 0.87, 1.0)),
  m("Bombay Beach under water", v(LAKEV, highlight=[REG], places=[BOMBAY]),
    step("But today the lake", view=LAKEV, places=[BOMBAY],
         callouts=[call(-116.13, 33.24, "-15 FT", "LAKE LEVEL SINCE 2003", color="red")])),
  m("Look south on the", v(near(-115.85, 33.13, 3.7), highlight=[REG], places=[MEXICALI]),
    step("over a million live", places=[MEXICALI],
         callouts=[call(-115.1, 32.75, "1,049,792", "MEXICALI, 2020", color="gold")]),
    step("Around this whole lake", highlight=[REGR] + [f"{x}:quiet" for x in SHORE + [NILC]], places=[MEXICALI],  # no town names: one number
         callouts=[call(-115.1, 32.75, "1,049,792", "MEXICALI, 2020", color="gold"),
                   call(-116.5, 33.0, "~10,000", "AROUND THE LAKE", color="red")]), cut=False))
P("P1",
  m(0, v(NIGHT, layer="night", highlight=[]),
    step("Palm Springs and the", layer="night", places=[PALMS]),
    step("Mexicali and the Imperial", layer="night", places=[PALMS, MEXICALI]),
    step("and in between lies", layer="night", highlight=[REGR])))
P("P2",
  photo(0, PH_SEAPLANE, "Sounding the lake for a seaplane landing site, 1942", year=1942),
  photo("but the first reason", PH_BOMSUN, "Bombay Beach at sunset"))

# ================================================================== 1. The Shore That Will Not Stay Put
P("P3",
  satm(0, v(near(-115.725, 33.345, 0.27), places=[BOMBAY])),
  photo("Walk to the end", PH_PILLARS, "Bombay Beach, 2017",
        now={"lon": -115.7294, "lat": 33.3511, "span": 0.05, "at": "Between the last houses", "then": "2017",
             "label": "BOMBAY BEACH"}))
P("P3b",
  m(0, v(SHOREV, highlight=[REGN] + EAST),
    step("Desert Shores and Salton", highlight=WEST,
         callouts=[call(-116.2, 33.21, "1,636", "DESERT SHORES + SALTON SEA BEACH", color="red")]),
    step("and Salton City, the", highlight=[SCC],
         callouts=[call(-116.2, 33.21, "5,155", "SALTON CITY, 2020", color="red")]),
    step("Add them all up,",
         callouts=[call(-116.2, 33.21, "10,607", "ALL SHORE TOWNS, 2020", color="red")])))
P("P4",
  m(0, v(STORMV, highlight=[REG]),
    step("In September 1976, Tropical", view=STORMV,
         routes=[line("kathleen", "Kathleen, September 1976", "red", 2.4, on=STORML)])),
  m("on the desert, and", v(TOWNV, highlight=[REG]),
    step("Bombay Beach and Salton", view=TOWNV, highlight=[BOMC, SCC]),
    step("A year later, Tropical", view=TOWNV,
         callouts=[call(-115.05, 33.12, "DOREEN", "TROPICAL STORM, AUGUST 1977", color="blue")]),
    step("the farm drains and", view=DRAINV, routes=[line("new", "New River", "blue", 2.0, on=DRAINL),
                                                     line("alamo", "Alamo River", "blue", 2.0, on=DRAINL)]), cut=False),
  photo("Marinas, motels and beach", PH_CLUB2009, "North Shore Yacht Club, c. 2009", crop=(0.0, 0.0, 0.593, 1.0)))
P("P5",
  m(0, v(RISEV, highlight=[REG]),
    step("The gauge near Westmorland,", view=GAUGEV, places=[GAUGE]),
    step("recorded its highest level", view=GAUGEV, places=[GAUGE],
         callouts=[call(-115.544, 33.145, "-226.6 FT", "THIS GAUGE'S HIGHEST, APRIL 1995", color="gold")])),
  chart("Then the water turned", "Lake surface, yearly average, feet (sea level = 0)", "",
        [[str(y), round(LEVEL[y], 1)] for y in LEVEL_YEARS], "USGS gauge 10254005", kind="line", highlight=0,
        reveal=["turned around, and", "since 2003 it", "has dropped about", "fifteen feet, and", "and it has fallen",
                "almost twice as", "fast since 2018", "2018 as it", "as it did"]))
P("P6",
  satm(0, {"view": FLATV, "compare": {"before": "2019-04-01/2019-06-15", "after": "2025-04-01/2025-06-15",
                                       "label_before": "SPRING 2019", "label_after": "SPRING 2025", "seconds": 3.0}}),
  photo("and the state counts", PH_SALTCRUST, "Salt crust on the old lake bed (photo c. 1900s)"))
P("P7",
  photo(0, PH_BOMMUD, "Mud in Bombay Beach after a storm, 2010 (FEMA)"),
  m("A town can live", v(LK(), highlight=[REGR])),
  m("And to understand why", v(BS(), highlight=[REG])),
  ask=("A town can live", "Could you live by a shore that moves this much?"))

# ================================================================== 2. An Accident With a Job
P("P8",
  {"type": "terrain3d", "at": 0, "terrain3d": {
      "center": [-115.9, 33.3], "size_km": 120, "exaggerate": 1.6, "heading_deg": 330, "orbit_deg": 20, "tilt_deg": 45,
      "title": "The Salton basin, below sea level"}},
  photo("The last big lake,", PH_OLDEDGE, "The old shoreline of Lake Cahuilla, c. 1903"))
P("P9",
  m(0, v(RIVV, highlight=[REGN], places=[town(YUMA)], routes=[line("colorado", "Colorado River", "blue", 2.0, on=RIVV)])),
  m("In 1905 a series", v(RIVV, highlight=[REGN], places=[town(YUMA), MEXICALI],
                          routes=[line("flood", "1905: the river turns north", "blue", 3.5)]), year=1905))
P("P10",
  photo(0, PH_BREAK, "The canal flooded by the Colorado River, c. 1905"),
  m("In early 1907, the", v(LK(), highlight=[REG],
                            callouts=[call(-115.45, 33.55, "-197 FT", "LAKE SURFACE, 1907", color="blue")])))
P("P10b",
  photo(0, PH_SALTWORKS, "The salt works on the basin floor, before the flood"),
  m("So did land of", v(LK(), highlight=[REG], places=[pin("Torres Martinez", -116.03, 33.56)],
                        callouts=[call(-116.35, 33.2, "9,000 ACRES", "OF 12,000 UNDER WATER, 1909", color="red")])))
P("P11",
  m(0, v(fresh(IVV), highlight=[REG], places=[town(BRAWLEY), town(ELC)])),
  m("drained downhill, through the", v(IVV, highlight=[REG], places=[town(BRAWLEY), town(ELC)],
                                       routes=[line("new", "New River", "blue", 2.5, on=IVV),
                                               line("alamo", "Alamo River", "blue", 2.5, on=IVV)])),
  photo("The company that had", PH_FIELDS, "The Imperial Valley and the Salton Sea from the air (1917-64)"))
P("P11b",
  m(0, v(MEXV, highlight=[REGN], places=[MEXICALI, town(CALEX)], routes=[line("new", "New River", "red", 3.0, on=MEXV)])),
  satm("The cleanup has taken", v(near(-115.5, 32.665, 0.4), places=[CALEX])))
P("P12",
  stat(0, "1924 & 1928", "the land under the lake set aside as a permanent drainage reservoir",
       "Public Water Reserve Orders 90 and 114 (Reclamation chronology)"),
  m("set aside the land", v(near(-115.86, 33.28, 1.6), highlight=[REGR]),
    step("for the farms of", places=[VALI, VALC])),
  m("And in 1968, a", v(LK(), highlight=[REGR], places=[VALI, VALC]), year=1968, cut=False))
P("P13",
  m(0, v(BS(), highlight=[REG],
         arrows=[arrow((-115.5, 32.75), (-115.65, 33.15), "blue", "FARM RUNOFF"),
                 arrow((-116.2, 33.7), (-116.05, 33.5), "blue")])))

# ================================================================== 3. Heat, Salt and a Smell
P("P14",
  m(0, v(SOCALV, highlight=[REG], places=[LA, SD, IMPERIAL]),
    step("The Imperial Valley gets", callouts=[call(-115.4, 32.5, "2.4 IN", "RAIN A YEAR, IMPERIAL", color="red")]),
    step("against about fourteen in", callouts=[call(-115.4, 32.5, "2.4 IN", "RAIN A YEAR, IMPERIAL", color="red"),
                                                call(-118.4, 33.5, "14.3 IN", "LOS ANGELES", color="blue")]),
    step("and over the whole", callouts=[call(-115.4, 32.5, "89.8 °F", "AVERAGE DAILY HIGH, BRAWLEY", color="red"),
                                         call(-118.4, 33.5, "74.8 °F", "LOS ANGELES", color="blue")])))
P("P15",
  photo(0, PH_SCSHORE, "Alkali flats on the shore"),
  m("because the Salton Sea", v(BS(), highlight=[REGR])))
P("P16",
  chart(0, "Salt in the water, grams per litre", "",
        [["Ocean", 35], ["1974", 38], ["1995", 45], ["2015", 57], ["2025", 82]],
        "Reclamation 2016; California Natural Resources Agency 2026 (82-90 g/L, Dec 2025)", highlight=4,
        reveal=["and in December 2025"]))
P("P17",
  photo(0, PH_PEL1910, "Pelicans on the young lake, c. 1910"),
  stat("But one species after", "Tilapia", "the last fish still living in the lake", "Reclamation chronology"))
P("P18",
  photo(0, PH_FISH, "Brown pelicans at the Salton Sea"),
  stat("Two years later, in", "7.6 million", "fish dead in a single August, 1998", "Reclamation chronology"))
P("P18b",
  m(0, v(near(-118.5, 37.0, 12.0), highlight=[REGR], places=[LA, SD]),
    step("so birds travelling the", arrows=[arrow((-121.5, 42.5), (-116.2, 33.6), "blue", "PACIFIC FLYWAY", 0.15)])),
  photo("A refuge was set", PH_PELWHITE, "The wildlife refuge on the south shore, 2016"))
P("P19",
  m(0, v(SOCALV, highlight=[REG], places=[LA],
         arrows=[arrow((-115.85, 33.35), (-118.1, 34.0), "red", "THE SMELL, SEPTEMBER 2012", 0.15)]), year=2012),
  photo("Imagine selling a lakefront", PH_SCITY5, "The shore at Salton City, 2014"),
  ask=("Imagine selling a lakefront", "Would you buy a lakefront house here?"))

# ================================================================== 4. The Riviera That Came and Went
P("P20",
  photo(0, PH_SEAPLANE, "The Navy sounds the lake for seaplanes, 1942"),
  m("and the Navy flew", v(LK(), highlight=[REG], places=[town(pin("Navy seaplane base", -115.92, 33.18))])))
P("P21",
  m(0, v(WENV, highlight=[REGR], places=[WENDOVER],
         routes=[{"from": [WENDOVER["lon"], WENDOVER["lat"]], "via": [], "to": [-115.83, 33.32], "mode": "air",
                  "label": "B-29 practice runs, 1944-45", "color": "red", "seconds": 3.0}]), year=1944),
  stat("On the sixth of", "August 6, 1945", "Tibbets and the Enola Gay drop the first atomic bomb", "US Air Force history"),
  m("The Navy kept dropping", v(LK(), highlight=[REG], places=[town(pin("Salton Sea Test Base", -115.92, 33.18))])))
P("P21b",
  m(0, v(BS(), highlight=[REGN], places=[town(SLAB)])),
  satm("When the camp was", v(SLABV, places=[SLAB, town(SALVM)])),
  photo("It is called Slab", PH_SALVATION, "Salvation Mountain at the gate of Slab City", from_map=[-115.4729, 33.2542]))
P("P22",
  m(0, v(LK(), highlight=[REG], places=[pin("State park", -115.92, 33.5)])),
  photo("and boaters, water-skiers and", PH_YC2018B, "North Shore, where the boats came in (2007)"))
P("P22b",
  photo(0, PH_SCITY1, "The shore at Salton City"))
P("P23",
  satm(0, v(SCV, places=[SALTONC])),
  stat("Newspaper ads in Los", "$1,990", "a lot in Salton City, ten percent down (ad, May 1958)", "Torrance Press, 19 May 1958"),
  stat("and on the opening", "$4.25 million", "sold on the opening weekend, 1958", "company figures, via contemporary press"))
P("P24",
  photo(0, PH_YC2018, "The North Shore Beach and Yacht Club (built 1960), 2007",
        now={"lon": -115.932, "lat": 33.516, "span": 0.06, "at": "opened on the other", "then": "2007", "label": "NORTH SHORE YACHT CLUB"}),
  m("and at the peak,", v(LK(), highlight=[REG] + SHORE4,
                          callouts=[call(-116.35, 33.2, "1.5 MILLION", "VISITORS A YEAR AT THE PEAK", color="gold")])))
P("P25",
  satm(0, v(near(-115.95, 33.31, 0.3), places=[SALTONC])),
  stat("By the 2010 census,", "81 %", "of Salton City's surveyed lots still empty, 2010", "US Census Bureau (via Wikipedia)"))
P("P26",
  m(0, v(SHOREV, highlight=[REGN, SCC],
         callouts=[call(-116.2, 33.25, "5,155", "SALTON CITY, 2020", color="red")])),
  satm("The North Shore yacht", v(NSV, places=[NSHORE])))
P("P26b",
  m(0, v(COACHV, highlight=[REGN] + VALLEY[:3]),
    step("Indio, at the top", callouts=[call(-116.45, 33.45, "89,137", "INDIO, 2020 (49,116 IN 2000)", color="gold")]),
    step("and the city of", callouts=[call(-116.45, 33.45, "41,941", "COACHELLA, 2020 (22,724 IN 2000)", color="gold")])),
  m("To the south, the", v(MEXV, highlight=[REGN, VALLEY[-1]] + [f"{x}:quiet" for x in VALLEY[3:-1]], places=[MEXICALI]),
    step("the little city of", callouts=[call(-115.95, 32.7, "20,263", "IMPERIAL, 2020 (7,560 IN 2000)", color="gold")]),
    step("and across the border", callouts=[call(-115.95, 32.7, "1,049,792", "MEXICALI, 2020 (764,602 IN 2000)",
                                                  color="gold")])))
P("P26c",
  m(0, v(LK(), highlight=[REGN, BOMC, NILC]),
    step("Bombay Beach lost more", callouts=[call(-115.45, 33.55, "231", "BOMBAY BEACH, 2020 (366 IN 2000)", color="red")]),
    step("and Niland, the farm", callouts=[call(-115.45, 33.55, "756", "NILAND, 2020 (1,143 IN 2000)", color="red")])),
  m("The valleys around the", v(fresh(WIDE), highlight=[REGR, BOMC] + VALLEY6)),
  ask=("The valleys around the", "Valley town or lakeshore: where would you live?"))

# ================================================================== 5. The Water Goes to the Coast
P("P27",
  photo(0, PH_LANDSAT, "The Imperial Valley from Landsat 8, April 2023"),
  m("fed by the All-American", v(AACV, highlight=[REGN], places=[town(YUMA), town(CALEX)],
                                 routes=[line("aac", "All-American Canal", "blue", 3.0, on=AACV)]),
    step("Its irrigation district has", highlight=[IMPCO])),
  stat("of Colorado River water", "3.1 million", "acre-feet of Colorado River water a year: the Imperial Irrigation District",
       "QSA / IID"),
  photo("and every drop of", PH_AIR2016, "Farm fields around the Salton Sea, 2016", crop=(0.19, 0.39, 1.0, 0.997)))
P("P28",
  m(0, v(SOCALV, highlight=[REG, IMPCO], places=[SD, LA]), year=2003),
  m("and sell what they", v(SOCALV, highlight=[REG, IMPCO], places=[SD, LA],
                            arrows=[arrow((-115.6, 32.85), (-117.05, 32.75), "blue", "WATER SOLD TO THE COAST", 0.25)])))
P("P29",
  chart(0, "Since 2003, yearly average, feet (sea level = 0)", "",
        [[str(y), round(LEVEL[y], 1)] for y in (2003, 2005, 2007, 2009, 2011, 2013, 2015, 2017, 2021, 2025)],
        "USGS gauge 10254005", kind="line", highlight=0,
        reveal=["extra water to", "for fifteen years.", "That mitigation water", "ended in the", "last days of", "and the gauge",
                "what happened next:", "has been falling", "faster ever since."]))
P("P29b",
  stat(0, "~1 ft a year", "how fast the lake has dropped since 2018 (half a foot before)", "USGS gauge 10254005"),
  stat("and in July 2026", "-244 ft", "the lake surface, July 25, 2026", "USGS gauge 10254005"),
  chart("In 2025, the state", "Water reaching the sea, thousand acre-feet", "",
        [["2023", 987], ["2024", 906], ["2025", 890]], "California Natural Resources Agency, SSMP 2026", highlight=2,
        reveal=["eight hundred and ninety"]))
P("P30",
  satm(0, {"view": fresh(FLATV), "compare": {"before": "2018-06-01/2018-08-15", "after": "2025-06-01/2025-08-15",
                                              "label_before": "SUMMER 2018", "label_after": "SUMMER 2025", "seconds": 3.0}}),
  photo("and when the desert", PH_DUST, "Bombay Beach, 2017", from_map=[-115.7294, 33.3511]))
P("P31",
  m(0, v(LK(), highlight=[REGR] + SHORE4 + [NILC])),
  stat("found that about one", "24 %", "of 722 children had asthma (about 8 % nationally)", "USC-led study, Environmental Research 2024"),
  m("Children living closest to", v(near(-115.86, 33.36, 0.85), highlight=[REG] + SHORE4)))
P("P31b",
  photo(0, PH_DITCH, "Near Salton City, 2014"),
  stat("Its researchers tested nearly", "Nearly 500", "children tested, all about ten years old, 2019 to 2022", "UC Irvine news, 14 Oct 2025"),
  satm("and the harm was", v(DESHV, date="2024-01-01/2024-12-31", places=[DSHORES]), text="Desert Shores, aerial photo, 2024"),
  photo("So the families who", PH_BOMSUN, "Bombay Beach"))
P("P32",
  satm(0, v(SCHV, date="2025-04-01/2025-06-30")),
  stat("at a cost of", "~$0.5 billion", "for about 9,500 acres of shallow ponds", "California Natural Resources Agency, 2026"),
  m("But they protect a", v(LK(), highlight=[REG])))

# ================================================================== Ending: The Heat Under the Lake
P("P33",
  m(0, v(BS(), highlight=[REGN],
         arrows=[arrow((-116.4, 33.9), (-115.75, 33.35), "red", "SAN ANDREAS FAULT", 0.05)])),
  photo("Since 1982, power plants", PH_GEO, "A geothermal power plant on the south shore", from_map=[-115.6, 33.17]))
P("P33b",
  satm(0, v(MUDW, places=[NILAND, MUDSP])),
  photo("a bubbling mud spring", PH_MUD, "A mud volcano near Niland"),
  # The same spot in two aerial photos: the pool crossed under the railroad between 2016 and 2024 (both measured on the photos).
  satm("began to travel around", {"view": MUDV, "places": [MUD16], "compare": {
           "before": "2016-01-01/2016-12-31", "after": "2024-01-01/2024-12-31", "source": "naip",
           "label_before": "2016", "label_after": "2024", "seconds": 2.2}},
       step("creeping across the desert", view=MUDV, places=[MUD24], arrows=[arrow(MUD16_AT, MUD24_AT, "red", None, 0.0)]),
       step("the main railroad line", view=MUDV, routes=[line("rail", "Union Pacific Railroad", "accent", 1.2, on=MUDL)]),
       step("and State Route 111.", view=MUDV, routes=[line("sr111", "Highway 111", "red", 1.2, on=MUDL)],
            callouts=[call(-115.5748, 33.2845, "~400 FT", "MOVED, 2016 TO 2024", color="red")]),
       step("closed the highway for", view=MUDV, callouts=[call(-115.5801, 33.2835, "CLOSED", "FOR TWO WEEKS, 2019", color="red")]),
       step("eleven point seven million", view=MUDV, callouts=[call(-115.5740, 33.2826, "$11.7M", "DETOUR AND CHANNELS", color="gold")])))
P("P34",
  photo(0, PH_EV, "An electric car charging in Los Angeles, 2020"),
  photo("In 2023, a study", PH_VENT, "Gas from below bubbles up by the Salton Sea (USGS, 2004)"),
  stat("estimated that the deposits", "3.4 million t", "lithium in the brine under the lake (estimate)", "Lawrence Berkeley National Laboratory, 2023"),
  stat("enough for more than", "375 million", "electric car batteries", "Lawrence Berkeley National Laboratory, 2023"))
P("P35",
  satm(0, v(near(-115.58, 33.19, 0.32))),
  m("But the first big", v(fresh(AACV), highlight=[REGN], places=[town(YUMA)],
                           routes=[line("colorado", "Colorado River", "blue", 2.0, on=AACV)]), year=2026))
P("P36",
  m(0, v(fresh(RIVV), highlight=[REG], routes=[line("flood", "", "blue", 2.5)])),
  m("The people here live", v(fresh(WIDE), highlight=[REGN] + VALLEY, places=[MEXICALI, PALMS])))
P("P36b",
  satm(0, v(near(-115.735, 33.355, 0.32), places=[BOMBAY])),
  photo("The town did not", PH_PILLARS, "Bombay Beach, 2017", from_map=[-115.7294, 33.3511]))
P("P37",
  m(0, v(LK(), highlight=[REGR] + SHORE)),
  ask=("If lithium did bring", "Would you move to the Salton Sea, or stay away from the dust?"))
