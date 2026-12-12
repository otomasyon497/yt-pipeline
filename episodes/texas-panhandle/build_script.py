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


def photo(at, name, text=None, crop=None, **kw):
    """kw: the documentary devices (from_map, now, year, sfx; docs/script-rules.md)."""
    d = {"type": "photo", "at": at, "photo": name if name.startswith("File:") else "File:" + name, **kw}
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


def P(key, *shots, ask=None, year=None):
    d = {"text": TEXT[key], "shots": list(shots)}
    if year:
        d["year"] = year  # year stamp as the paragraph starts (the narration says it)
    if ask:
        d["ask"] = {"at": ask[0], "text": ask[1]}
    return d




# (assembled into build_script.py by assemble.py; this part holds the episode's views, pictures and shots)

SU = "2025-06-01/2025-09-15"    # summer 2025 for close views
FIRE = "2024-03-04/2024-03-20"  # after the Smokehouse Creek fire
W24 = "2024-07-01/2024-08-31"   # as episodes/ogallala-aquifer (hand-checked Landsat pair 1986-08-17 / 2024-08-17)
DALLAM_LS = {"lon": -102.6, "lat": 36.1, "span": 0.28}  # same view as the Ogallala episode
# the 1986/2024 Landsat wipe runs at 0.6 deg (30 m ~ one screen pixel): at 0.28 it was stretched 2.3x and the
# sharpness check stopped the render (2026-12-12); both days (path 031) cover the wider view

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
FIRE_AREA = "file:smokehouse_fire.geojson@red"  # NIFC final perimeter (geo/make_fire.py); replaces the MODIS scar photo (user 2026-12-10: unreadable)
FIRE_AREA_N = "file:smokehouse_fire.geojson@neutral"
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
PH_BILLY_SALE = "Billy the Kid's Bill of Sale, October 24, 1878, Tascosa, Texas.jpg 2.jpg"  # 440 px scan (the 352 px one is the same paper)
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
# audit 5b (2026-12-07): real pictures in place of repeated maps (research.md, "Audit 5b" rows)
PH_JA_HQ = "East elevation - J A Ranch Headquarters, Main House, Paloduro, Armstrong County, TX HABS tx-3530-A-4.tif"
PH_CIMARRON = "Farmer walking in dust storm Cimarron County Oklahoma.jpg"
PH_LS_BRONC = "07334u The bronc gets ugly.tif"
PH_FENCE = "A five strand barbed wire perimeter fence surrounds wheat pasture in Randall County near Canyon, Texas. (24487661833).jpg"
FIRE_SCAR_CROP = (0.10, 0.27, 0.86, 0.79)  # the scars only: no lake or plain edges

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
GRANITEMTN = place("Granite Mountain", -98.30111, 30.58833,  # Wikipedia (C-A5j)
                    "Granite Mountain", "site", icon="mine")
RUSK = place("Rusk", -95.15, 31.80, "Rusk prison", "site", icon="factory")
ABERDEEN = place("Aberdeen", -2.10, 57.15, "Aberdeen", "city")
NEWYORK = place("New York", -74.0, 40.71, "New York", "city")
CHICAGO = place("Chicago", -87.63, 41.88, "Chicago", "city")
LONDON = place("London", -0.13, 51.51, "London", "capital")
QUIVIRA = place("Quivira", -98.2, 38.3, "QUIVIRA", "label")
LLANO_L = place("Llano Estacado", -102.6, 34.2, "LLANO ESTACADO", "label")
COMANCHERIA = place("Comancheria", -99.4, 35.4, "COMANCHE COUNTRY", "label")  # apart from LLANO ESTACADO (they stacked at 3:07)
WASHINGTON = place("Washington", -77.04, 38.90, "Washington", "capital")
# Neighbouring towns and features so no regional map shows one lonely dot (audit 5b; Wikipedia coordinates, research.md)
CANYON_T = place("Canyon", -101.92, 34.99, "Canyon", "city")
CLAUDE = place("Claude", -101.36, 35.11, "Claude", "city")
CLARENDON = place("Clarendon", -100.89, 34.94, "Clarendon", "city")
CHILDRESS = place("Childress", -100.22, 34.43, "Childress", "city")
VEGA = place("Vega", -102.43, 35.25, "Vega", "city")
TEXLINE = place("Texline", -103.02, 36.38, "Texline", "city")
GUYMON = place("Guymon", -101.48, 36.68, "Guymon", "city")
BOISE_CITY = place("Boise City", -102.51, 36.73, "Boise City", "city")
LIBERAL = place("Liberal", -100.93, 37.05, "Liberal, Kansas", "city")
HUGOTON = place("Hugoton", -101.34, 37.17, "Hugoton, Kansas", "city")
PANHANDLE_T = place("Panhandle", -101.38, 35.35, "Panhandle (town)", "city")
DALLAS = place("Dallas", -96.81, 32.78, "Dallas", "city")
JA_HQ = place("JA Ranch", -101.19, 34.82, "JA Ranch headquarters", "site")
XIT_PT = place("XIT Ranch", -102.75, 35.70, "XIT Ranch, Texas", "site")
XIT_L = place("XIT Ranch", -102.75, 35.75, "XIT RANCH", "label")
FRYINGPAN_L = place("Frying Pan Ranch", -102.11, 35.26, "FRYING PAN RANCH", "label")
CAP_LANDS_L = place("Capitol lands", -102.6, 35.0, "CAPITOL LANDS", "label")
RITA_NG = place("Rita Blanca National Grassland", -102.60, 36.43, "Rita Blanca National Grassland", "site", tint="green")
GAS_WELL = place("Discovery well", -101.93, 35.57, "First gas well, 1918 (approx.)", "site", icon="oil")
BOYS_RANCH = place("Boys Ranch", -102.256, 35.533, "Cal Farley's Boys Ranch", "site")  # ring on the Tascosa close-up (user 2026-12-10: mark close-ups like 6:28)
DIMMITT = place("Dimmitt", -102.31, 34.55, "Dimmitt", "city")
TOWN_1887 = place("Townsite 1887", -101.86, 35.21, "First townsite, 1887 (approx.)", "site")
TOWN_1889 = place("Townsite 1889", -101.83, 35.20, "Downtown today", "site")
# Black Sunday, 14 April 1935: arrival times of the dust front (NWS Norman)
BS_LIBERAL = place("Liberal", -100.93, 37.05, "Liberal, Kansas, 4:00 pm", "city")
BS_SPEARMAN = place("Spearman", -101.19, 36.20, "Spearman, 5:15 pm", "city")
BS_DALHART = place("Dalhart", -102.52, 36.06, "Dalhart, 5:15 pm", "city")
BS_BORGER = place("Borger", -101.40, 35.67, "Borger, 6:15 pm", "city")
BS_AMARILLO = place("Amarillo", -101.83, 35.20, "Amarillo, 7:20 pm", "city")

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
# Columns end in a tight ring around Palo Duro (user 2026-12-07: arrows should reach the target); Mackenzie's ends on it
ARMY = [{"from": [-99.95, 37.75], "to": [-101.50, 35.22], "color": "blue", "bend": 0.08},
        {"from": [-103.60, 35.19], "to": [-101.96, 35.00], "color": "blue", "bend": -0.08},
        {"from": [-100.43, 31.45], "to": [-101.66, 34.96], "color": "blue", "bend": 0.1, "label": "Mackenzie, Sept. 1874"},
        {"from": [-99.23, 32.93], "to": [-101.43, 34.77], "color": "blue", "bend": -0.08},
        {"from": [-98.40, 34.67], "to": [-101.36, 34.93], "color": "blue", "bend": 0.08}]
