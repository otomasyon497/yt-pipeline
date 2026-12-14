"""STAGE 2 of west-virginia-coal: hand-placed shots per paragraph key (visuals.md lists the pictures and what they show).

Imported by build_script.py. The helpers near/place/m/step/fresh/v/sat/photo/stat/chart/route/P come from
helpers.py (copied from episodes/upper-peninsula/build_script.py lines 46-157; P keeps SHOTS and PARA_KW).
terrain3d: two short shots only (P2, P53; user 2026-12-14: sparingly). map_terrain is on: `satm` = a satellite block.
"""
import json
from pathlib import Path

from helpers import PARA_KW, SHOTS, SU, P, chart, m, near, photo, place, route, stat, step, v  # noqa: F401

HERE = Path(__file__).parent

# ------------------------------------------------------------------ views
CFV = near(-81.75, 37.6, 2.9)        # the southern coalfields
WVV = near(-80.6, 38.75, 7.6)        # West Virginia
WVOH = near(-81.8, 39.3, 13.0)       # West Virginia and Ohio
USV = near(-96.5, 38.8, 60.0)        # the United States
MCDV = near(-81.65, 37.4, 1.3)       # McDowell County
KEYV = near(-81.4515, 37.4131, 0.2)  # Keystone between its ridges
ELKV = near(-81.5, 37.42, 0.34)      # Elkhorn Creek, Keystone to Welch
TIPV = near(-81.35, 37.33, 0.9)      # the southern tip: Pocahontas, Bramwell, Bluefield
NWV = near(-79.0, 37.3, 8.5)         # Pocahontas to Norfolk
ATLV = near(-35.0, 44.0, 110.0)      # Europe and the South to the coalfield
BLAIRV = near(-81.85, 37.95, 1.7)    # Charleston to Logan
NORTHV = near(-81.9, 40.0, 11.0)     # the roads north
BUFV = near(-81.77, 37.775, 0.5)     # Buffalo Creek
OWNV = near(-81.72, 37.58, 1.9)      # Wyoming, McDowell and Logan counties
APPV = near(-81.5, 37.8, 12.0)       # Central Appalachia
GORGEV = near(-81.0, 37.95, 2.0)     # the New River Gorge
NEV = near(-75.5, 41.5, 22.0)        # the Northeast
MIV = near(-85.8, 44.8, 15.0)        # Michigan

WV_RED = "West Virginia@red"
MCD, WYO, LOG, MIN, FAY = (f"file:county_{n}.geojson@red" for n in ("mcdowell", "wyoming", "logan", "mingo", "fayette"))
COAL5 = "file:coalfields.geojson@red"

# ------------------------------------------------------------------ sources
CEN = "US Census Bureau"
EWV = "e-WV, the West Virginia Encyclopedia"
PLAN = "McDowell County Comprehensive Plan, 2021"
WVC = "WV Center on Budget and Policy / AFSC, 2013"
WVM = "WV Office of Miners' Health, Safety and Training"

# ------------------------------------------------------------------ photos (visuals.md)
NARA = ", McDowell County, West Virginia. - NARA - "
PH_WELCH46 = f"Saturday afternoon street scene. Welch{NARA}541004.jpg"
PH_LUNCH = f"Welch is the shopping and entertainment center for the nearby mining camps. Welch{NARA}541006.jpg"
PH_BUS = f"People in the bus station. Welch{NARA}541003.jpg"
PH_WELCH15 = "Downtown Welch WV 1915.jpg"
PH_MINE15 = "A coal mine in the distressed Appalachian Mountains city of Welch, West Virginia LCCN2015634407.tif"
PH_OLDMINE = ("Old mining complex in the distressed Appalachian Mountains town of Keystone in southern West Virginia "
              "LCCN2015634403.tif")
PH_KEYRAIL = ("Buildings along the railroad line through the distressed Appalachian Mountains town of Keystone in southern "
              "West Virginia LCCN2015634402.tif")
PH_ELKROW = ("Row of homes along the dirt Pearly Road in the distressed Appalachian Mountains town of Elkhorn in southern "
             "West Virginia LCCN2015634399.tif")
PH_KIMBALL = ("One usually finds railroad tunnel entrances on remote mountainsides. But this one is right in town, in Kimball, "
              "a distressed Appalachian Mountains town in southern West Virginia LCCN2015634405.tif")
PH_KEY52 = "Keystone, 52 north from gas station.jpg"
PH_LOGANHILL = ("HOUSES PERCHED ON A HILLSIDE AT LOGAN, WEST VIRGINIA. MANY HOMES ARE BUILT THIS WAY BECAUSE LEVEL LAND IS "
                "AT A... - NARA - 556438.jpg")
PH_LOGANRAIL = ("VIEW OF MINERS' HOMES IN A COAL COMPANY TOWN NEAR LOGAN WEST VIRGINIA. NEXT TO THE RAILROAD TRACKS. THEY "
                "ARE ACROSS... - NARA - 556434.jpg")
PH_SLAGFIRE = ("COAL SLAG HEAP BURNS ABOVE COMPANY HOUSES NEAR HUTCHINSON WEST VIRGINIA, NEAR LOGAN, IN THE SOUTHERN PART OF "
               "THE... - NARA - 556416.jpg")
PH_BUFFALO = ("SLAG HEAP ON BUFFALO CREEK NEAR MAN AND LOGAN, WEST VIRGINIA. AN EARTHEN DAM GAVE WAY ON THIS STREAM IN THE "
              "EARLY... - NARA - 556432.jpg")
