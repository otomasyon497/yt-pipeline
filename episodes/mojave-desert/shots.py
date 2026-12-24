"""STAGE 2 of mojave-desert: hand-placed shots per paragraph key (written 2026-12-19, as far-west-texas).

Imported by build_script.py. Every shot shows what is being said at that moment; a picture from another year or place says so
in its caption. Lines start AND end inside the frame (line(..., on=VIEW)). Views stay under 25 degrees (render-speed rule);
the night map is followed by a non-map shot. Regions: geo/make_regions.py; lines: geo/make_lines.py; numbers: research.md.
Photos: Wikimedia Commons, public domain (NASA, NARA, LOC, HAER, DVIDS, NPS) or CC BY / CC0 (build/media/mojave-desert/picks.tsv).
"""
import json
import math
from pathlib import Path

from shapely.geometry import LineString, box

from helpers import P, chart, m, near, photo, place, stat, step, v  # noqa: F401

HERE = Path(__file__).parent
# ------------------------------------------------------------------ views
SWV = near(-116.4, 35.4, 9.0)           # Los Angeles to Las Vegas, the whole desert
MOJV = near(-116.0, 35.8, 7.0)          # the ecoregion
NIGHT = near(-116.6, 35.2, 8.5)         # night lights, LA to Vegas
RAINV = near(-117.4, 35.2, 4.6)         # coast, the wall, Barstow, Death Valley
STORMV = near(-118.5, 33.9, 5.0)        # storms off the Pacific: the coast high in frame, above the chapter tag (1:24)
DVV = near(-116.9, 36.3, 1.3)           # Death Valley
BADV = near(-116.83, 36.24, 0.12)       # Badwater basin floor
MULEV = near(-117.4, 35.75, 2.8)        # Harmony to Mojave, the twenty-mule road
BORV = near(-117.68, 35.035, 0.09)      # Rio Tinto borax pit (NAIP covers it fully here; wider views run into the Edwards AFB gap)
TRONAV = near(-117.36, 35.73, 0.22)     # Searles Lake and Trona
TRAILV = near(-112.0, 35.4, 14.0)       # Old Spanish Trail, Santa Fe to Los Angeles
RAILV = near(-115.85, 34.75, 3.0)       # Barstow to Needles
AMBV = near(-115.745, 34.558, 0.08)     # Amboy
I15V = near(-116.65, 35.1, 3.9)         # I-15, LA to Las Vegas
BAKV = near(-116.073, 35.266, 0.08)     # Baker
LAQV = near(-118.3, 35.4, 3.4)          # Owens Valley to the San Fernando Valley
CRAV = near(-115.9, 34.1, 4.3)          # Colorado River Aqueduct
EBV = near(-117.95, 34.55, 1.7)         # East Branch, Antelope Valley to Silverwood
MRV = near(-116.85, 34.75, 1.6)         # Mojave River
AFTV = near(-116.38, 35.04, 0.1)        # Afton Canyon
BARV = near(-117.02, 34.89, 0.15)       # Barstow
CADV = near(-115.45, 34.35, 0.9)        # Cadiz valley
IVAV = near(-115.46, 35.556, 0.1)       # Ivanpah
IRWV = near(-116.65, 35.35, 1.1)        # Fort Irwin
CHLV = near(-117.6, 35.8, 1.8)          # China Lake
TWPV = near(-116.0, 34.35, 1.3)         # Twentynine Palms and Wonder Valley
WONV = near(-115.9, 34.16, 0.1)         # Wonder Valley cabins
GOLDV = near(-116.889, 35.426, 0.08)    # Goldstone
EDWV = near(-117.83, 34.93, 0.36)       # Rogers Dry Lake (no NAIP over the base: Sentinel-2 only, keep it wide)
MJPV = near(-118.15, 35.06, 0.08)       # Mojave Air and Space Port
SCLAV = near(-117.385, 34.6, 0.08)      # Victorville airport
CALV = near(-117.93, 35.15, 0.35)       # California City's streets
CALPV = near(-117.985, 35.126, 0.08)    # Central Park lake
HAVV = near(-114.6, 34.45, 1.6)         # Havasu and the river
LBRV = near(-114.347, 34.472, 0.08)     # London Bridge
LVV = near(-115.15, 36.15, 0.6)         # Las Vegas
CLARKV = near(-115.2, 36.2, 2.4)        # Clark County
STGV = near(-113.58, 37.1, 0.3)         # St. George
VVV = near(-117.35, 34.42, 0.8)         # Cajon Pass and the Victor Valley
PRESV = near(-115.6, 35.15, 1.6)        # the preserve