ARMY_V = {"lon": -100.8, "lat": 34.6, "span": 12.0}      # the five forts around the Panhandle
TO_SILL = [{"from": [-101.66, 34.96], "to": [-98.40, 34.67], "color": "red", "bend": 0.15, "label": "June 1875"}]
CAP_LAND = [{"from": [-102.6, 35.0], "to": [-97.74, 30.27], "color": "red", "bend": 0.12, "label": "Land for a building"}]
GRANITE_RAIL = [{"from": [-98.30111, 30.58833], "to": [-97.74, 30.27], "mode": "line", "label": "Railroad to the quarry, 1885", "color": "accent", "seconds": 2.0}]
SCOTS = [{"from": [-2.10, 57.15], "to": [-74.0, 40.71], "color": "red", "bend": 0.12, "label": "Stonecutters, 1886"},
         {"from": [-74.0, 40.71], "to": [-97.74, 30.27], "color": "red", "bend": -0.1}]
LONDON_MONEY = [{"from": [-0.13, 51.51], "to": [-102.75, 35.70], "color": "red", "bend": 0.12, "label": "London money, 1885"},
                {"from": [-87.63, 41.88], "to": [-102.75, 35.70], "color": "blue", "bend": -0.15, "label": "Chicago owners"}]  # both end at the XIT marker
RAIL1887 = [{"from": [-100.20, 34.43], "via": [[-100.54, 34.72], [-100.89, 34.94], [-101.36, 35.11], [-101.83, 35.20], [-102.33, 35.68], [-102.52, 36.06]],
             "to": [-103.02, 36.38], "mode": "line", "label": "Fort Worth & Denver City, 1887-88 (approx.)", "color": "accent", "seconds": 3.0}]
RAIL_SEEN = [{**RAIL1887[0], "seconds": 0.8, "label": "Railroad, 1887-88 (approx.)"}]  # the full name only on its first map
RAIL_TASCOSA = [{"from": [-101.83, 35.20], "to": [-102.33, 35.68], "mode": "line", "label": "Railroad, 1887-88 (approx.)", "color": "accent", "seconds": 1.2}]  # the line again later: it is already known, no slow redraw
SANBORN = [{"from": [-101.86, 35.21], "to": [-101.83, 35.20], "color": "red", "bend": 0.4, "label": "1889: a mile east"}]
CREZ = [{"from": [-101.6, 35.3], "to": [-96.8, 32.8], "color": "red", "bend": 0.08, "label": "New lines from 2008"}]
# Parts of the 1887-88 line for closer views (same points as RAIL1887)
RAIL_EAST = [{"from": [-100.20, 34.43], "via": [[-100.54, 34.72], [-100.89, 34.94], [-101.36, 35.11]], "to": [-101.83, 35.20],
              "mode": "line", "label": "Railroad, 1887-88 (approx.)", "color": "accent", "seconds": 1.5}]
RAIL_AMA = [{"from": [-101.36, 35.11], "via": [[-101.83, 35.20]], "to": [-102.08, 35.44], "mode": "line",
             "label": "Railroad, 1887-88 (approx.)", "color": "accent", "seconds": 1.2}]