PH_COHOUSES = f"Part of company housing project. Kingston Pocahontas Coal Company, Exeter Mine, Welch{NARA}540686.jpg"
PH_MOHEGAN = f"Some of houses in company housing projcet. Pando Coal Company, Pando ^7 Mine, Mohegan{NARA}540680.jpg"
PH_GARYHOUSES = f"Housing for Negro miners. U.S. Coal and Coke Company, Gary Mines, Gary{NARA}540845.jpg"
PH_MINER = ("Coal miner. Mullens Smokeless Coal Company, Mullens Mine, Harmco, Wyoming County, West Virginia. - NARA - "
            "540667.jpg")
PH_WASHHOUSE = f"Miners at the wash house ready for work. U.S. Coal and Coke Company, Gary Mines, Gary{NARA}540798.jpg"
PH_MANTRIP = f"Mantrip entering mine. U.S. Coal and Coke Company, Gary Mines, Gary{NARA}540847.jpg"
PH_GARYCARS = f"Empty coal cars. U.S. Coal and Coke Company, Gary Mines, Gary{NARA}540876.jpg"
PH_BRADSHAW = f"Coal cars and houses. Southern Coal Corporation, Bradshaw Mine, Bradshaw{NARA}541021.jpg"
PH_TYPHOUSE = f"Typical house. Kingston Pocahontas Coal Company, Exeter Mine, Welch{NARA}540723.jpg"
PH_BOYS = "Child coal miners (1908).jpg"
PH_TIPPLECREW = ("Tipple Crew, (see photo -146) Turkey Knob Mine, Macdonald, W. Va. Oct. 1908 Witness E. N. Clopper. LOC "
                 "cph.3a24702.jpg")
PH_HATFIELD = "Sid Hatfield c1920.jpg"
PH_MATEWAN = "Matewan West Virginia aerial view.jpg"
PH_TROOPS = "Blair-camped-at-blair-wv.jpg"
PH_SURRENDER = "Blair-after-the-battle-4.jpg"
PH_LEWIS = "John L. Lewis at United Mine Workers Convention LCCN2016878172.tif"
PH_MACHINE = ("Machine used in Gary W. Va. mine that digs the coal and loads it on the car. With it 3 men can do the work of 50 in "
              "the old way. Yet they use boys to drive and trap. LOC nclc.01050.jpg")
PH_FLEET = "Us-atlantic-fleet-1907.jpg"
PH_JFK = "Portrait Photograph of President John F. Kennedy.jpg"
PH_BLAST = "Euniceblast4.JPG"
PH_FLOODHOME = "Operation Summer Rain Storm 2016 160626-Z-JR559-111.jpg"
PH_WELCH25 = "West Virginia National Guard after February 2025 flood in Welch, West Virginia.jpg"
PH_COALWOOD1 = "FEMA - 21505 - Photograph by Bob McMillan taken on 05-18-2002 in West Virginia.jpg"
PH_COALWOOD2 = "FEMA - 13867 - Photograph by Bob McMillan taken on 05-18-2002 in West Virginia.jpg"
PH_MARTINSBURG = "Martinsburg Train Station Martinsburg WV 2022-08-06 12-08-39.jpg"
PH_BRIDGE = "New River Gorge Bridge April 2024 02.jpg"
PH_BRIDGE2 = "View of New River Gorge Bridge.jpg"
PH_GRANDVIEW = "New River Gorge National Park - 53010440727.jpg"
PH_RAFTS = ("In addition to spectacular scenery, the overlook at Diamond Point is a great place to view whitewater rafters "
            "nearly 900 feet (23517764-412f-4a93-8605-524a17c25df3).JPG")
PH_THURMOND = "Thurmond, West Virginia 2026 07.jpg"
FILM = "File:Pocahontas Fuel Company in 1926.webm"


# ------------------------------------------------------------------ places (Wikipedia coordinates)
def pin(name, lon, lat, label=None):
    return place(name, lon, lat, label, "pin")


WELCH = pin("Welch", -81.5847, 37.4333)
KEYSTONE = pin("Keystone", -81.4515, 37.4151)
KIMBALL = pin("Kimball", -81.5067, 37.4275)
NORTHFORK = pin("Northfork", -81.4317, 37.4167)
GARY = pin("Gary", -81.5364, 37.3614)
COALWOOD = pin("Coalwood", -81.6525, 37.3872)
MATEWAN = pin("Matewan", -82.1664, 37.6231)
BLAIR = pin("Blair Mountain", -81.8564, 37.8625)
LOGAN = pin("Logan", -81.9878, 37.8483)
POCA = pin("Pocahontas", -81.3397, 37.3050)
MANWV = pin("Man", -81.8753, 37.7428)
SAUNDERS = pin("Saunders", -81.6722, 37.7997, "The dams")
AIRPORT = pin("Welch airport", -81.5289, 37.4167, "Airport")
MVHS = pin("Mount View High School", -81.5427, 37.4037)
MONONGAH = place("Monongah", -80.2183, 39.4625, "Monongah, 1907", "site", icon="warning")
WSS = place("White Sulphur Springs", -80.3003, 37.7983, "White Sulphur Springs", "site", icon="water")
NORFOLK = place("Norfolk", -76.292, 36.851, "Norfolk", "port")
AKRON = place("Akron", -81.519, 41.081, "Akron", "city")
CLEVELAND = place("Cleveland", -81.694, 41.499, "Cleveland", "city")
DETROIT = place("Detroit", -83.046, 42.331, "Detroit", "city")
WASHINGTON = place("Washington", -77.037, 38.907, "Washington", "capital")
HOBET = place("Hobet mine", -81.9833, 38.0833, "Hobet mine", "site", icon="mine")
BRIDGE = pin("New River Gorge Bridge", -81.0833, 38.0683)
THURMOND = pin("Thurmond", -81.0817, 37.9611)
APPAL_L = place("Appalachia", -82.6, 37.2, "APPALACHIA", "label")


