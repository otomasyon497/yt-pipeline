"""STAGE 2 of far-west-texas: hand-placed shots per paragraph key (written 2026-12-19 night, as northern-pennsylvania).

Imported by build_script.py. Every shot shows what is being said at that moment; a picture from another year or place says so
in its caption. Lines start AND end inside the frame (line(..., on=VIEW)); framed prints get their words beside them.
Regions: geo/make_regions.py; lines: geo/make_lines.py; numbers: data/make_population.py and research.md.
Photos: Wikimedia Commons, public domain (Library of Congress Highsmith, NARA DOCUMERICA, LOC Bain) or CC BY / CC0.
"""
import csv
import json
import math
from pathlib import Path

from shapely.geometry import LineString, box

from helpers import P, chart, m, near, photo, place, stat, step, v  # noqa: F401

HERE = Path(__file__).parent

# ------------------------------------------------------------------ views
TXV = near(-99.6, 31.3, 14.5)          # Texas
NIGHT = near(-100.2, 31.0, 13.5)       # Texas at night
REGV = near(-103.75, 30.45, 5.6)       # the eight counties
ELPV = near(-104.9, 31.3, 4.2)         # El Paso County next to the region
LOVV = near(-103.55, 31.55, 1.9)       # Loving and Reeves
BBV = near(-103.45, 29.55, 2.4)        # the Big Bend
RAINV = near(-101.0, 30.2, 10.5)       # Presidio to Alvin (Houston)
ALPMAR = near(-103.85, 30.35, 0.75)    # Marfa and Alpine
FTSV = near(-102.879, 30.888, 0.08)    # Comanche Springs, Fort Stockton
FTSW = near(-102.9, 30.9, 0.6)         # Fort Stockton and its farms
DELLV = near(-105.2, 31.93, 0.45)      # Dell City farms
DELLW = near(-105.85, 31.85, 1.9)      # Dell City to El Paso
TRAILV = near(-103.0, 30.4, 7.5)       # the raiders' trail and the San Antonio-El Paso road
FODV = near(-103.893, 30.599, 0.08)    # Fort Davis
RAILV = near(-104.0, 30.55, 4.6)       # the Sunset Route across the region
MARFAV = near(-104.02, 30.31, 0.08)    # Marfa
PRESV = near(-104.15, 29.95, 1.3)      # Presidio to Marfa
SHAFV = near(-104.305, 29.82, 0.08)    # Shafter
TERLV = near(-103.616, 29.322, 0.08)   # Terlingua
SANDV = near(-102.394, 30.142, 0.08)   # Sanderson
TERRV = near(-102.1, 30.2, 1.6)        # Terrell County
RANCHV = near(-103.0, 30.6, 2.2)       # the ranch country of Pecos and Brewster
PARKV = near(-103.55, 29.45, 2.0)      # the two parks
PERMV = near(-103.2, 31.75, 3.4)       # Delaware Basin: Loving, Reeves, Ward
PECOSV = near(-103.5, 31.42, 0.1)      # the town of Pecos
IRAV = near(-101.9, 30.91, 0.35)       # Iraan and the Yates field
BOQV = near(-102.96, 29.19, 0.25)      # Boquillas crossing (a border view: Sentinel-2 pixel, keep it wide)
BOQW = near(-103.1, 29.3, 0.9)         # the park's river edge
VALV = near(-104.3, 30.5, 0.6)         # Marfa, Valentine and Prada Marfa
MCDV = near(-104.022, 30.68, 0.08)     # McDonald Observatory
DSKY = near(-103.7, 29.9, 4.4)         # dark sky reserve

REG = "file:region8.geojson@red"
REGN = "file:region8.geojson@neutral"
COUNTIES = "file:counties8.geojson@accent"
SCO = "file:sc_over.geojson@blue"
ELP = "file:county_el_paso.geojson@blue"
LOV = "file:county_loving.geojson@red"
LOVB = "file:county_loving.geojson@blue"
HAR = "file:county_harris.geojson@blue"
BIBE = "file:park_bibe.geojson@accent"
BRE, PRE, REE, PEC, TER, HUD = (f"file:county_{n}.geojson@red" for n in ("brewster", "presidio", "reeves", "pecos", "terrell",
                                                                          "hudspeth"))


def grey(h):
    return h.split("@")[0] + "@neutral"


