"""STAGE 2 of northern-california: hand-placed shots per paragraph key (visuals.md lists the pictures and what they show).

Imported by build_script.py. User's rule for this episode (2026-12-17): no picture that does not fit its sentence, so every
shot shows what is being said at that moment, and a picture from another year or place says so in its caption.
terrain3d: one short shot (P4). map_terrain is on: `satm` = a satellite block. Lines: geo/make_lines.py.
"""
import json
import math
from pathlib import Path

from shapely.geometry import LineString, box

from helpers import PARA_KW, SHOTS, SU, P, chart, m, near, photo, place, stat, step, v  # noqa: F401

HERE = Path(__file__).parent

# ------------------------------------------------------------------ views
REGV = near(-122.7, 40.85, 7.4)      # the seven counties, sea on the left for the numbers
REGC = near(-122.2, 40.85, 6.4)      # the seven counties, closer
HOOK = near(-124.5, 41.7, 2.75)    # Del Norte County in the hook: the same frame for the sea and the river
CAV = near(-119.9, 37.3, 24.0)       # California
DNV = near(-124.15, 41.68, 2.1)      # Del Norte County and the sea in front of it
TRV = near(-123.1, 40.68, 3.4)       # Trinity County
CCV = near(-124.197, 41.7545, 0.072)  # Crescent City (kept inland: aerial photographs end at sea)
NORTHEND = near(-123.78, 39.79, 0.5)  # Rockport to Leggett
EELV = near(-123.9, 40.15, 3.2)      # the Eel River, Willits to Eureka
LCGV = near(-124.13, 41.645, 0.26)   # Last Chance Grade
IGV = near(-122.42, 41.95, 0.22)    # the reservoir behind Iron Gate Dam (0.22: Sentinel-2 at its own 10 m, sharp)
RIVERS = near(-123.3, 40.75, 5.8)    # the Klamath, the Trinity and the Eel
COPV = near(-122.335, 41.972, 0.22)  # Copco Lake (0.22 as above)

REG = "file:region7.geojson@red"
REGN = "file:region7.geojson@neutral"
COUNTIES = "file:counties7.geojson@accent"
SIX = "file:six.geojson@accent"
WVO = "file:wv_over.geojson@blue"
FLAT, FED = "file:flat.geojson@accent", "file:federal.geojson@accent"
BURN50, BURN00, BURN21 = (f"file:burn_{n}.geojson@accent" for n in ("1950_1999", "2000_2025", "2020_2021"))
CARR = "file:carr_fire.geojson@accent"
DEL, HUM, TRI, MOD, LAS, SIS, SHA = (f"file:county_{n}.geojson@red" for n in
                                     ("delnorte", "humboldt", "trinity", "modoc", "lassen", "siskiyou", "shasta"))
MARIN = "file:county_marin.geojson@blue"
EOR = "file:eastern_oregon.geojson@blue"


def blue(h):
    return h.split("@")[0] + "@blue"


def grey(h):
    return h.split("@")[0] + "@neutral"


# ------------------------------------------------------------------ photos (visuals.md)
PH_UP = "Looking up at redwoods - Flickr - chris.rycroft.jpg"
PH_BIXBY = "Beachside Bridge (Unsplash).jpg"
PH_BIGSUR = "Big Sur in Fog (Unsplash).jpg"
PH_SIGN = "Exit to Fort Bragg Leggett Drive Thru Tree Rd - November 2022 - Sarah Stierch.jpg"
PH_LOST1 = "Lost Coast Trail, The King Range National Conservation Area (54715139178).jpg"
PH_LOST2 = "Lost Coast Trail, The King Range National Conservation Area (50212489212).jpg"
PH_LOST3 = "Lost Coast Headlands (29323310824).jpg"
PH_FOREST = "King Range National Conservation Area (18806109170).jpg"
PH_ALPS25 = "California - Salman Alps - NARA - 23935053.jpg"
PH_EELRAIL = "Scenery along the Eel River on NWP Train 3, the Redwood, on January 31, 1971 (32858082911).jpg"
PH_DNROAD = "Del Norte Coast Redwoods State Park, Crescent City, United States (Unsplash).jpg"
PH_DNCOAST = "View of coast from scenic Route 101 in Northern California LCCN2013632297.tif"
PH_LBJ07 = "Sequoia sempervirens LBJ1.jpg"
PH_LBJ12 = "Lady Bird Johnson Grove in Northern California LCCN2013632714.tif"
PH_VANCE = "19 ft diameter 320 ft long. Vance Woods - Circa 1905.jpg"
PH_LOG05 = "Group of men and one woman atop a large, long redwood log.jpg"
PH_INDISC = ("INDISCRIMINATE LOGGING HAS DESTROYED TIMBER ON SLOPES OF THE REDWOOD CREEK WATER SHED, CAUSING - NARA - "
             "542864.jpg")
PH_STACK = "STACKED LUMBER - NARA - 542866.jpg"
PH_MEASURE = 'OLD STYLE "WIGWAM" BURNER, YANCEY LUMBER CO - NARA - 542620.tif'  # Fresno County: the place stays off the caption
PH_BURNER = "WOOD CHIP BURNER - NARA - 543020.jpg"  # the cone reads at a glance (543002 looked like a burning truck)
PH_CHIPS = "One rarely sees sawdust burners anymore (3945362869).jpg"
PH_LOWTIDE = "MUD FLATS, HUMBOLDT BAY AREA - NARA - 543058.jpg"
PH_TRUCK101 = "LOGS ARE TRANSPORTED TO MILLS ALONG HIGHWAY 101 - NARA - 545930.jpg"
PH_TRUCKPARK = "LOGGING TRUCKS MOVE THROUGH PARK FROM CUTTING NEAR PARK BOUNDARY - NARA - 542858.jpg"
PH_KLAM51 = ("M.C., photographer June 22, 1951 KLAMATH, DEL NORTE COUNTY, SECTION A, HIGHWAY 1. DN-1-A -452 NORTHERLY THROUGH "
             "KLAMATH FROM STA. 325+50, 6-22-51, M.C. Stamped office copy. - Redwood HAER CA-269-61.tif")