def call(lon, lat, value, label=None, **kw):
    return {"where": [lon, lat], "value": value, **({"label": label} if label else {}), **kw}


def arrow(a, b, color="red", label=None, bend=0.2):
    return {"from": list(a), "to": list(b), "color": color, "bend": bend, **({"label": label} if label else {})}


def film(at, start, text):
    return {"type": "film", "at": at, "film": FILM, "film_start": start, "on_screen_text": text}


def satm(at, *steps, **kw):
    """A satellite map block (this script's maps are terrain by default)."""
    s = m(at, *steps, **kw)
    s["map"]["satellite"] = True
    return s


# Soft scans with no sharper copy on Commons (episode_check 2026-12-14): rebuilt on the runner.
SOFT = {PH_WELCH15, PH_LOGANHILL, PH_LOGANRAIL, PH_SLAGFIRE, PH_BUFFALO, PH_HATFIELD}
_photo = photo


def photo(at, name, text=None, crop=None, **kw):  # noqa: F811
    d = _photo(at, name, text, crop, **kw)
    if name in SOFT:
        d["photo_restore"] = True
    return d


def document(at, text, highlight, source):
    return {"type": "document", "at": at, "document": {"text": text, "highlight": highlight, "source": source}}


# Creek lines (USGS National Hydrography Dataset, simplified; source to river mouth); the railroad follows the same valleys.
CREEKS = json.loads((HERE / "geo" / "creeks.json").read_text(encoding="utf-8"))


def creek(name, label, color="blue", seconds=3.0):
    pts = CREEKS[name]
    return {"from": pts[0], "via": pts[1:-1], "to": pts[-1], "mode": "line", "label": label, "color": color,
            "seconds": seconds}


MCD_CALL = (-81.8, 37.29)
FLOOR = [{"from": [-81.45519, 37.41107], "to": [-81.45599, 37.41216], "label": "VALLEY FLOOR {d}"}]
KEY_MARK = [{"text": "Keystone", "where": [-81.4552, 37.4111]}]
SLICE = {"from": [-81.43541, 37.38387], "to": [-81.47499, 37.43833], "title": "A slice through McDowell County",
         "label_from": "South", "label_to": "North", "marks": KEY_MARK, "seconds": 3.4}
# The rain runs over the middle 0.8 km of the same line: on the whole 2.4 km the water was too thin to see (stills 2026-12-14).
SLICE_RAIN = {"from": [-81.45294, 37.40802], "to": [-81.45746, 37.41424], "title": "The same valley floor, in the rain",
              "label_from": "South", "label_to": "North", "marks": KEY_MARK, "seconds": 1.6, "exaggerate": 1.6, "flood_m": 9}
# Clear Landsat days over the mine (Planetary Computer STAC, 2026-12-14: 1 % and 3 % cloud)
HOBET_WIPE = {"before": "1984-09-17", "after": "2015-09-07", "source": "landsat", "label_before": "1984", "label_after": "2015"}
# P21 "Follow the two lines on this chart" (schema.Chart.second: each line on its own scale). Sources: research.md, "The two
# lines of P21". Jobs: 1940 state capsule history, 1950 e-WV (about), 1980/1989 Minerals Yearbook 1989 (about), 2000 MSHA.
# Million tons: 1947 WV Geological Survey, 1970/1980/1989 Minerals Yearbook, 1997 state capsule history.
JOBS = [["1940", 130457], ["1950", 125000], ["1980", 44000], ["1989", 24000], ["2000", 16458]]
TONS = [["1947", 173.7], ["1970", 144], ["1980", 122], ["1989", 152], ["1997", 181.9]]

# ================================================================== Hook
P("P0", m(0,
  {"focus": ["West Virginia", "Ohio"], "highlight": [WV_RED], "callouts": [call(-81.0, 37.95, "19%", "NEARLY FLAT LAND")]},
  step("four times", clear=True, highlight=[WV_RED, "Ohio@neutral"],
       callouts=[call(-81.0, 37.95, "11.9°", "AVERAGE SLOPE", color="gold"),
                 call(-83.4, 40.75, "2.8°", "AVERAGE SLOPE", color="gold")]),
  step("Now look", clear=True, view=near(-81.6, 37.62, 2.4)),
  step("these thin", places=[WELCH, KEYSTONE]),
  step("McDowell County", highlight=[MCD], callouts=[call(*MCD_CALL, "98,887", "PEOPLE IN 1950")]),
  step("Today about", clear=True, highlight=[MCD], places=[WELCH, KEYSTONE],
       callouts=[call(*MCD_CALL, "16,878", "PEOPLE IN 2025", count_from=98887, color="red")]),
  step("so why build", clear=True, view=near(-81.4545, 37.4125, 0.05), places=[KEYSTONE], measures=FLOOR), cut=False))