# ------------------------------------------------------------------ places (Wikipedia coordinates)
def pin(name, lon, lat, label=None):
    return place(name, lon, lat, label, "pin")


ELPASO = place("El Paso", -106.4850, 31.7619, "El Paso", "city")
HOUSTON = place("Houston", -95.3698, 29.7604, "Houston", "city")
DALLAS = place("Dallas", -96.7970, 32.7767, "Dallas", "city")
SANANT = place("San Antonio", -98.4936, 29.4241, "San Antonio", "city")
AUSTIN = place("Austin", -97.7431, 30.2672, "Austin", "capital")
MARFA = pin("Marfa", -104.0207, 30.3094)
ALPINE = pin("Alpine", -103.6610, 30.3585)
FTDAVIS = pin("Fort Davis", -103.8941, 30.5882)
PRESIDIO = pin("Presidio", -104.3724, 29.5608)
OJINAGA = pin("Ojinaga", -104.4083, 29.5667)
TERLINGUA = pin("Terlingua", -103.616, 29.322)
SHAFTER = pin("Shafter", -104.3047, 29.8213)
SANDERSON = pin("Sanderson", -102.3941, 30.1424)
FTSTOCKTON = pin("Fort Stockton", -102.8794, 30.8940)
COMSPR = pin("Comanche Springs", -102.877, 30.887)
PECOS = pin("Pecos", -103.4932, 31.4229)
MENTONE = pin("Mentone", -103.5988, 31.7057)
IRAAN = pin("Iraan", -101.8979, 30.9140)
VANHORN = pin("Van Horn", -104.8308, 31.0401)
SIERRAB = pin("Sierra Blanca", -105.3572, 31.1740)
VALENTINE = pin("Valentine", -104.4983, 30.5874)
PRADA = pin("Prada Marfa", -104.5203, 30.6031)
MCDONALD = pin("McDonald Observatory", -104.0225, 30.6797)
DELLCITY = pin("Dell City", -105.2014, 31.9354)
BOQUILLAS = pin("Boquillas", -102.9542, 29.1853)
ALVIN = pin("Alvin", -95.2441, 29.4238)
JUNCTION = pin("Pecos River bridge", -101.45, 29.78, "Rails joined, 1883")


def call(lon, lat, value, label=None, **kw):
    return {"where": [lon, lat], "value": value, **({"label": label} if label else {}), **kw}


def arrow(a, b, color="blue", label=None, bend=0.2):
    return {"from": list(a), "to": list(b), "color": color, "bend": bend, **({"label": label} if label else {})}


def satm(at, *steps, **kw):
    """A satellite map block (this script's maps are terrain by default)."""
    s = m(at, *steps, **kw)
    s["map"]["satellite"] = True
    return s


LINES = json.loads((HERE / "geo" / "lines.json").read_text(encoding="utf-8"))


def line(name, label="", color="accent", seconds=3.0, pts=None, on=None):
    """on = the step's view: the line is cut INSIDE the frame, so both its start and its end show (user, 2026-12-18)."""
    q = pts or LINES[name]
    d = {"mode": "line", "label": label, "color": color, "seconds": seconds}
    if on:
        half = (on["span"] * 0.5 * 0.84, on["span"] * 0.5625 * math.cos(math.radians(on["lat"])) * 0.5 * 0.78)
        cut = LineString(q).intersection(box(on["lon"] - half[0], on["lat"] - half[1], on["lon"] + half[0], on["lat"] + half[1]))
        part = max(getattr(cut, "geoms", [cut]), key=lambda g: g.length)
        q = [[round(x, 4), round(y, 4)] for x, y in part.coords]
    return {"from": q[0], "via": q[1:-1], "to": q[-1], **d}


# ------------------------------------------------------------------ data (data/population.tsv, our own numbers)
POP = {r["county"]: r for r in csv.DictReader(open(HERE / "data" / "population.tsv", encoding="utf-8"), delimiter="\t")}
EIGHT = ("Brewster", "Culberson", "Hudspeth", "Jeff Davis", "Pecos", "Presidio", "Reeves", "Terrell")
REGLINE = [[y, sum(int(POP[c][y]) for c in EIGHT)] for y in ("1920", "1940", "1960", "1980", "2000", "2010", "2020", "2025")]
SHARE = [[y, round(100 * sum(int(POP[c][y]) for c in EIGHT) / int(POP["Texas"][y]), 2)] for y in
         ("1920", "1950", "1970", "1990", "2010", "2025")]