TASCOSA_VEGA = [{"from": [-102.25, 35.53], "to": [-102.43, 35.25], "color": "red", "bend": 0.25, "label": "County seat, 1915"}]
BLACK_SUNDAY = [{"from": [-100.6, 37.5], "to": [-101.83, 35.20], "color": "red", "bend": 0.06, "label": "Dust front from the north"}]
TASV = {"lon": -102.1, "lat": 35.45, "span": 2.8}         # Tascosa, Channing and Amarillo
PH_N = "file:panhandle.geojson@neutral"
# P39 goes on with P38's Tascosa map (keep: the towns, the line and the ranch names stay) and adds the move to Vega
P39_SEAT = m("When the county seat", {"view": near(-102.08, 35.43, 2.9), "places": [VEGA], "arrows": TASCOSA_VEGA})
P39_SEAT["map"]["keep"] = True

chapters = []
heads = iter(HEADS)


def chapter(*paras):
    title, mood = next(heads)
    chapters.append({"title": title, "mood": mood, "paragraphs": list(paras)})


# ================================================================== Hook
chapter(
    P("P0",
      photo(0, PH_CAP_DUSK, "The Texas Capitol, Austin"),
      photo("but it had almost", PH_DOME_IN, "Inside the dome"), year=1882),
    P("P1",
      m(0, v(TXV, highlight=[PH_RED], arrows=CAP_LAND, places=[AUSTIN])),
      stat("three million acres", "3,000,000 ACRES", "Land Texas paid for its capitol", LRL),
      m("bigger than Delaware and", v(PHV, highlight=[PH_RED, DRI_ON]), text="Delaware and Rhode Island at the same scale")),
    P("P2",  # the rotunda flashed by for 2 s here (audit 5b): it now splits the $3.7M card in ch. 3
      chart(0, "Height to the top of the statue", "ft", [["Texas Capitol", 302.64], ["US Capitol", 288]], TSPB, highlight=0)),
    P("P3",
      m(0, v(PHV, highlight=[PH_RED], places=[AMARILLO])),
      photo("and almost nobody lives", PH_LLANO, "The Llano Estacado")),
    P("P4",  # the Llano photo from P3 goes on (it was on screen 2.6 s; photo minimum 3 s)
      photo("And what did one", PH_CAP_DOME, "The dome")),
    P("P4b",
      m(0, v(PHV, highlight=[PH_RED, WV_ON]), text="West Virginia at the same scale"),
      stat("Since 2010, nearly every", "24 OF 26", "Panhandle counties with fewer people in 2024 than in 2010", CENSUS)),
    P("P5",
      photo(0, PH_PD1, "Palo Duro Canyon", crop=PD1_CROP),
      photo("Where one Sunday afternoon", PH_SPEARMAN, "Spearman, Texas, 14 April 1935", crop=(0.0, 0.0, 1.0, 0.865), sfx="wind"),
      # the burned land itself, right after the fire, with the official perimeter (the MODIS false-colour scene was unreadable, user 2026-12-10)
      m("in 2024, a single", v(near(-100.72, 35.80, 2.0), highlight=[FIRE_AREA], places=[CANADIAN, STINNETT], date=FIRE),
        text="After the fire, March 2024")),
    P("P6",  # the channel ident ("On Ink & Orbit today"): a globe that dives into the land around Amarillo;
             # the land itself (the red Panhandle frame was on screen ~9 times, audit 5b; a Texas-wide view would be a 3rd twin of 0:08)
      {**m(0), "map": {"steps": [v(near(-101.75, 35.1, 3.0), places=[AMARILLO, CANYON_T, PALODURO])], "cut": True, "globe": True}}),
    P("P7",
      photo(0, PH_CORONADO, "Coronado's march, painted by Frederic Remington"),
      m("five hundred years ago,", v(PLAINS, places=[LLANO_L], routes=CORONADO))),
)

# ================================================================== 1. A Table With No Water on It
chapter(
    P("P8",
      m(0, v(PLAINS, places=[QUIVIRA, LLANO_L], routes=CORONADO)),
      m("looking for a rich", v(near(-99.6, 37.0, 6.5), places=[QUIVIRA, LLANO_L], routes=CORONADO)), year=1541),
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
      sat(0, -101.06, 34.43, 0.35, "The Caprock near Quitaque", places=[CAPROCKC]),
      photo("hundreds of feet high,", PH_PD3, "The Caprock escarpment"),
      sat("the largest of them", -101.66, 34.97, 0.3, "Palo Duro Canyon", places=[PALODURO])),
    P("P11b",
      photo(0, PH_PD2, "Palo Duro Canyon from the CCC overlook", from_map=[-101.691, 34.980]),  # the photo's GPS (Commons)
      stat("about a hundred and", "~120 MILES", "Length of Palo Duro Canyon; up to ~800 ft deep", "Texas Parks and Wildlife"),
      photo("cut into a land", PH_PD4, "The rim of Palo Duro Canyon")),
    P("P12",
      sat(0, -101.95, 34.65, 0.4, "Open plains south of Canyon"),
      stat("Amarillo gets about twenty", "~20 IN", "Rain and snow a year, Amarillo (normal)", "National Weather Service Amarillo"),
      sat("fills shallow lakes called", -102.12, 34.92, 0.12, "Playas among the fields"),
      photo("which dry out again", PH_PLAYA, "A playa lake in dry years (Texas)")),
    P("P12b",  # the northern edge itself, with the towns on both sides of it (was the red Panhandle again)
      m(0, v(near(-101.6, 36.45, 4.4), routes=PH_TOP, places=[TEXLINE, DALHART, SPEARMAN, BOISE_CITY, GUYMON])),
      m("the old line of", v(CENTRAL, routes=LINE3630, places=[WASHINGTON], highlight=[PH_RED]))),
    P("P12c",
      photo(0, PH_LONGMAP, "Stephen Long's map, 1823: 'Great Desert'"), year=1820),
    P("P13",
      sat(0, -102.80, 35.30, 0.3, "Range near the New Mexico line"),
      m("But the people who", v(PLAINS, places=[COMANCHERIA]))),
)