PH_BEARS = ("REMAINS OF DOUGLAS MEMORIAL BRIDGE, OLD HIGHWAY 101. KLAMATH, DEL NORTE COUNTY, CALIFORNIA. LOOKING NE. - Redwood "
            "National and State Parks Roads, California coast from Crescent City to HAER CA-269-28.tif")
PH_SCOTIA = "Scotia, CA. (21904264156).jpg"
PH_DEDIC = ("President Richard Nixon and Former President Lyndon Baines Johnson Greeting the Crowd at the Eureka Airport in "
            "California - DPLA - 346c9084e914d02575bc3241102ea669.jpg")
PH_MARINA = "Boat marina in Crescent City, California LCCN2013632301.tif"
PH_LIGHT = "Battery Point Lighthouse (3634177826).jpg"
PH_CC12 = "Crescent City, CA.jpg"
NAVY = "repo:episodes/northern-california/media/"
PH_FRONT, PH_BARBER, PH_ODD, PH_HOME = (f"{NAVY}{n}.jpg" for n in ("front_street", "barber_shop", "odd_fellows", "home_half"))
PH_SHASTA = "Shasta Dam (36321582492).jpg"
PH_SMELTER = "A smelter at a mammoth copper mine in Shasta County, California, ca.1900 (CHS-5202).jpg"
PH_HOUSEBOAT = "Houseboats on Shasta Lake, Slaughterhouse Island (33354929163).jpg"
PH_TDAM3 = "TrinityDam3.jpg"
PH_TRIVER = "My Public Lands Roadtrip- Trinity Wild and Scenic River in California (18311853944).jpg"
PH_AQUEDUCT = ("The California Aqueduct, part of a system of canals, tunnels, and pipelines that conveys water collected from the "
               "Sierra Nevada Mountains and valleys of Northern and Central California to Southern LCCN2013631236.tif")
PH_YUROK = "Yurok fishing.jpg"
PH_RALLY = "Klamath tribes dam removal demo (208453581).jpg"
PH_IGOUT = "Iron Gate Dam removal.jpg"
PH_IGAFTER = "Former Site of Iron Gate Dam.jpg"
PH_SALMON = "Chinook Salmon (14925031653).jpg"
PH_KBASIN = "Klamath Basin landscape.jpg"
PH_KWILD = "Klamath River (27693726054).jpg"
PH_WOOD1 = ("Woodland, California. Evacuees of Japanese ancestry are boarding a special train for Merced Assembl . . . - NARA - "
            "537818.jpg")
PH_WOOD2 = "Woodland, California. Farm families of Japanese ancestry waiting at the railroad station for the sp . . . - NARA - 537809.jpg"
PH_TULE1 = "Tule Lake Relocation Center, Newell, California. A view showing the artistic way in which the evacu . . . - NARA - 536361.jpg"
PH_TULEGEN = "Tule Lake Relocation Center, Newell, California. A general view, showing buildings which house the . . . - NARA - 536751.jpg"
PH_PBAIR = "Aerial shot of Pelican Bay State Prison, taken 27-July-2009.jpg"
PH_PB = "PelicanBayStatePrison.jpg"
PH_SUS1 = "Downtown Susanville 2.jpg"
PH_AUG1 = "09272020-FS-AugustComplex-MM-01.jpg"
PH_AUGROAD = "09282020-FS-AugustComplex-KC-02.jpg"
PH_CARR1 = "180723-FS-SHF-BJ-003 (44237384981).jpg"
PH_CARR2 = "180723-FS-Shasta-Trinity-BK-001 (44217783411).jpg"
PH_CARR3 = "180723-FS-Shasta-BK-004 (44237382331).jpg"
PH_SLIDE = "Landslide SR299 down.jpg"
PH_YREKA = "08164-Yreka, Cal.-1906-Court House-Brück & Sohn Kunstverlag.jpg"
PH_ARIZONA = "The USS Arizona (BB-39) burning after the Japanese attack on Pearl Harbor - NARA 195617 - Edit.jpg"
PH_GOLDEN = "Golden Gate Bridge from Marin Headlands 1.jpg"
PH_MOUTH = "Redwood National Park REDW9340.jpg"
PH_FOG = "Fog over the Klamath River mouth and sandspit from a coastal bluff, Del Norte County, California.jpg"
FLOOD = "archive:car_000260"  # California's own film of the flood of December 1964 (places from its narration: visuals.md)
QUAKE = "File:1964 Quake- The Great Alaska Earthquake.webm"
CROP_BEARS = (0.055, 0.07, 0.95, 0.95)
CROP_KLAM51 = (0.115, 0.228, 0.9, 0.785)
CROP_ALPS = (0.1, 0.16, 0.9, 0.87)
CROP_YREKA = (0.02, 0.1, 0.98, 0.97)


# ------------------------------------------------------------------ places (Wikipedia coordinates)
def pin(name, lon, lat, label=None):
    return place(name, lon, lat, label, "pin")


ROCKPORT = pin("Rockport", -123.8161, 39.7389)
LEGGETT = pin("Leggett", -123.7153, 39.8649)
KINGPEAK = pin("King Peak", -124.1245, 40.1565)
CRESCENT = pin("Crescent City", -124.2017, 41.7558)
KLAMATH = pin("Klamath", -124.0383, 41.5264)
LCG = pin("Last Chance Grade", -124.112, 41.645)
EUREKA = pin("Eureka", -124.1637, 40.8021)
SCOTIA = pin("Scotia", -124.1008, 40.4822)
REDDING = pin("Redding", -122.3917, 40.5865)
WEAVERVILLE = pin("Weaverville", -122.942, 40.731)
YREKA = pin("Yreka", -122.6345, 41.7354)
SUSANVILLE = pin("Susanville", -120.653, 40.4163)
REDWOODNP = pin("Redwood National Park", -124.0046, 41.2132)
TULELAKE = pin("Tule Lake camp", -121.3747, 41.8894)
PELICAN = pin("Pelican Bay State Prison", -124.15, 41.855)
SHASTADAM = pin("Shasta Dam", -122.4189, 40.7186)
KENNETT = pin("Kennett", -122.4075, 40.7417)
TRINITYDAM = pin("Trinity Dam", -122.7634, 40.8011)
LEWISTON = pin("Lewiston Dam", -122.7961, 40.725)
IRONGATE = pin("Iron Gate", -122.4353, 41.9339)
COPCO = pin("Copco 1 and 2", -122.336, 41.979)
BOYLE = pin("J.C. Boyle", -122.0483, 42.1235)
OLDBRIDGE = pin("The old bridge", -124.0451, 41.5241)
SACRAMENTO = place("Sacramento", -121.4944, 38.5816, "Sacramento", "capital")
GOLDENGATE = pin("Golden Gate Bridge", -122.4783, 37.8199)