PRESLINE = [[y, int(POP["Presidio"][y])] for y in ("1900", "1910", "1920", "1930", "1950", "1970", "2000", "2025")]
TERRLINE = [[y, int(POP["Terrell"][y])] for y in ("1910", "1930", "1950", "1970", "1990", "2010", "2025")]
REEVLINE = [[y, int(POP["Reeves"][y])] for y in ("1950", "1960", "1980", "2000", "2010", "2020", "2025")]
LOVLINE = [[y, int(POP["Loving"][y])] for y in ("1900", "1920", "1940", "1960", "1980", "2000", "2020", "2025")]

# ------------------------------------------------------------------ photos (Commons scan 2026-12-19, build/fwt_cat.tsv)
PH_BIGBEND = "Big Bend National Park, United States (Unsplash jZmFZZuNyaI).jpg"
PH_CHISOS = "BIG Bend Texas.jpg"
PH_RIOBED = "Big Bend National Park - Rio Grande riverbed with cracked mud.jpg"
PH_ALPINE = "Alpine, Texas from atop Hancock Hill.JPG"
PH_FTST = "Landscape Fort Stockton Texas 2023.jpg"
PH_DELL = "Dell City sign TX.jpg"
PH_FODA = "A portion of Fort Davis National Historic Site in the Texas town of Fort Davis, Texas LCCN2014631186.tif"
PH_FODA2 = "Fort Davis National Historic Site FODA2881.jpg"
PH_MARFAGRAIN = "A grain elevator in Marfa, a surprising city in Presidio County, Texas LCCN2014630341.tif"
PH_SBCAFE = ("A deserted cafe in Sierra Blanca, made a virtual ghost town when the interstate highway bypassed it in Hudspeth County, "
             "Texas LCCN2014631018.tif")
PH_SANDTOWER = "Hiking in Sanderson - Water Tower.jpg"
PH_OJIFED = "Mexico, Federalists at Ojinaga, watching advance of rebels LCCN97508907.jpg"
PH_OJICROSS = "Mexican crossing to U.S. at Ojinaga LCCN2014695632.jpg"
PH_SHAFTER = ("A portion of tiny Shafter, an unincorporated community in Presidio County, Texas, near the Rio Grande River "
              "LCCN2014630298.tif")
PH_SHAFCH = ("The community church in tiny Shafter, an unincorporated community in Presidio County, Texas, near the Rio Grande River "
             "LCCN2014630301.tif")
PH_TERLHOUSE = "ABANDONED HOUSE IN TERLINGUA. TERLINGUA HAD A THRIVING MERCURY MINE UNTIL THE END OF WORLD WAR II - NARA - 545810.jpg"
PH_TERLVIEW = "VIEW OF TERLINGUA - NARA - 545895.jpg"
PH_TERLCH = "OLD CHURCH IN TERLINGUA - NARA - 545813.jpg"
PH_SHED = "A pitched-metal-roof structure, common in rural West Texas, north of Alpine LCCN2014630334.tif"
PH_KERRS = "Kerr's Mercantile - 1982.jpg"
PH_WARNOCK = "Dr. Warnock taking a break from field work at Big Bend Ranch prior to the formation of the state park.jpg"
PH_BBRSP = ("A view of the Rio Grande River, looking generally west, in Big Bend Ranch State Park, Brewster County, Texas. The United "
            "States to the right, a sliver of Mexico on the left LCCN2014631625.tif")
PH_CANOE = ("A guide from the Far Flung river-tour company brings up the rear of a canoe excursion by the Berkman family of Houston on "
            "the Rio Grande River through Santa Elena Canyon, deep in Big Bend National LCCN2014630612.tif")