REG = "file:region.geojson@red"
REGN = "file:region.geojson@neutral"
REGB = "file:region.geojson@accent"
PAO = "file:pa_over.geojson@blue"
CELLS = "file:cells90.geojson@red"
CLARK = "file:county_clark.geojson@blue"
DEVA, JOTR, MOJA, LAKE = (f"file:park_{c}.geojson@accent" for c in ("deva", "jotr", "moja", "lake"))
IRW, CHL, EDW, TWP = (f"file:base_{c}.geojson@red" for c in ("irwin", "chinalake", "edwards", "twentynine"))
CALC = "file:city_california_city.geojson@red"
HAVC = "file:city_lake_havasu_city.geojson@blue"
STGC = "file:city_st_george.geojson@blue"
VICC = "file:city_victorville.geojson@blue"
# Every federal area at once, unnamed: eight names crowded the map and hopped about as the camera moved (9:43).
FED_QUIET = [h + ":quiet" for h in (DEVA, JOTR, MOJA, LAKE, IRW, CHL, EDW, TWP)]


def grey(h):
    return h.split("@")[0] + "@neutral"


def pin(name, lon, lat, label=None):
    return place(name, lon, lat, label, "pin")


# ------------------------------------------------------------------ places (Wikipedia coordinates)
LA = place("Los Angeles", -118.2437, 34.0522, "Los Angeles", "city")
LV = place("Las Vegas", -115.1398, 36.1699, "Las Vegas", "city")
SANTAFE = place("Santa Fe", -105.9378, 35.687, "Santa Fe", "capital")
BARSTOW = pin("Barstow", -117.0228, 34.8958)
BADWATER = pin("Badwater", -116.8325, 36.2297)
HARMONY = pin("Harmony Borax Works", -116.875, 36.48)
MOJAVE = pin("Mojave", -118.1739, 35.0525)
BORON = pin("Boron", -117.6489, 34.9994)
BORMINE = pin("Boron mine", -117.69, 35.04)
TRONA = pin("Trona", -117.3703, 35.7627)
RIDGE = pin("Ridgecrest", -117.6709, 35.6225)
AMBOY = pin("Amboy", -115.7444, 34.558)
CADIZ = pin("Cadiz", -115.51, 34.52)
DANBY = pin("Danby", -115.359, 34.649)
NEEDLES = pin("Needles", -114.6144, 34.8481)
BAKER = pin("Baker", -116.0731, 35.2655)
AFTON = pin("Afton Canyon", -116.38, 35.04)
VICTOR = pin("Victorville", -117.2928, 34.5362)
LANC = pin("Lancaster", -118.1542, 34.6868)
CALCITY = pin("California City", -117.9859, 35.1258)
HAVASU = pin("Lake Havasu City", -114.3225, 34.4839)
STGEORGE = pin("St. George", -113.5684, 37.0965)
TWENTYNINE = pin("Twentynine Palms", -116.0542, 34.1356)
WONDER = pin("Wonder Valley", -115.9, 34.16)
GOLDSTONE = pin("Goldstone", -116.889, 35.4267)
EDWARDS = pin("Edwards AFB", -117.8834, 34.9054)
IRWIN = pin("Fort Irwin", -116.684, 35.263)
IVANPAH = pin("Ivanpah", -115.4552, 35.5568)
SILVER = pin("Silverwood Lake", -117.33, 34.29)
SFV = pin("San Fernando Valley", -118.45, 34.2)
LONEPINE = pin("Owens Valley", -118.06, 36.6)
PARKER = pin("Lake Havasu", -114.15, 34.3)
KELSO = pin("Kelso", -115.6536, 35.0122)


def call(lon, lat, value, label=None, **kw):
    return {"where": [lon, lat], "value": value, **({"label": label} if label else {}), **kw}


def arrow(a, b, color="blue", label=None, bend=0.2):
    return {"from": list(a), "to": list(b), "color": color, "bend": bend, **({"label": label} if label else {})}


def satm(at, *steps, **kw):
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