# ================================================================== 2. The Land Was Emptied by Force
chapter(
    P("P14",
      m(0, v(PLAINS, places=[COMANCHERIA, LLANO_L])),
      # the ground photo was on Tascosa's "Boot Hill" line (audit 5b); here it is "exactly this country"
      photo("On horseback they followed", PH_CANADIAN_RIVER, "The Canadian River valley, east of Canadian, Texas")),
    P("P15",
      photo(0, PH_HIDES, "40,000 buffalo hides at Dodge City, Kansas, 1878")),
    P("P16",
      # 3:23 looked empty to the user (two names on bare land): the Panhandle's outline and the towns around
      m(0, v(PHV, highlight=["file:panhandle.geojson@neutral"], places=[ADOBE, AMARILLO, BORGER, PAMPA, SPEARMAN])),
      sat("at Adobe Walls, on", -101.45, 35.89, 0.12, "The Adobe Walls site, Canadian River", places=[ADOBE]), year=1874),  # 1908 magazine photo dropped (2026-12-07): 600 px source, too soft once its caption is cut off
    P("P16b",
      # user 2026-12-10 could not tell what the thin strip showed: the whole page with its handwritten note ("Adobe Wall
      # fight 1874 on Canadian River, Panhandle of Texas"), plain label. A full-frame crop of the wagon is not possible:
      # the original is only 1000x405 px, so that crop was 1296 px after the 4x upscale and render 7 refused it.
      # (no Isa-tai photo is large enough: 299-444 px; Adobe Walls photos are CC BY-SA)
      photo(0, PH_ADOBE_ART, "The Adobe Walls fight, drawn by a Cheyenne or Arapaho artist", crop=(0.02, 0.02, 0.985, 0.94),
            from_map=[-101.45, 35.89])),  # born from the site on the close-up before
    P("P17",
      sat(0, -101.44, 35.88, 0.25, "The plain around Adobe Walls", places=[ADOBE]),
      stat("knocked a warrior off", "~1,500 YD", "Billy Dixon's famous shot (as told; disputed)", PH_EN)),
    P("P18",
      m(0, v(ARMY_V, places=[PALODURO, FTSILL, FT_DODGE, FT_BASCOM, FT_CONCHO, FT_GRIFFIN], arrows=ARMY)),
      # the Palo Duro close-up here was one of five (audit 5b): the portrait holds to the end of the sentence
      photo("Colonel Ranald Mackenzie's cavalry", PH_MACKENZIE, "Ranald S. Mackenzie", crop=(0.20, 0.15, 0.835, 0.835))),
    P("P18b",
      photo(0, PH_PD5, "The walls of Palo Duro Canyon")),
    P("P19",
      sat(0, -101.55, 34.90, 0.3, "Palo Duro Canyon from orbit", places=[PALODURO]),
      stat("captured about fourteen hundred", "~1,424", "Horses and mules captured, 28 Sept 1874; most were shot", THC)),
    P("P20",
      # was a third Palo Duro close-up (audit 5b): a ground photo of the canyon, then one map from the canyon to Fort Sill
      photo(0, PH_PD2, "Palo Duro Canyon"),
      m("Within a year, the", v(near(-100.05, 34.85, 5.2), places=[PALODURO, FTSILL]), step("came in to Fort", arrows=TO_SILL))),
    P("P20b",
      photo(0, PH_QUANAH, "Quanah Parker, about 1890"),
      photo("He became a rancher", PH_QUANAH_WIFE, "Quanah Parker and his wife, 1888", crop=(0.12, 0.12, 0.98, 1.0))),
    P("P21",
      sat(0, -101.05, 34.40, 0.3, "Caprock Canyons", places=[CAPROCKC]),
      photo("and their descendants still", PH_BISON1, "The Texas State Bison Herd, Caprock Canyons")),  # was 2.5 s after a 2-dot map
    P("P22",
      # 2026-12-07: a 12 s hold on one view; pull back to the whole state when the narration turns to it
      m(0, v(PHV, highlight=[PH_N]), v(TXV, at="The state of Texas", highlight=[PH_RED], places=[AUSTIN])),
      photo("You already know what", PH_CAP_DAY, "The Texas Capitol", from_map=True)),  # born from the Austin marker
)