PH_MENTONE = "Mentone Courthouse.JPG"
PH_PUMP = "Oil pumpjack in the Permian Basin.jpg"
PH_TERLHABS = 'Town of Terlingua, Terlingua, Brewster County, TX HABS TEX,22-TERL,1- (sheet 1 of 1).tif'
PH_TERLART = 'Funky art in the isolated Terlingua settlement, just north of Big Bend National Park in Texas\'s "Trans-Pecos" region LCCN2014631088.tif'
PH_SBTRAIN = 'Eastbound freight train approaches Sierra Blanca, now virtually a ghost town in Hudspeth County, west Texas LCCN2014631004.tif'
PH_SBTHEATER = 'An abandoned movie theater in Sierra Blanca, made a virtual ghost town when the interstate highway bypassed it in Hudspeth County, Texas LCCN2014631012.tif'
PH_FDVIEW = 'A scenic view from outside Fort Davis, Texas. (24745840379).jpg'
PH_BOQAMER = 'Gfp-mexico-boquilas-del-carmen-looking-at-america.jpg'
PH_PECOS = "An abandoned shoestore and adjacent structures in Pecos, the seat of Reeves County, Texas LCCN2014630697.tif"
PH_BOQCROSS = "Gfp-mexico-boquillas-del-carmen-crossing-the-rio-grande.jpg"
PH_BOQTOWN = "Gfp-mexico-boquillas-del-carmen-looking-at-the-town.jpg"
PH_BOQHOUSES = "Gfp-mexico-boquillas-del-carmen-houses-in-the-town.jpg"
PH_BOQCANYON = "Boquillas Canyon, United States (Unsplash).jpg"
PH_CHINATI = "2019-02-17 — CHINATI foundation – Marfa, Texas - 05.jpg"
PH_MARFAART = "An art installation in Marfa, a surprising city in Presidio County, Texas LCCN2014630314.tif"
PH_PRADA = "2014-03-28 Prada Marfa - 13501163555.jpg"
PH_PRADAT = "2014-03-28 Prada Marfa twilight.jpg"
PH_MCD = ("Distant view of two facilities at the McDonald Observatory on Mount Locke, above the city of Fort Davis in the Davis "
          "Mountains of West Texas LCCN2014630333.tif")
PH_DAVISMTS = "Sunset on Davis Mountains (52095257874).jpg"

# ================================================================== Hook
P("P0",
  m(0, {"view": TXV, "highlight": ["Texas@neutral"], "places": [DALLAS, HOUSTON, SANANT],
        "callouts": [call(-97.2, 27.2, "31.7 M", "TEXANS, 2025")]},
    step("But look at this", clear=True, view=TXV, highlight=["Texas@neutral", REG]),
    step("It is bigger than", view=REGV, highlight=[REG, SCO],
         callouts=[call(-103.75, 28.95, "SOUTH CAROLINA", "AT THE SAME SCALE", color="blue")]),
    step("yet only about fifty", clear=True, view=REGV, highlight=[REG],
         callouts=[call(-103.75, 28.95, "49,702", "PEOPLE, 2025", color="red")]),
    step("So why does almost", view=REGV, highlight=[REG]), cut=False))
P("P0b",
  m(0, v(NIGHT, layer="night", highlight=[]),
    step("from Dallas down to", layer="night", places=[DALLAS, HOUSTON, SANANT]),
    step("But out here, most", layer="night", highlight=[REG], places=[ELPASO])))
P("P1",
  m(0, v(ELPV, highlight=[REG, ELP], places=[ELPASO],
         callouts=[call(-106.2, 30.35, "1/30", "OF THE LAND", color="blue")]),
    step("Yet almost nine hundred", callouts=[call(-106.2, 30.35, "877,858", "PEOPLE IN EL PASO COUNTY", color="blue")]),
    step("And just across the", clear=True, view=LOVV, highlight=[grey(REG), LOV], places=[MENTONE],
         routes=[line("pecos", "Pecos River", "blue", 2.5, on=LOVV)]),
    step("sitting on one of", callouts=[call(-103.55, 31.0, "64", "PEOPLE, 2020 CENSUS", color="red")])))
P("P2",
  photo(0, PH_MARFAGRAIN, "Marfa, a railroad water stop of the 1880s"),
  photo("a silver mine that", PH_SHAFTER, "Shafter, Presidio County"),
  photo("and a border crossing", PH_BOQCROSS, "Crossing the Rio Grande at Boquillas"),
  m("The first reason is", v(REGV, highlight=[REGN])))