# ------------------------------------------------------------------ photos (build/media/mojave-desert/picks.tsv)
PH_JOSHUA = "2017-03-05 USA, CA, Joshua Tree DSC 0874 DxO.jpg"
PH_JOSHUA2 = "2017-03-05 USA, CA, Joshua Tree DSC 0879 DxO.jpg"
PH_ROAD = "A very long and very brown road in the Mojave National Preserve in California LCCN2013631122.tif"
PH_ROYS = "Amboy (15107043407).jpg"
PH_ROYS66 = "Route 66 at Roy's.jpg"
PH_ROYSDUSK = "Roy's Motel & Cafe at dusk.jpg"
PH_CALBLVD = "California city boulevard (28709921564).jpg"
PH_CALPAN = "California City - panoramio.jpg"
PH_CALPARK = "Central Park, California City, California.jpg"
PH_CALPROC = "Proctor boulevard, California city (29224636192).jpg"
PH_IRWIN = "'Bulldog' brigade trains at NTC DVIDS418526.jpg"
PH_IRWIN2 = "'Ready First Brigade' Troops Prepare for Deployment at National Training Center DVIDS204375.jpg"
PH_IRWACT = '"Hunters" and Iraqi army run insurgents out of town DVIDS46688.jpg'
PH_BADWALK = "119 F - panoramio.jpg"
PH_BADOLD = "Bad Water and Telescope Peak, Death Valley National Monument, California - DPLA - d28da371315d32b3da6c250534d188bb.jpg"
PH_BADSALT = "Badwater (247367949).jpeg"
PH_MOHAVE = ('Four Mojave Indian chiefs-The second file from the left is "Rowdy", a Yuma Indian, acting as interpreter '
             'LCCN99471781.jpg')
PH_MOHHOUSE = "PSM V41 D821 House style built by mojave indians of arizona.jpg"
PH_MULEOLD = "20 mule Borax team, Mojave, Cal. Valley line LCCN2013647267.jpg"
PH_MULEDV = "20 Mule Team in Death Valley.jpg"
PH_WAGONS = ('"Twenty mule team" borax wagons at the Harmony Borax Works in California\'s Death Valley LCCN2013631223.tif')
PH_HARMONY = "Borax Smith's mine at Borate or Harmony, California, ca.1890-1900 (CHS-1598).jpg"
PH_BORON = "Rio Tinto Boron mine and plant.jpg"
PH_TRONAPL = "Argus Cogeneration Plant.jpg"
PH_SVM = "Searles Valley Mineral Company Building.jpg"
PH_CAJON = "AT&SF in Cajon Pass one evening in August 1981 (31465605552).jpg"
PH_CAJON2 = ("ATSF 3419, 3398, 3386, and 4 more including what looks like a CF7 just east of Summit, CA (Cajon Pass) in August "
             "1981 (31578941511).jpg")
PH_KELSO = "Kelso Depot Mojave Preserve (49030556192).jpg"
PH_I15 = ("Sunset over the Soda Mountains and the Barstow Freeway (Interstate Highway 15) east of Baker, California "
          "LCCN2013630754.tif")
PH_BAKER = "2010-0615-BakerCA.jpg"
PH_LAAQ = ("FIRST AND SECOND AQUEDUCTS LOOKING EAST-NORTHEAST - Los Angeles Aqueduct, From Lee Vining Intake (Mammoth Lakes) "
           "to Van Norman Reservoir Complex (San Fernando Valley), Los Angeles, Los HAER CA-298-83.tif")
PH_CRAMAP = "Colorado-River-Aqueduct-Map1.jpg"
PH_AFTON = "Afton Canyon (32916606184).jpg"
PH_AFTON2 = "Afton Canyon (32916610284).jpg"
PH_MRBRIDGE = "Mojave River Narrows bridge near Victorville, ca.1905-1910 (CHS-1481).jpg"
PH_SODA = "Barren salt flats on road to Zyzzyx - panoramio.jpg"
PH_TORT = "Mojave Desert Tortoise (Gopherus agassizii) (6012499810).jpg"
PH_TORT2 = "Desert Tortoise in the Mojave Desert (28563281534).jpg"
PH_IVANPAH = "Ivanpah Solar Electric Generating System (ISEGS) (14010508645).jpg"
PH_IVAFENCE = "Desert Tortoise Enclosure at Ivanpah Solar Electricity Generating Plant (14010958854).jpg"
PH_CHLAKE = "AIM-9 explodes F-89 ground target 1979.jpeg"
PH_WONDER = "Shadow Mountain Road. Wonder Valley. August 2, 2022.jpg"
PH_GOLD = "Dawn in the Apollo Valley, Goldstone Deep Space Communications Complex.jpg"
PH_GOLDAIR = "Goldstone Deep Space Communication Complex - GPN-2000-000506.jpg"
PH_NEPTUNE = "Neptune Full Disk View - GPN-2000-000443.jpg"
PH_STS1 = ("The Space Shuttle Columbia on Rogers Dry lakebed at Edwards AFB after landing to complete its first orbital mission "
           "on April 14, 1981 (ECN-14697).jpg")