# ================================================================== 3. Given Away in Pieces Too Big for Towns
chapter(
    P("P23",  # the words themselves (audit 5b: "XIT RANCH COUNTIES" showed under the constitution sentence)
      {"type": "document", "at": 0, "document": {
          "text": "Three millions acres of the public domain are hereby appropriated and set apart for the purpose of "
                  "erecting a new State capitol and other necessary public buildings at the seat of government...",
          "highlight": "Three millions acres of the public domain",
          "title": "Constitution of the State of Texas (1876), Art. XVI, Sec. 57",
          "source": "Texas Constitution of 1876, Art. XVI, Sec. 57 (Tarlton Law Library transcription)"}},
      stat("three million acres of", "3,000,000 ACRES", "Set aside for a new capitol (1876)", LRL)),
    P("P23b",
      m(0, v(PHV, highlight=[PH_RED])),
      sat("although almost nobody lived", -100.80, 35.85, 0.6, "Roberts County today")),
    P("P24",  # the land and the building on one map, then the numbers (the first card was held 10.8 s)
      m(0, v(CAPLINE, places=[AUSTIN, CAP_LANDS_L], arrows=CAP_LAND)),
      stat("three million and fifty", "3,050,000 ACRES", "Surveyed for the capitol, 1879 (50,000 paid the survey)", LRL),
      stat("Texas valued that land", "~50¢ AN ACRE", "The state's own value of the land, 1882", LRL),
      photo("Two years later the", PH_CAP_DOME2, "The capitol that replaced it"), year=1879),
    P("P25",
      photo(0, PH_HALL, "The capitol's halls", crop=(0.05, 0.075, 0.955, 0.935)),
      m("a group of Chicago", v(US, places=[CHICAGO, AUSTIN]), text="The Capitol Syndicate: the Farwell brothers and Abner Taylor")),
    P("P26",
      m(0, v(HILL, places=[AUSTIN, GRANITEMTN]))),
    P("P26b",
      # then and now: the mountain today (Wikipedia coordinates, C-A5j)
      photo(0, PH_GRANITE1, "Granite Mountain, near Marble Falls, 1890", crop=(0.042, 0.05, 0.978, 0.92), year=1890,  # card mount off; 1404 px wide, checked
            now={"lon": -98.30111, "lat": 30.58833, "span": 0.1, "at": "near Marble Falls,", "label": "GRANITE MOUNTAIN", "date": SU}),
      m("a railroad to the", v(HILL, places=[AUSTIN, GRANITEMTN], routes=GRANITE_RAIL)),  # a word later: today's view needs 2.5 s
      photo("The line reached the", PH_GRANITE2, "The granite quarry", crop=(0.025, 0.03, 0.975, 0.97)),
      m("in Rusk cast the", v(TXV, places=[RUSK, AUSTIN]))),
    P("P27",
      stat(0, "UP TO 500", "State convicts allowed to work the quarries", KUT),
      # framed east of the arrows so Aberdeen and Scotland stay well inside the picture (it drifted to the edge, audit 5b)
      m("brought in stonecutters from", v({"lon": -42.0, "lat": 44.0, "span": 140.0},
                                          places=[{**ABERDEEN, "label": "Aberdeen, Scotland"}, NEWYORK, AUSTIN], arrows=SCOTS))),
    P("P27b",
      stat(0, "88 → 15", "Scottish stonecutters: arrived in New York / still working in 1887", KUT)),
    P("P28",
      photo(0, PH_CAP_2020, "The Texas Capitol dome")),
    P("P28b",
      stat(0, "$3.7 MILLION", "Cost of the capitol, mostly paid by the syndicate", PH_EN),
      photo("The state was slow", PH_ROTUNDA, "The capitol's rotunda")),  # splits a 10 s card
    P("P29",
      m(0, v(WORLD, places=[LONDON, CHICAGO, XIT_PT], arrows=LONDON_MONEY)),  # both arrows end at the named ranch
      sat("and the first cattle", -102.75, 35.70, 0.4, "XIT range, Hartley County", places=[XIT_PT]), year=1885),
    P("P30",
      # Starts on the close-up the last paragraph ended on, then pulls back to the strip: one move with context
      # instead of a bare close-up and the strip drawn in again (user, 7:32-7:35, 2026-12-07)
      m(0, v(PHW, at="It ran in one", highlight=[XIT10]), cut=False),  # no title: it showed over the close-up; the label says it
      stat("about two hundred miles", "~200 MILES", "Length of the XIT, along the New Mexico line", "XIT Ranch history; Texas Tech")),
    P("P30b",
      photo(0, PH_XIT_COWBOYS, "XIT cowboys at the Escabada bunkhouse, 1891", crop=(0.025, 0.0, 0.985, 0.895)),
      stat("and its outer fence", "~575 MILES", "The XIT's outer fence", PH_EN)),
    P("P30c",
      # was a Tascosa close-up (one of five) and an 11 s card: the LS, one of the seven strike ranches; then the wire
      photo(0, PH_LS_BRONC, "Cowboys at the LS Ranch, one of the strike ranches (1907)", crop=(0.02, 0.05, 0.965, 0.965)),
      stat("more than three hundred", "300+ COWBOYS", "On strike at seven ranches, March 1883", PH_EN),
      photo("Within about two months", PH_FENCE, "Barbed wire near Canyon, Randall County (2010)")),
    P("P31",
      sat(0, -102.95, 35.10, 0.25, "Former XIT range, Deaf Smith County")),  # Hereford 1909 moved to ch. 5 only (was a repeat)
    P("P31b",
      # the HABS drawing read as a technical sheet (user 2026-12-10); no PD photo of the building: Channing marked on the map
      # first, then the towns around along the New Mexico line (the XIT strip was on screen 5 times, audit 5b)
      m(0, v(near(-102.6, 35.0, 4.2), places=[CHANNING]), step("and a town on", places=[HEREFORD, AMARILLO]),
        step("named Farwell after", places=[FARWELL])), year=1890),
    P("P32",
      photo(0, PH_DALHART_1910, "Dalhart, founded 1901"),
      stat("for sixteen years before", "1885 → 1901", "Ranching years before the first big land sales", PH_EN),
      # 2026-12-07: the close fields alone were hard to read (user): first the county on the map, then down to its fields
      m("and most of those", v(near(-102.55, 34.95, 2.6), highlight=[DEAF], places=[HEREFORD]),
        v(near(-102.60, 34.95, 0.4), at="in blocks of", date=SU, clear=True), text="Former XIT land, Deaf Smith County"),
      stat("The last piece was", "1963", "The last XIT parcel is sold", "Wikipedia; NPS")),
    P("P33",  # the JA is named, so it is shown (audit 5b): its headquarters on the map, then the house itself
      m(0, v(near(-101.45, 34.98, 2.6), places=[JA_HQ, PALODURO, CLAUDE, AMARILLO])),
      photo("in Palo Duro Canyon,", PH_JA_HQ, "The JA Ranch headquarters house (HABS)", crop=(0.05, 0.24, 0.94, 0.80),
            from_map=[-101.19, 34.82])),  # born from the JA marker (C-A5c)  # border and HABS number off
    P("P34",
      photo(0, PH_CAP_DOME2, "The Texas Capitol, Austin"),  # was the whole-Texas XIT map (the strip was on screen 6 times)
      sat("A ranch of three", -102.90, 35.40, 0.5, "The old XIT range, Oldham County"),
      sat("and it has no", -102.70, 35.35, 0.15, "Open country west of Vega, Oldham County")),
    P("P35",
      m(0, v(PHV, highlight=[OLDHAM])),
      stat("there's about one person", "1.2 PER SQ MI", "Oldham County, 2024", CENSUS),
      stat("Hartley County, next door,", "−17.6 %", "Hartley County population, 2010 → 2024", CENSUS)),
    P("P36",
      m(0, v(PHV, routes=RAIL1887))),
)