P("P1",
  m(0, {"view": USV, "highlight": [WV_RED], "callouts": [call(-73.5, 36.4, "1 OF 50", "BELOW ITS 1950 POPULATION", color="red")]},
    step("yet only Wyoming", clear=True, highlight=[WV_RED, "Wyoming@blue"],
         callouts=[call(-107.5, 39.4, "211.7M", "TONS OF COAL (2025)", color="blue"),
                   call(-73.5, 36.4, "80.8M", "TONS OF COAL (2025)", color="red")]),
    step("and lately", clear=True, highlight=[WV_RED], callouts=[call(-73.5, 36.4, "+22,451", "NET MOVE-INS, 2020-25", color="teal")])),
  {"type": "profile", "at": "we will slice", "profile": SLICE},
  m("open the property list", v(OWNV, highlight=[MCD, WYO], callouts=[
      call(-81.52, 37.66, "76%", "PRIVATE LAND, TOP 10 OWNERS"), call(*MCD_CALL, "63%", "PRIVATE LAND, TOP 10 OWNERS")])),
  photo("and read the deal", PH_LEWIS, "The miners' union president, John L. Lewis, 1938"),
  m("The first reason", {"focus": ["West Virginia"], "highlight": [WV_RED]}))

# ================================================================== 1. No Flat Ground
P("P2",
  m(0, v(CFV, highlight=[COAL5]), step("Most of West Virginia", clear=True, view=near(-80.9, 38.5, 6.2), highlight=[WV_RED])),
  {"type": "terrain3d", "at": "It is an old,", "terrain3d": {
      "center": [-81.6, 37.55], "size_km": 50, "exaggerate": 2.5, "heading_deg": 200, "orbit_deg": -25, "tilt_deg": 40,
      "title": "The southern coalfields", "marks": [{"text": "Welch", "where": [-81.5847, 37.4333]},
                                                    {"text": "Keystone", "where": [-81.4515, 37.4151]}]}},
  m("And it is the", v(WVV, highlight=[WV_RED], places=[APPAL_L])))
P("P3",
  m(0, v(KEYV, places=[KEYSTONE])),
  {"type": "profile", "at": "The ridge tops on", "profile": {**SLICE, "title": "Keystone: the ridges and the valley floor"}},
  m("by our measurement the", v(near(-81.4552, 37.4118, 0.06), places=[KEYSTONE], measures=FLOOR)),
  photo("Into that strip go", PH_KEY52, "Keystone, West Virginia"))
P("P4",
  m(0, v(ELKV, places=[KEYSTONE]), step("and if you trace", routes=[creek("elkhorn", "Elkhorn Creek")], places=[KIMBALL, WELCH])),
  photo("with the hillside rising", PH_KEYRAIL, "Keystone, 2015"))
P("P5",
  photo(0, PH_WELCH15, "Welch, 1915", now={"lon": -81.5847, "lat": 37.4333, "span": 0.1, "at": "into its valley",
                                           "label": "WELCH", "then": "1915"}),
  stat("four levels high, said", "4 LEVELS", "Welch's parking garage, said to be the first one a US city owned and ran",
       "National Register of Historic Places nomination"),
  m("Its little airport went", v(near(-81.556, 37.427, 0.16), places=[WELCH, AIRPORT]),
    step("and it has been", callouts=[call(-81.529, 37.404, "CLOSED 2013", "ON TOP OF A RIDGE")])))
P("P6",
  m(0, v(WVOH, highlight=[WV_RED]), step("and across the river", highlight=["Ohio@neutral"], callouts=[
      call(-82.9, 40.5, "80%", "GENTLE LAND", color="teal"), call(-80.6, 38.4, "19%", "GENTLE LAND", color="red")])),
  document("McDowell County's own plan", "constrained by steep topography, limited amounts of flat land",
           "limited amounts of flat land", PLAN),
  m("and one more thing", v(near(-81.6, 37.45, 1.9), highlight=[MCD])))
P("P7",
  m(0, v(near(-81.5, 37.43, 0.14), places=[KIMBALL])),
  photo("So picture the choice", PH_LOGANHILL, "Logan, West Virginia, 1974"),
  ask=("Would you build down", "Down by the creek, or up the slope?"))
P("P8", photo(0, PH_BRADSHAW, "Coal cars and houses, Bradshaw, McDowell County, 1946"))

# ================================================================== 2. Coal Fills the Hollows
P("P9",
  m(0, v(CFV, highlight=[COAL5]), v(TIPV, at="Look at the southern", clear=True, places=[POCA]),
    step("In the 1870s, a", view=near(-81.34, 37.31, 0.35)), step("he sold some of", callouts=[call(-81.34, 37.35, "1¢", "A BUSHEL OF COAL", color="gold")])))
P("P10",
  film(0, 493, "Inside a Pocahontas mine, 1926"),
  film("it made excellent coke", 157, "Loaded coal cars at the tipple, 1926"),
  photo("the United States Navy", PH_FLEET, "The US Atlantic Fleet, 1907"),
  m("But in those years", v(near(-81.5, 37.4, 1.1), places=[POCA], callouts=[call(-81.75, 37.55, "NO RAILROAD", "IN THE 1870S")])))