PH_STS1CROWD = ("Large crowds gathered on Rogers Dry Lake at Edwards AFB to see the first landing of the Space Shuttle Columbia, "
                "completing its first orbital mission (ED06-0045-2).jpg")
PH_SS1 = "White Knight ^ Space Ship 1 - Flickr - rmahle.jpg"
PH_SS1LAND = "Space Ship 1 Landing - Flickr - rmahle.jpg"
PH_SCLA = "2009-0727-CA-VictorvilleBoneyard.jpg"
PH_SCLA2 = "Parked planes at Southern California Logistics Airport.jpg"
PH_MOJPORT = "Mojave Air and Space Port.jpg"
PH_LBR72 = "ENGLAND'S LONDON BRIDGE, \"AT HOME\" IN LAKE HAVASU CITY SINCE 1971 - NARA - 548816.jpg"
PH_LBRAIR = "London Bridge, Lake Havasu City - 2011 (Aerial Photo).jpg"
PH_LBRARM = ("LONDON BRIDGE, TRANSPLANTED HERE IN 1971, CROSSES ARM OF HAVASU LAKE, WHICH IS FED BY COLORADO RIVER - NARA - "
             "548945.jpg")
PH_VEGASGRID = "05 Rainbow Park baseball fields in Las Vegas - Creative Commons free photo with attribution.jpg"
PH_VEGASEDGE = "A Las Vegas compound from the air (3192203566).jpg"
PH_VEGASHWY = ("Aerial view of Las Vegas, Nevada, and the spaghetti-bowl maze of highways into and around it "
               "LCCN2011633162.tif")
PH_STG = "20230831 St George Panorama 7629 1 (53189688199).jpg"
PH_HELEN = "2009-0727-CA-Helendale.jpg"
# "Needles sf.jpg" (until 2026-12-24) is a sea rock at the Golden Gate, not the town: always read the file page (tools/photo_words.py)
PH_NEEDLES = ("IRRIGATED BY WATER FROM THE COLORADO RIVER, NEWLY PLANTED COTTON FIELD NEAR NEEDLES WILL PRODUCE FAST RESULTS IN THE... "
              "- NARA - 548997.jpg")  # public domain, 1972

# ================================================================== Hook
P("P0",
  m(0, {"view": SWV, "highlight": [], "places": [LA, LV]},
    step("and this red line", view=SWV, highlight=[REG]),
    step("Millions of people live", view=MOJV, highlight=[REG, PAO],
         callouts=[call(-116.0, 33.6, "PENNSYLVANIA", "AT THE SAME SCALE", color="blue")]),
    step("yet look closely at", clear=True, view=MOJV, highlight=[REGN, CELLS]),
    step("At the last census,", view=MOJV, highlight=[REGN, CELLS],
         callouts=[call(-116.0, 33.6, "3,657,878", "PEOPLE, 2020 CENSUS", color="red")]),
    step("and ninety percent of", view=MOJV, highlight=[REGN, CELLS],
         callouts=[call(-116.0, 33.6, "90 % ON 2.4 %", "OF THE PEOPLE / OF THE LAND", color="red")]), cut=False))
P("P0b",
  m(0, v(NIGHT, layer="night", highlight=[]),
    step("Las Vegas burns at", layer="night", places=[LV]),
    step("the whole Los Angeles", layer="night", places=[LV, LA]),
    step("while in between lies", layer="night", highlight=[REG])),
  photo("broken only by a", PH_ROAD, "A road through the Mojave National Preserve"))
P("P2",
  photo(0, PH_LBRAIR, "London Bridge, Lake Havasu City"),
  m("but the first reason", v(MOJV, highlight=[REGN])))

