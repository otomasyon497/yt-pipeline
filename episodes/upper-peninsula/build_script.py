"""Builds script.json for upper-peninsula.  python build_script.py

STAGE 1 (2026-12-12): narration only, from drafts/narration.md, in reading order. Fact ids in [brackets] are stripped.
[ASK card: "..."] lines become the paragraph's `ask`. The voice files are named cXXpYY in this order, so the order of
paragraphs never changes after the voice is made.
STAGE 2 (2026-12-13, after the full ElevenLabs read, as in episodes/new-mexico-empty): hand-placed shots per paragraph
key, from visuals.md. A photo or map frame appears at most twice, 60 s apart, and every chapter opens on a painted map
with its region in red (the lake chapter: Lake Superior). Regions come from geo/make_regions.py. Devices: photos born
from the map (Ontonagon Boulder, Quincy, Fayette, Isle Royale, Ontonagon), then-and-now (Lake Linden, Marquette
harbor, Houghton), year stamps where the story jumps in time.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
from schema import Paragraph, load_script  # noqa: E402

TITLE = "Why Almost Nobody Lives in Michigan's Upper Peninsula"

# ------------------------------------------------------------------ narration (drafts/narration.md)
chapters, keys, TEXT = [], [], {}
for line in (HERE / "drafts" / "narration.md").read_text(encoding="utf-8").splitlines():
    if line.startswith("## "):
        mt = re.match(r"## (?:\d+\. |Ending: )?(.+?) \((\w+)[^)]*\)\s*$", line)
        chapters.append({"title": mt.group(1), "mood": mt.group(2), "paragraphs": []})
        continue
    mp = re.match(r"(P\w+)(?: \([^)]*\))?: (.+)", line)
    if mp:
        if mp.group(1) in TEXT:
            sys.exit(f"{mp.group(1)}: key used twice in narration.md")
        text = re.sub(r"\s*\[[^\]]*\]", "", mp.group(2)).strip()
        if not text:
            sys.exit(f"{mp.group(1)}: no text on its line")
        chapters[-1]["paragraphs"].append({"text": text, "shots": []})
        keys.append(mp.group(1))
        TEXT[mp.group(1)] = text
        continue
    ma = re.match(r'\[ASK card: "(.+)"\]', line)
    if ma:
        chapters[-1]["paragraphs"][-1]["ask"] = {"at": 0, "text": ma.group(1)}


# ------------------------------------------------------------------ helpers (as episodes/new-mexico-empty)
def near(lon, lat, span):
    return {"lon": lon, "lat": lat, "span": span}


def place(name, lon, lat, label=None, kind="site", icon=None, tint=None):
    d = {"name": name, "lon": lon, "lat": lat, "kind": kind, "label": label if label is not None else name}
    if icon:
        d["icon"] = icon
    if tint:
        d["tint"] = tint
    return d


def m(at, *steps, text=None, cut=True, globe=False, **kw):
    """kw: shot-level fields (year)."""
    s = {"type": "map", "at": at, "map": {"steps": list(steps)}, **kw}
    if cut:
        s["map"]["cut"] = True
    if globe:
        s["map"]["globe"] = True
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
    zoom = [1.08, 1.16, 1.24, 1.12, 1.2, 1.04, 1.28, 1.32][(k - 1) % 8] * (1.03 ** ((k - 1) // 8))
    return {"lon": round(view["lon"] + dx * view["span"], 3), "lat": round(view["lat"] + dy * view["span"], 3), "span": round(view["span"] * zoom, 3)}


def v(view, at=None, **kw):
    d = {"view": fresh(view), **kw}
    if at is not None:
        d["at"] = at
    return d


SAT_MIN_SPAN = 0.08
SU = "2025-06-01/2025-09-15"  # summer 2025 for close views


def sat(at, lon, lat, span, label=None, date=None, year=None, **kw):
    extra = {"year": year} if year else {}
    return m(at, v(near(lon, lat, max(span, SAT_MIN_SPAN)), date=date or SU, **kw), text=label, **extra)


def photo(at, name, text=None, crop=None, **kw):
    """kw: the documentary devices (from_map, now, year, sfx; docs/script-rules.md)."""
    d = {"type": "photo", "at": at, "photo": name if name.startswith(("File:", "nasa:")) else "File:" + name, **kw}
    if text:
        d["on_screen_text"] = text
    if crop:
        d["photo_crop"] = list(crop)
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


def route(a, b, label, color="accent", mode="air", via=(), seconds=2.5):
    return {"from": [a["lon"], a["lat"]] if isinstance(a, dict) else list(a), "via": [list(q) for q in via],
            "to": [b["lon"], b["lat"]] if isinstance(b, dict) else list(b), "mode": mode, "label": label,
            "color": color, "seconds": seconds}


SHOTS: dict = {}
PARA_KW: dict = {}


def P(key, *shots, ask=None, year=None):
    if key not in TEXT:
        sys.exit(f"{key}: not in narration.md")
    SHOTS[key] = list(shots)
    kw = {}
    if year:
        kw["year"] = year
    if ask:
        kw["ask"] = {"at": ask[0], "text": ask[1]}
    PARA_KW[key] = kw


# ------------------------------------------------------------------ views (painted views stay above 2.5 degrees)
MIV = near(-86.0, 44.6, 15.0)       # all of Michigan, both peninsulas
MIT = near(-85.0, 44.0, 13.0)       # Toledo to the Keweenaw
UPV = near(-87.0, 46.45, 8.2)       # the whole Upper Peninsula
UPW = near(-88.8, 46.85, 4.0)       # the west: Keweenaw, Houghton, Ontonagon, Ironwood
KEWV = near(-88.3, 47.25, 2.8)      # the Keweenaw Peninsula
PORTV = near(-88.55, 47.12, 2.6)    # Portage Lake: Houghton, Hancock, Quincy
ONTV = near(-89.25, 46.75, 2.6)     # Ontonagon and its river
GLV = near(-84.0, 44.8, 19.0)       # the upper Great Lakes
NEV = near(-80.0, 42.8, 22.0)       # Michigan to the Atlantic: the eight small states
CONGV = near(-83.0, 43.0, 22.0)     # Washington and Michigan
TOLV = near(-83.9, 41.85, 2.8)      # the Toledo Strip
SEMIV = near(-83.7, 42.4, 3.0)      # Ann Arbor, Detroit, Toledo
ERIEV = near(-79.0, 42.2, 13.0)     # Toledo to New York
SHIELDV = near(-86.5, 47.6, 12.0)   # Lake Superior and the Shield north of it
AMV = near(-92.0, 42.0, 60.0)       # North America
USV = near(-97.0, 40.5, 40.0)       # the United States (lower 48)
ATLV = near(-32.0, 52.0, 130.0)     # Europe to the Keweenaw
IRONV = near(-88.2, 46.2, 3.6)      # the three iron ranges
NEGV = near(-87.62, 46.5, 2.6)      # Negaunee, Ishpeming, Marquette
SOOWIDE = near(-84.4, 46.0, 6.0)    # Lake Superior meets Lake Huron at the Soo
OREV = near(-84.5, 44.2, 12.0)      # Marquette to Cleveland and Gary
FAYV = near(-86.75, 45.75, 2.6)     # Fayette on Big Bay de Noc
SENEYV = near(-86.0, 46.3, 2.6)     # Seney and the Great Manistique Swamp
LSV = near(-88.2, 47.6, 9.0)        # Lake Superior
FITZV = near(-88.5, 47.4, 9.5)      # Superior, Wisconsin to Whitefish Point
SHIPV = near(-85.8, 46.65, 2.8)     # Whitefish Point to Munising: the Shipwreck Coast
KEWIR = near(-88.4, 47.6, 3.4)      # Keweenaw County with Isle Royale
STRAITSV = near(-84.75, 45.85, 2.6)  # the Straits of Mackinac
STRAITS2 = near(-84.6, 45.95, 3.6)  # the Straits, wider
DEERV = near(-84.68, 45.7, 2.6)     # Mackinaw City and the road south
DISTV = near(-88.5, 44.5, 13.0)     # Ironwood to St. Paul, Madison and Lansing
DIST2V = near(-83.5, 42.5, 22.0)    # Ironwood, Detroit, Washington
SOOV = near(-84.6, 46.2, 2.8)       # St. Ignace to Sault Ste. Marie (I-75)
MAINEV = near(-69.0, 46.0, 7.0)     # Maine

UP_RED = "file:up.geojson@red"
UP_N = "file:up.geojson@neutral"
LP_N = "file:lp.geojson@neutral"
LP_RED = "file:lp.geojson@red"
KEW = "file:county_keweenaw.geojson@red"
HOU = "file:county_houghton.geojson@red"
ONT = "file:county_ontonagon.geojson@red"
COPPER = "file:copper3.geojson@red"
CEDED = "file:ceded1842.geojson@red"
TOLEDO_RED = "file:toledo_strip.geojson@red"
IRON4 = "file:iron4.geojson@red"
SUP = "file:superior.geojson@blue"
OHIO = "Ohio@alt"
SMALL8 = [f"{s}@alt" for s in ("Rhode Island", "Delaware", "Connecticut", "New Jersey", "Massachusetts",
                               "New Hampshire", "Vermont", "Maryland")]

# ------------------------------------------------------------------ sources (research.md)
CEN = "US Census Bureau (census; Vintage 2025 estimates; ACS 2020-24)"
NPS_K = "National Park Service, Keweenaw National Historical Park"
MTU = "Michigan Tech, the 1913 Copper Country strike"
MSU = "MSU Extension; NRCS soil survey"
NMGL = "National Museum of the Great Lakes (1955)"
USACE = "US Army Corps of Engineers, Detroit District"
GLSHS = "Great Lakes Shipwreck Historical Society"
BRIDGE_MI = "Bridge Michigan / Michigan Public, 2026-12-09"

# ------------------------------------------------------------------ photos (Commons, checked 2026-12-12/13: PD / CC0 / CC BY, see visuals.md)
PH_MASON = "Thomas Mickell Burnham - Stevens Thomson Mason - 57.268 - Detroit Institute of Arts.jpg"
PH_JACKSON = "JACKSON, Andrew-President (BEP engraved portrait).jpg"
PH_HOUGHTON = "Douglass Houghton 2.jpg"
PH_BOULDER = "Ontonagon Copper Boulder.jpg"
PH_COPPER = ("Copper and silver (Mesoproterozoic, 1.05-1.06 Ga; Calumet and Hecla Mine, Calumet, Upper Peninsula of "
             "Michigan, USA) 1 (16691610774).jpg")
PH_CALUMET_PAN = "Calumet, Michigan panorama c1900.jpg"
PH_STAMP_MILL = "Calumet and Hecla stamp mill, Lake Linden, Mich..jpg"
PH_TAMARACK = "Tamarack no. 5, Calumet, Mich. c1900-1910.jpg"
PH_TROOPS = ("\"Chief Wawatam\" car ferry, crossing the Straits of Mackinaw in 1913, with Michigan National Guard troops "
             "and their troop train, en route to the Keweenaw copper district to quell the miners' strike..jpg")
PH_FUNERAL_1450 = "Funeral for victims of the Italian Hall Disaster, Calumet, Michigan, December 24, 1913 (NBY 1450).jpg"
PH_FUNERAL_1378 = "Funeral for victims of the Italian Hall Disaster, Calumet, Michigan, December 24, 1913 (NBY 1378).jpg"
PH_QUINCY = "Shaft No. 2, Quincy Copper Mine, Hancock, Mich..jpg"
PH_HOIST = "Copper Country Trail - Quincy Mine Hoist and Shafthouse - NARA - 7717799.jpg"
PH_CH_2020 = "Aerial panorama of Copper Harbor, Michigan 2020-08-31.jpg"
PH_CH_2025 = "Copper Harbor Michigan-20251123.jpg"
PH_CH_LIGHT = "Copper Harbor Light from the air 2020-08-31.jpg"
PH_SHELDEN_1906 = "SheldenAve-HoughtonMich-1906.jpg"
PH_PORTAGE = "Portage Lake on the Keweenaw Waterway, Michigan.jpg"
PH_ISHPEMING = "Birds eye view of Ishpeming, L.S., Michigan (2674979621).jpg"
PH_IRON_MINE = "Ironwood-mining05-1910.jpg"
PH_SOO_2020 = "Soo Locks 2020-09-06.jpg"
PH_MARQ_1908 = "The Harbor, Marquette Michigan, c1908.jpg"
PH_ORE_DOCK = "Lower Harbor Ore Dock, 2025.jpg"
PH_GARY = "View of Steel Mills, Gary, Indiana (63385).jpg"
PH_FAYETTE = "Fayette Blast Furnace Complex.jpg"
PH_LOGS_BANKS = "Photograph of Banks of White Pine Logs in Northern Michigan - NARA - 2129576.jpg"
PH_LOGS_SLED = "Photograph of a Load of White Pine Logs on a Sled - NARA - 2127491.jpg"
PH_SENEY_NWR = "Seney national wildlife refuge Michigan.jpg"
PH_HIAWATHA = "Hiawatha National Forest, Michigan (20181002-FS-Hiawatha-SB-008).jpg"
PH_TRAIL = "North Country Scenic Trail Hiawatha National Forest.jpg"
PH_ISS_MINES = "ISS067-E-174345 Tilden and Empire mines in Marquette County, Michigan.jpg"
PH_WINTER = 'Winter scenery on Keweenaw Point, "Hotel de Flap-Jack." (NYPL NYPG90-F397-G90F397 062F).tiff'
PH_ISLE_ROYALE = "Isle Royale - View from the top of Mount Franklin.JPG"
PH_FITZ_USACE = "Edmund Fitzgerald-USACE.jpg"
PH_FITZ_CG = "SS Edmund Fitzgerald Upbound & In Ballast - Coast Guard.jpg"
PH_WHITEFISH_LIGHT = "Whitefish Point Light 2026.jpg"
PH_WHITEFISH_LAKE = "Lake Superior - Whitefish Point (15437931986).jpg"
PH_BELL = "Bell from the SS Edmund Fitzgerald (36255067084).jpg"
PH_SAINTE_MARIE = "S.S. Sainte Marie 1911.JPG"
PH_VACATIONLAND = "The Vacationland, Michigan State Ferry, Hiawatha Card Co. Postcard.png"
PH_WAWATAM = "Chief Wawatam.JPG"
PH_BRIDGE1 = "Mackinac Bridge, Michigan1.jpg"
PH_BRIDGE2022 = "Mackinac Bridge 2022.jpg"
PH_SAULT = "Downtown Sault Ste. Marie, MI.jpg"
PH_MARQ_LIGHT = "Marquette Harbor Lighthouse in January 2025.jpg"
PH_IRONWOOD = "2009-0617-downtown-Ironwood.jpg"
PH_ONT_SCHOOL = "2009-0617-Ontonagon-school.jpg"
PH_PR1 = "Pictured Rocks National Lakeshore, Michigan.jpg"
PH_PR2 = "Pictured Rocks National Lakeshore, Michigan2.jpg"
PH_PR7 = "Pictured Rocks National Lakeshore, Michigan7.jpg"
PH_PASTY = "Cornish pasties at Cornish Pasty Shop, Brighton 2023-06-19.jpg"

# ------------------------------------------------------------------ places (Wikipedia / GNIS coordinates, rounded)
MARQUETTE = place("Marquette", -87.395, 46.544, "Marquette", "city")
SAULT = place("Sault Ste. Marie", -84.345, 46.495, "Sault Ste. Marie", "city")
IRONWOOD = place("Ironwood", -90.171, 46.455, "Ironwood", "city")
ESCANABA = place("Escanaba", -87.064, 45.745, "Escanaba", "city")
HOUGHTON_T = place("Houghton", -88.569, 47.122, "Houghton", "city")
CALUMET = place("Calumet", -88.454, 47.247, "Calumet", "city")
COPPER_HARBOR = place("Copper Harbor", -87.889, 47.469, "Copper Harbor", "site")
MOHAWK = place("Mohawk", -88.358, 47.304, "Mohawk: the snow sign", "site")
ONTONAGON = place("Ontonagon", -89.314, 46.871, "Ontonagon", "city")
ONT_FIRE = place("Ontonagon fire", -89.314, 46.871, "Ontonagon, August 1896", "site", icon="fire")
ONT_RIVER = place("Ontonagon River", -89.315, 46.86, "Ontonagon River", "site", icon="water")
NEGAUNEE = place("Negaunee", -87.612, 46.499, "Negaunee", "city")
ISHPEMING = place("Ishpeming", -87.668, 46.489, "Ishpeming", "city")
BURT_FIND = place("Teal Lake", -87.60, 46.515, "Iron ore, 1844", "site", icon="mine")
IRON_MTN = place("Iron Mountain", -88.066, 45.820, "Iron Mountain", "city")
JACKSON_MI = place("Jackson", -84.401, 42.246, "Jackson", "city")
ST_IGNACE = place("St. Ignace", -84.727, 45.866, "St. Ignace", "city")
MACKINAW_CITY = place("Mackinaw City", -84.728, 45.784, "Mackinaw City", "city")
WHITEFISH = place("Whitefish Point", -84.957, 46.770, "Whitefish Point", "site")
MUNISING = place("Munising", -86.648, 46.411, "Munising", "city")
SENEY = place("Seney", -85.951, 46.349, "Seney", "site")
FAYETTE = place("Fayette", -86.668, 45.717, "Fayette", "site")  # Wikipedia: Fayette Historic State Park (-86.792 was 10 km out in Big Bay de Noc: render 3, 9:27 all water)
GAY = place("Gay", -88.165, 47.226, "Gay", "site")
LA_POINTE = place("La Pointe", -90.787, 46.778, "La Pointe (treaty, 1842)", "site")
ANN_ARBOR = place("Ann Arbor", -83.743, 42.281, "Ann Arbor", "city")
DETROIT = place("Detroit", -83.046, 42.331, "Detroit", "city")
LANSING = place("Lansing", -84.555, 42.733, "Lansing", "capital")
TOLEDO = place("Toledo", -83.555, 41.654, "Toledo", "city")
CLEVELAND = place("Cleveland", -81.694, 41.499, "Cleveland", "city")
GARY = place("Gary", -87.346, 41.593, "Gary", "city")
NEW_YORK = place("New York", -74.006, 40.713, "New York", "city")
WASHINGTON = place("Washington", -77.037, 38.907, "Washington", "capital")
SUPERIOR_WI = place("Superior", -92.104, 46.721, "Superior, Wisconsin", "port")
FITZ_WRECK = place("Edmund Fitzgerald", -85.108, 46.999, "Edmund Fitzgerald, 10 November 1975", "site", icon="ship")
ISLE_ROYALE = place("Isle Royale", -88.90, 48.00, "Isle Royale", "site")
ST_PAUL = place("St. Paul", -93.090, 44.954, "St. Paul", "capital")
MADISON = place("Madison", -89.401, 43.073, "Madison", "capital")
QUINCY = place("Quincy Mine", -88.5755, 47.1366, "Quincy Mine", "site", icon="mine")
WHITE_PINE = place("White Pine", -89.584, 46.762, "White Pine", "site", icon="mine")
KI_SAWYER = place("K.I. Sawyer", -87.396, 46.354, "K.I. Sawyer (former air base)", "site", icon="plane")
CH_MINE = place("Calumet and Hecla", -88.454, 47.247, "Calumet and Hecla, Calumet", "site", icon="mine")
KEWEENAW_P = place("Keweenaw", -88.3, 47.3, "Keweenaw", "site", icon="mine")
COPPER_L = place("Copper", -88.35, 47.05, "COPPER", "label")
IRON_L = place("Iron", -87.9, 46.25, "IRON", "label")
PINE_L = place("Pine", -86.4, 46.1, "PINE", "label")
LAKE_L = place("Lake Superior", -87.4, 47.75, "LAKE SUPERIOR", "label")
HURON_L = place("Lake Huron", -83.4, 45.2, "LAKE HURON", "label")
SHIELD_L = place("Canadian Shield", -86.0, 49.3, "CANADIAN SHIELD", "label")
STRAITS_L = place("Straits of Mackinac", -84.95, 45.95, "STRAITS OF MACKINAC", "label")
MARQ_RANGE_L = place("Marquette Range", -87.75, 46.42, "MARQUETTE RANGE", "label")
MENOM_RANGE_L = place("Menominee Range", -88.15, 45.95, "MENOMINEE RANGE", "label")
GOGEBIC_RANGE_L = place("Gogebic Range", -89.9, 46.55, "GOGEBIC RANGE", "label")
HIAWATHA_L = place("Hiawatha National Forest", -85.6, 46.2, "HIAWATHA NATIONAL FOREST", "label")
OTTAWA_L = place("Ottawa National Forest", -89.2, 46.35, "OTTAWA NATIONAL FOREST", "label")
SHIPWRECK_L = place("Shipwreck Coast", -85.8, 46.75, "THE SHIPWRECK COAST", "label")
NMAINE_L = place("Northern Maine", -68.6, 46.9, "NORTHERN MAINE", "label")

# routes and arrows (drawn through main points: approximate)
ERIE = [route(TOLEDO, NEW_YORK, "Lake Erie and the Erie Canal to New York", mode="line", seconds=3.0,
              via=[(-82.9, 41.73), (-81.7, 41.85), (-80.5, 42.25), (-79.4, 42.6), (-78.9, 42.88), (-77.61, 43.16),
                   (-76.15, 43.05), (-75.23, 43.1), (-73.76, 42.65)])]
MILITIA = [{"from": [-83.25, 42.25], "to": [-83.62, 41.73], "color": "red", "label": "Michigan militia", "bend": 0.15},
           {"from": [-83.75, 41.15], "to": [-83.8, 41.66], "color": "blue", "label": "Ohio militia", "bend": -0.15}]
CONGRESS = [{"from": [-77.037, 38.907], "to": [-83.6, 41.7], "color": "red", "bend": 0.15, "label": "Congress decides, 1836"}]
IMMIGRANTS = [{"from": [-5.05, 50.26], "to": [-88.454, 47.247], "color": "red", "label": "Cornwall", "bend": 0.2},
              {"from": [25.0, 61.5], "to": [-88.454, 47.247], "color": "blue", "label": "Finland", "bend": 0.25}]
DRIFT = [{"from": [-88.165, 47.222], "to": [-88.225, 47.175], "color": "red", "label": "Stamp sand: about 5 miles", "bend": 0.15}]
TO_DETROIT = [{"from": [-88.454, 47.247], "to": [-83.046, 42.331], "color": "accent", "label": "Detroit's car factories", "bend": 0.15}]
TO_IRON = [{"from": [-84.401, 42.246], "to": [-87.612, 46.499], "color": "red", "label": "A company from Jackson, 1845", "bend": 0.12}]
ORE = [route(MARQUETTE, CLEVELAND, "Iron ore to Cleveland", mode="line", seconds=3.0,
             via=[(-86.6, 46.75), (-85.4, 46.9), (-84.95, 46.86), (-84.6, 46.62), (-84.35, 46.5), (-84.1, 46.25),
                  (-83.95, 46.0), (-83.3, 45.4), (-82.6, 44.3), (-82.42, 43.0), (-82.6, 42.55), (-83.1, 42.3),
                  (-82.9, 41.95), (-82.0, 41.75)]),
       route((-83.95, 46.0), GARY, "and to Gary", mode="line", seconds=3.0,
             via=[(-84.4, 45.9), (-84.73, 45.81), (-85.3, 45.75), (-86.4, 45.0), (-86.9, 43.5), (-87.2, 42.2)])]
LAKE_EFFECT = [{"from": [-91.0, 48.4], "to": [-88.5, 47.3], "color": "blue", "label": "Cold air picks up moisture", "bend": 0.1},
               {"from": [-89.6, 48.7], "to": [-87.75, 46.6], "color": "blue", "bend": 0.1}]
FITZ_ROUTE = [route(SUPERIOR_WI, (-85.108, 46.999), "Her last trip (approximate)", color="red", mode="line", seconds=3.0,
                    via=[(-90.2, 47.2), (-88.0, 47.8), (-86.2, 47.6), (-85.6, 47.3)])]
FERRY = [route(MACKINAW_CITY, ST_IGNACE, "State ferries, about 45 minutes", mode="line", seconds=1.5)]
DEER_LINE = [route((-84.73, 45.775), (-84.66, 45.565), "Deer season: about 15 miles of cars", color="red", mode="line",
                   via=[(-84.71, 45.69)], seconds=2.0)]
DIST1 = [route(IRONWOOD, ST_PAUL, "175 miles", color="blue"), route(IRONWOOD, MADISON, "237 miles", color="blue"),
         route(IRONWOOD, LANSING, "377 miles", color="red")]
DIST2 = [route(IRONWOOD, DETROIT, "452 miles", color="red"), route(DETROIT, WASHINGTON, "394 miles", color="blue")]
I75 = [route(ST_IGNACE, SAULT, "I-75: the only interstate, about 50 miles", mode="line", seconds=2.0,
             via=[(-84.62, 46.05), (-84.52, 46.25), (-84.40, 46.42)])]

# ================================================================== Hook
P("P0",
  stat(0, "SB 1248", "December 2026: a bill to make the Upper Peninsula the 51st state", BRIDGE_MI),
  m("northern part of his", v(MIV, highlight=[UP_N, LP_N]), step("That northern part is", highlight=[UP_RED, LP_N])),
  m("bigger than nine American", v(NEV, highlight=[UP_RED, *SMALL8]), step("Yet only three percent", layer="night"),
    text="Smaller than the U.P. by land: these 8 states, and Hawaii"),
  photo("Most people blame the", PH_WINTER, "Winter on Keweenaw Point (old stereograph)"),
  photo("and about a ninth", PH_CALUMET_PAN, "Calumet, a copper town, around 1900", year=1910),
  photo("So why does almost", PH_PR1, "Pictured Rocks, on Lake Superior"))
P("P1",
  m(0, v(MIV, highlight=[UP_RED, LP_N], places=[MARQUETTE, SAULT, IRONWOOD]), text="The Upper Peninsula: 29 % of Michigan's land"),
  chart("For every square mile", "People per square mile, 2020", "people", [["Upper Peninsula", 18], ["Rest of Michigan", 243]],
        CEN, reveal=["In the rest of"]))
P("P2",
  chart(0, "Upper Peninsula, people (census)", "people",
        [["1900", 261362], ["1910", 325628], ["1920", 332556], ["1930", 318676], ["1950", 302258], ["1970", 304347],
         ["1980", 319757], ["2000", 317616], ["2010", 311361], ["2020", 301608]], "US Census Bureau (census)", highlight=2),
  chart("while the rest of", "1920 → 2020", "million people",
        [["U.P., 1920", 0.333], ["U.P., 2020", 0.302], ["Rest of Michigan, 1920", 3.34], ["Rest of Michigan, 2020", 9.78]],
        "US Census Bureau (census)", highlight=3))
P("P3",
  m(0, v(KEWV, highlight=[KEW]), text="Keweenaw County, 1910 → 2020: 7,156 → 2,046 people"),
  photo("A Christmas party in", PH_FUNERAL_1450, "Calumet, December 1913"),
  stat("A winter with almost", "390 INCHES", "of snow in one Keweenaw winter, 1978-79 (unofficial gauge)",
       "Keweenaw County snow record (Delaware gauge)"),
  photo("And an ore ship", PH_FITZ_USACE, "The Edmund Fitzgerald"))
P("P4",
  m(0, v(UPV, highlight=[UP_N]), step("the copper, the iron", places=[COPPER_L]), step("the iron and the", places=[IRON_L]),
    step("the lake, to see", places=[LAKE_L]), step("Michigan never wanted this", highlight=[UP_RED])))

# ================================================================== 1. The Land Michigan Did Not Want
P("P5",
  m(0, v(TOLV, highlight=[LP_N, OHIO]), step("a narrow strip of", highlight=[TOLEDO_RED]), step("the lake port of", places=[TOLEDO])),
  year=1835)
P("P6",
  photo(0, PH_MASON, "Stevens T. Mason, Michigan's 'Boy Governor'"),
  m("He sent about a", v(TOLV, highlight=[TOLEDO_RED], places=[TOLEDO], arrows=MILITIA[:1]), step("and Ohio sent its", arrows=MILITIA[1:])),
  stat("The only real casualty", "1 STABBED", "The Toledo War's only real casualty: a Michigan deputy. He survived.",
       "Michigan DMVA; Toledo War histories"))
P("P7",
  photo(0, PH_JACKSON, "President Andrew Jackson"),
  m("Then Congress, where Ohio", v(CONGV, highlight=[OHIO, LP_N], places=[WASHINGTON], arrows=CONGRESS),
    v(TOLV, at="Ohio would keep Toledo", highlight=[TOLEDO_RED], places=[TOLEDO]),
    v(GLV, at="as compensation it would", highlight=[UP_RED, LP_N]),
    v(UPV, at="forest, swamp and rock", highlight=[UP_RED]), year=1836))
P("P8",
  m(0, v(SEMIV, places=[ANN_ARBOR, DETROIT, TOLEDO])),
  stat("In December, a second", "DECEMBER 1836", "Ann Arbor's second convention, the 'Frostbitten Convention', accepts the deal",
       "Michigan Manual"),
  m("A few weeks later,", v(MIV, highlight=[UP_RED, LP_RED]), text="Michigan, the 26th state: January 26, 1837"))
P("P9",
  m(0, v(ERIEV, places=[TOLEDO, NEW_YORK]), step("Toledo sat on Lake", routes=ERIE),
    v(GLV, at="The Upper Peninsula was", highlight=[UP_RED, LP_N], places=[STRAITS_L])))
P("P10",
  m(0, v(SHIELDV, highlight=[UP_RED]), step("the southern edge of", places=[SHIELD_L])),
  stat("The growing season lasts", "~100 DAYS", "Growing season in much of the U.P. (less in the western uplands)", MSU),
  photo("and in the western", PH_HIAWATHA, "Hiawatha National Forest"))
P("P11",
  m(0, v(MIT, highlight=[UP_RED, TOLEDO_RED, LP_N], places=[TOLEDO])))
P("P12",
  sat(0, -88.0, 47.42, 0.6, "The Keweenaw's rock, on Lake Superior", places=[COPPER_HARBOR]))

# ================================================================== 2. The Copper Boom
P("P13",
  m(0, v(UPW, highlight=[UP_N, COPPER]), text="The Copper Country: Keweenaw, Houghton and Ontonagon counties"),
  photo("that geologist, Douglass Houghton,", PH_HOUGHTON, "Douglass Houghton, state geologist"))
P("P14",
  m(0, v(UPW, places=[LA_POINTE]), step("Ojibwe leaders gave up", highlight=[CEDED]), text="Ceded in 1842 (approximate)"),
  year=1842)
P("P15",
  m(0, v(ONTV, places=[ONT_RIVER])),
  photo("It weighed about thirty-seven", PH_BOULDER, "The Ontonagon Boulder, Smithsonian", from_map=[-89.315, 46.86]),
  stat("It was one of", "6 YEARS EARLIER", "The Keweenaw copper rush began six years before the California gold rush", NPS_K))
P("P16",
  photo(0, PH_COPPER, "Native copper from a Keweenaw mine"),
  m("It was the oldest", v(AMV, places=[KEWEENAW_P]), text="The oldest metal mining in the Americas"))
P("P17",
  m(0, v(USV, highlight=[COPPER], places=[COPPER_L]), text="No US region produced more copper, 1845-1887"),
  m("The biggest company was", v(KEWV, places=[CH_MINE])),
  stat("about half of all", "~HALF", "of all US copper came from Calumet and Hecla's mines in the 1870s", NPS_K))
P("P18",
  m(0, v(ATLV, places=[CALUMET], arrows=IMMIGRANTS)),
  m("By 1910, Houghton County", v(KEWV, highlight=[HOU], places=[CALUMET, HOUGHTON_T]), text="Houghton County, 1910: 88,098 people"))
P("P19",
  photo(0, PH_STAMP_MILL, "Calumet and Hecla's stamp mill, Lake Linden",
        now={"lon": -88.403, "lat": 47.19, "span": 0.1, "at": "a hospital and a", "label": "LAKE LINDEN",
             "then": "EARLY 1900S", "date": SU}))
P("P20",
  stat(0, "63 DEATHS", "in Copper Country mines in 1911: more than one a week", MTU),
  photo("In July 1913, thousands", PH_TAMARACK, "Tamarack mine, shaft no. 5, Calumet", year=1913),
  stat("a new drill that", "2 MEN → 1", "The new drill: one man ran it alone, where two had worked before", MTU))
P("P21",
  photo(0, PH_TROOPS, "National Guard troops on the ferry Chief Wawatam, 1913"))
P("P22",
  m(0, v(KEWV, places=[CALUMET])),
  photo("Someone shouted fire.", PH_FUNERAL_1450, "Funeral for the Italian Hall victims, Calumet, 1913"),
  stat("seventy-three people died.", "73 DEAD", "Italian Hall, Calumet, 24 December 1913: most of them children",
       "Michigan Tech; Michigan historical marker"))
P("P23",
  photo(0, PH_FUNERAL_1378, "Funeral for the Italian Hall victims, Calumet"),
  stat("By 1920, Houghton County", "−16,168", "Houghton County's people, 1910 → 1920", CEN))
P("P24",
  m(0, v(USV, highlight=["Montana@alt", "Utah@alt", "Arizona@alt", COPPER]), text="Copper mines in the West: Montana, Utah, Arizona"),
  chart("By 1930, Houghton County", "Houghton County, people (census)", "people", [["1910", 88098], ["1920", 71930], ["1930", 52851]],
        CEN, highlight=2))
P("P25",
  m(0, v(PORTV, places=[QUINCY, HOUGHTON_T])),
  photo("At the Quincy mine,", PH_QUINCY, "Quincy Mine, shaft no. 2, Hancock", from_map=[-88.5755, 47.1366]),
  stat("at a slant for", "9,300 FEET", "Quincy's No. 2 shaft, following the copper down at a slant",
       "ASME landmark no. 96"),
  photo("In 1920, the company", PH_HOIST, "The Quincy hoist house"))
P("P26",
  photo(0, PH_TAMARACK, "A Calumet mine shaft house"),
  sat("White Pine, the last", -89.575, 46.76, 0.2, "White Pine: the last of the big old copper mines", places=[WHITE_PINE]),
  year=1968)
P("P27",
  m(0, v(near(-88.19, 47.2, 0.2), date=SU, places=[GAY]), step("has drifted about five", arrows=DRIFT),
    text="Black stamp sand at Gay, on Lake Superior"))
P("P28",
  m(0, v(KEWV, highlight=[KEW])),
  chart("had more than seven", "Keweenaw County, people (census)", "people", [["1910", 7156], ["2020", 2046]], CEN,
        reveal=["Today it has"], highlight=1))
P("P29",
  m(0, v(MIV, places=[CALUMET, DETROIT], arrows=TO_DETROIT)))
P("P30",
  m(0, v(UPV, highlight=[COPPER]), v(IRONV, at="Farther south, two other", places=[IRON_L, PINE_L])))

# ================================================================== 3. Iron and Pine, Shipped Away
P("P31",
  m(0, v(IRONV, highlight=[IRON4], places=[MARQ_RANGE_L, MENOM_RANGE_L, GOGEBIC_RANGE_L]),
    text="The iron range counties: Marquette, Dickinson, Iron and Gogebic"),
  m("On September 19, 1844,", v(NEGV, places=[NEGAUNEE, MARQUETTE]), year=1844),
  sat("And under his feet", -87.6, 46.5, 0.15, "Negaunee: the iron country today", places=[NEGAUNEE, BURT_FIND]))
P("P32",
  m(0, v(MIV, places=[JACKSON_MI, NEGAUNEE], arrows=TO_IRON)),
  photo("Over the following decades,", PH_IRON_MINE, "Iron mining on the Gogebic Range, Ironwood, 1910"),
  photo("and towns like Ishpeming,", PH_ISHPEMING, "Ishpeming"))
P("P33",
  m(0, v(SOOWIDE, places=[SAULT, LAKE_L, HURON_L]), text="Lake Superior sits about 21 feet higher than Lake Huron"),
  # On the Canadian border: no NAIP photograph (naip.py refuses views with Canada in them), so Sentinel-2's 10 m is
  # the limit; 0.4 pushes in to 0.25 deg, its own pixel size (render 2 refused the push-in to 0.15: detail 0.44)
  sat("In 1855, the first", -84.351, 46.503, 0.4, "The Soo Locks today", places=[SAULT]))
P("P34",
  stat(0, "3 BILLION TONS", "of iron ore through the Soo Locks in their first hundred years", NMGL))
P("P35",
  m(0, v(OREV, places=[MARQUETTE]), step("steel mills on the", routes=ORE, places=[CLEVELAND, GARY])),
  photo("The furnaces, the factories,", PH_GARY, "Steel mills, Gary, Indiana"))
P("P36",
  m(0, v(FAYV, places=[FAYETTE, ESCANABA]), year=1867),
  photo("called Fayette on the", PH_FAYETTE, "Fayette's blast furnaces, today a state park", from_map=[-86.668, 45.717]),
  stat("By 1891, the trees", "1867 → 1891", "Fayette's furnaces: the trees ran out, the demand for iron fell",
       "Michigan DNR, Fayette Historic Townsite"),
  sat("Most of the families", -86.668, 45.717, 0.08, "Fayette Historic State Park today", places=[FAYETTE]))
P("P37",
  photo(0, PH_LOGS_BANKS, "White pine logs, northern Michigan"),
  photo("and by 1910 almost", PH_LOGS_SLED, "A load of white pine logs"))
P("P38",
  m(0, v(ONTV, places=[ONT_FIRE])),
  stat("destroyed most of the", "~2,000", "people lost their homes in the Ontonagon fire, August 1896",
       "Michigan Tech Archives; MiGenWeb"),
  sat("and the match company", -89.314, 46.872, 0.25, "Ontonagon today", places=[ONTONAGON]),
  year=1896)
P("P39",
  m(0, v(SENEYV, places=[SENEY])),
  sat("a developer dug long", -86.05, 46.25, 0.25, "The Great Manistique Swamp at Seney", places=[SENEY]),
  photo("the farms failed, and", PH_SENEY_NWR, "Seney National Wildlife Refuge"))
P("P40",
  m(0, v(UPV, highlight=[UP_N]), step("In 1931, the federal", places=[HIAWATHA_L, OTTAWA_L])),
  photo("the Hiawatha and the", PH_TRAIL, "The North Country Trail, Hiawatha National Forest"),
  stat("Add the state forests,", "35 %", "of the Upper Peninsula is public forest, national and state (our count)",
       "USFS; MSU Extension; own sum"))
P("P41",
  photo(0, PH_ISS_MINES, "The Tilden and Empire mines, seen from the International Space Station"))
P("P42",
  photo(0, PH_ORE_DOCK, "Marquette's Lower Harbor ore dock"),
  photo("the lake that buries", PH_WHITEFISH_LAKE, "Lake Superior at Whitefish Point"))

# ================================================================== 4. The Lake That Sets the Rules
P("P43",
  m(0, v(LSV, highlight=[SUP, UP_N]), text="Lake Superior: the largest freshwater lake on Earth by area"),
  stat("It holds about a", "~10 %", "of the fresh water in all the world's lakes and rivers", "National Park Service; Minnesota Sea Grant"),
  photo("and it runs life", PH_CH_LIGHT, "Copper Harbor Light, on the peninsula's northern shore"))
P("P44",
  m(0, v(LSV, highlight=[SUP], arrows=LAKE_EFFECT), text="Lake-effect snow"),
  stat("On the Keweenaw, a", "200+ INCHES", "of snow in a normal Keweenaw winter", "National Weather Service Marquette"))
P("P45",
  photo(0, PH_WINTER, "Winter 1978-79: 390 inches of snow on the Keweenaw (unofficial gauge)"),
  sat("A painted sign beside", -88.358, 47.304, 0.08, "Mohawk: the snow sign shows 390.4 inches, over 32 feet", places=[MOHAWK]))
P("P46",
  photo(0, PH_SOO_2020, "The Soo Locks"),
  stat("from mid-January to late", "JAN 15 → MAR 25", "The Soo Locks close every winter", USACE))
P("P47",
  m(0, v(KEWIR, highlight=[KEW], places=[ISLE_ROYALE]), text="Keweenaw County, with Isle Royale"),
  photo("Every year it closes", PH_ISLE_ROYALE, "Isle Royale, from Mount Franklin", from_map=[-88.9, 48.0]))
P("P48",
  photo(0, PH_MARQ_LIGHT, "Marquette, January 2025"))
P("P49",
  photo(0, PH_FITZ_CG, "The Edmund Fitzgerald"),
  m("left Superior, Wisconsin, with", v(FITZV, highlight=[SUP], places=[SUPERIOR_WI]), year=1975),
  photo("When she was launched", PH_FITZ_USACE, "The Edmund Fitzgerald, launched in 1958"))
P("P50",
  m(0, v(FITZV, places=[SUPERIOR_WI, WHITEFISH], routes=FITZ_ROUTE), step("about seventeen miles from", places=[FITZ_WRECK])),
  stat("She never sent a", "29 MEN", "No distress call. All 29 aboard died.", "National Geographic; NTSB"))
P("P51",
  photo(0, PH_WHITEFISH_LIGHT, "Whitefish Point Light"),
  stat("Of the five hundred", "200+ OF 550", "known Lake Superior wrecks lie between Whitefish Point and Munising", GLSHS),
  m("It is known as", v(SHIPV, places=[WHITEFISH, MUNISING, SHIPWRECK_L])))
P("P52",
  stat(0, "No. 2", "Gordon Lightfoot's song about the Fitzgerald, US chart, 1976", "Billboard Hot 100"),
  photo("In 1995, her bell", PH_BELL, "The Fitzgerald's bell, Whitefish Point", year=1995))
P("P53",
  photo(0, PH_MARQ_1908, "Marquette's ore docks, around 1908",
        now={"lon": -87.392, "lat": 46.543, "span": 0.08, "at": "road for everything it", "label": "MARQUETTE HARBOR",
             "then": "C. 1908", "date": SU}))
P("P54",
  photo(0, PH_SAINTE_MARIE, "A ferry at the Straits of Mackinac, 1911"))

# ================================================================== 5. An Island Until 1957
P("P55",
  m(0, v(STRAITSV, highlight=[UP_RED, LP_N], places=[ST_IGNACE, MACKINAW_CITY]), text="The Straits of Mackinac"),
  stat("For a hundred and", "1837 → 1957", "120 years without a bridge across the Straits", "Mackinac Bridge Authority"))
P("P56",
  m(0, v(STRAITSV, places=[MACKINAW_CITY, ST_IGNACE], routes=FERRY)),
  stat("but at the busiest", "18 HOURS", "The longest waits for the state ferries", "Mackinac Bridge Authority; CBS Detroit"),
  m("In deer season, the", v(DEERV, places=[MACKINAW_CITY], routes=DEER_LINE)))
P("P56b",
  photo(0, PH_VACATIONLAND, "The Vacationland, Michigan's newest state ferry (postcard)"),
  photo("Trains crossed on a", PH_WAWATAM, "The train ferry Chief Wawatam"))
P("P57",
  m(0, v(STRAITS2, highlight=[UP_RED, LP_N], places=[MACKINAW_CITY, ST_IGNACE])))
P("P58",
  photo(0, PH_BRIDGE1, "The Mackinac Bridge"),
  sat("It is about five", -84.727, 45.817, 0.2, "The Mackinac Bridge: about five miles long", year=1957))
P("P59",
  m(0, v(DISTV, places=[IRONWOOD, LANSING]), step("closer to the capitals", places=[ST_PAUL, MADISON], routes=DIST1),
    v(DIST2V, at="It is even farther", places=[DETROIT, WASHINGTON], routes=DIST2)))
P("P60",
  m(0, v(SOOV, places=[ST_IGNACE, SAULT], routes=I75)),
  stat("Even today, the peninsula's", "21,325", "people in Marquette, the Upper Peninsula's biggest city", CEN))
P("P61",
  photo(0, PH_IRONWOOD, "Ironwood"))

# ================================================================== 6. Frozen at Three Hundred Thousand
P("P62",
  m(0, v(UPV, highlight=[UP_RED]), text="All 15 counties: more deaths than births"),
  chart("From 2021 to 2025,", "Upper Peninsula, 2021-2025", "people", [["Births", 12176], ["Deaths", 19427]], CEN, highlight=1))
P("P63",
  photo(0, PH_SHELDEN_1906, "Shelden Avenue, Houghton, 1906",
        now={"lon": -88.569, "lat": 47.121, "span": 0.08, "at": "about six thousand more", "label": "HOUGHTON",
             "then": "1906", "date": SU}))
P("P64",
  sat(0, -87.396, 46.354, 0.12, "K.I. Sawyer, the former bomber base near Marquette", places=[KI_SAWYER], year=1995),
  stat("and about five thousand", "~5,000 JOBS", "went when the Air Force closed K.I. Sawyer, 1995", "Federal Reserve Bank of Minneapolis (1998)"))
P("P65",
  stat(0, "25.7 %", "of Upper Peninsula people are 65 or older (Michigan: 20.5 %)", CEN),
  m("In Ontonagon County, where", v(UPW, highlight=[ONT], places=[ONTONAGON])),
  photo("half the people are", PH_ONT_SCHOOL, "Ontonagon, in Michigan's oldest county", from_map=[-89.314, 46.871]))
P("P66",
  m(0, v(UPW, highlight=[HOU], places=[HOUGHTON_T, CALUMET])),
  stat("more than a hundred", "1 IN 4", "Houghton County people with Finnish roots (whole US: 0.18 %)", CEN),
  photo("The descendants of the", PH_PORTAGE, "Houghton and Hancock on Portage Lake"))
P("P67",
  stat(0, "303,960", "people in the Upper Peninsula, 2025 (2020 census: 301,608)", CEN),
  photo("Others come only part", PH_CH_2020, "Copper Harbor: 41 % of Keweenaw County's homes are seasonal"))
P("P68",
  photo(0, PH_PR1, "Pictured Rocks National Lakeshore"),
  stat("gets close to a", "910,939", "visits to Pictured Rocks in 2023", "National Park Service"))
P("P69",
  m(0, v(MIV, highlight=[UP_RED, LP_N], places=[LANSING]), step("In 1975, voters in", places=[MARQUETTE, IRON_MTN]),
    text="The proposed state of Superior (1970s)"),
  year=1975)
P("P70",
  stat(0, "SB 1248", "Senate Bill 1248, December 2026: the Upper Peninsula as the 51st state", BRIDGE_MI),
  m("Its sponsor, Senator Ed", v(UPV, highlight=[UP_RED], places=[MARQUETTE])),
  chart("As a state, the", "People, 2025", "people", [["Upper Peninsula", 303960], ["Wyoming, the smallest state", 588753]], CEN))
P("P70b",
  photo(0, PH_SAULT, "Sault Ste. Marie"))

# ================================================================== Ending: The People Who Stay
P("P71",
  m(0, v(UPV, highlight=[UP_RED])),
  m("Because Michigan took it", v(MIV, highlight=[UP_RED, TOLEDO_RED, LP_N])),
  photo("Because its copper, iron", PH_GARY, "Steel mills, Gary, Indiana"),
  photo("Because the lake that", PH_SOO_2020, "The Soo Locks"),
  photo("Because for a hundred", PH_VACATIONLAND, "The Vacationland ferry (postcard)"),
  photo("And because the young", PH_IRONWOOD, "Ironwood"))
P("P72",
  photo(0, PH_BRIDGE2022, "The Mackinac Bridge"),
  m("The shaft house on", v(KEWV, places=[QUINCY]), step("The quiet roads of", highlight=[KEW]),
    step("The snow sign at", places=[MOHAWK]), v(UPV, at="The Fitzgerald's bell at", places=[WHITEFISH])),
  sat("And in Calumet, a", -88.454, 47.246, 0.08, "Calumet: the Italian Hall once stood here", places=[CALUMET]))
P("P73",
  photo(0, PH_MARQ_LIGHT, "Marquette, on Lake Superior"),
  stat("In 2014, the word", "YOOPER", "in Merriam-Webster's dictionary since 2014", "Merriam-Webster (AP, 2014)"),
  photo("And their pasties, the", PH_PASTY, "Pasties: the Cornish miners' meat pie"))
P("P74",
  photo(0, PH_CALUMET_PAN, "Calumet, around 1900", year=1910))
P("P75",
  photo(0, PH_CH_2025, "Copper Harbor"))
P("P76",
  photo(0, PH_PR7, "Pictured Rocks, Lake Superior"),
  m("That is the story", v(MAINEV, highlight=["Maine@red"], places=[NMAINE_L])))

# ------------------------------------------------------------------ assemble in narration order
flat = [p for c in chapters for p in c["paragraphs"]]
missing = [k for k in keys if k not in SHOTS]
if missing:
    sys.exit(f"no shots for {missing}")
for k, p in zip(keys, flat):
    p["shots"] = SHOTS[k]
    for kk, vv in PARA_KW[k].items():
        p[kk] = vv
# the closing question (P75), worded for a comment that is read without the video
PINNED = ("If you could live anywhere in Michigan's Upper Peninsula, would you go for the quiet, the lake and the "
          "forests? Or would the winters keep you away?")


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
for para in flat:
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
        return {"lon": round(t["x"] * 360 - 180, 3), "lat": round(lat, 3), "span": round(t["w"] * 360, 3)}

    n = 0
    for para in flat:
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
    j = 0
    for para in flat:
        for sh in para["shots"]:
            for st in (sh.get("map") or {}).get("steps", []):
                if st.get("view") and not st.get("compare") and st["view"]["span"] > 2.5:
                    nv = fresh(dict(st["view"]))
                    j += nv != st["view"]
                    st["view"] = nv
    print(f"prefit: {j} repeated wide frames reframed")


prefit_views()

script = {
    "title": TITLE,
    "voice": "eleven:UT7AugYlxWsVdrgk7TZr",  # Ink & Orbit Narrator (v4 design ses4), stored audio in voice/
    # Kokoro is not used for an ElevenLabs voice. voice_speed only tunes episode_check's length estimate here:
    # 0.395 s a word x 1.08 / 1.25 = 0.341 s, the measured channel pace at ElevenLabs speed 1.08 (docs/voice-pace.json:
    # 2.719 words/s at 1.0 -> 2.937 at 1.08). New Mexico used 1.15 for its read at speed 1.0.
    "voice_speed": 1.25,
    "voice_tempo": 1.0,  # never a local stretch (user, 2026-12-12); the speed comes from ElevenLabs itself
    "captions": False,  # user 2026-12-11: no burned-in captions; our own caption file goes to YouTube instead
    "music": "auto",  # the music library when it is there (user 2026-12-11), else procedural
    # 12 s after the last word (user, 2026-12-12): 3 s of the recap map, then the 9-s neon end screen
    "outro_region": "file:up.geojson@red",
    "outro_layer": "night",
    "outro_sec": 12.0,
    "end_screen_related": "MaiFqokoUdM",  # northern-maine-empty: the narration's last paragraph hands over to it
    "map_style": "satellite",
    "look": "none",
    "photo_upscale": True,
    "photo_motion": "kenburns",  # user 2026-12-10: no 2.5D depth move
    "devices": True,  # documentary devices (user, 2026-12-07)
    "sources": ["episodes/upper-peninsula/research.md and factcheck.md", "Contains modified Copernicus Sentinel data 2025",
                "Counties: US Census Bureau; states and Lake Superior: Natural Earth (geo/make_regions.py)",
                "The Toledo Strip and the 1842 cession are drawn from county lines (approximate)",
                "Routes (the Erie Canal, the ore boats, the Fitzgerald's last trip, the ferry line) drawn through main points (approximate)"],
    "thumbnail": {"text": "MICHIGAN DIDN'T WANT IT"},
    "chapters": chapters,
    "youtube": {
        "title": TITLE,
        "title_candidates": [TITLE, "Michigan Got This Land for Losing Toledo",
                             "Why Michigan's Upper Peninsula Stopped Growing"],
        "description": "Michigan's Upper Peninsula is bigger than nine American states and covers nearly a third of "
                       "Michigan's land, yet only about 3 percent of Michigan's people live there. In 1910 it was "
                       "about a ninth, and the winters were just as long. So why does almost nobody live in the U.P.? "
                       "We follow the copper, the iron and the lake: the Toledo War and the Frostbitten Convention, the "
                       "Keweenaw copper rush and Calumet and Hecla, the 1913 strike and the Italian Hall disaster, "
                       "iron ore and the Soo Locks, the white pine cutover, lake-effect snow and the Edmund "
                       "Fitzgerald, 120 years without a bridge across the Straits of Mackinac, and a population that "
                       "has held at about 300,000 for a century, up to the 2026 bill to make the peninsula the 51st "
                       "state.",
        "tags": ["Upper Peninsula", "Michigan", "why nobody lives in the Upper Peninsula", "Yoopers", "Keweenaw",
                 "Calumet", "Italian Hall", "Edmund Fitzgerald", "Mackinac Bridge", "Lake Superior",
                 "State of Superior", "Michigan history"],
        "hashtags": ["UpperPeninsula", "Michigan", "Geography"],
        "pinned_comment": PINNED,
    },
}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
load_script(out)  # validates
words = sum(len(p["text"].split()) for p in flat)
shots = [s for p in flat for s in p["shots"]]
kinds = {k: sum(1 for s in shots if s["type"] == k) for k in ("map", "photo", "stat", "chart")}
asks = sum(1 for p in flat if p.get("ask"))
print(f"{words} words, {len(chapters)} chapters, {len(flat)} paragraphs, {len(shots)} shots {kinds}, {asks} question cards")