# ================================================================== 4. The Railroad Picked the Winners
chapter(
    P("P37",  # Tascosa among the other early places on the Canadian River (was a one-dot Panhandle map)
      m(0, v(near(-101.35, 35.6, 4.0), places=[TASCOSA, ADOBE, MOBEETIE])),
      # one close-up that holds through Boot Hill (the valley photo was east of Canadian, not Tascosa)
      sat("on the Canadian River,", -102.25, 35.53, 0.3, "Tascosa, on the Canadian River", places=[TASCOSA])),
    P("P37b",
      # the tintype pushed viewers away (user 2026-12-10); his only certain photo, so his own handwriting in Tascosa that fall
      # (the 440 px scan is too small for the frame: his words as a clipping card, transcribed from the scan)
      doc(0, "I do hereby sell and deliver to Henry F. Hoyt one Sorrel Horse ... for the sum of Seventy five dollars",
          "Bill of sale signed W. H. Bonney (Billy the Kid), Tascosa, 24 October 1878")),
    P("P38",
      # closer view: at 7.8 degrees the line seemed to run through Tascosa under "passed Tascosa by";
      # the two ranches are named on the same map (the XIT strip was on screen 5 times)
      m(0, v(TASV, places=[TASCOSA, CHANNING, AMARILLO], routes=RAIL_TASCOSA), step("At the same time", places=[XIT_L, FRYINGPAN_L])), year=1887),
    P("P39",
      P39_SEAT,  # the same map goes on: the county seat moves to Vega
      stat("about fifteen people were", "~15", "People left in Tascosa when the county seat moved, 1915", THC),
      sat("Today the site is", -102.25, 35.53, 0.08, "Cal Farley's Boys Ranch, on the Tascosa site", places=[BOYS_RANCH])),
    P("P40",  # the railroad's eastern part: it went by way of Clarendon and missed Mobeetie (was the Panhandle rail map again)
      m(0, v(near(-100.95, 35.0, 3.2), places=[MOBEETIE, CLARENDON, CHILDRESS, AMARILLO], routes=RAIL_EAST)),
      sat("and the old town", -100.44, 35.53, 0.1, "Mobeetie", places=[MOBEETIE])),
    P("P40b",
      m(0, v(PHV, highlight=["file:county_wheeler.geojson@red"], places=[MOBEETIE])),  # Mobeetie and Fort Elliott: Wheeler County
      stat("in 1879 it became", "1879", "Wheeler County, the first organized in the Panhandle; seat: Mobeetie", THC)),
    P("P41",
      photo(0, PH_AMA_1943, "Amarillo and the Santa Fe railroad, 1943", crop=(0.055, 0.07, 0.945, 0.94)),  # slide border off
      m("into the only real", v(near(-101.75, 35.2, 1.5), places=[AMARILLO, CANYON_T, CLAUDE], routes=RAIL_AMA))),
    P("P41b",
      photo(0, PH_AMA_MAP36, "Amarillo, 1936", from_map=[-101.83, 35.20]),  # born from the Amarillo marker
      sat("after heavy rains in", -101.84, 35.21, 0.08, "Downtown Amarillo", arrows=SANBORN, places=[TOWN_1887, TOWN_1889])),
    P("P41c",
      sat(0, -101.85, 35.19, 0.35, "Amarillo", places=[AMARILLO]),
      photo("more than half of", PH_AMA_SKY, "Amarillo")),
    P("P42",  # a town where the trains stopped (was the red Panhandle with the line, again)
      sat(0, -102.33, 35.68, 0.1, "Channing, a railroad town, today", places=[CHANNING]),
      photo("For a few years,", PH_DALHART_1920, "Dalhart, about 1920")),
)