# ================================================================== 1. The Wall That Takes the Rain
P("P3",
  m(0, v(STORMV, places=[LA], arrows=[arrow((-120.5, 33.85), (-118.3, 34.25), "blue", "PACIFIC STORMS", 0.1)])),
  {"type": "terrain3d", "at": "the San Gabriels and", "terrain3d": {
      "center": [-117.9, 34.35], "size_km": 90, "exaggerate": 1.5, "heading_deg": 20, "orbit_deg": 20, "tilt_deg": 45,
      "title": "The San Gabriel Mountains: the wall"}},
  m("Downtown Los Angeles gets", v(RAINV, places=[LA, BARSTOW, BADWATER],
         callouts=[call(-118.6, 33.6, "14.3 IN", "RAIN A YEAR, LOS ANGELES", color="blue")]),
    step("Barstow gets less than", callouts=[call(-118.6, 33.6, "14.3 IN", "RAIN A YEAR, LOS ANGELES", color="blue"),
                                             call(-116.6, 34.4, "3.8 IN", "BARSTOW", color="red")]),
    step("Death Valley gets a", callouts=[call(-118.6, 33.6, "14.3 IN", "RAIN A YEAR, LOS ANGELES", color="blue"),
                                          call(-116.6, 34.4, "3.8 IN", "BARSTOW", color="red"),
                                          call(-118.05, 36.05, "2.2 IN", "DEATH VALLEY", color="red")])))
P("P3b",
  m(0, v(DVV, places=[BADWATER])),
  photo("Water runs down into", PH_SODA, "A dry lakebed on the road to Zzyzx"))
P("P4",
  m(0, v(MOJV, highlight=[REG])),
  photo("It also has a", PH_JOSHUA, "Joshua trees, Joshua Tree National Park"),
  stat("And it gets hot.", "134 °F", "Death Valley, July 10, 1913: the world's official hottest air",
       "World Meteorological Organization"))
P("P4b",
  photo(0, PH_MOHAVE, "Mohave men, 1887", year=1887),
  m("For centuries they farmed", v(HAVV, places=[NEEDLES], routes=[line("colorado", "Colorado River", "blue", 2.5, on=HAVV)])),
  photo("Even then, life in", PH_MOHHOUSE, "A Mohave house, drawn in 1892"))
P("P5",
  m(0, v(SWV, highlight=[REGN], places=[LV, BARSTOW],
         callouts=[call(-114.6, 36.9, "4.2 IN", "RAIN A YEAR, LAS VEGAS", color="blue"),
                   call(-117.4, 34.3, "3.8 IN", "BARSTOW", color="red")])),
  photo("And the first clue", PH_BADOLD, "Badwater, Death Valley, an old postcard"),
  ask=("The question is what", "Would you live in a desert city like Las Vegas?"))

# ================================================================== 2. The Lakes That Turned to Salt
P("P6",
  m(0, v(DVV, places=[BADWATER])),
  satm("When the climate warmed", v(near(-116.86, 36.12, 0.35), places=[BADWATER])))
P("P6b",
  satm(0, {"view": BADV, "compare": {"before": "2023-12-20/2024-01-15", "after": "2024-02-20/2024-03-02",
                                     "label_before": "JANUARY 2024", "label_after": "FEBRUARY 2024", "seconds": 3.0}}),
  satm("By March, the wind", v(near(-116.85, 36.3, 0.5), date="2024-03-10/2024-03-31", places=[BADWATER])))
P("P7",
  photo(0, PH_HARMONY, "Borax works in the desert, 1890s", year=1890),
  photo("The Harmony Borax Works", PH_WAGONS, "Twenty-mule-team wagons at the Harmony Borax Works"),
  m("Each trip ran a", v(MULEV, places=[HARMONY, MOJAVE],
         arrows=[arrow((-116.88, 36.47), (-118.15, 35.07), "red", "165 MILES, ABOUT 10 DAYS", 0.15)])))
P("P8",
  m(0, v(near(-117.7, 35.05, 0.9), places=[BORON, MOJAVE])),
  satm("and in 1957 it", v(BORV, places=[BORMINE])),
  photo("Today it's the largest", PH_BORON, "The borax mine and plant at Boron", from_map=[-117.69, 35.04]),
  stat("Yet the town beside", "2,086", "people in Boron, 2020 (2,253 in 2010)", "US Census Bureau"))
P("P9",
  satm(0, v(TRONAV, places=[TRONA])),
  photo("during the First World", PH_TRONAPL, "The plant at Trona, on Searles Lake"),
  stat("Today, the census place", "11", "people in the census place of Trona, 2020", "US Census Bureau"),
  photo("Many of the plant's", PH_SVM, "Searles Valley Minerals, Trona"))