def call(lon, lat, value, label=None, **kw):
    return {"where": [lon, lat], "value": value, **({"label": label} if label else {}), **kw}


def arrow(a, b, color="blue", label=None, bend=0.2):
    return {"from": list(a), "to": list(b), "color": color, "bend": bend, **({"label": label} if label else {})}


def film(at, name, start, text):
    return {"type": "film", "at": at, "film": name, "film_start": start, "on_screen_text": text}


def satm(at, *steps, **kw):
    """A satellite map block (this script's maps are terrain by default)."""
    s = m(at, *steps, **kw)
    s["map"]["satellite"] = True
    return s


SOFT: set[str] = set()  # soft scans to rebuild on the runner (none left: the soft ones were replaced, 2026-12-18)
_photo = photo


def photo(at, name, text=None, crop=None, **kw):  # noqa: F811
    d = _photo(at, name, text, crop, **kw)
    if name in SOFT:
        d["photo_restore"] = True
    return d


def document(at, text, highlight, source):
    return {"type": "document", "at": at, "document": {"text": text, "highlight": highlight, "source": source}}


LINES = json.loads((HERE / "geo" / "lines.json").read_text(encoding="utf-8"))
US101N = [p for p in LINES["us101"] if 40.86 < p[1] < 41.6]  # Arcata to just south of Last Chance Grade


def line(name, label="", color="accent", seconds=3.0, pts=None, on=None):
    """on = the step's view: the line is cut INSIDE the frame, so both its start and its end show (user, 2026-12-18:
    lines that ran off the edge left the viewer asking where they came from or went). Margins keep the ends clear of
    the locator inset (top right) and the scale bar (bottom left)."""
    q = pts or LINES[name]
    d = {"mode": "line", "label": label, "color": color, "seconds": seconds}
    if on:
        half = (on["span"] * 0.5 * 0.84, on["span"] * 0.5625 * math.cos(math.radians(on["lat"])) * 0.5 * 0.78)
        cut = LineString(q).intersection(box(on["lon"] - half[0], on["lat"] - half[1], on["lon"] + half[0], on["lat"] + half[1]))
        part = max(getattr(cut, "geoms", [cut]), key=lambda g: g.length)
        q = [[round(x, 4), round(y, 4)] for x, y in part.coords]
    return {"from": q[0], "via": q[1:-1], "to": q[-1], **d}


# The state's old idea of a coast road, through main points only (the label says "old plan").
OLDPLAN = [[-123.816, 39.739], [-123.85, 39.83], [-123.96, 39.95], [-124.07, 40.03], [-124.2, 40.14], [-124.34, 40.25],
           [-124.36, 40.4], [-124.31, 40.52], [-124.26, 40.58]]
SLICE = {"from": [-124.1500, 40.0940], "to": [-124.1050, 40.2045], "title": "From the sea to the top of King Peak",
         "label_from": "Pacific Ocean", "label_to": "Inland", "marks": [{"text": "King Peak, 4,088 ft", "where": [-124.1245, 40.1565]}],
         "seconds": 3.4}
IG_WIPE = {"before": "2022-07-11", "after": "2026-07-25", "label_before": "JULY 2022", "label_after": "JULY 2026",
           "until": "and here is the", "seconds": 2.0}
COP_WIPE = {"before": "2022-07-11", "after": "2026-07-25", "label_before": "JULY 2022", "label_after": "JULY 2026",
            "until": "The water is gone", "seconds": 2.4}
SEA = (-125.55, 40.9)  # where the region's numbers stand: open water left of the coast

# ================================================================== Hook
P("P0",
  m(0, {"view": CAV, "highlight": ["California@neutral"]},
    step("the top corner of", clear=True, view=HOOK, highlight=[DEL], places=[CRESCENT],
         callouts=[call(-125.2, 41.95, "MARCH 1964", "THE OCEAN TAKES A DOWNTOWN", color="blue")],
         arrows=[arrow((-125.5, 41.45), (-124.25, 41.73))]),
    step("because just before Christmas", clear=True, view=HOOK, highlight=[DEL], places=[KLAMATH],
         routes=[line("klamath", "", "blue", 1.6, on=HOOK)],
         callouts=[call(-125.2, 41.6, "DECEMBER 1964", "A RIVER TAKES A TOWN", color="blue")]),
    step("The region around it", clear=True, view=near(-122.6, 41.15, 8.6), highlight=[REG]),
    step("bigger than West Virginia", view=near(-122.6, 41.15, 8.6), highlight=[WVO],
         callouts=[call(-125.7, 42.3, "WEST VIRGINIA", "AT THE SAME SCALE", color="blue")]),
    step("yet barely one percent", clear=True, view=CAV, highlight=["California@neutral", REG],
         callouts=[call(-128.2, 40.9, "1.1%", "OF CALIFORNIANS LIVE HERE", color="red")]),
    step("So why does almost", clear=True, view=near(-120.6, 38.2, 19.0), layer="night", highlight=[REG]), cut=False))
P("P1",
  photo(0, PH_UP, "Coast redwoods, Redwood National Park, 2025"),
  m("so it should be", v(REGC, highlight=[REG])),
  photo("Today on Ink", PH_BIXBY, "Highway 1 at Big Sur, 2016"),
  satm("the town that lies", v(near(-122.40, 40.75, 0.26), date=SU)),
  photo("and the river that", PH_IGOUT, "Taking out Iron Gate Dam, Klamath River, July 2024"),
  m("Look at the top", v(near(-122.8, 40.4, 8.4), highlight=[REG]),
    step("and follow the coast", clear=True, view=near(-123.95, 39.72, 1.9), routes=[line("hwy1", "Highway 1", seconds=2.4)]),
    step("because the first reason", view=near(-123.86, 39.76, 0.8), places=[ROCKPORT])))