# ================================================================== 5. The One Time People Came
chapter(
    P("P43",
      # the printed "HEREFORD, TEX. 09" (bottom right) and the torn top edge cropped off (audit 5b)
      photo(0, PH_HEREFORD_1909, "Hereford, Texas, 1909", crop=(0.04, 0.06, 0.84, 0.715)),
      stat("and by 1917 more", "175,000+", "Settlers drawn to the Panhandle and South Plains, 1890-1917", "Land-promotion study (UT Press)")),
    P("P44",
      sat(0, -101.40, 36.10, 0.5, "Farmland, Hansford County"),
      sat("in the wet years", -101.80, 36.25, 0.35, "Farmland, Sherman County")),
    P("P45",
      photo(0, PH_DUST_PH2, "Dust over the Texas Panhandle, 1936", sfx="wind")),  # the red-Panhandle map after it was a repeat (audit 5b)
    P("P46",
      photo(0, PH_SPEARMAN, "Dust storm approaching Spearman, Texas, 14 April 1935", crop=(0.0, 0.0, 1.0, 0.865)),
      # the storm's own map: where the front came from and when it reached each town (NWS Norman)
      m("rolled across the Panhandle", v(DUST, places=[BS_LIBERAL, BS_SPEARMAN, BS_DALHART, BS_BORGER, BS_AMARILLO], arrows=BLACK_SUNDAY),
        text="Black Sunday: when the dust arrived"),
      photo("The next day, a", PH_DUST_AMA, "Dust storm, Amarillo, 1936"), year=1935),
    P("P46b",  # Pampa in its county, with its neighbours (was a one-dot Panhandle map)
      m(0, v(near(-101.2, 35.45, 2.6), highlight=[GRAY], places=[PAMPA, BORGER, AMARILLO])),
      photo("Woody Guthrie.", PH_GUTHRIE, "Woody Guthrie, 1943")),
    P("P47",
      photo(0, PH_DALHART_1910, "Dalhart, about 1910-1930"),  # was a one-dot Panhandle map
      sat("Its members promised to", -102.52, 36.06, 0.12, "Dalhart today", places=[DALHART])),  # the dust photo was a near-twin of 11:39
    P("P48",
      # "The heart of the Dust Bowl" was a Dalhart dot on an empty map (audit 5b): a photo from the Dust Bowl beyond Texas
      photo(0, PH_CIMARRON, "Cimarron County, Oklahoma, April 1936 (Arthur Rothstein)", crop=(0.03, 0.30, 0.955, 0.80)),
      stat("but about a quarter", "~1 IN 4", "People who left, across the Dust Bowl", PBS)),
    P("P47b",
      photo(0, PH_LANGE1, "Dorothea Lange: north of Dalhart, June 1938"),
      photo("and photographed what the", PH_LANGE2, "'This farm was abandoned in 1937', near Dalhart")),
    P("P48b",
      photo(0, PH_RITA1, "Rita Blanca National Grassland, Dallam County"),
      photo("the federal government bought", PH_RITA2, "Pronghorn on the Rita Blanca National Grassland", crop=(0.0, 0.24, 1.0, 1.0)),
      # the grassland on the map when it is named, with Dalhart and Texline (was the county and one dot)
      m("and around Dalhart that", v(near(-102.6, 36.27, 1.6), highlight=[DALLAM_C], places=[DALHART, TEXLINE, RITA_NG]))),
    P("P49",
      sat(0, -102.45, 36.20, 0.3, "Farms north of Dalhart"),
      ask=("would you have joined", "Join the Last Man Club, or load the truck?")),
    P("P50",
      m(0, v(PHV, places=[BORGER, AMARILLO, HEREFORD]))),
)