P("P10",
  m(0, v(MOJV, highlight=[REGN], places=[BARSTOW, BAKER, AMBOY])))

# ================================================================== 3. Built for the Trip Across
P("P10b",
  m(0, v(TRAILV, highlight=[REGN], places=[SANTAFE, LA])),
  m("For years afterward, mule", v(TRAILV, highlight=[REGN], places=[SANTAFE, LA],
         arrows=[arrow((-105.9, 35.7), (-118.2, 34.1), "red", "OLD SPANISH TRAIL, 1829", 0.12)])),
  photo("What the traders wanted", PH_ROAD, "The middle: the eastern Mojave today"))
P("P11",
  m(0, v(RAILV, highlight=[REGN], routes=[line("rail", "Railroad, 1883", "accent", 3.0, on=RAILV)])),
  m("A for Amboy, then", v(RAILV, places=[AMBOY, CADIZ, DANBY, NEEDLES], routes=[line("rail", "", "accent", 2.0, on=RAILV)])),
  photo("Most of them are", PH_KELSO, "Kelso Depot, a railroad stop of 1924, now a visitor center", from_map=[-115.6536, 35.0122]))
P("P12",
  m(0, v(RAILV, places=[AMBOY, BARSTOW, NEEDLES], routes=[line("rt66", "Route 66, 1926", "red", 2.5, on=RAILV)])),
  photo("Amboy got a famous", PH_ROYS66, "Roy's Motel and Café, Amboy"),
  satm("For decades, almost everyone", v(AMBV, places=[AMBOY])))
P("P13",
  m(0, v(RAILV, places=[AMBOY], routes=[line("rt66", "Route 66", "red", 2.0, on=RAILV),
                                       line("i40", "Interstate 40", "accent", 2.5, on=RAILV)])),
  photo("In 2005, the whole", PH_ROYSDUSK, "Roy's at dusk, Amboy"),
  stat("He paid four hundred", "$425,000", "the price of Amboy, 2005", "Los Angeles Times; Planetizen"))
P("P14",
  m(0, v(I15V, places=[LA, LV, BAKER], routes=[line("i15", "Interstate 15", "accent", 3.0, on=I15V)])),
  photo("Most of them cross", PH_I15, "Interstate 15 east of Baker"),
  satm("In Baker, one of", v(BAKV, places=[BAKER])),
  stat("and four hundred and", "442", "people in Baker, 2020 (735 in 2010)", "US Census Bureau"))
P("P15",
  photo(0, PH_NEEDLES, "Cotton field near Needles, on Colorado River water, 1972", crop=(0.012, 0.03, 0.985, 0.975)),
  m("It needs water.", v(MOJV, highlight=[REGN], routes=[line("colorado", "Colorado River", "blue", 2.5, on=MOJV)])))

# ================================================================== 4. The Water Goes Straight Through
P("P16",
  m(0, v(LAQV, places=[LONEPINE, SFV], routes=[line("laaqueduct", "Los Angeles Aqueduct, 1913", "blue", 3.0, on=LAQV)])),
  photo("It was finished in", PH_LAAQ, "The first and second Los Angeles Aqueducts in the western Mojave"),
  stat("On the day it", "30,000", "people watched the water arrive, November 5, 1913",
       "American Society of Civil Engineers; LADWP"))
P("P17",
  m(0, v(CRAV, places=[PARKER, LA], routes=[line("cra", "Colorado River Aqueduct", "blue", 3.0, on=CRAV)])),
  photo("and runs two hundred", PH_CRAMAP, "The Colorado River Aqueduct, map of 1939", year=1939))
P("P18",
  m(0, v(SWV, highlight=[REGN], places=[LA],
         routes=[line("laaqueduct", "", "blue", 2.0, on=SWV), line("cra", "", "blue", 2.0, on=SWV)])),
  photo("The desert towns along", PH_HELEN, "Helendale, on the Mojave River"))
P("P18b",
  m(0, v(EBV, places=[LANC, SILVER], routes=[line("eastbranch", "California Aqueduct, East Branch", "blue", 3.0, on=EBV)])),
  photo("The desert's water agency", PH_CAJON2, "Cajon Pass, where the water and the railroad climb the wall"))
