"""Builds script.json for eastern-oregon.  python build_script.py

Same production logic as episodes/northern-idaho (hand-placed shots, a photo or map frame at most twice, 60 s apart,
every reason opens on a painted map). The narration lives in drafts/narration.md; every sentence comes from
research.md. Photos and satellite tests: visuals.md. Regions: geo/make_regions.py; measurements: geo/measure_*.py.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
from schema import Paragraph  # noqa: E402


def near(lon, lat, span):
    return {"lon": lon, "lat": lat, "span": span}


def place(name, lon, lat, label=None, kind="site", icon=None):
    d = {"name": name, "lon": lon, "lat": lat, "kind": kind, "label": label if label is not None else name}
    if icon:
        d["icon"] = icon
    return d


def m(at, *steps, text=None, cut=True):
    s = {"type": "map", "at": at, "map": {"steps": list(steps)}}
    if cut:
        s["map"]["cut"] = True
    if text:
        s["on_screen_text"] = text
    return s


def step(at, **kw):
    return {"at": at, **kw}


_uses: dict = {}


def fresh(view):
    """Wide views come back with new content; frame each use a little differently so no map frame is seen twice."""
    if view["span"] <= 2.5:
        return view
    key = (view["lon"], view["lat"], view["span"])
    k = _uses.get(key, 0)
    _uses[key] = k + 1
    if k == 0:
        return view
    dx, dy = [(0.05, 0.02), (-0.05, -0.02), (0.03, -0.04), (-0.03, 0.04), (0.07, 0.0), (-0.07, 0.0), (0.0, 0.05), (0.0, -0.05)][(k - 1) % 8]
    zoom = [1.08, 1.16, 1.24, 1.12, 1.2, 1.04, 1.28, 1.32][(k - 1) % 8] * (1.03 ** ((k - 1) // 8))  # out only: prefit snaps zoom-ins back
    return {"lon": round(view["lon"] + dx * view["span"], 3), "lat": round(view["lat"] + dy * view["span"], 3), "span": round(view["span"] * zoom, 3)}


def v(view, at=None, **kw):
    d = {"view": fresh(view), **kw}
    if at is not None:
        d["at"] = at
    return d


SAT_MIN_SPAN = 0.08

SU = "2025-06-15/2025-09-10"    # Oregon early summer 2025: scratch eosat.py 2026-11-28


def sat(at, lon, lat, span, label=None, date=SU, **kw):
    return m(at, v(near(lon, lat, max(span, SAT_MIN_SPAN)), date=date, **kw), text=label)


def photo(at, name, text=None):
    d = {"type": "photo", "at": at, "photo": name if name.startswith("File:") else "File:" + name}
    if text:
        d["on_screen_text"] = text
    return d


def stat(at, value, label, source, note=None):
    s = {"value": value, "label": label, "source": source}
    if note:
        s["note"] = note
    return {"type": "stat", "at": at, "stat": s}


def chart(at, title, unit, data, source, reveal=None, highlight=0, kind="bar"):
    c = {"type": kind, "title": title, "unit": unit, "data": data, "source": source, "highlight": highlight}
    if reveal:
        c["reveal"] = reveal
    return {"type": "chart", "at": at, "chart": c}


TEXT = {}
HEADS = []
for line in (HERE / "drafts" / "narration.md").read_text(encoding="utf-8").splitlines():
    if line.startswith("## "):
        mt = re.match(r"## (?:\d+\. )?(.+?) \((\w+)\)", line)
        HEADS.append((mt.group(1), mt.group(2)))
    mp = re.match(r"(P\w+)(?: \([^)]*\))?: (.+)", line)
    if mp:
        TEXT[mp.group(1)] = mp.group(2).strip()


def P(key, *shots, ask=None):
    d = {"text": TEXT[key], "shots": list(shots)}
    if ask:
        d["ask"] = {"at": ask[0], "text": ask[1]}
    return d




# ------------------------------------------------------------------ views (painted views stay above 2.5 degrees)
USAW = {"lon": -98.0, "lat": 40.0, "span": 52.0}     # the lower 48
WESTUS = {"lon": -108.0, "lat": 42.5, "span": 30.0}  # Missouri to the Pacific
NWV = {"lon": -118.5, "lat": 44.5, "span": 12.0}     # Oregon, Idaho, Washington
ORV = {"lon": -120.6, "lat": 44.1, "span": 8.0}      # Oregon
EASTV = {"lon": -119.3, "lat": 44.0, "span": 6.0}    # eastern Oregon
SEV = {"lon": -119.2, "lat": 43.0, "span": 4.2}      # the southeast: Harney, Lake, Malheur
NEV = {"lon": -118.0, "lat": 45.1, "span": 3.0}      # Baker, Wallowa
CENTV = {"lon": -120.8, "lat": 43.6, "span": 3.2}    # Fort Rock / Christmas valleys
CENTN = {"lon": -120.7, "lat": 44.8, "span": 2.8}    # Wasco / Jefferson: the ranch and Antelope
NORTHV = {"lon": -120.6, "lat": 45.6, "span": 4.2}   # the Columbia: Oregon City to Walla Walla

E_RED = "file:east.geojson@red"
E_ALT = "file:east.geojson@alt"
W_ALT = "file:west.geojson@alt"
OR_ALT = "file:oregon.geojson@alt"
WILL_RED = "file:willamette.geojson@red"
SE_RED = "file:southeast.geojson@red"
HAR_RED = "file:harney.geojson@red"
LAKE_RED = "file:lake.geojson@red"
WAS_RED = "file:wasco.geojson@red"
DES_RED = "file:deschutes.geojson@red"
MU_RED = "file:morrow_umatilla.geojson@red"
GI_RED = "file:gi13.geojson@red"
ID_ALT = "file:idaho.geojson@alt"
NJ_BLUE = "file:new_jersey.geojson@blue"

# ------------------------------------------------------------------ sources (research.md)
CENSUS = "US Census Bureau, 2020 census"
OWN_POP = "Own count: 2020 census, Oregon counties (geo/measure_population.py)"

# ------------------------------------------------------------------ photos (visuals.md; PD / CC0 / CC BY)
PH_GORGE2 = "Columbia river gorge from crown point.jpg"
PH_BRIDALVEIL = "Basalt Cliffs at Bridal Veil, Columbia River Gorge National Scenic Area.jpg"
PH_BIGEDDY = "Mt. Hood from Big Eddy on the Columbia River near The Dalles, Oregon (3387136415).jpg"
PH_MILLCREEK = "Mill Creek Auto Court, The Dalles, Oregon (77952).jpg"
PH_STEENS_GORGE = "Big Indian Gorge on Steens Mountain (54686729792).jpg"
PH_STEENS_CLOUD = "Cloud formations over Steens Mtn OR.jpg"
PH_HOTSPRING = "Steaming hot springs near the Alvord Desert, October 2021.jpg"
PH_XMAS_HOME = "Christmas valley home I (8455107807).jpg"
PH_FR2 = "Fort Rock (8491408857).jpg"
PH_FR3 = "Fort Rock IMG 7680 (36696421774).jpg"
PH_FR4 = "Fort Rock IMG 7686 (37406039661).jpg"
PH_HART1 = "Hart Lake, adjacent to the Warner Wetlands ACEC (24212694047).jpg"
PH_HART2 = "Hart Lake, adjacent to the Warner Wetlands ACEC (38363720674).jpg"
PH_MUDLAKE = "Mud Lake at the Narrows - DPLA - 28c9b40e410d3c0b42f9cd94094e381d.jpg"
PH_GEESE = "Wild geese, circa 1934 (6478688733).jpg"
PH_MAL_ISLAND = "Man-made island in Malheur Lake 01.jpg"
PH_LOGTRUCK2 = "Truck load of ponderosa pine, Edward Hines Lumber Co. operations in Malheur National Forest, Grant County, Oregon LCCN2017877600.jpg"
PH_TR_ECHO = "Echo Meadows Interpretive Site (30603684711).jpg"
PH_TR_SIGN = "NHOTIC 7 (13986583875).jpg"
PH_TR_X1 = "-mypubliclandsroadtrip 2016- Teacher Approved, National Historic Oregon Trail Interpretive Center (28958963344).jpg"
PH_TR_X2 = "-mypubliclandsroadtrip 2016- Teacher Approved, National Historic Oregon Trail Interpretive Center (29504046181).jpg"
PH_PEND1 = "Pendleton - DPLA - 2565719342d4fb59823dcb36274b7d1c.jpg"
PH_PEND2 = "Pendleton - DPLA - 3b9859931531fabb4a81c58828ea90df.jpg"
PH_WALLOWA2 = "Wallowa Lake - DPLA - 1180c04aa59151b2963bbc9f288c4345.jpg"
PH_WALLOWA_MTN = "Wallowa Mountains, Joseph - DPLA - ac55241f5a2d47ea9af2a474c4423800.jpg"
PH_RAJ_FEST2 = "The Orange Full Moon Affair een internationaal Bhagwanfestival in het Frans Otte, Bestanddeelnr 931-5921.jpg"
PH_RAJ_FEST3 = "The Orange Full Moon Affair een internationaal Bhagwanfestival in het Frans Otte, Bestanddeelnr 931-5922.jpg"
PH_RAJ_PROT3 = "Demonstratie Bhagwan-aanhangers in Amsterdam tegen arrestatie Bhagwan in de VS e, Bestanddeelnr 933-4728.jpg"
PH_IDCAP1 = "01 Idaho State Capitol Dome.jpg"
PH_BEND_TOWER = "2026 09 18 Tower Theatre Bend, Oregon.jpg"
PH_DALLES_ST = "Second Street, The Dalles, Oregon (3227056548).jpg"
PH_DALLES_AIR = "The Dalles, Oregon from the air.jpg"
PH_DALLES_RIV = "The Dalles OR with Columbia River.jpg"
PH_DALLES2 = "The Dalles, Oregon (2430446506).jpg"
PH_DALLES77 = "The Dalles 1977.jpg"
PH_PORTLAND = "Portland, United States (Unsplash x8xsbx4zfYs).jpg"
PH_HOOD_COL = "Columbia River and Mt Hood (17116091592).jpg"
PH_ALV1 = "Alvord Desert (21987528533).jpg"
PH_ALV2 = "Alvord Desert (22595161812).jpg"
PH_ALV3 = "Alvord Desert (21985913744).jpg"
PH_ALV_CRACK = "Alvord Desert (22608689215).jpg"
PH_STEENS1 = "-mypubliclandsroadtrip 2016- Our Camping Picks, Alvord Desert (27843161651).jpg"
PH_CATTLE = "Cattle grazing on Steens Mountain (42084207980).jpg"
PH_CATLOW = "Catlow Valley Rd., Oregon - Flickr - Bonnie Moreland (free images).jpg"
PH_TR_WAG1 = "-mypubliclandsroadtrip 2016- Teacher Approved, National Historic Oregon Trail Interpretive Center (29504053791).jpg"
PH_TR_WAG2 = "Flag Hill Loop (14104700503).jpg"
PH_TR_WAG3 = "NHOTIC 2 (13986570845).jpg"
PH_TR_WAG4 = "-mypubliclandsroadtrip 2016- Teacher Approved, National Historic Oregon Trail Interpretive Center (29584504205).jpg"
PH_TR_SAGE = "-mypubliclandsroadtrip 2016- Teacher Approved, National Historic Oregon Trail Interpretive Center (28958964544).jpg"
PH_TR_CABIN = "-mypubliclandsroadtrip 2016- Teacher Approved, National Historic Oregon Trail Interpretive Center (29584502615).jpg"
PH_TR_LAND = "NHOTIC 34 (13986625585).jpg"
PH_TR_CENTER = "NHOTIC 37 (13983458001).jpg"
PH_POWDER = "Powder River, Oregon.jpg"
PH_WHITMAN_DRAW = "How Marcus Whitman Saved Oregon scan p. 101.png"
PH_WHITMAN_PAN = "Whitman Mission from Monument Hill in the Summer (a7ee092a-89dc-47e1-98f8-99f2004d5e2a).jpg"
PH_BARLOW_GRAVE = "11-825 Pioneer Woman's Grave, Mt. Hood NF, OR (22030721042).jpg"
PH_BARLOW_SIGN = "Barlow Road Memorial Sign, Mt Hood National Forest (37193441715).jpg"
PH_GORGE = "COLUMBIA RIVER GORGE BETWEEN THE DALLES AND THE HOOD RIVER - NARA - 548143.jpg"
PH_BLUE = "Oregon - Blue Mountains - NARA - 68147264.jpg"
PH_BLUE2 = "Blue Mountains behind Charles Reynolds Rest Area.jpg"
PH_WILL = "Big oak in snow, Willamette Valley, Oregon (40112243973).jpg"
PH_WALLOWA = "Wallowa Lake (10489019274).jpg"
PH_JOSEPH = "Chief Joseph, Nez Perce - NARA - 523606.jpg"
PH_HS1 = "Homestead Village Museum, Fort Rock - DPLA - 03ee660aa01ce457ec4cd2f2173f49be.jpg"
PH_HS2 = "Homestead Village Museum, Fort Rock - DPLA - 0f349a83330a1a9ee41aa3543c883036.jpg"
PH_HS3 = "Homestead Village Museum, Fort Rock - DPLA - 2cfb5cddfdb283aabadb3eaa5a7a2113.jpg"
PH_HS4 = "Homestead Village Museum, Fort Rock - DPLA - 7362a055e8f47960ba23d3bcc035d7b9.jpg"
PH_HS5 = "Homestead Village Museum, Fort Rock - DPLA - 779f5bfb4ff45ea178c862125fd8b557.jpg"
PH_HS6 = "Homestead Village Museum, Fort Rock - DPLA - dacbe0937c75dc6015314167e44705ce.jpg"
PH_FR_HV1 = "Fort Rock, Oregon, USA - Homestead Village - panoramio.jpg"
PH_FR_HV2 = "Fort Rock, Oregon, USA - Homestead Village - panoramio (1).jpg"
PH_FR_PD = "Fort Rock, Fort Rock State Natural Area, Oregon States Parks & Recreation (35941871990).jpg"
PH_FR1 = "Fort Rock IMG 7673 (37148340570).jpg"
PH_FR_RIM = "Day 48- Fort Rock rim (8481388641).jpg"
PH_FR_PANO = "Fort Rock, Oregon, USA - panoramio (1).jpg"
PH_FR_CAVE = "Fort Rock State Park, Oregon - View from top of Fort Rock - Cow Cave - 9000 yr. Sandals - panoramio.jpg"
PH_XMAS = "Christmas Valley (8455109417).jpg"
PH_MAL_HOME = "Former homestead, Malheur Refuge (7071607069).jpg"
PH_HINES_RUIN = "Hines lumber mill, Oregon.jpg"
PH_HINES_NARA = "Photograph of Edward J. Hines Sawmill and Finishing Mill - NARA - 2128650.jpg"
PH_LOGTRUCK = "Truck load of ponderosa pine, Edward Hines Lumber Co, operations in Malheur National Forest, Grant County, Oregon, July 1942.jpg"
PH_REFUGE = "Malheur National Wildlife Refuge, Oregon - Flickr - Bonnie Moreland (free images).jpg"
PH_BIRDING = "Birdwatching and wildlife viewing at Malheur NWR by George Gentry USFWS (54181963403).jpg"
PH_DAMAGE1 = "Damage at Malheur NWR (25377217734).jpg"
PH_DAMAGE2 = "Damage at Malheur NWR (25709376990).jpg"
PH_PELICAN = "American White Pelican Malheur 1908.jpg"
PH_BURNS_SILO = "Silo in Burns, Oregon (13992031779).jpg"
PH_BURNS_GUARD = "Oregon Guard gives back to patriotic Burns-Hines community.jpg"
PH_RAJ = "Osho Rajneesh.jpg"
PH_RAJ_POSTER = "Bhagwan beweging gekwetst door reclame-affiche van het NRC met de tekst profeet, Bestanddeelnr 933-0734-cropped.jpg"
PH_RAJ_DEMO = "Demonstranten dragen een portret van leider Baghwan Shree Rajneesh, Bestanddeelnr 932-4720.jpg"
PH_RAJ_FEST = "The Orange Full Moon Affair een internationaal Bhagwan festival in het Frans Ott, Bestanddeelnr 931-5920.jpg"
PH_RAJ_PROT1 = "Demonstratie Bhagwan-aanhangers in Amsterdam tegen arrestatie Bhagwan in de VS e, Bestanddeelnr 933-4727.jpg"
PH_RAJ_PROT2 = "Demonstratie Bhagwan-aanhangers in Amsterdam tegen arrestatie Bhagwan in de VS e, Bestanddeelnr 933-4730.jpg"
PH_ANT_BLDG = "Antelope OR - abandoned building.jpg"
PH_ANT_PO = "Antelope Oregon post office.jpg"
PH_BEND_MILL = "Bend Old Mill District (52369765343).jpg"
PH_IDCAP = "02 Idaho State Capitol Dome.jpg"
PH_GI_MAP = "Map of Greater Idaho counties as of May 2024.png"

# ------------------------------------------------------------------ places, routes and arrows
PORTLAND = place("Portland", -122.68, 45.52, "Portland", "city")
SALEM = place("Salem", -123.03, 44.94, "Salem", "capital")
BOISE = place("Boise", -116.20, 43.62, "Boise", "capital")
BEND = place("Bend", -121.31, 44.06, "Bend", "city")
REDMOND = place("Redmond", -121.17, 44.27, "Redmond", "city")
KLAMATH = place("Klamath Falls", -121.78, 42.22, "Klamath Falls", "city")
HERMISTON = place("Hermiston", -119.29, 45.84, "Hermiston", "city")
PENDLETON = place("Pendleton", -118.79, 45.67, "Pendleton", "city")
BOARDMAN = place("Boardman", -119.70, 45.84, "Boardman", "site")
BURNS = place("Burns", -119.05, 43.59, "Burns", "city")
REFUGE = place("Refuge HQ", -118.84, 43.27, "Malheur refuge HQ", "site", icon="conflict")
DALLES = place("The Dalles", -121.18, 45.60, "The Dalles", "city")
RAJ = place("Rajneeshpuram", -120.48, 44.83, "Rajneeshpuram", "site")
ANTELOPE = place("Antelope", -120.72, 44.91, "Antelope", "site")
FORTROCK = place("Fort Rock", -121.06, 43.37, "Fort Rock", "site")
CHRISTMAS = place("Christmas Valley", -120.66, 43.24, "Christmas Valley", "site")
ALVORD = place("Alvord", -118.55, 42.50, "Alvord Desert", "site")
STEENS = place("Steens", -118.58, 42.64, "Steens Mountain", "site")
SENECA = place("Seneca", -118.97, 44.13, "Seneca", "site")
BAKER = place("Baker City", -117.83, 44.78, "Baker City", "city")
AUBURN = place("Auburn", -117.98, 44.71, "Auburn, 1862", "site")
WHITMAN = place("Whitman Mission", -118.46, 46.04, "Whitman Mission", "site", icon="conflict")
OREGONCITY = place("Oregon City", -122.61, 45.36, "Oregon City", "city")
L_HOOD = place("hood", -121.70, 45.37, "Mount Hood", "label")
L_JEFF = place("jeff", -121.80, 44.67, "Mount Jefferson", "label")
L_SIS = place("sis", -121.77, 44.13, "Three Sisters", "label")

TRAIL_BIG = [{"from": [-94.42, 39.09], "via": [[-98.5, 40.6], [-102.0, 41.1], [-104.6, 42.2], [-106.3, 42.8], [-108.9, 42.3], [-110.9, 42.1],
                                         [-112.45, 42.9], [-114.9, 42.9], [-117.0, 44.3], [-118.79, 45.67], [-121.18, 45.60]],
              "to": [-122.61, 45.36], "mode": "line", "label": "The Oregon Trail", "color": "red", "seconds": 3.5}]
TRAIL_OR = [{"from": [-117.0, 44.3], "via": [[-117.83, 44.78], [-118.09, 45.32], [-118.45, 45.55], [-118.79, 45.67], [-119.6, 45.75], [-120.5, 45.70]],
             "to": [-121.18, 45.60], "mode": "line", "label": "The trail across the east", "color": "red", "seconds": 3}]
RAFT = [{"from": [-121.18, 45.60], "via": [[-121.6, 45.70], [-122.2, 45.62], [-122.66, 45.62]], "to": [-122.61, 45.36], "mode": "line",
         "label": "By raft, down the Columbia", "color": "blue", "seconds": 2.5}]
BARLOW = [{"from": [-121.18, 45.60], "via": [[-121.15, 45.25], [-121.6, 45.15], [-121.75, 45.27], [-122.05, 45.32]], "to": [-122.61, 45.36],
           "mode": "line", "label": "Barlow Road, 1846", "color": "accent", "seconds": 2.5}]
RAIN = [{"from": [-126.5, 44.6], "to": [-122.4, 44.6], "color": "blue", "label": "Pacific storms", "bend": 0.1}]
TODC = [{"from": [-120.0, 43.6], "to": [-77.03, 38.9], "color": "red", "label": "Federal land", "bend": 0.15}]
DC = place("Washington, D.C.", -77.03, 38.9, "Washington, D.C.", "capital")

chapters = []
heads = iter(HEADS)


def chapter(*paras):
    title, mood = next(heads)
    chapters.append({"title": title, "mood": mood, "paragraphs": list(paras)})


# ================================================================== Hook
chapter(
    P("P0",
      photo(0, PH_DALLES_ST, "The Dalles, Oregon"),
      photo("salad bars of restaurants", PH_MILLCREEK, "The Dalles"),
      stat("Seven hundred and fifty-one", "751 SICK", "Salmonella on restaurant salad bars, autumn 1984", "JAMA 1997 (Torok et al.)")),
    P("P1",
      sat(0, -120.48, 44.83, 0.06, "Where the poison came from: Rajneeshpuram's site today"),
      m("out in the empty", v(EASTV, highlight=[E_RED])),
      stat("That part is most", "69 %", "Of Oregon's land lies east of the Cascades", OWN_POP),
      stat("but fewer people live", "569,844", "People east of the Cascades, 2020 (city of Portland: 652,503)", CENSUS)),
    P("P2",
      m(0, v(NWV, highlight=[E_RED, W_ALT], places=[PORTLAND, BEND]))),
    P("P3",
      photo(0, PH_PORTLAND, "Portland"),
      photo("The other Oregon is", PH_ALV3, "The high desert: Alvord Desert"),
      photo("the desert is the", PH_HOTSPRING, "Hot springs by the Alvord Desert"),
      sat("Bend sits in the", -121.30, 44.10, 0.5, "Bend"),
      stat("and it has almost", "99,178", "Bend in 2020, up from 52,029 in 2000", CENSUS),
      stat("Nearly seventy percent of", "1 IN 8", "Oregonians who live east of the Cascades", OWN_POP),
      stat("Leave Bend out, and", "1 IN 11", "Without Deschutes County (Bend)", OWN_POP)),
    P("P4",
      photo(0, PH_TR_WAG2, "Oregon Trail wagons, Flagstaff Hill"),
      photo("a land rush that", PH_HS3, "Fort Rock homestead museum"),
      photo("and an armed takeover", PH_DAMAGE1, "Malheur refuge, after the 2016 occupation"),
      m("And it runs through", v(NWV, highlight=[GI_RED, ID_ALT], places=[BOISE])),
      stat("thirteen counties out here", "13 COUNTIES", "Passed measures to join Idaho, 2020-2024", "Ballotpedia")),
    P("P5",
      sat(0, -121.75, 44.60, 1.2, "The Cascades from orbit")),
)

# ================================================================== 1. The Wall
chapter(
    P("P6",
      m(0, v(ORV, highlight=[E_RED, W_ALT], places=[L_HOOD, L_JEFF, L_SIS])),
      sat("Mount Hood, Mount Jefferson", -121.70, 45.37, 0.3, "Mount Hood"),
      sat("the Three Sisters. Together", -121.77, 44.13, 0.35, "The Three Sisters"),
      photo("and they split the", PH_HOOD_COL, "Mount Hood above the Columbia")),
    P("P7",
      m(0, v(ORV, highlight=[W_ALT], arrows=RAIN)),
      photo("and drop their water", PH_BRIDALVEIL, "The wet side: the Columbia Gorge"),
      stat("Portland's airport gets about", "37 IN", "Rain and snow a year, Portland airport", "NOAA / NWS, 1991-2020 normals"),
      stat("Cross the crest, and", "11 IN", "A year at Bend, east of the crest", "NOAA, 1991-2020 normals")),
    P("P8",
      m(0, v(SEV, highlight=[SE_RED], places=[ALVORD, STEENS])),
      sat("Under Steens Mountain lies", -118.55, 42.50, 0.35, "Alvord Desert"),
      photo("a dry lake bed", PH_ALV1, "Alvord Desert"),
      stat("that gets roughly seven", "~7 IN", "Of rain a year on the Alvord playa", "BLM"),
      photo("Geographers call this a", PH_STEENS1, "Steens Mountain over the Alvord"),
      photo("and eastern Oregon sits", PH_STEENS_CLOUD, "Clouds over Steens Mountain")),
    P("P9",
      sat(0, -118.97, 44.13, 0.1, "Seneca, Grant County"),
      stat("fell to fifty-four degrees", "54 BELOW ZERO", "Seneca, 10 February 1933: Oregon's record low (°F)", "Western Regional Climate Center"),
      photo("The state's hottest reading", PH_PEND1, "Pendleton"),
      stat("a hundred and nineteen", "119 °F", "Pendleton, 10 August 1898", "Western Regional Climate Center"),
      sat("also on the dry", -118.79, 45.67, 0.12, "Pendleton")),
    P("P10",
      photo(0, PH_TR_SAGE, "Sagebrush country"),
      sat("except where a river", -119.65, 44.65, 0.3, "The John Day River"),
      photo("Land like that feeds", PH_CATTLE, "Cattle on Steens Mountain"),
      photo("A ranch that supports", PH_CATLOW, "Catlow Valley, Harney County")),
    P("P11",
      m(0, v(ORV, highlight=[SE_RED])),
      photo("cover twenty-nine percent of", PH_ALV2, "The southeast: Alvord Desert, Harney County"),
      stat("They hold one percent", "1 %", "Of Oregon's people live on these 29 % of its land", OWN_POP),
      m("Harney County alone is", v(SEV, highlight=[HAR_RED, NJ_BLUE])),
      stat("and fewer than seventy-five", "7,495", "People in Harney County, 10,134 sq mi", CENSUS)),
    P("P12",
      sat(0, -121.31, 44.08, 0.3, "Bend and the dry country around it"),
      photo("The rain decided where", PH_WILL, "The Willamette Valley"),
      photo("What happened next decided", PH_TR_WAG4, "A covered wagon at Flagstaff Hill"),
      photo("and the first people", PH_TR_WAG3, "An Oregon Trail wagon")),
)

# ================================================================== 2. The Road That Went Past
chapter(
    P("P13",
      m(0, v(WESTUS, highlight=[OR_ALT], routes=TRAIL_BIG)),
      stat("somewhere between three and", "300,000+", "Overland travellers 1840-1860 (estimates up to 400,000)", "Oregon Encyclopedia"),
      photo("on the overland trails", PH_TR_WAG1, "Oregon Trail wagons, Flagstaff Hill"),
      m("The ones bound for", v(EASTV, routes=TRAIL_OR, places=[BAKER, PENDLETON, DALLES]))),
    P("P14",
      photo(0, PH_POWDER, "The Powder River"),
      sat("through the Powder River", -117.83, 44.78, 0.12, "The Powder River valley at Baker City"),
      photo("over the Blue Mountains", PH_BLUE, "The Blue Mountains"),
      photo("and down the Columbia", PH_GORGE2, "The Columbia Gorge"),
      m("In the early years", v(NORTHV, highlight=[WILL_RED], places=[DALLES, OREGONCITY], routes=RAFT)),
      photo("and families had to", PH_BIGEDDY, "The Columbia near The Dalles")),
    P("P15",
      m(0, v(ORV, highlight=[WILL_RED], places=[SALEM, PORTLAND])),
      photo("and to them the", PH_HOOD_COL, "Mount Hood, the last barrier"),
      photo("In 1846 a toll", PH_BARLOW_SIGN, "Barlow Road sign, Mount Hood National Forest"),
      m("the Barlow Road, so", v(NORTHV, highlight=[WILL_RED], places=[DALLES, OREGONCITY], routes=BARLOW)),
      photo("Almost nobody stopped on", PH_WILL, "The Willamette Valley")),
    P("P16",
      photo(0, PH_TR_LAND, "Hills above the Oregon Trail center"),
      sat("near Baker City. On", -117.73, 44.81, 0.12, "Flagstaff Hill"),
      photo("the federal government built", PH_TR_CENTER, "National Historic Oregon Trail Interpretive Center")),
    P("P17",
      photo(0, PH_WHITMAN_PAN, "Whitman Mission today, near Walla Walla"),
      stat("Measles swept through the", "1847", "Measles among the Cayuse", "Britannica; Oregon Encyclopedia"),
      m("in November that year", v(NORTHV, highlight=[E_RED], places=[WHITMAN, DALLES])),
      photo("and eleven others at", PH_TR_SIGN, "Oregon Trail Interpretive Center"),
      stat("and in 1856 the", "1856", "Army Order 7: settlers barred east of the Cascades", "Oregon Historical Quarterly"),
      sat("out of the country", -118.80, 45.60, 0.6, "The dry hills around Pendleton")),
    P("P18",
      photo(0, PH_TR_CABIN, "Baker County hills"),
      stat("In October 1861 a", "OCT 1861", "Henry Griffin finds gold near Baker City", "Oregon Encyclopedia"),
      sat("near what is now", -117.90, 44.75, 0.5, "Baker County gold country"),
      sat("A town called Auburn", -117.98, 44.71, 0.12, "Auburn's site today"),
      stat("one of the largest", "~5,000", "Auburn's people by 1862", "Oregon Encyclopedia")),
    P("P19",
      sat(0, -117.98, 44.72, 0.16, "The pines where Auburn stood"),
      sat("The gold towns of", -118.30, 45.00, 0.6, "The Blue Mountains"),
      photo("one after another, and", PH_TR_LAND, "Hills near Baker City"),
      sat("like Baker City, became", -117.83, 44.77, 0.22, "Baker City today")),
    P("P20",
      sat(0, -117.30, 45.20, 0.5, "The Wallowa Mountains"),
      photo("the government pushed out", PH_WALLOWA_MTN, "The Wallowa Mountains at Joseph"),
      photo("The Nez Perce band", PH_JOSEPH, "Chief Joseph"),
      stat("was ordered onto a", "1877", "The Nez Perce ordered out of the Wallowa Valley", "National Park Service"),
      photo("Wallowa County, their old", PH_WALLOWA2, "Wallowa Lake"),
      stat("has about seventy-four hundred", "7,391", "People in Wallowa County, 2020", CENSUS)),
    P("P21",
      photo(0, PH_MAL_HOME, "A former homestead, Malheur refuge"),
      photo("mining camps and a", PH_PEND2, "Pendleton"),
      photo("What it did not", PH_HOTSPRING, "The empty southeast"),
      m("So the government tried", v(SEV, highlight=[LAKE_RED], places=[FORTROCK]))),
)

# ================================================================== 3. The Land Rush That Failed
chapter(
    P("P22",
      stat(0, "1909", "The Enlarged Homestead Act", "Oregon History Project"),
      photo("It doubled the free", PH_FR3, "The Fort Rock Valley"),
      stat("from a hundred and", "320 ACRES", "Free land per claim, up from 160", "Enlarged Homestead Act, 1909"),
      photo("if they lived on", PH_XMAS_HOME, "A homestead in Christmas Valley")),
    P("P23",
      m(0, v(CENTV, highlight=[LAKE_RED], places=[FORTROCK, CHRISTMAS])),
      sat("a flat basin in", -121.00, 43.30, 0.5, "The Fort Rock Valley"),
      photo("named after a ring", PH_FR_PD, "Fort Rock"),
      stat("The first claim there", "1905", "First homestead claim in the Fort Rock Valley", "Oregon Encyclopedia")),
    P("P24",
      photo(0, PH_FR1, "Fort Rock"),
      photo("the Bend Bulletin and", PH_HS2, "A homestead cabin, Fort Rock museum"),
      photo("printed article after article", PH_FR2, "The Fort Rock country"),
      photo("Many of their promises", PH_HS4, "Fort Rock homestead museum")),
    P("P25",
      photo(0, PH_FR_HV1, "Homestead cabins, Fort Rock"),
      stat("perhaps one in six", "1 IN 6", "Dry-farm homesteaders who were single women (estimate)", "Oregon History Project"),
      photo("filing claims of their", PH_FR4, "The Fort Rock Valley"),
      stat("By 1910 about twelve", "~1,200", "People on homestead claims around Fort Rock, 1910", "Oregon History Project")),
    P("P26",
      sat(0, -120.65, 43.24, 0.25, "Christmas Valley today"),
      photo("Across southeastern Oregon there", PH_HS5, "Fort Rock homestead museum")),
    P("P27",
      photo(0, PH_ALV_CRACK, "Dry ground"),
      stat("After about 1915 the", "1918", "A long drought begins", "Oregon History Project"),
      photo("and from 1918 a", PH_FR_RIM, "The Fort Rock basin from the rim")),
    P("P28",
      photo(0, PH_HS6, "A homestead cabin"),
      sat("many of them for", -123.00, 44.95, 0.6, "The Willamette Valley"),
      photo("leaning in the winter", PH_MAL_HOME, "A former homestead, Malheur refuge")),
    P("P29",
      photo(0, PH_FR_PANO, "The Fort Rock Valley"),
      m("Its Fort Rock Valley", v(CENTV, highlight=[LAKE_RED], places=[FORTROCK, CHRISTMAS])),
      photo("turned the farms back", PH_TR_SAGE, "Grazing land")),
    P("P30",
      photo(0, PH_HS3, "Fort Rock homestead museum"),
      photo("It is Fort Rock", PH_FR_HV2, "Fort Rock homestead village"),
      sat("a store, a few", -121.06, 43.36, 0.06, "Fort Rock village")),
    P("P31",
      photo(0, PH_FR_CAVE, "From Fort Rock toward the sandal cave"),
      photo("In a cave near", PH_HART1, "A lake in Lake County: Hart Lake"),
      stat("archaeologists found sandals woven", "9,000+ YEARS", "Sagebrush-bark sandals from Fort Rock Cave", "University of Oregon"),
      photo("from a time when", PH_HART2, "Hart Lake, Lake County"),
      photo("The homesteaders came ten", PH_XMAS, "Christmas Valley")),
    P("P32",
      sat(0, -121.00, 43.30, 0.8, "The Fort Rock basin"),
      m("Most of it ended", v(USAW, highlight=[OR_ALT], arrows=TODC, places=[DC]))),
)

# ================================================================== 4. Owned From Far Away
chapter(
    P("P33",
      m(0, v(ORV, highlight=[OR_ALT, HAR_RED])),
      stat("About fifty-three percent of", "53 %", "Of Oregon is federal land", "Congressional Research Service, 2012"),
      photo("In the east the", PH_CATLOW, "Federal range, Harney County"),
      stat("In Harney County, about", "7 IN 10", "Acres in Harney County that are federal land", "BLM Burns District, 2016"),
      photo("most of it run", PH_STEENS_GORGE, "Big Indian Gorge, Steens Mountain (BLM)")),
    P("P34",
      photo(0, PH_CATTLE, "Cattle on Steens Mountain"),
      photo("and for most of", PH_LOGTRUCK, "Ponderosa pine for the Hines mill, Grant County, 1942")),
    P("P35",
      m(0, v(SEV, highlight=[HAR_RED], places=[BURNS])),
      sat("a company town next", -119.08, 43.56, 0.06, "Hines, next to Burns"),
      photo("built around the big", PH_LOGTRUCK2, "Logs for the Edward Hines Lumber Company"),
      photo("A railroad brought logs", PH_BLUE, "The Blue Mountains")),
    P("P36",
      photo(0, PH_HINES_RUIN, "The Hines mill site"),
      stat("and the layoffs began", "1980", "The mill loses a federal timber bid; layoffs begin", "Oregon Encyclopedia"),
      stat("more than thirty percent", "30 %+", "Harney County out of work, February 1981", "Oregon Encyclopedia"),
      sat("That June the mill's", -119.05, 43.59, 0.12, "Burns and Hines")),
    P("P37",
      sat(0, -119.08, 43.565, 0.1, "Where the mill stood, Hines"),
      stat("until it closed for", "2006", "The Hines mill closes for good", "Oregon Encyclopedia; Wikipedia"),
      photo("Burns and Hines once", PH_BURNS_SILO, "Burns"),
      stat("In 2017 they had", "4,309", "People in Burns + Hines, 2017 (once close to 8,000)", "Capital Press")),
    P("P38",
      stat(0, "2 JAN 2016", "Armed men occupy the Malheur refuge", "NBC News; SPLC"),
      m("of Burns, armed men", v(SEV, highlight=[HAR_RED], places=[BURNS, REFUGE])),
      sat("headquarters of the Malheur", -118.84, 43.27, 0.06, "Malheur refuge headquarters"),
      photo("They said the federal", PH_DAMAGE2, "Malheur refuge, after the occupation"),
      photo("handed to the people", PH_REFUGE, "Malheur National Wildlife Refuge")),
    P("P39",
      stat(0, "41 DAYS", "The occupation, 2 January - 11 February 2016", "NBC News; SPLC"),
      photo("LaVoy Finicum, was shot", PH_MUDLAKE, "Malheur refuge"),
      photo("at a roadblock on", PH_DAMAGE1, "Damage left at the refuge"),
      stat("In October 2016 a", "ACQUITTED", "Seven defendants, federal jury in Portland, Oct 2016", "NBC News")),
    P("P40",
      photo(0, PH_PELICAN, "Pelicans at Malheur, 1908"),
      stat("created by Theodore Roosevelt", "1908", "Malheur refuge created", "US Fish and Wildlife Service"),
      photo("Its marshes still fill", PH_BIRDING, "Malheur refuge today"),
      sat("in a county where", -118.85, 43.33, 0.4, "Malheur Lake")),
    P("P41",
      photo(0, PH_MAL_ISLAND, "Malheur Lake"),
      m("eastern Oregon had already", v(CENTN, highlight=[WAS_RED], places=[RAJ, ANTELOPE]))),
)

# ================================================================== 5. The City in the Desert
chapter(
    P("P42",
      sat(0, -120.47, 44.83, 0.15, "The Big Muddy Ranch country")),
    P("P43",
      photo(0, PH_RAJ_DEMO, "Followers with a portrait of Bhagwan Shree Rajneesh, 1983"),
      stat("bought a ranch of", "64,000 ACRES", "The Big Muddy Ranch, bought 1981", "Oregon Encyclopedia; Wikipedia"),
      sat("in the hills of", -120.47, 44.80, 0.22, "The Big Muddy Ranch, Wasco County"),
      stat("for about five point", "$5.75 MILLION", "Price of the ranch", "Wikipedia")),
    P("P44",
      sat(0, -120.48, 44.84, 0.08, "Rajneeshpuram's site"),
      photo("It had its own", PH_RAJ_FEST, "Followers at a festival in the Netherlands, 1981"),
      stat("By 1984 about seven", "~7,000", "People at Rajneeshpuram, 1984", "Wikipedia"),
      stat("and a summer festival", "~15,000", "At the 1984 summer festival", "Bend Bulletin")),
    P("P45",
      m(0, v(CENTN, highlight=[WAS_RED], places=[ANTELOPE, RAJ])),
      photo("home to about fifty", PH_ANT_PO, "Antelope post office"),
      photo("won a majority on", PH_RAJ_FEST2, "Followers at a festival in the Netherlands, 1981"),
      stat("and in September 1984", "SEPT 1984", "Antelope renamed Rajneesh", "Oregon Encyclopedia")),
    P("P46",
      m(0, v(NORTHV, highlight=[WAS_RED], places=[DALLES, RAJ])),
      stat("In November 1984 two", "NOV 1984", "Two county court seats and the sheriff on the ballot", "Oregon Encyclopedia"),
      photo("and the sheriff's office", PH_DALLES_AIR, "The Dalles, the county seat"),
      stat("The commune bussed in", "~4,000", "Homeless people bussed in, autumn 1984 (estimates 3,000-4,300)", "Willamette Week 2018; The New Republic"),
      sat("hoping to register them", -121.19, 45.60, 0.3, "Farms around The Dalles, Wasco County"),
      stat("The county clerk stopped", "10 OCT 1984", "Wasco County halts voter registration", "Pacific University archives")),
    P("P47",
      sat(0, -121.18, 45.60, 0.12, "The Dalles, the county seat"),
      photo("Seven hundred and fifty-one", PH_DALLES_ST, "The Dalles"),
      stat("and forty-five went to", "45 IN HOSPITAL", "751 sick, none died", "JAMA 1997 (Torok et al.)"),
      sat("Investigators later found the", -120.47, 44.83, 0.1, "The ranch, where the lab strain was found")),
    P("P48",
      photo(0, PH_DALLES_RIV, "The Dalles on the Columbia"),
      photo("to make enough voters", PH_BIGEDDY, "The Columbia at The Dalles"),
      sat("Instead the town was", -121.20, 45.62, 0.5, "The Dalles and the Columbia"),
      sat("and the voters turned", -121.17, 45.59, 0.06, "Downtown The Dalles")),
    P("P49",
      photo(0, PH_RAJ_POSTER, "A Dutch newspaper poster of the guru, 1984"),
      stat("Ma Anand Sheela, fled", "SEPT 1985", "Sheela leaves the commune", "UPI; Wikipedia"),
      photo("In October the guru", PH_RAJ_PROT1, "Followers in Amsterdam protest his arrest, Oct 1985"),
      photo("He pleaded guilty to", PH_RAJ_PROT3, "Amsterdam, 31 October 1985"),
      stat("paid four hundred thousand", "$400,000", "Fines and costs; he leaves for India 14 Nov 1985", "UPI, 15 Nov 1985"),
      photo("Sheela went to prison", PH_RAJ_PROT2, "Amsterdam, 31 October 1985")),
    P("P50",
      sat(0, -120.47, 44.83, 0.3, "The ranch today"),
      photo("and Antelope got its", PH_ANT_BLDG, "Antelope")),
    P("P51",
      sat(0, -120.72, 44.91, 0.05, "Antelope and its creek"),
      photo("In this country, what", PH_ANT_PO, "Antelope"),
      m("and the most precious", v(SEV, highlight=[HAR_RED], places=[BURNS]))),
)

# ================================================================== 6. Water, and the New Divide
chapter(
    P("P52",
      m(0, v(EASTV, highlight=[HAR_RED, MU_RED], places=[BURNS, BOARDMAN])),
      sat("is running out, or", -118.85, 43.33, 0.6, "Malheur Lake, where the basin drains")),
    P("P53",
      sat(0, -119.05, 43.62, 0.3, "Fields around Burns"),
      stat("In one part of", "100+ FT", "Groundwater drop in one part of the Harney Basin", "OWRD; USGS; OPB"),
      stat("and it is still", "8 FT A YEAR", "Still falling where it is worst", "OPB, Dec 2025"),
      stat("At least seventy household", "70+ WELLS", "Household and livestock wells gone dry", "OPB")),
    P("P54",
      photo(0, PH_MAL_ISLAND, "Malheur Lake, Harney Basin"),
      stat("the state declared the", "DEC 2025", "Harney Basin declared a critical groundwater area", "Oregon Water Resources Commission; OPB"),
      photo("Farmers, the local tribe", PH_STEENS_CLOUD, "Harney County")),
    P("P55",
      m(0, v(NORTHV, highlight=[MU_RED], places=[BOARDMAN, HERMISTON])),
      sat("in Morrow and Umatilla", -119.70, 45.80, 0.4, "Farms around Boardman"),
      stat("Many of those wells", "~12,000", "People on private wells, Lower Umatilla Basin", "Oregon DEQ; OPB"),
      sat("In 2022 Morrow County", -119.29, 45.84, 0.12, "Hermiston"),
      stat("more than two hundred", "200+ OF 485", "Tested wells over the federal nitrate limit, Sept 2022", "Oregon Secretary of State audit")),
    P("P56",
      sat(0, -119.43, 45.83, 0.12, "The former Umatilla Chemical Depot"),
      stat("it stored about twelve", "12 %", "Of America's original chemical weapons stockpile", "US Army; Oregon DEQ"),
      sat("It took the Army", -119.40, 45.84, 0.3, "The depot and its farmland neighbours"),
      stat("and the last ton", "OCT 2011", "Last mustard agent destroyed", "US Army")),
    P("P57",
      sat(0, -121.21, 45.63, 0.05, "Google's data centers at The Dalles"),
      stat("In 2006 Google opened", "2006", "Google's first data center opens", "Google"),
      photo("the same town that", PH_DALLES_AIR, "The Dalles from the air"),
      stat("By 2024 Google's sites", "1/3", "Of The Dalles' water used by Google's sites, 2024", "OPB, Jan 2026")),
    P("P58",
      photo(0, PH_BEND_MILL, "Bend, Old Mill District"),
      sat("with pine forest, a", -121.69, 43.98, 0.2, "Mount Bachelor, above Bend"),
      stat("it grew from about", "99,178", "Bend in 2020, up from 52,029 in 2000", CENSUS),
      m("Deschutes County, around Bend", v(ORV, highlight=[DES_RED], places=[BEND])),
      stat("now holds a third", "1 IN 3", "Of eastern Oregon's people live in Deschutes County", OWN_POP)),
    P("P59",
      m(0, v(ORV, highlight=[E_RED], places=[BEND, REDMOND, KLAMATH, HERMISTON, PENDLETON])),
      sat("and more than half", -121.78, 42.22, 0.15, "Klamath Falls"),
      stat("live within about fifteen", "54 %", "Of the east's people live within 25 km of five towns", OWN_POP),
      sat("The rest of the", -120.23, 42.60, 0.35, "Lake Abert country")),
    P("P60",
      m(0, v(ORV, highlight=[WILL_RED, E_ALT], places=[PORTLAND, SALEM])),
      stat("Seven in ten Oregonians", "7 IN 10", "Oregonians in Portland and the Willamette Valley (10 counties)", OWN_POP),
      sat("on about a seventh", -123.00, 44.95, 0.3, "The Willamette Valley near Salem"),
      photo("Statewide votes are usually", PH_PORTLAND, "Portland"),
      m("Between 2020 and 2024", v(ORV, highlight=[GI_RED], places=[SALEM])),
      stat("thirteen eastern counties passed", "13", "Counties that passed Greater Idaho measures", "Ballotpedia"),
      m("so that they would", v(NWV, highlight=[GI_RED, ID_ALT], places=[BOISE]))),
    P("P61",
      photo(0, PH_IDCAP, "Idaho State Capitol"),
      stat("the Idaho House voted", "41 TO 28", "Idaho House vote, 15 Feb 2023 (non-binding)", "Idaho Capital Sun"),
      photo("Oregon's legislature has not", PH_IDCAP1, "Idaho State Capitol, Boise"),
      m("and any new border", v(WESTUS, highlight=[GI_RED, ID_ALT], places=[SALEM, BOISE]))),
)

# ================================================================== Ending
chapter(
    P("P62",
      m(0, v(NWV, highlight=[E_RED, W_ALT], places=[PORTLAND, BOISE]))),
    P("P63",
      sat(0, -121.77, 44.13, 0.6, "The Cascades"),
      photo("Because the great migration", PH_TR_WAG1, "Oregon Trail wagons"),
      photo("Because the homesteaders who", PH_HS2, "Fort Rock homestead museum"),
      photo("and the government bought", PH_FR_HV2, "Fort Rock homestead village")),
    P("P64",
      photo(0, PH_HINES_RUIN, "Hines"),
      photo("and when the mills", PH_LOGTRUCK, "Hines Lumber logs, 1942"),
      photo("Because a nearly empty", PH_RAJ_POSTER, "Bhagwan Shree Rajneesh"),
      sat("And because the water", -119.70, 45.80, 0.25, "Wells and pivots near Boardman")),
    P("P65",
      photo(0, PH_ALV2, "The Alvord Desert"),
      photo("two thirds of Oregon", PH_STEENS_GORGE, "Steens Mountain"),
      sat("with a booming city", -121.31, 44.06, 0.15, "Bend")),
    P("P66",
      m(0, v(ORV, highlight=[GI_RED], places=[SALEM, PORTLAND])),
      photo("or move the border", PH_ALV1, "Eastern Oregon"),
      ask=("If you lived in", "Stay in Oregon, or move the border and join Idaho?")),
)

def push_span(span):
    if span > 2.5:
        return max(2.55, round(span * 0.85, 3))
    if span > 2.0:
        return max(2.05, round(span * 0.75, 3))
    return max(0.08, round(span * 0.62, 3))


def word_at(text, at):
    if isinstance(at, int):
        return at
    ws, ph = text.split(), at.split()
    for i in range(len(ws)):
        if [w.strip(".,;:!?\"'()").lower() for w in ws[i:i + len(ph)]] == [w.strip(".,;:!?\"'()").lower() for w in ph]:
            return i
    raise ValueError(at)


BEAT_WORDS = 14
for ch in chapters:
    for para in ch["paragraphs"]:
        anchors = Paragraph.model_validate(para).anchor_indices()
        n = len(para["text"].split())
        for i, (sh, start) in enumerate(zip(para["shots"], anchors)):
            end = anchors[i + 1] if i + 1 < len(anchors) else n
            steps = (sh.get("map") or {}).get("steps", [])
            if sh["type"] != "map" or not steps or any(st.get("compare") for st in steps) or "view" not in steps[0]:
                continue
            if any(st.get(k) for st in steps for k in ("highlight", "routes", "arrows")):
                continue
            marks = [start] + [word_at(para["text"], st["at"]) for st in steps[1:] if st.get("at") is not None] + [end]
            last = steps[-1].get("view") or steps[0]["view"]
            for a, b in list(zip(marks, marks[1:])):
                k = (b - a) // (BEAT_WORDS + 1)
                if k == 0:
                    continue
                vw = dict(last)
                for j in range(1, k + 1):
                    vw = {"lon": vw["lon"], "lat": vw["lat"], "span": push_span(vw["span"]) if j % 2 or vw["span"] > 2.5 else round(vw["span"] * 1.6, 3)}
                    move = {"at": a + (b - a) * j // (k + 1), "view": vw}
                    for key in ("date", "layer"):
                        if steps[0].get(key):
                            move[key] = steps[0][key]
                    steps.append(move)
            steps[1:] = sorted(steps[1:], key=lambda st: word_at(para["text"], st["at"]) if st.get("at") is not None else 0)


def prefit_views():
    """Write the camera the pipeline would choose into the script (see scottish-highlands/build_script.py)."""
    import math
    import geo
    from maps import _arrow_hull, _inside_safe, _bounds_of, _span_for, fit, resolve_area, union_box, unit_pt, view_box

    def items_of(st):
        out = [("pt", (*unit_pt(pl["lon"], pl["lat"]), "site")) for pl in st.get("places", [])]
        for a in st.get("arrows", []):
            out.append(("line", _arrow_hull(unit_pt(*a["from"]), unit_pt(*a["to"]), a.get("bend", 0.2))))
        for r in st.get("routes", []):
            out.append(("line", [unit_pt(*q) for q in [r["from"], *r.get("via", []), r["to"]]]))
        for h in st.get("highlight", []):
            area = resolve_area(h.split("@")[0], HERE)
            if area:
                out.append(("geom", area[2]))
        return out

    def to_view(t):
        lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * t["y"]))))
        span = t["w"] * 360
        lon = t["x"] * 360 - 180
        return {"lon": round(lon, 3), "lat": round(lat, 3), "span": round(span, 3)}

    n = 0
    for ch in chapters:
        for para in ch["paragraphs"]:
            for sh in para["shots"]:
                if sh["type"] != "map":
                    continue
                cur = None
                for st in sh["map"]["steps"]:
                    if st.get("compare"):
                        cur = None
                        continue
                    if st.get("view"):
                        cur = {"x": float(geo.mx(st["view"]["lon"])), "y": float(geo.my(st["view"]["lat"])), "w": st["view"]["span"] / 360.0}
                    items = items_of(st)
                    if cur is None or not items or _inside_safe(_bounds_of(items), cur, True, slack=0.0):
                        continue
                    span0 = cur["w"] * 360
                    cur = fit(union_box([_bounds_of(items), view_box(cur, 0.4)]), True, min(_span_for(items), span0))
                    st["view"] = to_view(cur)
                    n += 1
    print(f"prefit: {n} views widened to fit their content")


prefit_views()


TITLE = "Why Almost Nobody Lives in Eastern Oregon"
script = {
    "title": TITLE,
    "voice": "am_michael",
    "voice_speed": 1.15,
    "music": "procedural",
    "map_style": "satellite",
    "look": "none",
    "photo_upscale": True,
    "sources": ["episodes/eastern-oregon/research.md and factcheck.md", "Contains modified Copernicus Sentinel data 2025",
                "People east of the Cascades: own count from the 2020 census (geo/measure_population.py)",
                "Counties: US Census Bureau; states: Natural Earth (geo/make_regions.py); New Jersey moved onto Harney County for scale",
                "Routes (Oregon Trail, Barlow Road) drawn through main points (approximate)"],
    "thumbnail": {"text": "1 IN 8"},
    "chapters": chapters,
    "youtube": {
        "title": TITLE,
        "title_candidates": [TITLE, "Why Eastern Oregon Is So Empty", "The Empty Two Thirds of Oregon"],
        "description": "Nearly seventy percent of Oregon lies east of the Cascades, yet only about one Oregonian in eight lives there, and fewer than one in eleven if you leave out Bend. We follow why: the Cascades rain shadow and the Alvord Desert, the Oregon Trail that crossed the east without stopping, the gold town of Auburn, the 1909 homestead rush in the Fort Rock Valley and the drought that emptied it, federal land and the Hines mill, the 2016 takeover of the Malheur refuge, Rajneeshpuram and the 1984 salmonella attack in The Dalles, falling groundwater in the Harney Basin, nitrate in Umatilla wells, Google's water, Bend's boom, and the thirteen counties that voted to join Idaho.",
        "tags": ["Eastern Oregon", "Oregon", "high desert", "Cascades rain shadow", "Alvord Desert", "Oregon Trail", "Fort Rock",
                 "Malheur refuge", "Rajneeshpuram", "The Dalles", "Burns Oregon", "Bend Oregon", "Greater Idaho", "geography", "satellite images"],
        "pinned_comment": "If you lived in eastern Oregon, would you rather stay in Oregon, or move the border and join Idaho?",
    },
}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
words = sum(len(p["text"].split()) for c in chapters for p in c["paragraphs"])
shots = [s for c in chapters for p in c["paragraphs"] for s in p["shots"]]
kinds = {k: sum(1 for s in shots if s["type"] == k) for k in ("map", "photo", "stat", "document", "chart")}
print(f"{words} words, {len(chapters)} chapters, {len(shots)} shots {kinds}")