# ================================================================== 6. Wealth That Needs Few Hands
chapter(
    P("P51",  # the map from P50 goes on under "First came oil." (it already shows Borger)
      # then and now (was the photo, then a "Borger today" close-up): the town today; the postcard names the town, not
      # the street, so the ring says BORGER at the town's Wikipedia point (C-A5j); in at "In 1926" so the wipe
      # comes after the chapter title
      photo("In 1926 a", PH_BORGER27, "Borger, 8 March 1927: one year old", crop=(0.07, 0.04, 0.97, 0.855), year=1927,
            now={"lon": -101.4017, "lat": 35.6592, "span": 0.15, "at": "oil field and", "label": "BORGER", "date": SU})),
    P("P52",
      photo(0, PH_BORGER_MAP, "Borger, Sanborn fire insurance map, 1933", crop=(0.05, 0.355, 0.985, 0.795)),  # the map area, no page margins
      stat("the governor of Texas", "MARTIAL LAW", "Borger, Hutchinson County, autumn 1929", TSLAC)),
    P("P53",
      # the field is named but its outline is not public as a shape: its two ends instead (the 1918 discovery well north of
      # Amarillo, Hugoton and Liberal in Kansas), then down to Amarillo and the helium plant (it crowded Amarillo up there)
      m(0, v(near(-101.5, 36.25, 5.6), places=[GAS_WELL, AMARILLO, BORGER, LIBERAL, HUGOTON]),
        v(near(-101.9, 35.24, 0.9), at="near Amarillo the", places=[AMARILLO, HELIUM], clear=True),
        text="Hugoton-Panhandle gas field: from the Panhandle into Kansas"),
      stat("until it sold it", "2024", "Federal Helium Reserve sold to a private company", "Bureau of Land Management")),
    P("P53b",  # the drawing moved here: it splits a 9 s card
      photo(0, PH_HELIUM, "The Amarillo helium plant (HAER drawing)", crop=(0.16, 0.21, 0.86, 0.535)),  # plant drawing only: title, notes, flow chart, text and title block off
      stat("and until 1943 it", "1929-1943", "The Amarillo plant made almost all of the world's helium", THC)),
    P("P54",
      # NRCS logo and the jacket patch cropped off (audit 5b); Morton is on the Texas High Plains, south of the Panhandle
      photo(0, PH_PIVOT2, "A center-pivot nozzle, Morton, on the Texas High Plains", crop=(0.40, 0.16, 0.85, 1.0)),
      m("Farmers drilled into the", v({**DALLAM_LS, "span": 0.6}, date=W24, compare={"before": "1986-08-17", "after": "2024-08-17", "source": "landsat", "seconds": 2.6}), text="Dallam County: 1986 and 2024")),
    P("P54b",
      stat(0, "88,000 → 73,000", "Wells in the High Plains water district, then and now", "National Geographic; Texas Tribune"),
      # the wells still pumping (splits a 9 s card; goes on under "That water is running down.")
      # was PH_PIVOT, a second close-up of the same nozzle; real pivots instead (clear 2025 summer view, checked on the PC)
      sat("Today about seventy-three", -102.31, 34.55, 0.2, "Center pivots around Dimmitt, Castro County", places=[DIMMITT])),
    P("P55",
      stat("has shrunk by about", "−40 %", "Irrigated land on the Texas High Plains, from its peak", "NOAA"),
      stat("by about eight inches", "~8 INCHES", "Average water-level drop, 2025", HPWD)),
    P("P55b",  # a picture between the cards (three were back to back)
      sat(0, -102.45, 34.70, 0.4, "Fields near Hereford"),
      stat("is now only about", "51 FT", "Average saturated thickness left, 2025", HPWD)),
    P("P56",
      sat(0, -102.40, 34.82, 0.3, "Hereford and its fields", places=[HEREFORD]),
      photo("and around them stand", PH_CATTLE, "Cattle near Canyon, Texas"),  # was 1.6 s
      stat("about nine in ten", "~9 IN 10", "Share of Texas fed cattle finished on the High Plains", AGRI)),
    P("P56b",
      chart(0, "Northern High Plains of Texas", "", [["Cattle on feed, 1 Jan 2025", 2480000], ["Panhandle people, 2024", 438048]], NASS + "; " + CENSUS,
            highlight=0, reveal=["many times more cattle"])),  # the people's bar comes on its words: the card moves
    P("P57",  # Pantex with Amarillo and the town of Panhandle (was a two-dot Panhandle map)
      m(0, v(near(-101.58, 35.3, 0.9), places=[PANTEX, AMARILLO, PANHANDLE_T])),
      sat("the only place in", -101.56, 35.32, 0.1, "Pantex", places=[PANTEX]),
      stat("And across the Panhandle", "4,000+ MW", "Wind power in the Panhandle", ERCOT)),  # the wind photo flashed by here (2 s)
    P("P57a",
      photo(0, PH_PANTEX, "Pantex, 1957"),
      stat("reopened in 1951 for", "1942 → 1951", "Army bomb plant, then the Atomic Energy Commission", "Pantex (DOE) history")),
    P("P57b",
      photo(0, PH_WIND, "A wind farm in Carson County"),
      # the lines from the Panhandle to the cities (was the red Panhandle on all of Texas again)
      m("out to the Panhandle,", v(near(-99.9, 34.6, 8.5), highlight=[PH_N], places=[AMARILLO, DALLAS], arrows=CREZ))),
    P("P58",
      sat(0, -101.95, 34.95, 0.3, "Fields near Canyon", places=[CANYON_T]),
      m("and nearly all of", v(PHV, places=[BORGER, PANTEX, HEREFORD, AMARILLO]))),
)

# ================================================================== Close
chapter(
    P("P59",
      m(0, v(PHV, highlight=[HUTCH], places=[STINNETT])),
      photo("Power lines were later", PH_FIRE_SMOKE, "Smoke from the Smokehouse Creek fire, 27 Feb 2024"), year=2024),
    P("P60",  # the smoke photo goes on; the scene was taken 2 March (NASA's photo id is 2024-03-05)
      stat("the Smokehouse Creek fire", "1,058,482 ACRES", "Smokehouse Creek fire, the largest in Texas history", TAMFS),
      m("the largest wildfire in", v(PHV, highlight=[FIRE_AREA], places=[CANADIAN, STINNETT]))),  # its size in the Panhandle
    P("P60b",
      sat(0, -100.38, 35.91, 0.12, "Canadian, March 2024", date=FIRE, places=[CANADIAN])),
    P("P61",
      m(0, v(near(-100.72, 35.80, 2.6), highlight=[FIRE_AREA_N, RI_FIRE], places=[CANADIAN, STINNETT]), text="Rhode Island at the same scale")),  # the 5 March MODIS day had cloud bands
    P("P61b",
      # one picture per reason, each seen once before (the red Panhandle and the rail map were repeats, audit 5b)
      photo(0, PH_LLANO, "The Llano Estacado"),
      photo("the people who lived", PH_PD5, "Palo Duro Canyon"),
      photo("Texas then paid for", PH_CAP_DAY, "The Texas Capitol"),
      sat("The railroad let most", -100.44, 35.53, 0.1, "Mobeetie", places=[MOBEETIE]),
      photo("the dust years sent", PH_LANGE3, "Near Dalhart, 1938", crop=(0.06, 0.06, 0.94, 0.94)),  # negative border off
      photo("wealth under the ground", PH_BORGER27, "Borger, 1927: the oil boom", crop=(0.07, 0.04, 0.97, 0.855))),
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


TITLE = "Why the Texas Panhandle Is Emptying Out"  # user 2026-12-12 (was "Texas Traded This Land for One Building"): "Why" titles click best
script = {
    "title": TITLE,
    "voice": "eleven:UT7AugYlxWsVdrgk7TZr",  # Ink & Orbit Narrator (v4 design ses4), stored audio in voice/
    "voice_speed": 1.15,
    "music": "procedural",
    "map_style": "satellite",
    "look": "none",
    "photo_upscale": True,
    "photo_motion": "kenburns",  # user 2026-12-10: the 2.5D depth move is disliked (it was their choice on 2026-12-07)
    "devices": True,  # documentary devices (user, 2026-12-07): born-from-map, then and now, year stamps, light sounds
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