P("P11",
  m(0, v(NWV, places=[POCA], routes=[route(POCA, NORFOLK, "Norfolk and Western", mode="line", seconds=3.0, via=[
      (-81.2186, 37.2622), (-80.72, 37.33), (-80.43, 37.13), (-79.94, 37.27), (-79.14, 37.41), (-78.39, 37.30), (-77.40, 37.23)])]),
    step("rolled into the port", places=[NORFOLK])),
  film("Five years later its", 368, "Coal into Norfolk and Western cars, 1926"),
  m("and the line pushed", v(near(-81.48, 37.4, 0.62), routes=[creek("elkhorn", "Down Elkhorn Creek", "red")], places=[NORTHFORK]),
    step("Watch the map, because", places=[KEYSTONE, KIMBALL]), step("appear wherever the tracks", places=[WELCH, GARY])),
  year=1883)
P("P12",
  photo(0, PH_COHOUSES, "Company houses at Welch, 1946", from_map=[-81.5847, 37.4333]),
  film("the store, and many", 252, "A company store, 1926"),
  chart("By 1922, almost eighty", "Miners living in company houses, 1922", "%", [["West Virginia", 80], ["Illinois", 10]], EWV,
        reveal=["In Illinois, it was"]))
P("P13",
  m(0, v(ATLV, arrows=[arrow((-86.8, 33.5), (-81.6, 37.4), label="The South")]),
    step("others came from Italy,", arrows=[
        arrow((12.5, 41.9), (-81.6, 37.4), "blue", "Italy"), arrow((19.0, 47.5), (-81.6, 37.4), "accent", "Hungary", 0.28),
        arrow((21.0, 52.2), (-81.6, 37.4), "alt", "Poland", 0.36)])),
  photo("and in 1907 the", PH_TIPPLECREW, "A tipple crew, Macdonald, West Virginia, 1908"),
  chart("a third of the", "Miners of the Pocahontas coalfield, 1923", "%", [["Black miners", 33], ["Born abroad", 20]],
        "US Coal Commission, via e-WV", reveal=["and a fifth had"]))
P("P14",
  m(0, v(MCDV, highlight=[MCD], callouts=[call(-81.65, 37.4, "18,747", "PEOPLE IN 1900")]),
    step("by 1930 it had", clear=True, highlight=[MCD], callouts=[call(-81.65, 37.4, "90,479", "PEOPLE IN 1930", count_from=18747)]),
    step("and in 1950 it", clear=True, highlight=[MCD],
         callouts=[call(-81.65, 37.4, "98,887", "PEOPLE IN 1950", count_from=90479, color="gold")])),
  photo("On Saturday nights, miners", PH_LUNCH, "Welch, August 1946"))
P("P15",
  photo(0, PH_BOYS, "Drivers and mules, Gary mine, West Virginia, 1908"),
  m("farther north, killed three", v(WVV, places=[MONONGAH]),
    step("three hundred and sixty-one", callouts=[call(-80.2, 38.75, "361", "MINERS KILLED", color="red")])),
  stat("and in 1925, the", "686 DEATHS", "in West Virginia's mines in 1925, the worst year of all", WVM))
P("P16",
  m(0, v(near(-82.05, 37.62, 0.9), highlight=[MIN], places=[MATEWAN])),
  photo("private detectives came to", PH_MATEWAN, "Matewan, between the river and the ridges", from_map=[-82.1664, 37.6231]),
  photo("and the police chief,", PH_HATFIELD, "Sid Hatfield, about 1920"),
  stat("and ten people died:", "10 DEAD", "Seven detectives, two miners and the mayor. Matewan, May 19, 1920", EWV), year=1920)
P("P17",
  m(0, v(near(-81.5847, 37.4333, 0.24), places=[WELCH], callouts=[
      call(-81.5847, 37.395, "1921", "SHOT ON THE COURTHOUSE STEPS", color="red")])),
  m("Thousands of armed miners", v(BLAIRV, places=[BLAIR, LOGAN], arrows=[
      arrow((-81.577, 38.246), (-81.83, 37.89), label="The miners' march, 1921")])),
  photo("The National Park Service", PH_SURRENDER, "A union miner hands over his bullets, 1921"),
  photo("and it ended only", PH_TROOPS, "Federal troops at Blair, 1921"))
P("P18",
  photo(0, PH_MINER, "Coal miner, Wyoming County, 1946"),
  photo("and by 1950 the", PH_MOHEGAN, "Company houses, Mohegan, McDowell County, 1946"))

# ================================================================== 3. The Machines
P("P19",
  m(0, v(near(-82.0, 38.6, 18.0), highlight=[WV_RED]),
    step("that became known as", callouts=[call(-76.2, 37.0, "1950", "THE MECHANIZATION AGREEMENT", color="gold")])),
  photo("Their president, John L.", PH_LEWIS, "John L. Lewis speaks to the miners' union, 1938"),
  photo("and the miners who", PH_MANTRIP, "Miners ride into the mountain, Gary, 1946"), year=1950)
P("P20",
  photo(0, PH_MACHINE, "A machine that dug and loaded coal, Gary, 1908", crop=(0.02, 0.03, 0.98, 0.97)),
  film("work that had once", 462, "Loading coal by hand, 1926"),
  stat("more than half of", "MORE THAN HALF", "of West Virginia's miners lost their jobs during the 1950s", EWV),
  photo("Black miners were the", PH_GARYHOUSES, "Housing for Black miners, Gary, 1946"))
P("P21", {"type": "chart", "at": 0, "chart": {
    "type": "line", "title": "Fewer miners, more coal", "unit": "coal miners", "data": JOBS, "highlight": 0,
    "reveal": ["Yet in 1997, those"], "second": {"unit": "million tons of coal", "data": TONS, "highlight": 4},
    "source": "WV Office of Miners' Health, Safety and Training; US Bureau of Mines; MSHA; e-WV"}})