# ================================================================== 1. The Road That Turned Away
P("P2",
  photo(0, PH_BIGSUR, "Highway 1 along the ocean, Big Sur, 2016"),
  m("But north of a", v(NORTHEND, routes=[line("hwy1", "Highway 1", seconds=3.6, on=NORTHEND)], places=[ROCKPORT]),
    step("and comes to an", places=[LEGGETT])),
  m("The state had planned", v(near(-124.35, 40.15, 2.2), routes=[line("", "The old plan", "neutral", 3.4, OLDPLAN)],
                               callouts=[call(-125.0, 40.45, "1933", "A COAST ROAD IS PLANNED")]),
    step("and it was still", callouts=[call(-125.0, 39.9, "1953", "STILL ON THE STATE'S MAP")])),
  photo("In 1984, the state", PH_SIGN, "Leggett, where Highway 1 ends, 2022"),
  m("and the coast was", v(near(-124.1, 40.25, 1.7), routes=[line("us101", "Highway 101", "neutral", 1.5, on=near(-124.1, 40.25, 1.7))])))
P("P3",
  {"type": "profile", "at": 0, "profile": SLICE},
  m("King Peak stands more", v(near(-124.135, 40.14, 0.3), places=[KINGPEAK],
                               measures=[{"from": [-124.1407, 40.1167], "to": [-124.1245, 40.1565], "label": "{d} TO THE SEA", "unit": "mi"}])),
  document("The Bureau of Land", "too rugged for highway building, forcing State Highway 1 inland", "too rugged for highway building",
           "Bureau of Land Management, King Range"),
  photo("So people gave this", PH_LOST1, "The Lost Coast, King Range"))
P("P4",
  m(0, v(REGV, highlight=[REG]),
    step("only about a third", clear=True, highlight=[REGN, FLAT], callouts=[call(*SEA, "35.5%", "CLOSE TO LEVEL", color="gold")]),
    step("most of that on", clear=True, view=near(-121.3, 41.5, 4.8), highlight=[grey(MOD), "file:flat_modoc.geojson@accent"],
         callouts=[call(-120.7, 41.5, "73%", "OF MODOC COUNTY", color="gold")])),
  {"type": "terrain3d", "at": "In Trinity County, right", "terrain3d": {
      "center": [-122.98, 40.95], "size_km": 42, "exaggerate": 2.0, "heading_deg": 200, "orbit_deg": 26, "tilt_deg": 38,
      "title": "Trinity County: 5 percent close to level"}},
  m("More than half of", v(REGV, highlight=[REGN, FED], callouts=[call(*SEA, "54.9%", "FEDERAL LAND", color="gold")]),
    step("and in Trinity County", clear=True, view=TRV, highlight=[grey(TRI), "file:federal_trinity.geojson@accent"],
         callouts=[call(-124.35, 40.3, "75.8%", "OF TRINITY COUNTY", color="gold")])),
  photo("That land is there", PH_FOREST, "Public land in the King Range, 2014"),
  satm("but a town cannot", v(near(-122.942, 40.735, 0.16), date=SU, places=[WEAVERVILLE])),
  photo("So there is very", PH_ALPS25, "The Salmon Mountains from the air, 1925", CROP_ALPS))
P("P5",
  photo(0, PH_EELRAIL, "The railroad along the Eel River, 1971"),
  m("was finished in 1914", v(EELV, routes=[line("nwp", "The railroad", "accent", 3.0, on=EELV)], places=[EUREKA],
                              callouts=[call(-125.0, 40.15, "1914", "THE LAST SPIKE")])),
  film("Floods and slides closed", FLOOD, 1246, "The railroad after the flood of 1964"),
  m("and today the plan", v(near(-123.85, 40.25, 1.6), routes=[line("nwp", "Great Redwood Trail (plan)", "blue", 2.4, on=near(-123.85, 40.25, 1.6))])))
P("P6",
  m(0, v(near(-124.13, 41.66, 0.5), routes=[line("lcg", "Highway 101")], places=[CRESCENT, LCG]),
    step("Since the 1930s, parts", clear=True, view=LCGV, routes=[line("lcg", "", "red", 1.0, on=LCGV)], places=[LCG],
         callouts=[call(-124.2, 41.672, "40 FT", "SIDEWAYS", color="red"), call(-124.2, 41.625, "30 FT", "DOWN", color="red")])),
  m("When it closes, the", v(near(-123.4, 41.5, 4.8), routes=[
      line("us199", "", "red", 1.6), line("i5", "", "red", 1.8), line("sr299", "", "red", 1.8), line("", "", "red", 1.6, US101N)],
      callouts=[call(-125.0, 41.35, "8 HOURS", "THE WAY AROUND", color="red")], places=[CRESCENT])),
  stat("Last August, California approved", "$180 MILLION", "approved in August 2026 for the design of the tunnel",
       "Jefferson Public Radio, August 21, 2026"))
P("P7",
  photo(0, PH_DNROAD, "The redwoods south of Crescent City, 2016"),
  m("and the county it", v(DNV, highlight=[DEL], callouts=[call(-124.85, 41.75, "26,410", "PEOPLE IN DEL NORTE COUNTY")])),
  photo("So what would you", PH_DNCOAST, "The coast from Highway 101, 2012"),
  ask=("Build it, or let", "Build the tunnel, or let the road go?"))

# ================================================================== 2. A Land That Lived on Trees
P("P8",
  m(0, v(REGC, highlight=[REG])),
  photo("They came for these", PH_LBJ07, "Coast redwoods, Redwood National Park, 2007"),
  m("and the tallest one", v(near(-124.1, 41.3, 1.5), places=[REDWOODNP],
                             callouts=[call(-124.5, 41.45, "379 FT", "THE TALLEST TREE KNOWN", color="gold")])),
  chart("Stand the Statue of", "How high do they stand?", "feet", [["Tallest redwood", 379], ["Statue of Liberty with pedestal", 305]],
        "National Park Service"))