P("P19",
  m(0, v(MRV, places=[VICTOR, BARSTOW, AFTON], routes=[line("mojaveriver", "Mojave River", "blue", 3.0, on=MRV)])),
  photo("but for most of", PH_MRBRIDGE, "The Mojave River near Victorville, about 1905",
        now={"lon": -117.27, "lat": 34.56, "span": 0.06, "at": "and comes up only", "then": "1905", "label": "MOJAVE RIVER"}),
  satm("Then it sinks again", v(AFTV, places=[AFTON])))
P("P20",
  satm(0, v(BARV, places=[BARSTOW])),
  stat("in 1996 a judgment", "1996", "a court judgment sets how much each pumper in the basin may take", "Mojave Water Agency"))
P("P20b",
  m(0, v(CADV, places=[CADIZ, AMBOY],
         arrows=[arrow((-115.4, 34.3), (-116.9, 34.0), "blue", "PIPELINE TO THE CITIES", 0.1)])),
  photo("Tribes and environmental groups", PH_SODA, "The dry Mojave"))
P("P21",
  m(0, v(SWV, highlight=[REGN], routes=[line("laaqueduct", "", "blue", 2.0, on=SWV), line("cra", "", "blue", 2.0, on=SWV)])))

# ================================================================== 5. The Desert Washington Kept
P("P22",
  m(0, v(MOJV, highlight=[REGN, *FED_QUIET],
         callouts=[call(-116.0, 33.6, "83 %", "FEDERAL LAND, BY OUR COUNT", color="red")]),
    step("Some of it is", clear=True, view=MOJV, highlight=[REGN, DEVA, JOTR, MOJA])),
  photo("and created the Mojave", PH_JOSHUA, "Joshua Tree National Park"))
P("P23",
  photo(0, "Baby Mojave Desert tortoise (54154775592).jpg", "A young Mojave desert tortoise"))
P("P23b",
  satm(0, v(IVAV, places=[IVANPAH])),
  photo("surveys had predicted only", PH_IVANPAH, "The Ivanpah solar plant"),
  photo("and the company had", PH_IVAFENCE, "A tortoise enclosure at Ivanpah, 2014"))
P("P24",
  m(0, v(IRWV, highlight=[IRW], places=[IRWIN, BARSTOW])),
  photo("Out in the training", PH_IRWIN2, "A mock town at the National Training Center"),
  photo("During exercises, hundreds of", PH_IRWACT, "An exercise in a mock town, National Training Center, 2006"))
P("P25",
  m(0, v(CHLV, highlight=[CHL], places=[RIDGE, TRONA])),
  photo("It has been a", PH_CHLAKE, "A missile test at China Lake, 1979", year=1979),
  m("And east of Joshua", v(TWPV, highlight=[TWP, JOTR])))
P("P25b",
  m(0, v(MOJV, highlight=[REGN])),
  photo("let Americans claim up", PH_WONDER, "A small-tract cabin, Wonder Valley, 2022", from_map=[-115.9, 34.16]),
  satm("East of Twentynine Palms,", v(WONV, places=[WONDER])),
  m("Thousands have since been", v(TWPV, places=[TWENTYNINE, WONDER])))
P("P26",
  m(0, v(MOJV, highlight=[REGN, *FED_QUIET])),
  ask=("If you could open", "Open the Mojave for new towns, or keep it as it is?"))

# ================================================================== 6. What the Emptiness Is For
P("P27",
  satm(0, v(GOLDV, places=[GOLDSTONE])),
  photo("That first dish is", PH_GOLD, "Antennas at Goldstone today"))
P("P28",
  stat(0, "2.8 BILLION MI", "from Earth to Voyager 2 at Neptune, 1989", "NASA"),
  photo("The pictures it sent", PH_NEPTUNE, "Neptune, from Voyager 2, 1989"))
P("P29",
  satm(0, v(EDWV, places=[EDWARDS]), step("a dry lakebed", view=near(-117.83, 34.93, 0.32))),
  photo("that runs for miles.", PH_STS1, "Columbia on Rogers Dry Lake, April 14, 1981",
        now={"lon": -117.83, "lat": 34.93, "span": 0.1, "at": "the first space shuttle,", "then": "1981", "label": "ROGERS DRY LAKE"}))
P("P29b",
  satm(0, v(MJPV, places=[MOJAVE])),
  photo("was carried up from", PH_SS1, "SpaceShipOne under its mother ship, White Knight"),
  photo("It was the first", PH_SS1LAND, "SpaceShipOne lands at Mojave"))