P("P22",
  m(0, v(near(-81.6, 37.42, 0.75), places=[WELCH])),
  stat("They had fifteen children,", "MAY 29, 1961", "Welch: the first food stamps of the new federal program", EWV),
  photo("President Kennedy had ordered", PH_JFK, "President John F. Kennedy", crop=(0, 0.38, 1, 0.88)), year=1961)
P("P23",
  m(0, v(NORTHV, highlight=[WV_RED], arrows=[arrow((-81.2, 38.9), (-82.3, 41.0), label="Out of the state")]),
    step("West Virginia lost about", callouts=[call(-77.6, 38.25, "−261,315", "PEOPLE, 1950-1970", color="red")])),
  m("and McDowell County lost", v(near(-81.6, 37.45, 1.6), highlight=[MCD],
                                  callouts=[call(-81.65, 37.4, "50,666", "PEOPLE IN 1970", count_from=98887, color="red")])))
P("P24",
  photo(0, PH_BLAST, "A mountaintop mine blast, Eunice, West Virginia, 2004"),
  m("and pushed the rock", v(near(-81.7, 38.0, 2.6), places=[HOBET])),
  satm("In 1984 it is", {"view": near(-81.92, 38.095, 0.3), "compare": HOBET_WIPE},
       text="The Hobet mine from orbit"))
P("P25",
  m(0, v(APPV, highlight=[WV_RED], places=[APPAL_L]), step("about twenty-three hundred square", callouts=[
      call(-78.0, 36.2, "2,300 SQ MI", "CLEARED FOR COAL SINCE THE 1970S", color="red")])),
  stat("That is seven percent", "7%", "of Central Appalachia, mapped from satellite images", "Pericak et al., 2018"))
P("P26",
  satm(0, v(near(-81.93, 38.1, 0.24), date=SU, places=[HOBET])),
  satm("McDowell County put a", v(near(-81.5427, 37.4037, 0.08), date=SU, places=[MVHS])),
  stat("only seven percent of", "7%", "of surface-mine permit land was meant for homes, businesses or public services",
       "Associated Press, 2010"))
P("P27",
  photo(0, PH_MINE15, "A coal mine at Welch, 2015"),
  stat("with around thirteen thousand", "13,342", "coal mining jobs in West Virginia, 2025", "US Energy Information Administration"),
  photo("but most of the", PH_KIMBALL, "Kimball, McDowell County, 2015"))
P("P28", photo(0, PH_WASHHOUSE, "Miners ready for work, Gary, 1946"),
  ask=("Would you have fought", "Save every job, or better pay for fewer?"))
P("P29",
  photo(0, PH_BUS, "The bus station, Welch, 1946"),
  photo("and for that, we", PH_ELKROW, "Elkhorn, McDowell County, 2015"))

# ================================================================== 4. Who Owns the Hills
P("P30",
  m(0, v(CFV, highlight=[COAL5]),
    step("agents for out-of-state land,", callouts=[call(-81.75, 37.6, "COAL + TIMBER", "RIGHTS BOUGHT UP", color="gold")])),
  photo("and many families were", PH_TYPHOUSE, "A house at Welch, 1946"))
P("P31",
  m(0, v(WVV, highlight=[WV_RED])),
  stat("Two dozen out-of-state companies,", "1/3", "of West Virginia's private land: owned by two dozen out-of-state companies",
       "Tom Miller, 1974, cited in " + WVC),
  m("and not one of", v(near(-79.5, 39.6, 12.0), highlight=[WV_RED],
                        callouts=[call(-80.6, 38.7, "0 OF 10", "TOP OWNERS BASED IN THE STATE", color="red")])), year=1974)
P("P32",
  m(0, v(near(-82.4, 37.4, 11.0), places=[APPAL_L])),
  stat("outsiders owned nearly three", "80%", "of the minerals in the sampled counties: owned by outsiders",
       "Appalachian Land Ownership Task Force, 1981"),
  stat("and most of the", "UNDER 25¢", "an acre: the yearly property tax most mineral owners paid",
       "Appalachian Land Ownership Task Force, 1981"),
  photo("The study found that", PH_LOGANRAIL, "Miners' homes near Logan, 1974"))
P("P33",
  m(0, v(WVV, highlight=[WV_RED]), v(near(-81.75, 37.6, 2.1), at="but look at the", clear=True, highlight=[COAL5]),
    step("In Wyoming County, the", clear=True, highlight=[WYO], callouts=[call(-81.52, 37.62, "76%", "TOP 10 OWNERS")]),
    step("In McDowell they held", highlight=[MCD], callouts=[call(-81.65, 37.36, "63%", "TOP 10 OWNERS")]),
    step("and in Logan, sixty-one.", highlight=[LOG], callouts=[call(-81.93, 37.86, "61%", "TOP 10 OWNERS")]),
    text="Share of all private land, 2013"))
P("P34",
  photo(0, PH_GRANDVIEW, "Forest above the New River, 2023"),
  stat("The largest one, from", "500,366 ACRES", "owned by one timber investment fund, in 31 of 55 counties", WVC))
P("P35",
  m(0, v(OWNV, highlight=[MCD])),
  document("Right after the steep", "constrained by steep topography, limited amounts of flat land, concentrated private "
           "landownership by large land holding and railroad companies", "concentrated private landownership", PLAN),
  m("When the county surveyed", v(near(-81.7, 37.33, 1.65), highlight=[MCD], places=[WELCH])),
  photo("and sell some of", PH_OLDMINE, "An old mining complex, Keystone, 2015"))