P("P9",
  m(0, v(near(-125.0, 40.7, 6.2), highlight=[HUM, DEL],
         callouts=[call(-126.4, 41.0, "2 MILLION", "ACRES OF OLD REDWOOD FOREST", color="gold")])),
  photo("With axes and hand", PH_VANCE, "Vance Woods, Humboldt County, about 1905"),
  film("Then, in the 1930s", FLOOD, 132, "Logging on the north coast, 1960s"),
  stat("By the 1960s, almost", "ALMOST 90%", "of the original redwood forest had been logged by the 1960s", "National Park Service"))
P("P10",
  chart(0, "New homes started in the United States", "million a year", [["1946", 1.02], ["1950", 1.90]], "US Census Bureau, via FRED",
        reveal=["After the Second World"], highlight=1),
  photo("the whole country was", PH_STACK, "Stacked redwood lumber, 1972"),
  m("In Humboldt County, twenty-four", v(near(-124.4, 40.75, 3.0), highlight=[HUM],
                                         callouts=[call(-125.2, 40.75, "160", "MILLS, FOUR YEARS LATER", count_from=24, color="gold")])),
  photo("and through the 1950s", PH_MEASURE, "A sawmill at work, California, 1972"))
P("P11",
  m(0, v(near(-124.6, 41.0, 7.8), highlight=[HUM], callouts=[call(-126.3, 40.5, "104,892", "HUMBOLDT, 1960", count_from=45812)]),
    step("and next door in", highlight=[DEL], callouts=[call(-126.3, 41.75, "17,771", "DEL NORTE, 1960", count_from=4745)])),
  m("For one generation, the", v(near(-124.04, 41.53, 0.4), places=[KLAMATH])),
  photo("It was one of", PH_KLAM51, "Klamath, June 1951", CROP_KLAM51, from_map=[-124.0383, 41.5264]))
P("P12",
  photo(0, PH_LOG05, "A single redwood log, 1905"),
  photo("Once the big trees", PH_INDISC, "Redwood Creek, 1972"),
  photo("In Humboldt, lumber's share", PH_BURNER, "A sawmill's waste burner at night, 1972"),
  photo("before most of the", PH_SCOTIA, "The mill town of Scotia, Humboldt County, 2015"))
P("P13",
  photo(0, PH_DEDIC, "Nixon and Johnson arrive in Eureka for the new park, August 1969"),
  m("and ten years later", v(near(-124.1, 41.25, 1.1), places=[REDWOODNP],
                             callouts=[call(-124.4, 41.33, "+48,000", "ACRES ADDED IN 1978", color="gold")]),
    step("most of them already", callouts=[call(-124.4, 41.13, "39,000", "OF THEM ALREADY LOGGED", color="red")])),
  photo("Washington promised to look", PH_TRUCKPARK, "Log trucks driving through the park, 1972"),
  stat("and some of them received", "$45,000", "the most that some laid-off timber workers received",
       "US General Accounting Office, HRD-94-16BR"),
  m("When auditors came back", v(near(-124.6, 41.0, 4.0), highlight=[HUM, DEL],
                                 callouts=[call(-125.7, 41.2, "FEW", "WORKERS WERE RETRAINED", color="red")])),
  document("and that incomes in", "dropped steeply in the two counties", "dropped steeply", "US General Accounting Office, HRD-94-16BR"))
P("P14",
  photo(0, PH_LBJ12, "Lady Bird Johnson Grove, Redwood National Park, 2012"),
  photo("and most of the", PH_CHIPS, "An old sawdust burner, long out of use"),
  photo("If it had been", PH_TRUCK101, "Logs on Highway 101, 1972"),
  ask=("would you have saved", "Save the trees, or save the mill?"))

# ================================================================== 3. Twice in One Year
P("P15",
  m(0, v(DNV, highlight=[DEL], places=[CRESCENT])),
  {**film("On the evening of", QUAKE, 34.5, "Alaska, March 27, 1964"), "year": 1964},
  film("and it sent a", QUAKE, 342, "The wave crossing the Pacific, a NOAA model"),
  m("Just before midnight, the", v(near(-124.25, 41.74, 0.5), places=[CRESCENT], arrows=[arrow((-124.45, 41.66), (-124.21, 41.742))])))
P("P16",
  photo(0, PH_MARINA, "Crescent City harbor, 2012"),
  satm("and the lowest streets", v(CCV, date=SU, callouts=[call(-124.2195, 41.7475, "1960", "WET THE DOCKS AND WENT HOME", color="blue")]),
       step("This one did the", clear=True, callouts=[call(-124.2195, 41.7475, "WAVE 1", "MARCH 27, 1964", color="blue")]),
       step("and then a smaller", clear=True, callouts=[call(-124.2195, 41.7475, "WAVE 2", "A SMALLER ONE", color="blue")]),
       step("for about forty minutes", clear=True, callouts=[call(-124.2195, 41.7475, "40 MINUTES", "NOTHING HAPPENS")])),
  photo("So shop owners went", PH_FRONT, "Front Street, boarded up after the waves, 1964"))
P("P17",
  satm(0, v(near(-124.17, 41.735, 0.34), date=SU, callouts=[call(-124.27, 41.725, "WAVE 3", "JUST BEFORE ONE IN THE MORNING", color="blue")])),
  photo("and behind it the", PH_LOWTIDE, "Mud flats at low tide, Humboldt Bay, 1972"),
  satm("Then came the fourth", v(near(-124.21, 41.745, 0.22), date=SU, callouts=[call(-124.27, 41.735, "WAVE 4", "THE BIGGEST", color="red")],
                                 arrows=[arrow((-124.235, 41.722), (-124.2, 41.75), "red")])),
  photo("It lifted houses built", PH_HOME, "A home on Front Street, broken in half, 1964"),
  satm("pushed cars through shop", v(near(-124.185, 41.762, 0.075), date=SU,
                                      callouts=[call(-124.206, 41.7575, "CARS", "THROUGH SHOP WINDOWS", color="red")]),
       step("and set fuel tanks", clear=True, callouts=[call(-124.206, 41.7575, "FUEL TANKS", "BURNED FOR DAYS", color="red")])))