# ================================================================== 1. West of the Pecos
P("P3",
  m(0, v(REGV, highlight=[COUNTIES], routes=[line("pecos", "Pecos River", "blue", 2.5, on=REGV)], places=[ELPASO]),
    step("Brewster County alone is", clear=True, highlight=[REGN, BRE],
         callouts=[call(-103.2, 28.95, "6,184 SQ MI", "BREWSTER COUNTY", color="red")]),
    step("It has three and", clear=True, view=TXV, highlight=[BRE, HAR], places=[HOUSTON]),
    step("Harris has more than", callouts=[call(-95.4, 28.4, "5,045,026", "HARRIS COUNTY", color="blue")]),
    step("Brewster has about nine", callouts=[call(-95.4, 28.4, "5,045,026", "HARRIS COUNTY", color="blue"),
                                              call(-103.3, 28.5, "9,458", "BREWSTER COUNTY", color="red")])),
  {"type": "terrain3d", "at": "Out here, the Rio", "terrain3d": {
      "center": [-103.35, 29.25], "size_km": 60, "exaggerate": 1.6, "heading_deg": 200, "orbit_deg": 22, "tilt_deg": 42,
      "title": "The Big Bend of the Rio Grande"}},
  photo("Texans call the whole", PH_BIGBEND, "Big Bend National Park"))
P("P4",
  photo(0, PH_CHISOS, "The Chihuahuan Desert below the Chisos Mountains"),
  m("In an average year", v(RAINV, highlight=["Texas@neutral"], places=[PRESIDIO],
                            callouts=[call(-104.3, 28.7, "8.9 IN", "RAIN A YEAR, PRESIDIO", color="red")]),
    step("Near Houston, the town", places=[PRESIDIO, ALVIN],
         callouts=[call(-104.3, 28.7, "8.9 IN", "RAIN A YEAR, PRESIDIO", color="red"),
                   call(-95.3, 28.6, "55 IN", "RAIN A YEAR, ALVIN", color="blue")])),
  photo("The two big rivers", PH_RIOBED, "The Rio Grande in Big Bend National Park, its bed cracked dry"),
  m("And the mountains decide", v(ALPMAR, places=[MARFA, ALPINE])))
P("P5",
  m(0, v(near(-108.5, 32.6, 9.0), places=[ELPASO, place("Phoenix", -112.074, 33.4484, "Phoenix", "city")])),
  m("Far West Texas had", v(REGV, highlight=[REGN], places=[FTSTOCKTON])))
P("P6",
  satm(0, v(FTSV, places=[COMSPR])),
  photo("The raiders' trail ran", PH_FTST, "Fort Stockton today"),
  m("Then, around 1951, irrigation", v(FTSW, places=[FTSTOCKTON],
                                       callouts=[call(-102.9, 30.72, "1951", "IRRIGATION WELLS DRILLED", color="gold")])))
P("P7",
  stat(0, "1954", "the court rules: the water under a man's land is his to pump",
       "Pecos County WCID No. 1 v. Williams, 271 S.W.2d 503 (Tex. Civ. App. 1954)"),
  stat("By 1961, Comanche Springs", "1961", "Comanche Springs runs dry", "US Geological Survey, WRI 92-4190"),
  satm("The spring has flowed", v(near(-102.879, 30.888, 0.25), places=[COMSPR])))
P("P8",
  photo(0, PH_DELL, "Dell City, Hudspeth County", from_map=[-105.2117, 31.9357]),
  stat("more than two hundred", "$222 M", "El Paso's land and water rights around Dell City, 2016-2021",
       "El Paso Water; El Paso Times"),
  satm("For now, much of", v(DELLV, places=[DELLCITY])),
  m("some time around 2050,", v(DELLW, places=[DELLCITY, ELPASO],
                                 arrows=[arrow((-105.2, 31.93), (-106.4, 31.78), "blue", "WATER TO THE CITY")])))
P("P9",
  satm(0, v(near(-105.25, 31.9, 0.3), places=[DELLCITY])))
P("P10",
  m(0, v(REGV, highlight=[REGN])),
  m("and for that we", v(TRAILV, highlight=[REGN], places=[ELPASO, SANANT])))

# ================================================================== 2. Towns Built for Someone Passing Through
P("P11",
  m(0, v(TRAILV, highlight=[REGN], arrows=[arrow((-101.5, 33.0), (-104.4, 28.9), "red", "RAIDERS' TRAIL", 0.1)])),
  m("When the United States", v(TRAILV, highlight=[REGN], places=[ELPASO, SANANT, FTDAVIS],
                                arrows=[arrow((-101.5, 33.0), (-104.4, 28.9), "red", None, 0.1),
                                        arrow((-98.6, 29.5), (-106.3, 31.75), "blue", "SAN ANTONIO-EL PASO ROAD", -0.08)])))