P("P36",
  satm(0, v(near(-81.62, 37.36, 0.12), date=SU), v(near(-81.605, 37.35, 0.22), at="has held a mountain", date=SU),
       v(near(-81.585, 37.425, 0.16), at="should it have to", date=SU), v(near(-81.65, 37.39, 0.28), at="or is it their", date=SU)),
  ask=("If a company has", "Make them sell, or their land, their call?"))
P("P37",
  m(0, v(near(-81.5, 37.4, 0.5), places=[WELCH, KEYSTONE]),
    step("What is left is", view=near(-81.5, 37.42, 0.3)), step("and that is exactly", routes=[creek("elkhorn", "Elkhorn Creek")])))

# ================================================================== 5. When the Water Comes
P("P38",
  m(0, v(near(-81.55, 37.47, 1.5), highlight=[MCD])),
  {"type": "profile", "at": "and this time, let", "profile": SLICE_RAIN},
  m("When planners rated the", v(near(-81.6, 37.4, 0.95), places=[WELCH, KEYSTONE, GARY, KIMBALL]),
    step("they marked every one", callouts=[call(-81.72, 37.28, "HIGH", "FLOOD RISK, EVERY TOWN BUT ONE", color="blue")])))
P("P39",
  m(0, v(BUFV, places=[SAUNDERS, MANWV], highlight=[LOG]),
    step("A hundred and thirty-two", routes=[creek("buffalo", "132 million gallons", seconds=4.0)])),
  photo("and in three hours", PH_BUFFALO, "Buffalo Creek, two years after the flood, 1974"),
  stat("One hundred and twenty-five", "125 DEAD", "4,000 of the 5,000 people along the creek lost their homes", EWV), year=1972)
P("P40",
  photo(0, PH_SLAGFIRE, "Mine waste above company houses, Hutchinson, 1974"),
  m("Investigators blamed the way", v(near(-81.69, 37.796, 0.14), places=[SAUNDERS])),
  satm("Some families rebuilt on", v(near(-81.71, 37.787, 0.1), date=SU), text="Upper Buffalo Creek today"))
P("P41",
  m(0, v(near(-80.5, 37.95, 2.7), places=[WSS]),
    step("more than eight inches", callouts=[call(-80.3, 37.6, "8.29 IN", "OF RAIN IN ONE DAY", color="blue")])),
  photo("twice the old record,", PH_FLOODHOME, "Greenbrier County, June 26, 2016"))
P("P42",
  m(0, v(near(-81.62, 37.45, 0.6), places=[WELCH]), step("the Tug Fork rose", routes=[creek("tug", "Tug Fork")])),
  photo("level with the highest", PH_WELCH25, "The National Guard clears Welch, February 18, 2025", from_map=[-81.5847, 37.4333]),
  year=2025)
P("P43",
  photo(0, PH_COALWOOD1, "Coalwood after the flood of May 2002"),
  photo("Rebuild on the same", PH_COALWOOD2, "Coalwood, May 2002"),
  m("But the strangest part", v(WVV, highlight=[WV_RED],
                                callouts=[call(-80.6, 38.7, "+22,451", "NET MOVE-INS, 2020-25", color="teal")])))

# ================================================================== 6. The Quiet Emptying
P("P44",
  m(0, v(NORTHV, highlight=[WV_RED]),
    step("families from the coalfields", arrows=[arrow((-81.6, 37.6), (-81.55, 40.95), label="The hillbilly highways", bend=0.12),
                                                 arrow((-81.8, 37.7), (-82.95, 42.2), "accent", bend=0.1)]),
    step("to places like Akron,", places=[AKRON, CLEVELAND, DETROIT])))
P("P45",
  chart(0, "West Virginia, people (census)", "", [["1970", 1744237], ["1980", 1949644], ["1990", 1793477]], CEN,
        reveal=["and for a while", "and in ten years"], highlight=2),
  photo("In 1986, U.S. Steel", PH_GARYCARS, "Coal cars at Gary, 1946", now={
      "lon": -81.5364, "lat": 37.3614, "span": 0.1, "at": "tore down some of", "label": "GARY", "then": "1946"}))
P("P46",
  m(0, v(near(-81.6, 37.39, 0.42), places=[COALWOOD, WELCH, GARY]),
    step("it is where Homer", callouts=[call(-81.62, 37.355, "OCTOBER SKY", "THE TRUE STORY STARTED HERE", color="gold")])), year=1986)
P("P47",
  m(0, v(WVV, highlight=[WV_RED]),
    step("about twenty-two thousand more", callouts=[call(-80.6, 38.7, "+22,451", "MOVED IN, NET, 2020-25", color="teal")]),
    step("because about a hundred", clear=True, highlight=[WV_RED], callouts=[call(-82.6, 39.9, "132,923", "DEATHS, 2020-25", color="red")]),
    step("and only eighty-five thousand", callouts=[call(-78.6, 37.6, "85,003", "BIRTHS, 2020-25", color="teal")])))
P("P48",
  photo(0, PH_KEYRAIL, "Keystone, 2015"),
  m("Half of the people", v(NEV, highlight=[WV_RED], callouts=[call(-80.2, 36.9, "43.0", "MEDIAN AGE, 2024", color="red")]),
    step("and only three states", highlight=["Maine@blue", "Vermont@blue", "New Hampshire@blue"])),
  stat("West Virginia now has", "65+ > UNDER 18", "More older adults than children, one of 11 such states", CEN + ", 2025"))