P("P18",
  satm(0, v(near(-124.199, 41.7575, 0.06), date=SU, callouts=[call(-124.2175, 41.752, "29", "CITY BLOCKS HIT", color="blue")])),
  photo("with a hundred and", PH_ODD, "The Odd Fellows Hall, moved thirty feet, 1964"),
  m("and eleven people were", v(near(-124.2, 41.66, 0.7), places=[CRESCENT, KLAMATH],
                                callouts=[call(-124.4, 41.62, "11", "PEOPLE DEAD ALONG THIS SHORE", color="red")])),
  photo("The town did rebuild", PH_CC12, "Crescent City, 2012"),
  photo("heart back. Three blocks", PH_BARBER, "A barber shop carried across Second Street, 1964",
        now={"lon": -124.1995, "lat": 41.7527, "span": 0.06, "at": "were cleared for a", "then": "1964", "label": "SECOND STREET"}))
P("P19",
  m(0, v(DNV, highlight=[DEL], places=[CRESCENT, KLAMATH]),
    step("a warm storm ran", clear=True, view=near(-124.3, 40.9, 5.4), arrows=[arrow((-126.4, 39.6), (-124.0, 40.6), "red", "Warm storm")]),
    step("and dropped as much", callouts=[call(-125.8, 41.7, "22 IN", "OF RAIN IN TWO DAYS", color="blue")]),
    step("Every river on this", clear=True, view=RIVERS, routes=[
        line("klamath", "Klamath", "blue", 2.0, on=RIVERS), line("trinity", "Trinity", "blue", 2.0, on=RIVERS), line("eel", "Eel", "blue", 2.0, on=RIVERS)])))
P("P20",
  film(0, FLOOD, 490, "Where the Eel meets the Van Duzen, December 1964"),
  m("On the Eel River", v(near(-124.0, 40.3, 2.2), routes=[line("eel", "Eel River", "blue", 2.4, on=near(-124.0, 40.3, 2.2))], places=[SCOTIA]),
    step("seven hundred and fifty-two", callouts=[call(-124.65, 40.0, "752,000", "CUBIC FEET A SECOND", color="blue")])),
  chart("That is more than", "Water going past every second", "cubic feet",
        [["Eel River, December 1964", 752000], ["Mississippi at New Orleans, usual", 600000]], "USGS; National Park Service"),
  film("Almost every river gauge", FLOOD, 522, "Flooded homes in Humboldt County, December 1964"))
P("P21",
  m(0, v(near(-124.0, 41.53, 0.7), routes=[line("klamath", "Klamath River", "blue", 2.6, on=near(-124.0, 41.53, 0.7))], places=[KLAMATH]),
    step("the water rose higher", callouts=[call(-124.2, 41.44, "RECORD FLOOD", "HIGHER THAN IN 1861-62", color="blue")])),
  film("The government report says", FLOOD, 1056.5, "The town of Klamath, December 1964"),
  film("The highway bridge broke", FLOOD, 1076.5, "The broken bridge at Klamath, December 1964"),
  photo("and only the concrete", PH_BEARS, "What is left of the bridge at Klamath", CROP_BEARS))
P("P22",
  m(0, v(DNV, highlight=[DEL], places=[CRESCENT, KLAMATH]),
    step("and over that decade", callouts=[call(-124.85, 41.75, "-18%", "DEL NORTE COUNTY, 1960-1970", color="red")])),
  photo("The water was not", PH_STACK, "A lumber yard on the north coast, 1972"),
  film("But when the work", FLOOD, 954, "Wrecked homes, December 1964"))
P("P23", photo(0, PH_FRONT, "Front Street, Crescent City, 1964"), ask=("Do you open again", "Open again, or go?"))

# ================================================================== 4. The Water Went South
P("P24",
  satm(0, v(near(-122.75, 40.86, 0.36), date=SU, places=[TRINITYDAM])),
  m("look at all of", v(CAV, highlight=["California@neutral"], places=[SACRAMENTO]),
    step("About three quarters of", callouts=[call(-127.2, 40.6, "75%", "OF THE RAIN AND SNOW", color="blue")]),
    step("but eighty percent of", callouts=[call(-124.6, 34.4, "80%", "OF THE WATER DEMAND", color="gold")])))
P("P25",
  photo(0, PH_AQUEDUCT, "The California Aqueduct, 2012"),
  m("and it starts up", v(near(-121.4, 38.6, 9.5), places=[SHASTADAM, SACRAMENTO],
         arrows=[arrow((-122.35, 40.5), (-120.6, 36.6), "blue", "Water goes south", 0.12)]),
    step("Shasta Dam was finished", clear=True, view=near(-122.4, 40.73, 0.5), places=[SHASTADAM])),
  photo("six hundred and two", PH_SHASTA, "Shasta Dam, 2017", from_map=[-122.4189, 40.7186]),
  photo("There was a mining", PH_SMELTER, "A copper smelter in Shasta County, about 1900"),
  satm("Today it lies under", v(near(-122.41, 40.742, 0.12), date=SU, places=[KENNETT])),
  photo("and families rent houseboats", PH_HOUSEBOAT, "Houseboats on Shasta Lake, 2016"))
P("P26",
  m(0, v(near(-123.3, 41.0, 3.2), routes=[line("trinity", "Trinity River", "blue", 3.0)])),
  photo("In 1964, two new", PH_TDAM3, "Trinity Dam, 2004"),
  m("it through the mountains", v(near(-122.3, 40.0, 3.6), places=[TRINITYDAM],
                              arrows=[arrow((-122.76, 40.7), (-121.95, 39.2), "blue", "To the Central Valley", -0.15)])),
  m("In those years, up", v(near(-122.95, 40.75, 1.2), routes=[line("trinity", "Trinity River", "blue", 1.0, on=near(-122.95, 40.75, 1.2))], places=[LEWISTON],
                            callouts=[call(-123.2, 40.55, "UP TO 90%", "OF THE FLOW TAKEN AWAY", color="red")]),
    step("and salmon lost more", clear=True, routes=[line("trinity", "Trinity River", "blue", 0.6, on=near(-122.95, 40.75, 1.2))], places=[LEWISTON],
         callouts=[call(-123.2, 40.55, "109 MILES", "OF SALMON WATER LOST", color="red")])),
  photo("Since the year 2000", PH_TRIVER, "The Trinity River, 2009"))
