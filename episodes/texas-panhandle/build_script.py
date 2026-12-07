"""Builds script.json for texas-panhandle.  python build_script.py

Same production logic as episodes/wyoming-empty (hand-placed shots, a photo or map frame at most twice, 60 s apart,
every reason opens on a painted map). The narration lives in drafts/narration.md (fact ids in [brackets] are stripped);
every sentence comes from research.md. Photos: visuals.md. Regions: geo/make_regions.py.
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


def place(name, lon, lat, label=None, kind="site", icon=None, tint=None):
    d = {"name": name, "lon": lon, "lat": lat, "kind": kind, "label": label if label is not None else name}
    if icon:
        d["icon"] = icon
    if tint:
        d["tint"] = tint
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


def sat(at, lon, lat, span, label=None, date=None, **kw):
    date = date or SU
    return m(at, v(near(lon, lat, max(span, SAT_MIN_SPAN)), date=date, **kw), text=label)  # locator: run.py, all episodes


def photo(at, name, text=None, crop=None):
    d = {"type": "photo", "at": at, "photo": name if name.startswith("File:") else "File:" + name}
    if text:
        d["on_screen_text"] = text
    if crop:
        d["photo_crop"] = list(crop)
    return d


def doc(at, text, source):
    """Our own clipping card: a short verbatim line from a public-domain source, with its source."""
    return {"type": "document", "at": at, "document": {"text": text, "source": source}}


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
        TEXT[mp.group(1)] = re.sub(r"\s*\[[^\]]*\]", "", mp.group(2)).strip()


def P(key, *shots, ask=None):
    d = {"text": TEXT[key], "shots": list(shots)}
    if ask:
        d["ask"] = {"at": ask[0], "text": ask[1]}
    return d




# (assembled into build_script.py by assemble.py; this part holds the episode's views, pictures and shots)

SU = "2025-06-01/2025-09-15"    # summer 2025 for close views
FIRE = "2024-03-04/2024-03-20"  # after the Smokehouse Creek fire
W24 = "2024-07-01/2024-08-31"   # as episodes/ogallala-aquifer (hand-checked Landsat pair 1986-08-17 / 2024-08-17)
DALLAM_LS = {"lon": -102.6, "lat": 36.1, "span": 0.28}  # same view as the Ogallala episode

# ------------------------------------------------------------------ views (painted views stay above 2.5 degrees)
US = {"lon": -97.0, "lat": 39.5, "span": 62.0}
TXV = {"lon": -99.6, "lat": 31.4, "span": 14.5}         # all of Texas
PHV = {"lon": -101.52, "lat": 35.27, "span": 7.8}        # the Panhandle
PHW = {"lon": -101.0, "lat": 35.0, "span": 9.0}         # Panhandle with New Mexico and Oklahoma edges
PLAINS = {"lon": -100.5, "lat": 36.0, "span": 16.0}     # Southern Plains (NM to Kansas)
CAPLINE = {"lon": -99.2, "lat": 32.8, "span": 10.5}     # Austin to the Panhandle
WORLD = {"lon": -45.0, "lat": 45.0, "span": 110.0}      # Aberdeen / London to Texas
CENTRAL = {"lon": -97.0, "lat": 37.5, "span": 30.0}     # the Missouri Compromise line across the country
HILL = {"lon": -97.9, "lat": 30.6, "span": 3.0}         # Austin to Marble Falls
DUST = {"lon": -101.0, "lat": 36.6, "span": 9.0}        # the Dust Bowl heart: Panhandles, SW Kansas, SE Colorado

PH_RED = PH_ALT = "file:panhandle.geojson@red"  # one colour per subject (was red/teal alternating)
SHRANK = "file:shrank.geojson@red"
AMA2 = "file:amarillo2.geojson@red"
XIT10 = XIT10_ALT = "file:xit10.geojson@red"
WV_ON = "file:wv_on_ph.geojson@neutral"
DRI_ON = "file:dri_on_ph.geojson@neutral"
RI_FIRE = "file:ri_on_fire.geojson@neutral"
OLDHAM = "file:county_oldham.geojson@red"
HARTLEY = "file:county_hartley.geojson@red"
HUTCH = "file:county_hutchinson.geojson@red"
HEMP = "file:county_hemphill.geojson@red"
DALLAM_C = "file:county_dallam.geojson@red"
GRAY = "file:county_gray.geojson@red"
DEAF = "file:county_deaf_smith.geojson@red"
TX_ALT = "Texas@alt"

# ------------------------------------------------------------------ sources (research.md)
TSPB = "Texas State Preservation Board"
CENSUS = "US Census Bureau (2010 census, 2024 estimates); own sums"
OWN_AREA = "Own measurement: Census county boundaries (geo/make_regions.py)"
KUT = "KUT Austin; Texas State Library and Archives"
TSLAC = "Texas State Library and Archives Commission"
THC = "Texas Historical Commission"
PH_EN = "Plains Humanities (Encyclopedia of the Great Plains)"
LRL = "Texas Legislative Reference Library"
PBS = "PBS American Experience, 'The Dust Bowl'"
HPWD = "High Plains Underground Water Conservation District"
NASS = "USDA NASS, Cattle on Feed"
AGRI = "Texas A&M AgriLife"
DNFSB = "Defense Nuclear Facilities Safety Board"
ERCOT = "ERCOT seasonal assessments 2022-2023"
TAMFS = "Texas A&M Forest Service"
NPR = "NPR, 2025"

# ------------------------------------------------------------------ photos (visuals.md; PD / CC0 / CC BY, find_media 2026-12-06)
PH_CAP_DUSK = "Texas State Capitol - Austin, Texas - DSC08268.jpg"
PH_CAP_DAY = "Texas State Capitol - Austin, Texas - DSC07601.jpg"
PH_CAP_DOME = "Texas State Capitol dome (144940783).jpg"
PH_CAP_DOME2 = "TexasStateCapitol-2010-01.JPG"
PH_CAP_2020 = "Texas State Capitol dome (144940895).jpg"
PH_ROTUNDA = "ROTUNDA - Texas State Capitol, Eleventh Street at Congress Avenue, Austin, Travis County, TX HABS TEX,227-AUST,13-8.tif"
PH_DOME_IN = "INTERIOR OF DOME - Texas State Capitol, Eleventh Street at Congress Avenue, Austin, Travis County, TX HABS TEX,227-AUST,13-20.tif"
PH_HALL = "HALLWAY - Texas State Capitol, Eleventh Street at Congress Avenue, Austin, Travis County, TX HABS TEX,227-AUST,13-9.tif"
PH_GODDESS = "Texas capitol goddess 1888.jpg"
PH_GODDESS_NOW = "Original Texas Capitol Goddess of Liberty.jpg"
PH_GRANITE1 = "Granite Mountain in 1890.jpg"
PH_GRANITE2 = "Metapth703957 xl ASPL AR-X-016-E104 01.jpg"
PH_JVF = "Portrait of John Villiers Farwell (1825–1908) from A History of Chicago - Its Men and Institutions, 1900.png"
PH_CBF = "C.B.Farwell.jpg"
PH_TAYLOR = "Abner Taylor (Illinois Congressman).jpg"
PH_LLANO = "Llano Estacado Caprock at Sunrise.jpg"
PH_LLANO1900 = "Llano Estacado 1900.jpg"
PH_PD1 = "Palo Duro canyon 5 14 2025.jpg"
PD1_CROP = (0.19, 0.0, 1.0, 0.81)  # the camera printed its date stamp bottom right: cut it off, keep 16:9
PH_PD2 = "Palo Duro Canyon from CCC Overlook 2024.jpg"
PH_PD3 = "Public Lands Institute - Palo Duro Canyon State Park - 008.tif"
PH_PD4 = "Palo Duro Canyon 2.jpg"
PH_PD5 = "Public Lands Institute - Palo Duro Canyon State Park - 013.tif"
PH_CORONADO = "Frederic Remington - Coronado's March.jpg"
PH_CORONADO2 = "Frederic Remington - Coronado sets out to the north.jpg"
PH_LONGMAP = "Great American Desert, mapped by Stephen H. Long.jpg"
PH_PLAYA = "Drought conditions have hurt the playa lakes area in Anson, Texas. (24992372152).jpg"
PH_ADOBE_ART = "Battle at Adobe Walls MET page2.jpg"
PH_ADOBE_SITE = "Adobewalls battlefield.jpg"
PH_DIXON = "Billydixon.jpg"
PH_ISATAI = "White Eagle, Also Known as Isa-tai, Comanche Medicine Man and Chief (3966029309).jpg"
PH_HIDES = "\"Rath & Wright's buffalo hide yard in 1878, showing 40,000 buffalo hides, Dodge City, Kansas.\" - NARA - 520093.jpg"
PH_VILLAGE = "William S. Soule - Arapaho or Kiowa village.jpg"
PH_MACKENZIE = "Gen. Ranald S. Mackenzie - NARA - 526920.jpg"
PH_QUANAH = "Chief Quanah Parker of the Kwahadi Comanche.jpg"
PH_QUANAH_HORSE = "Chief Quanah Parker of the Kwahadi Comanche2.jpg"
PH_QUANAH_WIFE = "Chief Quanah and squaw, Comanches.jpg"
PH_GOODNIGHT = "Goodnite.jpg"
PH_BISON1 = "Bison in Caprock Canyons State Park Texas.jpg"
PH_BISON2 = "Bison Caprock Canyons SP Texas 2023.jpg"
PH_XIT_COWBOYS = "XIT cowboys.jpg"
PH_XIT_HQ = "Statement of significance - XIT Ranch Headquarters, Fifth and West Railroad Avenue, Channing, Hartley County, TX HABS TX-3537 (sheet 1 of 10).tif"
PH_BILLY = "Billy the Kid, by Ben Wittick, crop.jpg"
PH_BILLY_SALE = "Billy the Kid's Bill of Sale, October 24, 1878, Tascosa, Texas.jpg"
PH_AMA_1943 = "General view of the city and the Atchison, Topeka, and Santa Fe Railroad1a34718v.jpg"
PH_AMA_MAP36 = "Map of Amarillo, Texas 1936.jpg"
PH_AMA_SKY = "Amarillo skyline, 2007.jpg"
PH_DALHART_1920 = "Dalhart TX.jpg"
PH_DALHART_1910 = "Dalhart, Texas (circa 1910-1930).jpg"
PH_HEREFORD_1909 = "Title- Hereford, Tex. (7163451143).jpg"
PH_SPEARMAN = "Dust storm in Spearman,Texas, Wea01422.jpg"
PH_DUST_PH = "Heavy black clouds of dust rising over the Texas Panhandle, Texas.jpg"
PH_DUST_PH2 = "Dust bowl, Texas Panhandle, TX fsa.8b27276 edit.jpg"
PH_DUST_AMA = "Dust storm, Amarillo, Texas, 8b27554a.jpg"
PH_LANGE1 = "Dust Bowl farm. Coldwater District, north of Dalhart, Texas.jpg"
PH_LANGE2 = "This farm was abandoned in 1937. Near Dalhart, Coldwater District, Texas, 8b32408.jpg"
PH_LANGE3 = "Dust Bowl farm, Coldwater District, north of Dalhart, Texas, 8b32396a.tif"
PH_GUTHRIE = "Woody Guthrie 2.jpg"
PH_RITA1 = "Rita Blanca National Grassland, West High Lonesome Lane, Dallam County, Texas.jpg"
PH_RITA2 = "Rita Blanca NG Pronghorn.jpg"
PH_BORGER27 = "Borger, Texas. March 8, 1927, one year old (6938050356).jpg"
PH_BORGER_MAP = "Sanborn Fire Insurance Map from Borger, Hutchinson County, Texas, 1933, Plate 0005.jpg"
PH_HELIUM = "Helium Production Process - U.S. Bureau of Mines, Helium Plants, Amarillo Helium Plant, 10001 Interchange 552, Amarillo, Potter County, TX HAER TX-105-A (sheet 3 of 4).png"
PH_PIVOT = "Irrigation drop nozzle on center pivot sprinkler in Morton, Texas (25021127761).jpg"
PH_PIVOT2 = "Irrigation drop nozzle on center pivot sprinkler in Morton, Texas (25088071046).jpg"
PH_CATTLE = "Cattle in Canyon, Texas (9383).jpg"
PH_PANTEX = "Pantex Plant West Fence Line.png"
PH_WIND = "Part of a large wind farm in rural Carson County in the Texas panhandle LCCN2014633726.tif"
PH_FIRE_SMOKE = "Smoke from the Smokehouse Creek Fire (2024-02-27).jpg"
PH_FIRE_SCAR = "Burn Scar from the Smokehouse Creek Fire (MODIS 2024-03-05).jpg"
PH_FIRE_TMO = "Texas burnscar tmo 20240302 smokehouse creek fire.jpg"
PH_CANADIAN_RIVER = "Canadian River Valley north of Texas State Highway 33.jpg"

# ------------------------------------------------------------------ places, routes and arrows
AUSTIN = place("Austin", -97.74, 30.27, "Austin", "capital")
AMARILLO = place("Amarillo", -101.83, 35.20, "Amarillo", "city")
PALODURO = place("Palo Duro Canyon", -101.66, 34.96, "Palo Duro Canyon", "site", tint="green")
CAPROCKC = place("Caprock Canyons", -101.05, 34.43, "Caprock Canyons", "site", tint="green")
ADOBE = place("Adobe Walls", -101.45, 35.89, "Adobe Walls", "site", icon="conflict")
FTSILL = place("Fort Sill", -98.40, 34.67, "Fort Sill", "site", icon="military")
TASCOSA = place("Tascosa", -102.25, 35.53, "Tascosa", "site")
MOBEETIE = place("Mobeetie", -100.44, 35.53, "Mobeetie", "site")
CHANNING = place("Channing", -102.33, 35.68, "Channing (XIT headquarters)", "site")
DALHART = place("Dalhart", -102.52, 36.06, "Dalhart", "city")
FARWELL = place("Farwell", -103.03, 34.38, "Farwell", "site")
BORGER = place("Borger", -101.40, 35.67, "Borger", "city", icon="oil")
PAMPA = place("Pampa", -100.96, 35.54, "Pampa", "city")
SPEARMAN = place("Spearman", -101.19, 36.20, "Spearman", "city")
HEREFORD = place("Hereford", -102.40, 34.82, "Hereford", "city")
PANTEX = place("Pantex", -101.56, 35.32, "Pantex", "site", icon="military")
HELIUM = place("Helium plant", -101.95, 35.25, "Helium plant (approx.)", "site", icon="factory")
CANADIAN = place("Canadian", -100.38, 35.91, "Canadian", "city")
STINNETT = place("Stinnett", -101.44, 35.83, "Stinnett", "city", icon="fire")
GRANITEMTN = place("Granite Mountain", -98.30, 30.57, "Granite Mountain", "site", icon="mine")
RUSK = place("Rusk", -95.15, 31.80, "Rusk prison", "site", icon="factory")
ABERDEEN = place("Aberdeen", -2.10, 57.15, "Aberdeen", "city")
NEWYORK = place("New York", -74.0, 40.71, "New York", "city")
CHICAGO = place("Chicago", -87.63, 41.88, "Chicago", "city")
LONDON = place("London", -0.13, 51.51, "London", "capital")
QUIVIRA = place("Quivira", -98.2, 38.3, "QUIVIRA", "label")
LLANO_L = place("Llano Estacado", -102.6, 34.2, "LLANO ESTACADO", "label")
COMANCHERIA = place("Comancheria", -99.4, 35.4, "COMANCHE COUNTRY", "label")  # apart from LLANO ESTACADO (they stacked at 3:07)
WASHINGTON = place("Washington", -77.04, 38.90, "Washington", "capital")

CORONADO = [{"from": [-105.68, 35.57], "via": [[-103.6, 35.0], [-102.2, 34.6], [-100.8, 35.4]], "to": [-98.2, 38.3], "mode": "line",
             "label": "Coronado, 1541 (approx.)", "color": "accent", "seconds": 3.0}]
LINE3630 = [{"from": [-89.53, 36.5], "to": [-103.0, 36.5], "mode": "line", "label": "36°30' N", "color": "red", "seconds": 2.5}]
PH_TOP = [{"from": [-103.0, 36.5], "to": [-100.0, 36.5], "mode": "line", "label": "36°30' N", "color": "red", "seconds": 2.0}]
# Red River War, 1874: five columns converged on the Panhandle (Fort Dodge, Fort Bascom, Fort Concho, Fort Griffin,
# Fort Sill; Wikipedia "Red River War"). Mackenzie's (from Fort Concho) found the camps in Palo Duro Canyon.
# 2026-12-07 (user): the arrows' starting points must be named.
FT_DODGE = place("Fort Dodge", -99.95, 37.75, "Fort Dodge", "site", icon="military")
FT_BASCOM = place("Fort Bascom", -103.60, 35.19, "Fort Bascom", "site", icon="military")
FT_CONCHO = place("Fort Concho", -100.43, 31.45, "Fort Concho", "site", icon="military")
FT_GRIFFIN = place("Fort Griffin", -99.23, 32.93, "Fort Griffin", "site", icon="military")
ARMY = [{"from": [-99.95, 37.75], "to": [-101.2, 35.6], "color": "blue", "bend": 0.08},
        {"from": [-103.60, 35.19], "to": [-102.2, 35.1], "color": "blue", "bend": -0.08},
        {"from": [-100.43, 31.45], "to": [-101.66, 34.96], "color": "blue", "bend": 0.1, "label": "Mackenzie, Sept. 1874"},
        {"from": [-99.23, 32.93], "to": [-100.9, 34.5], "color": "blue", "bend": -0.08},
        {"from": [-98.40, 34.67], "to": [-100.6, 35.2], "color": "blue", "bend": 0.08}]
ARMY_V = {"lon": -100.8, "lat": 34.6, "span": 12.0}      # the five forts around the Panhandle
TO_SILL = [{"from": [-101.66, 34.96], "to": [-98.40, 34.67], "color": "red", "bend": 0.15, "label": "June 1875"}]
CAP_LAND = [{"from": [-102.6, 35.0], "to": [-97.74, 30.27], "color": "red", "bend": 0.12, "label": "Land for a building"}]
GRANITE_RAIL = [{"from": [-98.30, 30.57], "to": [-97.74, 30.27], "mode": "line", "label": "Railroad to the quarry, 1885", "color": "accent", "seconds": 2.0}]
SCOTS = [{"from": [-2.10, 57.15], "to": [-74.0, 40.71], "color": "red", "bend": 0.12, "label": "Stonecutters, 1886"},
         {"from": [-74.0, 40.71], "to": [-97.74, 30.27], "color": "red", "bend": -0.1}]
LONDON_MONEY = [{"from": [-0.13, 51.51], "to": [-102.4, 35.2], "color": "red", "bend": 0.12, "label": "London money, 1885"},
                {"from": [-87.63, 41.88], "to": [-102.4, 35.2], "color": "blue", "bend": -0.15, "label": "Chicago owners"}]
RAIL1887 = [{"from": [-100.20, 34.43], "via": [[-100.54, 34.72], [-100.89, 34.94], [-101.36, 35.11], [-101.83, 35.20], [-102.33, 35.68], [-102.52, 36.06]],
             "to": [-103.02, 36.38], "mode": "line", "label": "Fort Worth & Denver City, 1887-88 (approx.)", "color": "accent", "seconds": 3.0}]
RAIL_SEEN = [{**RAIL1887[0], "seconds": 0.8, "label": "Railroad, 1887-88 (approx.)"}]  # the full name only on its first map
RAIL_TASCOSA = [{"from": [-101.83, 35.20], "to": [-102.33, 35.68], "mode": "line", "label": "Railroad, 1887-88 (approx.)", "color": "accent", "seconds": 1.2}]  # the line again later: it is already known, no slow redraw
SANBORN = [{"from": [-101.86, 35.21], "to": [-101.83, 35.20], "color": "red", "bend": 0.4, "label": "1889: a mile east"}]
CREZ = [{"from": [-101.6, 35.3], "to": [-96.8, 32.8], "color": "red", "bend": 0.08, "label": "New lines from 2008"}]

chapters = []
heads = iter(HEADS)


def chapter(*paras):
    title, mood = next(heads)
    chapters.append({"title": title, "mood": mood, "paragraphs": list(paras)})


# ================================================================== Hook
chapter(
    P("P0",
      photo(0, PH_CAP_DUSK, "The Texas Capitol, Austin"),
      photo("but it had almost", PH_DOME_IN, "Inside the dome")),
    P("P1",
      m(0, v(TXV, highlight=[PH_RED], arrows=CAP_LAND, places=[AUSTIN])),
      stat("three million acres", "3,000,000 ACRES", "Land Texas paid for its capitol", LRL),
      m("bigger than Delaware and", v(PHV, highlight=[PH_RED, DRI_ON]), text="Delaware and Rhode Island at the same scale")),
    P("P2",
      photo(0, PH_ROTUNDA, "The rotunda"),
      chart("nearly fifteen feet taller", "Height to the top of the statue", "ft", [["Texas Capitol", 302.64], ["US Capitol", 288]], TSPB, highlight=0)),
    P("P3",
      m(0, v(PHV, highlight=[PH_RED], places=[AMARILLO])),
      photo("and almost nobody lives", PH_LLANO, "The Llano Estacado")),
    P("P4",
      sat(0, -102.10, 35.45, 0.6, "Oldham County, the Texas Panhandle"),
      photo("And what did one", PH_CAP_DOME, "The dome")),
    P("P4b",
      m(0, v(PHV, highlight=[PH_RED, WV_ON]), text="West Virginia at the same scale"),
      stat("Since 2010, nearly every", "24 OF 26", "Panhandle counties with fewer people in 2024 than in 2010", CENSUS)),
    P("P5",
      photo(0, PH_PD1, "Palo Duro Canyon", crop=PD1_CROP),
      photo("Where one Sunday afternoon", PH_SPEARMAN, "Spearman, Texas, 14 April 1935", crop=(0.0, 0.0, 1.0, 0.865)),
      photo("And where, in 2024,", PH_FIRE_TMO, "The Panhandle from orbit, 2 March 2024")),
    P("P6",  # the channel ident ("On Ink & Orbit today"): a globe that dives into the Panhandle (was a third
             # Panhandle-to-Austin arrow frame, after 0:08 and before 5:15; the user allows a frame twice at most)
      {**m(0, v(PHV, highlight=[PH_RED], places=[AMARILLO])), "map": {"steps": [v(PHV, highlight=[PH_RED], places=[AMARILLO])], "cut": True, "globe": True}}),
    P("P7",
      photo(0, PH_CORONADO, "Coronado's march, painted by Frederic Remington"),
      m("almost five hundred years", v(PLAINS, places=[LLANO_L], routes=CORONADO))),
)

# ================================================================== 1. A Table With No Water on It
chapter(
    P("P8",
      m(0, v(PLAINS, places=[QUIVIRA, LLANO_L], routes=CORONADO)),
      m("looking for a rich", v(near(-99.6, 37.0, 6.5), places=[QUIVIRA, LLANO_L], routes=CORONADO))),
    P("P9",
      sat(0, -102.55, 35.05, 0.35, "The Llano Estacado"),
      doc("The expedition's chronicler, Pedro",
          "Many fellows were lost at this time who went out hunting and did not get back to the army for two or three days...",
          "Pedro de Castañeda, translated by G. P. Winship (1896)"),
      sat("and that the guide", -102.30, 34.75, 0.2, "The plains west of Hereford")),
    P("P10",
      m(0, v(PHW, places=[LLANO_L])),
      sat("one of the largest", -101.25, 34.55, 0.35, "The Caprock edge of the Llano Estacado"),  # Llano 1900 photo too soft; sunset photo was a repeat
      m("tens of thousands of", v(PHW, places=[LLANO_L, AMARILLO]))),
    P("P11",
      sat(0, -101.06, 34.43, 0.35, "The Caprock near Quitaque"),
      photo("hundreds of feet high,", PH_PD3, "The Caprock escarpment"),
      sat("the largest of them", -101.66, 34.97, 0.3, "Palo Duro Canyon", )),
    P("P11b",
      photo(0, PH_PD2, "Palo Duro Canyon from the CCC overlook"),
      stat("about a hundred and", "~120 MILES", "Length of Palo Duro Canyon; up to ~800 ft deep", "Texas Parks and Wildlife"),
      photo("cut into a land", PH_PD4, "The rim of Palo Duro Canyon")),
    P("P12",
      sat(0, -101.95, 34.65, 0.4, "Open plains south of Canyon"),
      stat("Amarillo gets about twenty", "~20 IN", "Rain and snow a year, Amarillo (normal)", "National Weather Service Amarillo"),
      sat("fills shallow lakes called", -102.12, 34.92, 0.12, "Playas among the fields"),
      photo("which dry out again", PH_PLAYA, "A playa lake in dry years (Texas)")),
    P("P12b",
      m(0, v(PHV, highlight=[PH_ALT], routes=PH_TOP)),
      m("the old line of", v(CENTRAL, routes=LINE3630, places=[WASHINGTON], highlight=[PH_RED]))),
    P("P12c",
      photo(0, PH_LONGMAP, "Stephen Long's map, 1823: 'Great Desert'")),
    P("P13",
      sat(0, -102.80, 35.30, 0.3, "Range near the New Mexico line"),
      m("But the people who", v(PLAINS, places=[COMANCHERIA]))),
)

# ================================================================== 2. The Land Was Emptied by Force
chapter(
    P("P14",
      m(0, v(PLAINS, places=[COMANCHERIA, LLANO_L])),
      sat("On horseback they followed", -101.30, 35.75, 0.6, "The Canadian River valley")),
    P("P15",
      photo(0, PH_HIDES, "40,000 buffalo hides at Dodge City, Kansas, 1878")),
    P("P16",
      # 3:23 looked empty to the user (two names on bare land): the Panhandle's outline and the towns around
      m(0, v(PHV, highlight=["file:panhandle.geojson@neutral"], places=[ADOBE, AMARILLO, BORGER, PAMPA, SPEARMAN])),
      sat("at Adobe Walls, on", -101.45, 35.89, 0.12, "The Adobe Walls site, Canadian River")),  # 1908 magazine photo dropped (2026-12-07): 600 px source, too soft once its caption is cut off
    P("P16b",
      photo(0, PH_ADOBE_ART, "The fight at Adobe Walls, in a Native drawing (c. 1884)")),
    P("P17",
      sat(0, -101.44, 35.88, 0.25, "The plain around Adobe Walls"),
      stat("knocked a warrior off", "~1,500 YD", "Billy Dixon's famous shot (as told; disputed)", PH_EN)),
    P("P18",
      m(0, v(ARMY_V, places=[PALODURO, FTSILL, FT_DODGE, FT_BASCOM, FT_CONCHO, FT_GRIFFIN], arrows=ARMY)),
      photo("Colonel Ranald Mackenzie's cavalry", PH_MACKENZIE, "Ranald S. Mackenzie", crop=(0.20, 0.15, 0.835, 0.835)),
      sat("hidden deep in Palo", -101.68, 34.95, 0.2, "Palo Duro Canyon")),
    P("P18b",
      photo(0, PH_PD5, "The walls of Palo Duro Canyon")),
    P("P19",
      sat(0, -101.55, 34.90, 0.3, "Palo Duro Canyon from orbit"),
      stat("captured about fourteen hundred", "~1,424", "Horses and mules captured, 28 Sept 1874; most were shot", THC)),
    P("P20",
      # summer 2025 had clouds and their shadows in this wider view; 2024-06-13 is clear (checked on the PC 2026-12-07)
      sat(0, -101.70, 34.93, 0.4, "Palo Duro Canyon", date="2024-06-01/2024-09-15"),
      m("came in to Fort", v(PLAINS, places=[FTSILL, PALODURO], arrows=TO_SILL))),
    P("P20b",
      photo(0, PH_QUANAH, "Quanah Parker, about 1890"),
      photo("He became a rancher", PH_QUANAH_WIFE, "Quanah Parker and his wife, 1888", crop=(0.12, 0.12, 0.98, 1.0))),
    P("P21",
      sat(0, -101.05, 34.40, 0.3, "Caprock Canyons"),
      m("their descendants still graze", v(PHV, places=[CAPROCKC, PALODURO])),
      photo("as the Texas State", PH_BISON1, "The Texas State Bison Herd, Caprock Canyons")),
    P("P22",
      # 2026-12-07: a 12 s hold on one view; pull back to the whole state when the narration turns to it
      m(0, v(PHV, highlight=[PH_ALT]), v(TXV, at="The state of Texas", highlight=[PH_ALT], places=[AUSTIN])),
      photo("You already know what", PH_CAP_DAY, "The Texas Capitol")),
)

# ================================================================== 3. Given Away in Pieces Too Big for Towns
chapter(
    P("P23",
      m(0, v(CAPLINE, places=[AUSTIN], highlight=[XIT10])),
      stat("three million acres of", "3,000,000 ACRES", "Set aside for a new capitol (1876)", LRL)),
    P("P23b",
      m(0, v(PHV, highlight=[PH_RED])),
      sat("although almost nobody lived", -100.80, 35.85, 0.6, "Roberts County today")),
    P("P24",
      stat(0, "3,050,000 ACRES", "Surveyed for the capitol, 1879 (50,000 paid the survey)", LRL),
      stat("Texas valued that land", "~50¢ AN ACRE", "The state's own value of the land, 1882", LRL),
      photo("Two years later the", PH_CAP_DOME2, "The capitol that replaced it")),
    P("P25",
      photo(0, PH_HALL, "The capitol's halls", crop=(0.05, 0.075, 0.955, 0.935)),
      m("a group of Chicago", v(US, places=[CHICAGO, AUSTIN]), text="The Capitol Syndicate: the Farwell brothers and Abner Taylor")),
    P("P26",
      m(0, v(HILL, places=[AUSTIN, GRANITEMTN]))),
    P("P26b",
      photo(0, PH_GRANITE1, "Granite Mountain, near Marble Falls, 1890", crop=(0.042, 0.05, 0.978, 0.92)),  # card mount off; 1404 px wide, checked
      m("build a railroad to", v(HILL, places=[AUSTIN, GRANITEMTN], routes=GRANITE_RAIL)),
      photo("The line reached the", PH_GRANITE2, "The granite quarry", crop=(0.025, 0.03, 0.975, 0.97)),
      m("Prisoners at the state", v(TXV, places=[RUSK, AUSTIN]))),
    P("P27",
      stat(0, "UP TO 500", "State convicts allowed to work the quarries", KUT),
      m("brought in stonecutters from", v(WORLD, places=[ABERDEEN, NEWYORK, AUSTIN], arrows=SCOTS))),  # dome interior was a repeat of 0:05
    P("P27b",
      stat(0, "88 → 15", "Scottish stonecutters: arrived in New York / still working in 1887", KUT)),
    P("P28",
      photo(0, PH_CAP_2020, "The Texas Capitol dome")),
    P("P28b",
      stat(0, "$3.7 MILLION", "Cost of the capitol, mostly paid by the syndicate", PH_EN)),
    P("P29",
      m(0, v(WORLD, places=[LONDON, CHICAGO], arrows=LONDON_MONEY)),
      sat("and the first cattle", -102.75, 35.70, 0.4, "XIT range, Hartley County")),
    P("P30",
      # Starts on the close-up the last paragraph ended on, then pulls back to the strip: one move with context
      # instead of a bare close-up and the strip drawn in again (user, 7:32-7:35, 2026-12-07)
      m(0, v(PHW, at="It ran in one", highlight=[XIT10]), cut=False),  # no title: it showed over the close-up; the label says it
      stat("about two hundred miles", "~200 MILES", "Length of the XIT, along the New Mexico line", "XIT Ranch history; Texas Tech")),
    P("P30b",
      photo(0, PH_XIT_COWBOYS, "XIT cowboys at the Escabada bunkhouse, 1891", crop=(0.025, 0.0, 0.985, 0.895)),
      stat("and its outer fence", "~575 MILES", "The XIT's outer fence", PH_EN)),
    P("P30c",
      sat(0, -102.20, 35.52, 0.3, "The Canadian River at Tascosa"),
      stat("more than three hundred", "300+ COWBOYS", "On strike at seven ranches, March 1883", PH_EN)),
    P("P31",
      sat(0, -102.95, 35.10, 0.25, "Former XIT range, Deaf Smith County")),  # Hereford 1909 moved to ch. 5 only (was a repeat)
    P("P31b",
      photo(0, PH_XIT_HQ, "The XIT headquarters at Channing (HABS)", crop=(0.568, 0.585, 0.937, 0.89)),
      m("and a town on", v(PHW, highlight=[XIT10_ALT], places=[CHANNING, FARWELL]))),
    P("P32",
      photo(0, PH_DALHART_1910, "Dalhart, founded 1901"),
      stat("ran as a ranch", "1885 → 1901", "Ranching years before the first big land sales", PH_EN),
      # 2026-12-07: the close fields alone were hard to read (user): first the county on the map, then down to its fields
      m("and most of those", v(near(-102.55, 34.95, 2.6), highlight=[DEAF]),
        v(near(-102.60, 34.95, 0.4), at="in blocks of", date=SU, clear=True), text="Former XIT land, Deaf Smith County"),
      stat("The last piece was", "1963", "The last XIT parcel is sold", "Wikipedia; NPS")),
    P("P33",
      m(0, v(PHV, places=[PALODURO])),
      sat("in Palo Duro Canyon,", -101.40, 34.85, 0.4, "Palo Duro Canyon, JA Ranch country",
          date="2024-06-01/2024-09-15")),  # summer 2025 had clouds here; 2024-06-13 is clear (checked on the PC)
    P("P34",
      m(0, v(TXV, highlight=[XIT10], places=[AUSTIN])),  # one building in Austin -> the XIT counties (rotunda was a repeat of 0:16)
      sat("A ranch of three", -102.90, 35.40, 0.5, "The old XIT range, Oldham County"),
      sat("and it has no", -102.70, 35.35, 0.15, "Oldham County, close up")),
    P("P35",
      m(0, v(PHV, highlight=[OLDHAM])),
      stat("there's about one person", "1.2 PER SQ MI", "Oldham County, 2024", CENSUS),
      stat("Hartley County, next door,", "−17.6 %", "Hartley County population, 2010 → 2024", CENSUS)),
    P("P36",
      m(0, v(PHV, routes=RAIL1887))),
)

# ================================================================== 4. The Railroad Picked the Winners
chapter(
    P("P37",
      m(0, v(PHV, places=[TASCOSA])),
      sat("on the Canadian River,", -102.25, 35.53, 0.12, "Tascosa, on the Canadian River"),
      photo("with its own Boot", PH_CANADIAN_RIVER, "The Canadian River valley")),
    P("P37b",
      photo(0, PH_BILLY, "Billy the Kid"),
      sat("with a herd of", -102.25, 35.50, 0.3, "Tascosa country")),
    P("P38",
      # closer view: at 7.8 degrees the line seemed to run through Tascosa under "passed Tascosa by"
      m(0, v(near(-102.1, 35.45, 2.8), places=[TASCOSA, CHANNING, AMARILLO], routes=RAIL_TASCOSA)),
      m("At the same time", v(PHV, highlight=[XIT10_ALT], places=[TASCOSA]))),
    P("P39",
      sat(0, -102.27, 35.55, 0.25, "Tascosa and the Canadian River"),
      stat("about fifteen people were", "~15", "People left in Tascosa when the county seat moved, 1915", THC),
      sat("Today the site is", -102.25, 35.53, 0.08, "Cal Farley's Boys Ranch, on the Tascosa site")),
    P("P40",
      m(0, v(PHV, places=[MOBEETIE], routes=RAIL_SEEN)),
      sat("and the old town", -100.44, 35.53, 0.1, "Mobeetie")),
    P("P40b",
      m(0, v(PHV, highlight=["file:county_wheeler.geojson@red"], places=[MOBEETIE])),  # Mobeetie and Fort Elliott: Wheeler County
      stat("in 1879 it became", "1879", "Wheeler County, the first organized in the Panhandle; seat: Mobeetie", THC)),
    P("P41",
      photo(0, PH_AMA_1943, "Amarillo and the Santa Fe railroad, 1943", crop=(0.055, 0.07, 0.945, 0.94)),  # slide border off
      m("into the only real", v(PHV, places=[AMARILLO], routes=RAIL_SEEN))),
    P("P41b",
      photo(0, PH_AMA_MAP36, "Amarillo, 1936"),
      sat("after heavy rains in", -101.84, 35.21, 0.08, "Downtown Amarillo", arrows=SANBORN)),
    P("P41c",
      sat(0, -101.85, 35.19, 0.35, "Amarillo"),
      photo("more than half of", PH_AMA_SKY, "Amarillo")),
    P("P42",
      m(0, v(PHV, highlight=[PH_ALT], routes=RAIL_SEEN)),
      photo("For a few years,", PH_DALHART_1920, "Dalhart, about 1920")),
)

# ================================================================== 5. The One Time People Came
chapter(
    P("P43",
      photo(0, PH_HEREFORD_1909, "Hereford, Texas, 1909", crop=(0.03, 0.03, 0.955, 0.97)),  # scan edge and the number on the right edge off
      stat("and by 1917 more", "175,000+", "Settlers drawn to the Panhandle and South Plains, 1890-1917", "Land-promotion study (UT Press)")),
    P("P44",
      sat(0, -101.40, 36.10, 0.5, "Farmland, Hansford County"),
      sat("in the wet years", -101.80, 36.25, 0.35, "Farmland, Sherman County")),
    P("P45",
      photo(0, PH_DUST_PH2, "Dust over the Texas Panhandle, 1936"),
      m("and the soil had", v(DUST, highlight=[PH_RED]))),
    P("P46",
      photo(0, PH_SPEARMAN, "Dust storm approaching Spearman, Texas, 14 April 1935", crop=(0.0, 0.0, 1.0, 0.865)),
      m("rolled across the Panhandle", v(PHV, places=[SPEARMAN, AMARILLO, DALHART])),
      photo("The next day, a", PH_DUST_AMA, "Dust storm, Amarillo, 1936")),
    P("P46b",
      m(0, v(PHV, places=[PAMPA])),
      photo("Woody Guthrie.", PH_GUTHRIE, "Woody Guthrie, 1943")),
    P("P47",
      m(0, v(PHV, places=[DALHART])),
      sat("Its members promised to", -102.52, 36.06, 0.12, "Dalhart today")),  # the dust photo was a near-twin of 11:39
    P("P48",
      # was PH_LANGE3: the same Lange negative as PH_LANGE1 eight seconds later (a visible repeat)
      m(0, v(DUST, places=[DALHART]), text="The heart of the Dust Bowl"),
      stat("about a quarter of", "~1 IN 4", "People who left, across the Dust Bowl", PBS)),
    P("P47b",
      photo(0, PH_LANGE1, "Dorothea Lange: north of Dalhart, June 1938"),
      photo("and photographed what the", PH_LANGE2, "'This farm was abandoned in 1937', near Dalhart")),
    P("P48b",
      photo(0, PH_RITA1, "Rita Blanca National Grassland, Dallam County"),
      m("and around Dalhart that", v(PHV, highlight=[DALLAM_C], places=[DALHART])),
      photo("Rita Blanca National Grassland.", PH_RITA2, "Pronghorn on the Rita Blanca grassland")),
    P("P49",
      sat(0, -102.45, 36.20, 0.3, "Farms north of Dalhart"),
      ask=("would you have joined", "Join the Last Man Club, or load the truck?")),
    P("P50",
      m(0, v(PHV, places=[BORGER, AMARILLO, HEREFORD]))),
)

# ================================================================== 6. Wealth That Needs Few Hands
chapter(
    P("P51",
      m(0, v(PHV, places=[BORGER])),
      photo("founded a town on", PH_BORGER27, "Borger, 8 March 1927: one year old", crop=(0.07, 0.04, 0.97, 0.855)),
      sat("Within months, thousands of", -101.40, 35.67, 0.15, "Borger today")),
    P("P52",
      photo(0, PH_BORGER_MAP, "Borger, Sanborn fire insurance map, 1933"),
      stat("the governor of Texas", "MARTIAL LAW", "Borger, Hutchinson County, autumn 1929", TSLAC)),
    P("P53",
      m(0, v(PHW, places=[AMARILLO, HELIUM])),
      photo("Some of its gas", PH_HELIUM, "The Amarillo helium plant (HAER drawing)", crop=(0.16, 0.21, 0.86, 0.535)),  # plant drawing only: title, notes, flow chart, text and title block off
      stat("until it sold it", "2024", "Federal Helium Reserve sold to a private company", "Bureau of Land Management")),
    P("P53b",
      stat(0, "1929-1943", "The Amarillo plant made almost all of the world's helium", THC)),
    P("P54",
      photo(0, PH_PIVOT2, "A center-pivot sprinkler nozzle, Morton, Texas"),  # the picture is the nozzle, not a pivot
      m("Farmers drilled into the", v(DALLAM_LS, date=W24, compare={"before": "1986-08-17", "after": "2024-08-17", "source": "landsat", "seconds": 2.6}), text="Dallam County: 1986 and 2024")),
    P("P54b",
      stat(0, "88,000 → 73,000", "Wells in the High Plains water district, then and now", "National Geographic; Texas Tribune")),
    P("P55",
      sat(0, -102.45, 34.70, 0.4, "Fields near Hereford"),
      stat("has shrunk by about", "−40 %", "Irrigated land on the Texas High Plains, from its peak", "NOAA"),
      stat("by about eight inches", "~8 INCHES", "Average water-level drop, 2025", HPWD)),
    P("P55b",
      stat(0, "51 FT", "Average saturated thickness left, 2025", HPWD),
      # was PH_PIVOT, a second close-up of the same nozzle; real pivots instead (clear 2025 summer view, checked on the PC)
      sat("We told the story", -102.31, 34.55, 0.2, "Center pivots around Dimmitt, Castro County")),
    P("P56",
      sat(0, -102.40, 34.82, 0.3, "Hereford and its fields"),
      photo("The High Plains fattens", PH_CATTLE, "Cattle near Canyon, Texas"),
      stat("about nine in ten", "~9 IN 10", "Share of Texas fed cattle finished on the High Plains", AGRI)),
    P("P56b",
      chart(0, "Northern High Plains of Texas", "", [["Cattle on feed, 1 Jan 2025", 2480000], ["Panhandle people, 2024", 438048]], NASS + "; " + CENSUS, highlight=0)),
    P("P57",
      m(0, v(PHV, places=[PANTEX, AMARILLO])),
      sat("the only place in", -101.56, 35.32, 0.1, "Pantex"),
      photo("And across the Panhandle", PH_WIND, "A wind farm in Carson County"),
      stat("more than four thousand", "4,000+ MW", "Wind power in the Panhandle", ERCOT)),
    P("P57a",
      photo(0, PH_PANTEX, "Pantex, 1957"),
      stat("reopened in 1951 for", "1942 → 1951", "Army bomb plant, then the Atomic Energy Commission", "Pantex (DOE) history")),
    P("P57b",
      m(0, v(TXV, highlight=[PH_ALT], arrows=CREZ))),
    P("P58",
      sat(0, -101.95, 34.95, 0.3, "Fields near Canyon"),
      m("and nearly all of", v(PHV, places=[BORGER, PANTEX, HEREFORD, AMARILLO]))),
)

# ================================================================== Close
chapter(
    P("P59",
      m(0, v(PHV, highlight=[HUTCH], places=[STINNETT])),
      photo("Power lines were later", PH_FIRE_SMOKE, "Smoke from the Smokehouse Creek fire, 27 Feb 2024")),
    P("P60",
      photo(0, PH_FIRE_SCAR, "The burn scar from orbit (MODIS, 5 March 2024)"),
      stat("burned one million fifty-eight", "1,058,482 ACRES", "Smokehouse Creek fire, the largest in Texas history", TAMFS)),
    P("P60b",
      sat(0, -100.38, 35.91, 0.12, "Canadian, March 2024", date=FIRE)),
    P("P61",
      m(0, v(PHV, highlight=[RI_FIRE], places=[CANADIAN, STINNETT]), text="Rhode Island at the same scale")),  # the 5 March MODIS day had cloud bands
    P("P61b",
      m(0, v(PHV, highlight=[PH_ALT])),
      photo("and the army took", PH_PD5, "Palo Duro Canyon"),
      photo("Texas then paid for", PH_CAP_DAY, "The Texas Capitol"),
      m("The railroad let most", v(PHV, routes=RAIL_SEEN, places=[MOBEETIE])),
      photo("the dust years sent", PH_LANGE3, "Near Dalhart, 1938", crop=(0.06, 0.06, 0.94, 0.94)),  # negative border off
      photo("and the wealth under", PH_BORGER27, "Borger, 1927: the oil boom", crop=(0.07, 0.04, 0.97, 0.855))),
    P("P62",
      m(0, v(PHV, highlight=[AMA2], places=[AMARILLO])),
      m("Twenty-four of its twenty-six", v(PHV, highlight=[SHRANK]),
        v(PHW, at="And the land around", highlight=[XIT10_ALT], clear=True))),  # one map: the XIT step no longer reloads the map (17:03)
    P("P63",
      photo(0, PH_CAP_DUSK, "The Texas Capitol"),
      ask=("will the Panhandle keep", "Will the Panhandle keep emptying out, or hold on?")),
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


TITLE = "Texas Traded This Land for One Building"
script = {
    "title": TITLE,
    "voice": "eleven:UT7AugYlxWsVdrgk7TZr",  # Ink & Orbit Narrator (v4 design ses4), stored audio in voice/
    "voice_speed": 1.15,
    "music": "procedural",
    "map_style": "satellite",
    "look": "none",
    "photo_upscale": True,
    "photo_motion": "parallax",  # user's choice 2026-12-07: 2.5D depth moves on the archive photos
    "sources": ["episodes/texas-panhandle/research.md and factcheck.md", "Contains modified Copernicus Sentinel data 2024-2025",
                "Landsat imagery courtesy of the US Geological Survey",
                "Counties and population: US Census Bureau; states: Natural Earth (geo/make_regions.py)",
                "XIT on maps: the ten counties it spread across, not the ranch outline",
                "Routes (Coronado 1541, army columns 1874, railroad 1887-88) drawn through main points (approximate)"],
    "thumbnail": {"text": "TRADED FOR ONE BUILDING"},
    "chapters": chapters,
    "youtube": {
        "title": TITLE,
        "title_candidates": [TITLE, "Why Is the Texas Panhandle So Empty?", "The Land Texas Gave Away, and Everyone Who Left It"],
        "description": "In 1882 Texas paid for its capitol building with three million acres of the Texas Panhandle. Today 26 counties bigger than West Virginia hold about 438,000 people, and 24 of them have fewer people than in 2010. Why is the Panhandle so empty? We follow the land: the Llano Estacado, the Comanche and the horses shot in Palo Duro Canyon, the XIT Ranch that paid for the Capitol, the railroad that killed Tascosa, Black Sunday and the Dust Bowl, Borger's oil, helium, the Ogallala Aquifer, feedlots, Pantex, wind power and the 2024 Smokehouse Creek fire.",
        "tags": ["Texas Panhandle", "why nobody lives in the Texas Panhandle", "Amarillo", "XIT Ranch", "Texas Capitol",
                 "Palo Duro Canyon", "Dust Bowl", "Llano Estacado", "Texas panhandel"],
        "hashtags": ["TexasPanhandle", "Texas", "Geography"],
        "related": ["Why Kansas and Texas Are Running Out of Water: https://youtu.be/903F5prq9EM"],
        "pinned_comment": "As the water drops, will the Panhandle keep emptying out, or will wind and cattle keep it going?",
    },
}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
words = sum(len(p["text"].split()) for c in chapters for p in c["paragraphs"])
shots = [s for c in chapters for p in c["paragraphs"] for s in p["shots"]]
kinds = {k: sum(1 for s in shots if s["type"] == k) for k in ("map", "photo", "stat", "document", "chart")}
print(f"{words} words, {len(chapters)} chapters, {len(shots)} shots {kinds}")