P("P49",
  stat(0, "81.9", "overdose deaths per 100,000 people in 2023, the highest rate of any state",
       "CDC, National Center for Health Statistics", "It fell sharply the year after"),
  m("And fewer than fifty-four", v(near(-80.6, 38.8, 9.0), highlight=[WV_RED],
                                   callouts=[call(-80.6, 38.7, "53.8%", "WORK OR LOOK FOR WORK", color="gold")])))
P("P50",
  m(0, v(WVV, highlight=["file:change_half.geojson@red", "file:change_lost.geojson@alt", "file:change_grew.geojson@blue"]),
    step("In the far east,", places=[WASHINGTON], callouts=[call(-78.6, 40.1, "4.6×", "BERKELEY COUNTY SINCE 1950", color="blue")]),
    text="Population change, 1950 to 2025"),
  photo("has more than four", PH_MARTINSBURG, "Martinsburg, Berkeley County, 2022", from_map=[-77.9956, 39.4536]),
  m("In the south, McDowell", v(CFV, highlight=[MCD], callouts=[call(-81.65, 37.36, "−83%", "McDOWELL", color="red")]),
    step("Logan sixty-one, and", highlight=[LOG], callouts=[call(-81.93, 37.86, "−61%", "LOGAN", color="red")]),
    step("Mingo fifty-five.", highlight=[MIN], callouts=[call(-82.2, 37.72, "−55%", "MINGO", color="red")])),
  stat("Forty of the state's", "40 OF 55", "counties have fewer people today than in 1950", CEN))
P("P51",
  stat(0, "$12,000", "for remote workers who move to West Virginia (Ascend West Virginia)", "NPR, July 2026"),
  m("and by the summer", v(WVV, highlight=[WV_RED], callouts=[call(-80.6, 38.7, "~1,500", "PEOPLE BROUGHT IN SINCE 2021", color="teal")]),
    step("deaths outnumbered births by", clear=True, highlight=[WV_RED],
         callouts=[call(-80.6, 38.7, "−47,920", "BIRTHS MINUS DEATHS, 2020-25", color="red")])))
P("P52", photo(0, PH_BRIDGE2, "The New River Gorge Bridge"), ask=("would you take the", "Take the money and move, or stay put?"))

# ================================================================== 7. The Gorge
P("P53",
  m(0, v(GORGEV, places=[BRIDGE, THURMOND], highlight=[FAY])),
  {"type": "terrain3d", "at": "and the same steep", "terrain3d": {
      "center": [-81.07, 38.03], "size_km": 14, "exaggerate": 2.0, "heading_deg": 150, "orbit_deg": 28, "tilt_deg": 36,
      "title": "The New River Gorge", "marks": [{"text": "New River Gorge Bridge", "where": [-81.0833, 38.0683]}]}},
  photo("and in December 2020", PH_BRIDGE, "The New River Gorge Bridge, April 2024"))
P("P54",
  photo(0, PH_RAFTS, "Rafts on the New River, 2008"),
  photo("and between them stand", PH_THURMOND, "Thurmond, an old coal town in the gorge, 2026"),
  stat("In 2025 the park", "1.96 MILLION", "visits to the New River Gorge in 2025, a record", "National Park Service"),
  m("That is more visits", v(WVV, highlight=[WV_RED], callouts=[call(-80.6, 38.7, "1.77M", "PEOPLE IN THE WHOLE STATE")])))
P("P55",
  m(0, v(near(-81.8, 37.6, 2.5), highlight=[COAL5])),
  stat("In 2024, riders bought", "93,830", "Hatfield-McCoy Trails permits in 2024", "Hatfield-McCoy Trails Authority"),
  m("which run through McDowell", v(near(-81.75, 37.55, 1.8), highlight=[MCD], places=[WELCH])),
  photo("Visitors love the very", PH_GRANDVIEW, "Grandview, New River Gorge, 2023"))

# ================================================================== Ending: The Same Two Ridges
P("P56",
  m(0, v(WVV, highlight=[WV_RED])),
  m("The ground left no", v(near(-81.455, 37.413, 0.28), places=[KEYSTONE])),
  photo("The machines took the", PH_MANTRIP, "Gary, 1946"),
  m("and the water kept", v(near(-81.52, 37.42, 0.3), routes=[creek("elkhorn", "Elkhorn Creek")], places=[WELCH])),
  photo("Then the young left", PH_ELKROW, "Elkhorn, 2015"))
P("P57",
  m(0, v(near(-81.5847, 37.4333, 0.2), places=[WELCH])),
  photo("stood on a street", PH_WELCH46, "Welch, Saturday, August 24, 1946. Photo: Russell Lee", from_map=[-81.5847, 37.4333]), year=1946)
P("P58",
  satm(0, v(near(-81.5847, 37.4345, 0.08), date=SU), text="Welch today"),
  m("and the two steep", v(near(-81.58, 37.435, 0.13), places=[WELCH])))
P("P59", photo(0, PH_KEY52, "Keystone, West Virginia"), ask=("if good jobs came", "Would people come back?"))
P("P60",
  m(0, v(MIV, highlight=["Michigan@red"]),
    step("And every Sunday, we", clear=True, view=near(-92.0, 42.0, 55.0), highlight=["Michigan@red", WV_RED])))