P("P27",
  m(0, v(near(-123.1, 41.85, 4.0), routes=[line("klamath", "Klamath River", "blue", 2.6)]),
    step("Power dams had blocked", clear=True, view=near(-122.3, 42.02, 1.1), places=[IRONGATE, COPCO, BOYLE],
         routes=[line("klamath", "", "blue", 0.8, on=near(-122.3, 42.02, 1.1))]),
    step("and in 2002, more", clear=True, view=near(-123.6, 41.65, 2.6), routes=[line("klamath", "Klamath River", "blue", 0.8, on=near(-123.6, 41.65, 2.6))],
         callouts=[call(-124.5, 41.95, "30,000+", "SALMON DEAD IN 2002", color="red")])),
  photo("The tribes who have", PH_YUROK, "Yurok fishing on the Klamath, 2011"),
  photo("twenty years asking for", PH_RALLY, "Calling for the dams to come down, 2006"))
P("P28",
  satm(0, {"view": IGV, "compare": IG_WIPE}, step("and here is the", view=IGV, places=[IRONGATE])),
  photo("the largest dam removal", PH_IGAFTER, "Where Iron Gate Dam stood, September 2024"),
  m("Within two years, more", v(near(-123.2, 41.85, 3.6), routes=[line("", "", "blue", 2.4, LINES["klamath"][::-1])],
                                callouts=[call(-124.35, 42.25, "20,000+", "CHINOOK SALMON BACK", color="teal")])))
P("P29",
  photo(0, PH_KBASIN, "The Klamath Basin, 2011"),
  m("and farmers and fish", v(near(-122.0, 42.0, 2.4), routes=[line("klamath", "Klamath River", "blue", 1.6, on=near(-122.0, 42.0, 2.4))],
                              callouts=[call(-121.5, 41.75, "240,000", "ACRES OF FARMS", color="gold")])),
  satm("And about three hundred", {"view": COPV, "compare": COP_WIPE},
       step("The water is gone", view=COPV, places=[pin("Copco Lake", -122.3036, 41.9794, "Once Copco Lake")])))
P("P30", photo(0, PH_KWILD, "The upper Klamath River, 2016"), ask=("the quiet lake, or", "The quiet lake, or the wild river?"))

# ================================================================== 5. The People the State Sent
P("P31",
  m(0, v(near(-121.8, 40.6, 9.0), layer="night", highlight=[REG]),
    step("it looks at a", view=near(-121.6, 41.2, 6.6), layer="night")),
  photo("In 1942, the United", PH_WOOD1, "Woodland, California, May 20, 1942", year=1942),
  photo("from their homes on", PH_WOOD2, "Waiting for the train, Woodland, 1942"))
P("P32",
  m(0, v(near(-121.2, 41.6, 3.0), highlight=[MOD], places=[TULELAKE])),
  photo("At its peak, it", PH_TULE1, "Tule Lake, November 3, 1942"),
  m("All of Modoc County", v(near(-121.2, 41.55, 2.8), highlight=[MOD], callouts=[
      call(-122.0, 41.8, "18,789", "IN THE CAMP, AT ITS PEAK", color="red"), call(-122.0, 41.3, "8,426", "IN MODOC COUNTY, 2025")])))
P("P33",
  photo(0, PH_TULEGEN, "Tule Lake, February 1943",
        now={"lon": -121.3747, "lat": 41.8894, "span": 0.1, "at": "corner went quiet again", "then": "1943", "label": "THE CAMP"}),
  m("In Del Norte County", v(DNV, highlight=[DEL], callouts=[call(-124.85, 41.75, "20%", "OUT OF WORK, AS REPORTED", color="red")])),
  satm("California chose a site", v(near(-124.15, 41.85, 0.12), date=SU, places=[PELICAN])))
P("P34",
  photo(0, PH_PBAIR, "Pelican Bay State Prison, July 2009"),
  m("Between 1980 and 2000", v(DNV, highlight=[DEL], callouts=[call(-124.85, 41.75, "27,507", "PEOPLE IN 2000, PRISON INCLUDED",
                                                                     count_from=18217)])),
  photo("A town that had", PH_LIGHT, "Battery Point, Crescent City"))
P("P35",
  m(0, v(near(-121.3, 40.45, 3.6), highlight=[LAS], places=[SUSANVILLE])),
  photo("the town of Susanville", PH_SUS1, "Susanville, 2007", from_map=[-120.653, 40.4163]),
  m("Since 2010, Lassen has", v(near(-121.3, 40.45, 3.6), highlight=[LAS],
                                callouts=[call(-122.35, 40.45, "-19.4%", "SINCE 2010", color="red")])))
P("P36", photo(0, PH_PB, "Pelican Bay State Prison"), ask=("would you say yes", "Say yes to the prison?"))

# ================================================================== 6. The Ground That Burns
P("P37",
  m(0, v(REGV, highlight=[REGN]),
    step("every large fire, and", callouts=[call(*SEA, "1950-2025", "EVERY LARGE FIRE ON RECORD")]),
    step("In the whole second", clear=True, highlight=[REGN, BURN50], callouts=[call(*SEA, "11.3%", "BURNED, 1950 TO 1999", color="gold")]),
    step("Since the year 2000", clear=True, highlight=[REGN, BURN00], callouts=[call(*SEA, "27.8%", "BURNED, 2000 TO 2025", color="red")])))
P("P38",
  m(0, v(TRV, highlight=[grey(TRI), "file:burn00_trinity.geojson@accent"], callouts=[call(-124.35, 40.3, "55.4%", "OF TRINITY COUNTY", color="red")]),
    step("Most of that burned", clear=True, highlight=[grey(TRI), "file:burn21_trinity.geojson@accent"], callouts=[call(-124.35, 40.3, "2020-2021", "TWO SUMMERS", color="red")])),
  photo("when one single fire", PH_AUG1, "The August Complex fire, September 2020"))