P("P12",
  satm(0, v(FODV, places=[FTDAVIS])),
  photo("named after the Secretary", PH_FODA, "Fort Davis National Historic Site"),
  photo("After the Civil War,", PH_FODA2, "The officers' row at Fort Davis"),
  m("Then, in 1891, the", v(REGV, highlight=[REGN], places=[FTDAVIS])))
P("P13",
  m(0, v(RAILV, highlight=[REGN], routes=[line("rail", "Southern Pacific, 1883", "accent", 3.0, on=RAILV)])),
  m("tracks laid from the", v(near(-102.3, 30.4, 3.4), places=[JUNCTION, SANDERSON],
                              routes=[line("pecos", "Pecos River", "blue", 2.0, on=near(-102.3, 30.4, 3.4))])),
  m("Steam engines need water", v(RAILV, places=[SANDERSON, ALPINE, MARFA, VALENTINE, SIERRAB],
                                  routes=[line("rail", "", "accent", 2.5, on=RAILV)])))
P("P14",
  satm(0, v(MARFAV, places=[MARFA])),
  photo("The story goes that", PH_MARFAGRAIN, "Marfa, Presidio County"),
  photo("Alpine, Valentine, Sierra Blanca", PH_SBCAFE, "Sierra Blanca, Hudspeth County"),
  photo("Towns like these were", PH_SANDTOWER, "Sanderson, Terrell County"))
P("P15",
  photo(0, PH_OJIFED, "Federal troops at Ojinaga, across from Presidio, 1913-14", now={"lon": -104.413, "lat": 29.563, "span": 0.06, "at": "The Mexican Revolution sent", "then": "1914", "label": "OJINAGA"}),
  m("The army even put", v(PRESV, places=[MARFA, PRESIDIO, OJINAGA])),
  photo("In January 1914, about", PH_OJICROSS, "Crossing from Ojinaga to the United States, 1914", year=1914),
  m("and were marched sixty", v(PRESV, places=[MARFA, PRESIDIO, OJINAGA],
                                arrows=[arrow((-104.37, 29.58), (-104.02, 30.29), "red", "60 MILES ON FOOT", 0.15)])))
P("P16",
  chart(0, "Presidio County, people", "people", PRESLINE, "US Census Bureau, decennial census; 2025 estimate",
        highlight=2, kind="line"),
  m("Today the county has", v(PRESV, highlight=[grey(PRE)], places=[MARFA, PRESIDIO],
                              callouts=[call(-104.15, 29.45, "5,433", "PEOPLE, 2025", color="red")])))
P("P17",
  photo(0, PH_SBTRAIN, "A freight train at Sierra Blanca", from_map=[-105.2297, 31.1749]))
P("P18",
  m(0, v(REGV, highlight=[REGN], places=[MARFA, FTDAVIS, SANDERSON, PRESIDIO])),
  m("and in one single", v(BBV, highlight=[grey(BRE), grey(PRE)], places=[SHAFTER, TERLINGUA])))

# ================================================================== 3. The Year the Mines Gave Up
P("P19",
  satm(0, v(SHAFV, places=[SHAFTER])),
  photo("Its mine opened in", PH_SHAFTER, "Shafter today"),
  stat("From 1883 to 1940,", "31 M oz", "silver recorded at Shafter, 1883-1940", "Shafter Historic Mining District records"),
  photo("Then came the Second", PH_SHAFCH, "Shafter's church"),
  stat("In 2000, Shafter had", "11", "people at Shafter in the 2000 census", "US Census Bureau"))
P("P20",
  satm(0, v(TERLV, places=[TERLINGUA])),
  photo("Its Chisos Mining Company", PH_TERLHABS, "Terlingua, Historic American Buildings Survey"),
  stat("on October first, 1942,", "1 Oct 1942", "the Chisos Mining Company files for bankruptcy", "Handbook of Texas"),
  satm("In 1943 the whole", v(near(-103.615, 29.321, 0.05), places=[TERLINGUA])),
  photo("Today Terlingua is a", PH_TERLART, "Terlingua today"))