P("P30",
  photo(0, PH_SCLA, "Stored airliners at Victorville"),
  satm("At Victorville, Qantas parked", v(SCLAV, places=[VICTOR])),
  photo("Its old Boeing 747s", PH_MOJPORT, "Stored jets at the Mojave Air and Space Port"))
P("P31",
  photo(0, PH_SCLA2, "Parked planes, Victorville, 2020"),
  m("But in a few", v(MOJV, highlight=[REGN, CALC, HAVC], places=[CALCITY, HAVASU])))

# ================================================================== 7. Two Cities on Empty Ground
P("P32",
  m(0, v(near(-117.95, 35.13, 0.9), highlight=[CALC], places=[CALCITY])),
  photo("He drew up a", PH_CALPAN, "California City's streets, cut into the desert", from_map=[-117.93, 35.15]))
P("P33",
  stat(0, "204 SQ MI", "of land in California City, the 3rd-largest city in California", "US Census Bureau, Gazetteer 2020"),
  satm("Its streets were scraped", v(CALV)),
  photo("Most of those lots", PH_CALPROC, "A California City street with no houses"),
  satm("The lake in its", v(CALPV, places=[CALCITY])),
  stat("In 2020, California City", "14,973", "people in California City, 2020", "US Census Bureau"))
P("P34",
  m(0, v(HAVV, highlight=[HAVC], places=[HAVASU], routes=[line("colorado", "Colorado River", "blue", 2.5, on=HAVV)])),
  stat("he bought London Bridge", "$2,460,000", "the price of London Bridge, 1968", "History.com; Lake Havasu City"),
  satm("It was taken apart,", v(LBRV, places=[HAVASU])))
P("P35",
  chart(0, "People, 2020", "", [["Lake Havasu City", 57144], ["California City", 14973]], "US Census Bureau", highlight=0),
  photo("The difference is right", PH_LBRAIR, "London Bridge and the channel, 2011"),
  m("California City was built", v(near(-116.2, 34.8, 4.4), highlight=[CALC, HAVC], places=[CALCITY, HAVASU],
         routes=[line("colorado", "Colorado River", "blue", 2.5, on=near(-116.2, 34.8, 4.4))])))
P("P36",
  m(0, v(CLARKV, highlight=[CLARK], places=[LV])),
  photo("and later took its", PH_VEGASHWY, "Las Vegas from the air"),
  stat("Today Clark County alone", "6 IN 10", "of the Mojave's people live in Clark County (2,265,461 of 3,657,878)",
       "US Census Bureau 2020; our count"))
P("P36b",
  photo(0, PH_STG, "St. George, Utah, 2023"),
  stat("from about fifty thousand", "95,342", "people in St. George, 2020 (49,663 in 2000)", "US Census Bureau"))
P("P36c",
  m(0, v(VVV, highlight=[VICC], places=[VICTOR], routes=[line("i15", "Interstate 15", "accent", 2.0, on=VVV)])),
  photo("the main gap in", PH_CAJON, "Cajon Pass at dusk, 1981", year=1981),
  stat("Victorville had about sixty-four", "134,810", "people in Victorville, 2020 (64,029 in 2000)", "US Census Bureau"))

# ================================================================== Ending: Where the Water Stops
P("P37",
  m(0, v(RAINV, highlight=[REGN], places=[LA])),
  photo("The old lakes left", PH_BADOLD, "Badwater, Death Valley"),
  photo("The railroad and the", PH_ROYS66, "Route 66 at Amboy"),
  m("The rivers that do", v(SWV, highlight=[REGN], routes=[line("laaqueduct", "", "blue", 2.0, on=SWV),
                                                            line("cra", "", "blue", 2.0, on=SWV)])),
  m("And most of the", v(MOJV, highlight=[REGN, *FED_QUIET])))
P("P38",
  m(0, v(MOJV, highlight=[REGN, CELLS], places=[LV, HAVASU, STGEORGE, VICTOR])),
  photo("Everywhere else, the desert", PH_BADSALT, "Salt on the floor of Death Valley"),
  photo("or park a jumbo", PH_SCLA, "Stored jets at Victorville"))
P("P39",
  m(0, v(NIGHT, layer="night", highlight=[], places=[KELSO])),
  photo("The sky is black", PH_JOSHUA2, "Joshua Tree National Park"),
  m("That's Las Vegas, the", v(PRESV, places=[KELSO, LV])))