P("P39",
  m(0, v(near(-122.7, 40.68, 1.0), routes=[line("sr299", "Highway 299", "neutral", 1.6, on=near(-122.7, 40.68, 1.0))], places=[REDDING],
         callouts=[call(-122.95, 40.5, "111°F", "JULY 23, 2018", color="red")])),
  photo("a piece of metal", PH_CARR2, "The Carr Fire, July 2018"),
  m("Within days, the fire", v(near(-122.6, 40.68, 0.9), highlight=[CARR], places=[REDDING])),
  photo("and it was spinning", PH_CARR1, "The Carr Fire near homes, July 2018"))
P("P40",
  photo(0, PH_SLIDE, "A landslide across Highway 299, 2017"),
  m("But when the state's", v(TRV, highlight=[TRI]),
    step("Trinity came second out", callouts=[call(-124.35, 40.3, "2ND OF 58", "COUNTIES BY HOMES AT FIRE RISK", color="red")])),
  photo("A house you cannot", PH_CARR3, "Homes near the Carr Fire, 2018"))
P("P40b", photo(0, PH_AUGROAD, "Smoke of the August Complex, 2020"), ask=("would you build again", "Build again, or start somewhere new?"))

# ================================================================== 7. Who Speaks for the North
P("P41",
  m(0, v(near(-122.5, 41.2, 5.6), highlight=[REG]),
    step("men on the road", clear=True, view=near(-122.65, 41.72, 1.0), places=[YREKA])),
  m("They called it Jefferson", v(near(-122.6, 41.6, 5.2), highlight=[blue(SIS), blue(DEL), blue(TRI), blue(MOD)],
                                  callouts=[call(-122.4, 42.5, "JEFFERSON", "ITS FOUR CALIFORNIA COUNTIES", color="blue")], places=[YREKA])),
  photo("they announced it on", PH_YREKA, "The courthouse in Yreka, 1906", CROP_YREKA, from_map=[-122.6345, 41.7354]))
P("P42",
  m(0, v(near(-123.2, 40.8, 5.0), routes=[line("hwy1", "Highway 1", "red", 1.6)], places=[ROCKPORT, YREKA]),
    step("a way into their", clear=True, view=near(-123.1, 41.6, 2.0), places=[YREKA])),
  photo("A few days later", PH_ARIZONA, "Pearl Harbor, December 7, 1941"))
P("P43",
  m(0, v(CAV, highlight=["California@neutral", REG], callouts=[call(-128.2, 40.9, "1.1%", "OF CALIFORNIANS", color="red")]),
    step("In November 2025, California", clear=True, highlight=["California@neutral"],
         callouts=[call(-127.2, 37.0, "NOVEMBER 2025", "A VOTE ON THE MAP FOR CONGRESS")]),
    step("About sixty-four percent of", clear=True, highlight=["California@neutral"],
         callouts=[call(-127.2, 37.0, "64.4%", "OF THE STATE SAID YES", color="gold")]),
    step("and every county up", clear=True, view=REGV, highlight=[COUNTIES], callouts=[call(*SEA, "NO", "IN ALL SEVEN COUNTIES", color="gold")])),
  m("Now six of these", v(near(-122.9, 39.8, 8.2), highlight=[SIX, MARIN], places=[GOLDENGATE])),
  photo("at the foot of", PH_GOLDEN, "The Golden Gate Bridge from Marin County"))
P("P44",
  m(0, v(near(-120.5, 38.2, 20.0), highlight=["California@neutral", REG])),
  ask=("one person and one", "One person, one vote, or a louder voice?"))

# ================================================================== Ending: The Bears at the Bridge
P("P45",
  m(0, v(REGV, highlight=[REG]),
    step("The mountains turned the", callouts=[call(-125.75, 40.1, "NO ROAD", "THE MOUNTAINS TURNED IT AWAY")]),
    step("and the big trees", callouts=[call(-125.75, 41.6, "FEW MILLS", "THE BIG TREES RAN OUT")])),
  film("The sea and the", FLOOD, 1031, "Ferndale, December 1964"),
  m("the water was sent", v(near(-121.4, 38.9, 9.5), arrows=[arrow((-122.35, 40.5), (-120.9, 37.4), "blue", "Water goes south", 0.12)])),
  photo("and the jobs that", PH_PBAIR, "Pelican Bay State Prison, July 2009"),
  m("Then came the fires", v(REGV, highlight=[REGN, BURN00]),
    step("No single one of", clear=True, highlight=[REG])))
P("P46",
  m(0, v(REGV, highlight=[COUNTIES], callouts=[call(*SEA, "7 OF 7", "FEWER PEOPLE THAN IN 2020", color="red")]),
    step("and in every one", clear=True, highlight=[COUNTIES], callouts=[call(*SEA, "7 OF 7", "MORE DEATHS THAN BIRTHS", color="red")])))
P("P47",
  photo(0, PH_MOUTH, "The mouth of the Klamath River"),
  m("where the old highway", v(near(-124.035, 41.53, 0.10), places=[OLDBRIDGE])),
  photo("One end of it", PH_BEARS, "The two bears on the old bridge, Klamath", CROP_BEARS, from_map=[-124.0451, 41.5241]),
  film("that watched the town", FLOOD, 1066.5, "The flood at Klamath, December 1964"))
P("P48",
  photo(0, PH_FOG, "Fog over the mouth of the Klamath"),
  photo("and every autumn, the", PH_SALMON, "A chinook salmon, 2014"))
P("P49", photo(0, PH_LOST3, "The Lost Coast"), ask=("a better road, a", "What would bring you up here?"))
P("P50",
  m(0, v(near(-120.6, 42.9, 24.0), highlight=[REG]),
    step("thirteen counties just across", highlight=[EOR]),
    step("And every Sunday, we", clear=True, view=near(-100.0, 40.0, 55.0), highlight=[REG, EOR])))