P("P21",
  photo(0, PH_SHED, "Ranch country north of Alpine"),
  m("On the dry ranges", v(REGV, highlight=[REGN])),
  stat("Across Texas, the number", "345,000 to 247,000", "farms and ranches in Texas, through the 1950s drought",
       "Texas Monthly; NPR 2012"))
P("P22",
  photo(0, PH_KERRS, "Kerr's Mercantile, Sanderson, 1982", now={"lon": -102.4174, "lat": 30.1424, "span": 0.05, "at": "a wall of water", "then": "1982", "label": "SANDERSON"}),
  stat("It carried away houses", "26", "people killed by the Sanderson flood, June 11, 1965", "US Geological Survey"))
P("P23",
  m(0, v(TERRV, highlight=[TER], places=[SANDERSON])),
  chart("Terrell County, around Sanderson,", "Terrell County, people", "people", TERRLINE,
        "US Census Bureau, decennial census; 2025 estimate", highlight=2, kind="line"))
P("P24",
  photo(0, PH_SBTHEATER, "An empty movie theater, Sierra Blanca"))
P("P25",
  m(0, v(REGV, highlight=[REGN])),
  m("And most of it", v(RANCHV, highlight=[grey(PEC), grey(BRE)])))

# ================================================================== 4. Land That Never Comes Up for Sale
P("P26",
  photo(0, PH_FDVIEW, "Ranch country outside Fort Davis"),
  m("Already in the 1890s,", v(RANCHV, highlight=[grey(PEC)], places=[FTSTOCKTON],
                               callouts=[call(-102.9, 29.85, "234 SQ MI", "ONE RANCH, 1890s", color="gold")])))
P("P26b",
  photo(0, PH_SHED, "Grazing land north of Alpine"))
P("P27",
  m(0, v(RANCHV, highlight=[grey(PEC), grey(BRE)])),
  photo("There is no edge", PH_BBRSP, "Big Bend Ranch State Park"))
P("P28",
  m(0, v(PARKV, highlight=[BIBE], places=[TERLINGUA, PRESIDIO])),
  stat("more than eight hundred", "801,163", "acres in Big Bend National Park", "National Park Service"),
  satm("In 1988, the state", v(near(-104.05, 29.45, 0.7), places=[PRESIDIO])))
P("P29",
  m(0, v(PARKV, highlight=[BIBE], callouts=[call(-103.55, 28.85, "1.1 M ACRES", "OF PARKLAND", color="gold")])),
  photo("And people do come:", PH_CANOE, "Canoeing through Santa Elena Canyon"),
  stat("That's about fifty-nine visits", "59", "park visits in 2024 for every person in Brewster County",
       "Our calculation: NPS (561,459 visits) and US Census Bureau (9,458 people)"))
P("P30",
  photo(0, PH_BIGBEND, "Big Bend National Park"))
P("P31",
  m(0, v(REGV, highlight=[REGN])),
  m("just across the river.", v(LOVV, highlight=[grey(REG), LOV], places=[MENTONE])))

# ================================================================== 5. Oil Next Door, and Nobody Stays
P("P32",
  photo(0, PH_MENTONE, "The courthouse at Mentone, Loving County", from_map=[-103.5985, 31.7049]),
  stat("it had sixty-four people", "64", "people in Loving County, 2020: the fewest of any US county", "US Census Bureau"),
  stat("its wells pumped more", "8.26 M", "barrels of crude from Loving County, September 2025 (3rd in Texas)",
       "Railroad Commission of Texas, preliminary data"))
P("P32b",
  chart(0, "Loving County, people", "people", LOVLINE, "US Census Bureau, decennial census; 2025 estimate", highlight=2,
        kind="line"))
P("P33",
  m(0, v(PERMV, highlight=[LOV, grey(REE)], places=[MENTONE, PECOS])),
  m("The same rock runs", v(PERMV, highlight=[LOV, REE], places=[MENTONE, PECOS])),
  satm("When fracking took off,", v(PECOSV, places=[PECOS])))
P("P33b",
  m(0, v(IRAV, places=[IRAAN], callouts=[call(-101.9, 30.8, "1926", "YATES FIELD", color="gold")])),
  stat("The Yates field went", "2 BILLION", "barrels from the Yates field by 1995", "Oil & Gas Journal via OSTI"),
  satm("The town that grew", v(near(-101.898, 30.914, 0.08), places=[IRAAN])))
P("P34",
  photo(0, PH_PUMP, "Oil country, Permian Basin"),
  photo("Rents across the region", PH_PECOS, "Pecos, Reeves County"),
  m("And because the workers", v(PERMV, highlight=[REE, LOV], places=[PECOS, MENTONE])))
P("P35",
  chart(0, "Reeves County, people", "people", REEVLINE, "US Census Bureau, decennial census; 2025 estimate", highlight=6,
        kind="line"),
  stat("Between 2020 and 2025,", "-3,245", "net people moving from Reeves County to elsewhere in the US, 2020-2025",
       "US Census Bureau, population estimates v2025"),
  chart("And the region as", "Far West Texas, people (8 counties)", "people", REGLINE,
        "US Census Bureau, decennial census; 2025 estimate", highlight=4, kind="line"))
P("P36",
  satm(0, v(near(-103.493, 31.423, 0.08), places=[PECOS])))
P("P37",
  m(0, v(REGV, highlight=[REGN])),
  m("And on its southern", v(BOQW, places=[BOQUILLAS], routes=[line("riogrande", "Rio Grande", "blue", 2.5, on=BOQW)])))

# ================================================================== 6. The River That Closed
P("P38",
  photo(0, PH_BOQCANYON, "Boquillas Canyon on the Rio Grande"),
  satm("Across from Big Bend", v(BOQV, places=[BOQUILLAS])),
  photo("lived on visitors who", PH_BOQCROSS, "Crossing to Boquillas by boat"))
P("P39",
  stat(0, "May 2002", "the Boquillas crossing closes after September 11", "NPR, 2013"),
  photo("with no date to", PH_BOQHOUSES, "Boquillas del Carmen, Coahuila"),
  stat("By 2006, only nineteen", "~100", "people left at Boquillas by 2006, of about 300", "Wikipedia: Boquillas del Carmen"))
P("P40",
  stat(0, "11 YEARS", "the crossing stays closed, 2002-2013", "NPR; KPBS, April 2013"),
  photo("a little station inside", PH_BOQTOWN, "Boquillas del Carmen today"),
  satm("A river that had", v(near(-102.955, 29.18, 0.3), places=[BOQUILLAS])))
P("P41",
  photo(0, PH_BOQAMER, "From Boquillas, looking across at the United States"))
P("P42",
  m(0, v(REGV, highlight=[REGN])),
  m("Some people came to", v(VALV, places=[MARFA, VALENTINE, PRADA])))

# ================================================================== Ending: The Emptiness Became the Point
P("P43",
  satm(0, v(MARFAV, places=[MARFA])),
  photo("He bought old buildings,", PH_CHINATI, "The Chinati Foundation, Marfa"),
  photo("In 1986, his foundation", PH_MARFAART, "Art in Marfa"))
P("P44",
  m(0, v(near(-104.5, 30.6, 0.3), places=[VALENTINE, PRADA])),
  photo("It has shoes and", PH_PRADA, "Prada Marfa, Elmgreen & Dragset, 2005", from_map=[-104.5167, 30.6034]),
  photo("and now travelers pull", PH_PRADAT, "Prada Marfa at dusk"))
P("P45",
  photo(0, PH_DAVISMTS, "The Davis Mountains"),
  photo("Since 1939, astronomers have", PH_MCD, "McDonald Observatory, Mount Locke"),
  m("In 2022, the land", v(DSKY, layer="night", highlight=[REGN], places=[MCDONALD],
                           callouts=[call(-103.7, 28.5, "15,000 SQ MI", "DARK SKY RESERVE", color="gold")])))
P("P45b",
  m(0, v(DSKY, layer="night", highlight=[REGN], places=[MCDONALD, PECOS])))
P("P46",
  m(0, v(REGV, highlight=[REG])),
  satm("Because it always had", v(FTSV, places=[COMSPR])),
  photo("Because its towns were", PH_SANDTOWER, "Sanderson"),
  photo("its mines closed in", PH_TERLHABS, "Terlingua"),
  m("Because the land stays", v(PARKV, highlight=[BIBE])),
  photo("and even an oil", PH_PUMP, "The Permian Basin"))
P("P47",
  chart(0, "Far West Texas, share of all Texans", "%", SHARE, "US Census Bureau; our calculation", highlight=5),
  m("But stand in Marfa", v(NIGHT, layer="night", highlight=[REG], places=[MARFA])))
