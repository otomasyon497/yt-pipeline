"""STAGE 2 of northern-pennsylvania: hand-placed shots per paragraph key (visuals.md lists the pictures and what they show).

Imported by build_script.py. Every shot shows what is being said at that moment; a picture from another year or place says so
in its caption. Lines start AND end inside the frame (line(..., on=VIEW)); framed prints get their words beside them.
Layers: geo/make_regions.py; lines: geo/make_lines.py; numbers: data/*.py.
"""
import csv
import json
import math
from pathlib import Path

from shapely.geometry import LineString, box

from helpers import P, chart, m, near, photo, place, stat, step, v  # noqa: F401

HERE = Path(__file__).parent

# ------------------------------------------------------------------ views
PAV = near(-77.6, 40.95, 6.6)        # Pennsylvania
NIGHT = near(-77.4, 41.0, 7.4)       # the state at night, Pittsburgh to Scranton
WILDS = near(-78.15, 41.45, 3.7)     # the twelve counties
RIDGES = near(-77.6, 40.75, 3.2)     # the ridges across the middle of the state
GORGE = near(-77.42, 41.55, 0.55)    # Pine Creek Gorge
OILV = near(-79.5, 41.62, 1.3)       # Titusville, Pithole, Oil City
PITH = near(-79.58, 41.525, 0.08)    # Pithole City
BRADV = near(-78.62, 41.88, 0.9)     # Bradford and its field
WMSPT = near(-77.25, 41.45, 2.0)     # Pine Creek and the West Branch down to Williamsport
POTV = near(-77.95, 41.62, 1.3)      # Potter County
AUSV = near(-78.09, 41.625, 0.1)     # Austin and the dam above it
YWCV = near(-77.72, 41.40, 0.6)      # Young Womans Creek
ANFV = near(-79.0, 41.6, 1.7)        # the Allegheny National Forest
USSIX = near(-78.1, 41.82, 2.7)      # US 6 across the top of the state
KZB = near(-78.588, 41.757, 0.06)    # Kinzua Bridge
KRES = near(-78.95, 41.95, 0.62)     # the Allegheny Reservoir
KDAM = near(-79.0, 41.84, 0.12)      # Kinzua Dam
DOWNR = near(-79.5, 41.15, 4.4)      # the Allegheny from the dam down to Pittsburgh
FORV = near(-79.2, 41.5, 0.9)        # Forest County
GASV = near(-77.25, 41.55, 1.9)      # Tioga and Lycoming
CSV = near(-77.823, 41.663, 0.06)    # Cherry Springs
SOUTH = (-78.15, 40.62)              # where the region's numbers stand: south of the twelve counties

REG = "file:region12.geojson@red"
REGN = "file:region12.geojson@neutral"
COUNTIES = "file:counties12.geojson@accent"
MDO = "file:md_over.geojson@blue"
FLAT, PUB = "file:flat.geojson@accent", "file:public.geojson@accent"
SFOR, ANF, SGL = "file:statefor.geojson@accent", "file:anf.geojson@accent", "file:gamelands.geojson@accent"
CAM, POT, FOR, TIO, LYC, MCK, WAR = (f"file:county_{n}.geojson@red" for n in
                                     ("cameron", "potter", "forest", "tioga", "lycoming", "mckean", "warren"))
LAN = "file:county_lancaster.geojson@blue"
TL = "file:tioga_lycoming.geojson@red"


def grey(h):
    return h.split("@")[0] + "@neutral"


# ------------------------------------------------------------------ photos (photo_probe 2026-12-18, visuals.md)
PH_AUS1 = "Austin Dam Disaster, on bank of Sinnemahoning Creek, (Pennsylvania) LCCN2014689757.jpg"
PH_AUSREF = "Austin. Stable Housing Refugees LCCN2014689754.jpg"
PH_AUSTRAIN = "RR train caught in flood, Austin LCCN2014689752.jpg"
PH_COSTELLO = "RR Station, Costello, After Flood LCCN2014689751.jpg"
PH_HARPER = "Harper's weekly (1865) (14785389603).jpg"
CROP_HARPER = (0.02, 0.53, 0.98, 0.985)   # the lower engraving only
PH_PITHMODEL = "Scale model of Pithole.jpg"
PH_USWELL = "UnitedStatesWell-PitholePA.jpg"
PH_PITHMAP = ("Map of Cornplanter Township. (with) Plan of Pithole Creek. (with) Siverlyville. Entered ... 1865 ... Southern District of "
              "New (IA dr map-of-cornplanter-township-with-plan-of-pithole-creek-with-siverlyvi-00604070).jpg")
PH_DRAKE = "The History of the Standard Oil Company Vol 1 - E. L. Drake.png"
PH_BOOM = "Susquehanna Log Boom 1898.JPG"
PH_MROW = "Millionaire's Row Historic District Apr 11.JPG"
PH_LOGDRIVE = "Pine Creek Log Drive.jpg"
PH_LOGDRIVE05 = "Little Pine Creek Log Drive 1905.jpg"
PH_GORGE = "Pine Creek Gorge (6299442065).jpg"
PH_GORGEOLD = "The gorge north from Harrison Park, Grand Canyon of Pa (66792).jpg"
PH_EMPORIUM = "Emporium, Pennsylvania Courthouse View.jpg"
PH_KZB1882 = ("Photocopied 1982 from Erie Railway Company files. ORIGINAL KINZUA VIADUCT, BEFORE 1900 RECONSTRUCTION - Erie Railway, "
              "Bradford Division, Bridge 27.66, Spanning Kinzua Creek HAER PA,42-MOJEW.V,1-27.tif")
PH_KZBOLD = "Kinzuabridge1.jpg"
PH_KZBDOWN = "Collapsed Kinzua Bridge.jpg"
PH_KZBWRECK = "Kinzua Bridge wreckage from valley.jpg"
PH_KZBSKY = "Glassed In End of Kinzua Bridge.jpg"
PH_KDAM1 = "Kinzua Dam water release 2013-09.jpg"
PH_KDAM2 = "Kinzua Dam, Warren County, Pennsylvania.jpg"
PH_KUP = "USACE Kinzua Dam upriver.jpg"
PH_KRES = "Allegheny Reservoir Pennsylvania.jpg"
PH_CORNPL = "Bass Otis, after F. Bartoli, Ki-On-Twog-Ky, or Cornplanter, 1837, NGA 160492.jpg"
PH_TREATY = "TreatyOfCanandaiguaCommemoration2023CouncilRockPlaque.jpg"
PH_ANFPAN = "092717-FS-Allegheny-JLP-005 (23501796048).jpg"
PH_ANF35 = "1935XXXX-FS-Allegheny-AWC-309628 (46117295571).jpg"
PH_ANF35B = "1935XXXX-FS-Allegheny-TCF-308678 (45393306834).jpg"
PH_CCC = "Civilian Conservation Corps - Pennsylvania - DPLA - abd445cab81b2c5f9d76ea5d4cd0382b.jpg"
PH_CCCCAMP = "Civilian Conservation Corps - Camps - Pennsylvania - DPLA - 60c48a09ed6b7926e71b21f101be45fe.jpg"
PH_MEADOW = "BeaverMeadowsAlleghenyForest.jpg"
PH_ELK = "Benzetteelk.jpg"
PH_NIGHT = "A night at Cherry Springs.jpg"
PH_OIL1864 = "Penn oil 1864.jpg"
PH_BRADWELL = "Oil Well -- Bradford Oil fields, oil metropolis of the world (69693).jpg"
PH_BRADRIG = "Standard drilling rig, Bradford Oil fields (72328).jpg"
PH_ROTHROCK = "Joseph T Rothrock.jpg"
PH_LOCO = "Colton Point Locomotive.jpg"
PH_COOK = "Cook Forest State Park Dense.jpg"
PH_SKYRIFT = "CSSP Sky Rift.jpg"


# ------------------------------------------------------------------ places (Wikipedia coordinates)
def pin(name, lon, lat, label=None):
    return place(name, lon, lat, label, "pin")


PITTSBURGH = place("Pittsburgh", -79.9959, 40.4406, "Pittsburgh", "city")
SCRANTON = place("Scranton", -75.6624, 41.4090, "Scranton", "city")
PHILLY = place("Philadelphia", -75.1652, 39.9526, "Philadelphia", "city")
HARRISBURG = place("Harrisburg", -76.8867, 40.2732, "Harrisburg", "capital")
ERIE = place("Erie", -80.0851, 42.1292, "Erie", "city")
TITUSVILLE = pin("Titusville", -79.6742, 41.6270)
DRAKE = pin("Drake Well", -79.6575, 41.6106)
PITHOLE = pin("Pithole", -79.5797, 41.5228)
OILCITY = place("Oil City", -79.7064, 41.4342, "Oil City", "city")
BRADFORD = place("Bradford", -78.6447, 41.9559, "Bradford", "city")
WILLIAMSPORT = place("Williamsport", -77.0011, 41.2412, "Williamsport", "city")
LOCKHAVEN = place("Lock Haven", -77.4470, 41.1370, "Lock Haven", "city")
AUSTIN = pin("Austin", -78.0894, 41.6328)
AUSDAM = pin("The dam", -78.0870, 41.6410)
LANCASTER = place("Lancaster", -76.3055, 40.0379, "Lancaster", "city")
EMPORIUM = pin("Emporium", -78.2353, 41.5115)
YWC = pin("Young Womans Creek", -77.690, 41.336)
WARREN = place("Warren", -79.1450, 41.8439, "Warren", "city")
KINZUADAM = pin("Kinzua Dam", -79.0042, 41.8390)
KINZUABR = pin("Kinzua Bridge", -78.5878, 41.7576)
BENEZETTE = pin("Benezette", -78.3858, 41.3128)
MARIENVILLE = pin("Marienville", -79.1240, 41.4689)
CHERRY = pin("Cherry Springs", -77.8236, 41.6627)
COUDERSPORT = pin("Coudersport", -78.0203, 41.7745)
WELLSBORO = pin("Wellsboro", -77.3006, 41.7487)
LHSP = pin("Leonard Harrison State Park", -77.4553, 41.6966)


def call(lon, lat, value, label=None, **kw):
    return {"where": [lon, lat], "value": value, **({"label": label} if label else {}), **kw}


def arrow(a, b, color="blue", label=None, bend=0.2):
    return {"from": list(a), "to": list(b), "color": color, "bend": bend, **({"label": label} if label else {})}


def satm(at, *steps, **kw):
    """A satellite map block (this script's maps are terrain by default)."""
    s = m(at, *steps, **kw)
    s["map"]["satellite"] = True
    return s


def document(at, text, highlight, source):
    return {"type": "document", "at": at, "document": {"text": text, "highlight": highlight, "source": source}}


LINES = json.loads((HERE / "geo" / "lines.json").read_text(encoding="utf-8"))


def line(name, label="", color="accent", seconds=3.0, pts=None, on=None):
    """on = the step's view: the line is cut INSIDE the frame, so both its start and its end show (user, 2026-12-18).
    Margins keep the ends clear of the locator inset (top right) and the scale bar (bottom left)."""
    q = pts or LINES[name]
    d = {"mode": "line", "label": label, "color": color, "seconds": seconds}
    if on:
        half = (on["span"] * 0.5 * 0.84, on["span"] * 0.5625 * math.cos(math.radians(on["lat"])) * 0.5 * 0.78)
        cut = LineString(q).intersection(box(on["lon"] - half[0], on["lat"] - half[1], on["lon"] + half[0], on["lat"] + half[1]))
        part = max(getattr(cut, "geoms", [cut]), key=lambda g: g.length)
        q = [[round(x, 4), round(y, 4)] for x, y in part.coords]
    return {"from": q[0], "via": q[1:-1], "to": q[-1], **d}


# ------------------------------------------------------------------ data for the charts (data/*.py, our own numbers)
POP = {r["county"]: r for r in csv.DictReader(open(HERE / "data" / "population.tsv", encoding="utf-8"), delimiter="\t")}
TWELVE = ("Cameron", "Clarion", "Clearfield", "Clinton", "Elk", "Forest", "Jefferson", "Lycoming", "McKean", "Potter", "Tioga", "Warren")
YEARS = ("1900", "1910", "1920", "1930", "1940", "1950", "1960", "1970", "1980", "1990", "2000", "2010", "2020", "2025")
POPLINE = [[y, sum(int(POP[c][y]) for c in TWELVE)] for y in ("1900", "1910", "1930", "1950", "1970", "1980", "2000", "2010", "2020", "2025")]
FORESTLINE = [[y, int(POP["Forest"][y])] for y in ("1900", "1920", "1940", "1960", "1980", "2000", "2010", "2020", "2025")]
WELLS = [["2008", 61], ["2009", 213], ["2010", 557], ["2011", 757], ["2012", 387], ["2013", 234], ["2014", 195], ["2015", 131],
         ["2016", 84], ["2017", 118]]  # data/count_wells.py, PA DEP SPUD report (2026-12-18)

# ================================================================== Hook
P("P0",
  m(0, {"view": PAV, "highlight": ["Pennsylvania@neutral"], "callouts": [call(-77.6, 39.35, "x2", "PEOPLE SINCE 1900")]},
    step("but its wild northern", clear=True, view=PAV, highlight=["Pennsylvania@neutral", REG],
         callouts=[call(-78.15, 42.45, "FEWER", "THAN IN 1900", color="red")]),
    step("Look at northern Pennsylvania", clear=True, view=NIGHT, layer="night", highlight=[]),
    step("between the glow of", layer="night", places=[PITTSBURGH]),
    step("and the lights of", layer="night", places=[PITTSBURGH, SCRANTON]),
    step("a dark block", layer="night", highlight=[REG]),
    step("bigger than Maryland", layer="night", highlight=[REG, MDO],
         callouts=[call(-78.15, 39.9, "MARYLAND", "AT THE SAME SCALE", color="blue")]),
    step("So why does almost", layer="night", highlight=[REG], places=[PHILLY, PITTSBURGH]), cut=False))
P("P1",
  photo(0, PH_USWELL, "The United States Well at Pithole, 1865"),
  photo("and where lumber money", PH_MROW, "Millionaires' Row, Williamsport"),
  photo("a boom town that", PH_PITHMODEL, "A model of Pithole as it stood in 1865"),
  photo("a dam that broke", PH_AUS1, "Austin, Pennsylvania, after the dam broke, 1911"),
  m("and a county where", v(FORV, highlight=[FOR], places=[MARIENVILLE])),
  m("Follow the dark band", v(NIGHT, layer="night", highlight=[REG]),
    step("because the first reason", clear=True, view=WILDS, highlight=[REG])))

# ================================================================== 1. A Plateau Cut Into Pieces
P("P2",
  m(0, v(RIDGES, places=[HARRISBURG]),
    step("North of those ridges", clear=True, view=WILDS, highlight=[REGN]),
    step("It is a high plateau", callouts=[call(*SOUTH, "1,670 FT", "TYPICAL HEIGHT ABOVE THE SEA", color="gold")]),
    step("and for millions of", clear=True, view=near(-78.0, 41.45, 0.9))))
P("P3",
  {"type": "terrain3d", "at": 0, "terrain3d": {
      "center": [-77.43, 41.60], "size_km": 30, "exaggerate": 1.8, "heading_deg": 190, "orbit_deg": 24, "tilt_deg": 40,
      "title": "Pine Creek Gorge"}},
  m("Pine Creek has cut", v(near(-77.38, 41.47, 0.95), routes=[line("pinecreek", "Pine Creek", "blue", 3.0, on=near(-77.38, 41.47, 0.95))],
                            places=[LHSP])),
  photo("People in the state", PH_GORGE, "Pine Creek Gorge, Tioga County"))
P("P4",
  m(0, v(WILDS, highlight=[REGN]),
    step("Across the twelve counties", clear=True, highlight=[REGN, FLAT],
         callouts=[call(*SOUTH, "40%", "GENTLE ENOUGH TO CALL FLAT", color="gold")]),
    step("In Potter and Cameron", clear=True, view=POTV, highlight=[grey(POT), grey(CAM), "file:flat.geojson@accent"],
         callouts=[call(-77.95, 41.05, "24%", "POTTER AND CAMERON", color="gold")]),
    step("In Lancaster County, the", clear=True, view=PAV, highlight=[REGN, LAN], places=[LANCASTER],
         callouts=[call(-76.3, 39.55, "83%", "LANCASTER COUNTY", color="blue")])))
P("P4b",
  m(0, v(PAV, highlight=["Pennsylvania@neutral", REG],
         callouts=[call(-78.15, 42.45, "23%", "OF THE LAND", color="red")]),
    step("yet fewer than four", callouts=[call(-78.15, 42.45, "23%", "OF THE LAND", color="red"),
                                          call(-77.6, 39.35, "3.7%", "OF THE PEOPLE", color="white")])),
  stat("That works out to", "47 vs 365", "people per square mile: the twelve counties vs the rest of Pennsylvania",
       "Our calculation: US Census Bureau, 2025 estimates and land areas"))
P("P5",
  satm(0, v(near(-78.235, 41.512, 0.09), date="2025-06-01/2025-09-15", places=[EMPORIUM])),
  photo("with the forest climbing", PH_EMPORIUM, "Emporium, Cameron County"))
P("P5b",
  photo(0, PH_ANFPAN, "The Allegheny National Forest"))
P("P6",
  m(0, v(WILDS, highlight=[REGN]),
    step("It did not keep", clear=True, view=near(-79.1, 41.6, 2.3), places=[TITUSVILLE, BRADFORD])))

# ================================================================== 2. Oil Came First, and Left First
P("P7",
  photo(0, PH_DRAKE, "Edwin Drake", year=1859),
  m("at Titusville, on the", v(OILV, places=[TITUSVILLE, DRAKE, OILCITY])),
  photo("Within a few years", PH_OIL1864, "Oil wells in Pennsylvania, 1864"))
P("P7b",
  photo(0, PH_USWELL, "A gusher at Pithole: the United States Well, 1865",
        now={"lon": -79.5797, "lat": 41.5228, "span": 0.08, "at": "started gushing six", "then": "1865", "label": "PITHOLE"}))
P("P8",
  photo(0, PH_PITHMODEL, "A model of Pithole as it stood in 1865"),
  stat("and by the count", "15,000", "people at Pithole in 1865, by the historical marker's count",
       "Pennsylvania Historical and Museum Commission marker"))
P("P8b",
  photo(0, PH_HARPER, "Oil country in Harper's Weekly, 1865", CROP_HARPER),
  m("one of the first", v(near(-79.6, 41.5, 0.3), places=[PITHOLE],
                          callouts=[call(-79.6, 41.43, "5 MILES", "OF PIPE TO THE RAILROAD, 1865", color="gold")])))
P("P9",
  stat(0, "4,000", "people left at Pithole by January 1866", "Pennsylvania Historical and Museum Commission"),
  stat("By 1870 the census", "280", "people at Pithole in the census of 1870", "Pithole City historical marker (PHMC)"),
  stat("In 1878, the county", "$4.37", "what the county paid for what was left of Pithole City, 1878",
       "Pithole City historical marker (PHMC)"))
P("P10",
  m(0, v(BRADV, highlight=[MCK], places=[BRADFORD])),
  photo("In 1881, the oil", PH_BRADWELL, "The Bradford field, 'oil metropolis of the world'"),
  stat("anywhere on Earth", "~75%", "of the world's oil came from the Bradford field in 1881",
       "American Oil & Gas Historical Society"))
P("P10b",
  photo(0, PH_BRADRIG, "A drilling rig in the Bradford field"),
  m("they were already moving", v(near(-79.6, 41.7, 3.2), places=[BRADFORD, TITUSVILLE],
                                  arrows=[arrow((-79.2, 41.75), (-80.7, 41.5), color="accent", label="NEW FIELDS")])))
P("P11",
  photo(0, PH_PITHMAP, "Pithole Creek on the map of 1865"))
P("P12",
  m(0, v(WILDS, highlight=[REGN]),
    step("And the next thing", clear=True, view=near(-77.9, 41.5, 1.6))))

# ================================================================== 3. The Trees, and the Town Under the Dam
P("P13",
  satm(0, v(near(-77.8, 41.55, 1.2), date="2025-06-01/2025-09-15")),
  photo("Up here, the woods", PH_COOK, "Old white pine and hemlock, Cook Forest State Park"))
P("P14",
  photo(0, PH_LOGDRIVE, "A log drive on Pine Creek"),
  m("to the West Branch", v(WMSPT, places=[WILLIAMSPORT, LOCKHAVEN],
                            routes=[line("pinecreek", "Pine Creek", "blue", 2.6, on=WMSPT),
                                    line("wbsusq", "West Branch Susquehanna", "blue", 2.2, on=WMSPT)])))
P("P14b",
  photo(0, PH_BOOM, "The Susquehanna Boom at Williamsport, 1898", year=1898),
  photo("It could hold three", PH_LOGDRIVE05, "A log drive on Little Pine Creek, 1905"))
P("P15",
  m(0, v(near(-77.01, 41.245, 0.12), places=[WILLIAMSPORT])),
  photo("Williamsport's lumbermen built a", PH_MROW, "Millionaires' Row, West Fourth Street, Williamsport", from_map=[-77.0211, 41.2410]))
P("P16",
  photo(0, PH_LOCO, "A logging locomotive, Colton Point State Park"),
  photo("People called the stripped", PH_ANF35B, "Cut-over hills in the Allegheny country, 1935"),
  chart("Look at the population", "People in the twelve counties", "people", POPLINE, "US Census Bureau; our sum of the twelve counties",
        highlight=1, kind="line"))
P("P16b",
  stat(0, "AUG 6, 1925", "the last log through the mill at Laquin", "Barclay Mountain history (Joyce M. Tice collection)"))
P("P17",
  m(0, v(POTV, highlight=[POT], places=[AUSTIN, COUDERSPORT])),
  satm("In 1909, the mill's", v(AUSV, date="2025-06-01/2025-09-15", places=[AUSTIN, AUSDAM])))
P("P18",
  stat(0, "SEPT 30, 1911", "a sunny Saturday: the reservoir full to within half an inch of the top",
       "Association of State Dam Safety Officials; NWS State College"))
P("P19",
  photo(0, PH_AUS1, "Austin after the dam broke, September 1911", year=1911),
  photo("and the village of", PH_COSTELLO, "The railroad station at Costello, after the flood"))
P("P20",
  stat(0, "482", "people in Austin in the 2020 census", "US Census Bureau, 2020"))
P("P21",
  photo(0, PH_AUSREF, "Austin, 1911: the flood's refugees"))
P("P22",
  photo(0, PH_ANF35, "The cut-over country, Allegheny National Forest, 1935"),
  m("Which raised a strange", v(WILDS, highlight=[REG])))

# ================================================================== 4. The State Bought What Was Left
P("P23",
  m(0, v(WILDS, highlight=[REGN])),
  photo("put a botanist named", PH_ROTHROCK, "Joseph Rothrock"),
  m("Two years later, the", v(WILDS, highlight=[REGN, SFOR])))
P("P23b",
  m(0, v(WILDS, highlight=[REGN, SFOR],
         callouts=[call(*SOUTH, "1 MILLION", "ACRES OF STATE FOREST BY 1913", color="gold")])))
P("P24",
  m(0, v(YWCV, places=[YWC], highlight=["file:statefor.geojson@accent"],
         callouts=[call(-77.72, 41.18, "1898", "THE FIRST STATE PURCHASE", color="gold")])),
  m("After that the state", v(WILDS, highlight=[REGN, SFOR])))
P("P25",
  m(0, v(ANFV, highlight=["file:anf.geojson@red"], places=[WARREN],
         callouts=[call(-79.0, 41.08, "1923", "ALLEGHENY NATIONAL FOREST", color="red")])),
  photo("Local people had a", PH_ANF35, "The Allegheny National Forest, 1935", year=1935))
P("P26",
  photo(0, PH_CCC, "The Civilian Conservation Corps in Pennsylvania"),
  photo("built thousands of miles", PH_CCCCAMP, "A CCC camp in Pennsylvania"))
P("P26b",
  m(0, v(near(-78.15, 41.45, 0.7), highlight=[CAM], places=[EMPORIUM],
         callouts=[call(-78.15, 41.2, "OCT 19, 1938", "THE PEPPER HILL FIRE", color="red")])),
  stat("Eight young men died", "8", "CCC firefighters killed on Pepper Hill, October 19, 1938",
       "NWCG / Wildland Fire Lessons Learned Center"))
P("P27",
  m(0, v(WILDS, highlight=[REGN]),
    step("Today, a third of", clear=True, highlight=[REGN, PUB], callouts=[call(*SOUTH, "34%", "BELONGS TO THE PUBLIC", color="gold")]),
    step("as state forest, national", clear=True, highlight=[REGN, SFOR]),
    step("national forest and state", clear=True, highlight=[REGN, SFOR, ANF]),
    step("and state game lands", clear=True, highlight=[REGN, SFOR, ANF, SGL]),
    step("In Cameron County, it", clear=True, view=near(-78.2, 41.42, 0.75), highlight=[grey(CAM), PUB],
         callouts=[call(-78.2, 41.2, "60%", "OF CAMERON COUNTY", color="gold")])))
P("P28",
  photo(0, PH_MEADOW, "Beaver Meadows, Allegheny National Forest"),
  stat("so in 1913 the", "50 ELK", "brought by train from Yellowstone, 1913", "Pennsylvania Game Commission"),
  m("and their descendants, more", v(near(-78.386, 41.313, 0.15), places=[BENEZETTE],
                                    callouts=[call(-78.386, 41.27, "1,342", "ELK IN THE 2025 COUNT", color="gold")])),
  photo("now graze in the", PH_ELK, "Elk at Benezette", from_map=[-78.3858, 41.3128]))
P("P29",
  m(0, v(near(-78.2, 41.42, 0.75), highlight=[PUB], places=[EMPORIUM, BENEZETTE])))
P("P30",
  photo(0, PH_ANF35B, "The forest the CCC planted, 1935"))
P("P30b",
  m(0, v(PAV, highlight=["Pennsylvania@neutral", REG], places=[HARRISBURG, PITTSBURGH, PHILLY])))

# ================================================================== 5. The Road Went South, the River Was Dammed
P("P31",
  m(0, v(PAV, highlight=["Pennsylvania@neutral"]),
    step("In 1970, Pennsylvania finished", routes=[line("i80", "Interstate 80", "red", 3.6, on=PAV)],
         callouts=[call(-77.6, 39.35, "313 MILES", "FINISHED IN 1970", color="red")]),
    step("along the southern edge", highlight=["Pennsylvania@neutral", REG], routes=[line("i80", "Interstate 80", "red", 0.8, on=PAV)])))
P("P32",
  m(0, v(PAV, highlight=["Pennsylvania@neutral", REG], places=[ERIE, SCRANTON]),
    step("The main road across", clear=True, view=USSIX, highlight=[REGN], routes=[line("us6", "US Route 6", "accent", 3.2, on=USSIX)],
         places=[WARREN, COUDERSPORT, WELLSBORO])))
P("P32b",
  photo(0, PH_KZB1882, "The Kinzua Viaduct before 1900", from_map=[-78.5878, 41.7576], year=1882),
  photo("Freight stopped crossing it", PH_KZBOLD, "The Kinzua Viaduct",
        now={"lon": -78.5878, "lat": 41.7576, "span": 0.06, "at": "a tornado tore eleven", "then": "BEFORE 2003", "label": "KINZUA VIADUCT"}),
  photo("Today six of the", PH_KZBSKY, "The skywalk on the old towers"))
P("P33",
  m(0, v(DOWNR, places=[KINZUADAM, PITTSBURGH, WARREN]),
    step("to hold back the", routes=[line("allegheny", "Allegheny River", "blue", 3.2, on=DOWNR)])))
P("P34",
  photo(0, PH_KDAM1, "Kinzua Dam, 2013"),
  photo("That land had been", PH_TREATY, "A plaque for the Treaty of Canandaigua, 1794"),
  photo("The Seneca fought the", PH_KUP, "The Allegheny Reservoir above Kinzua Dam"))
P("P34b",
  document(0, "construction would continue on the dam", "construction would continue",
           "President Kennedy to Basil Williams, President of the Seneca Nation, August 9, 1961 (American Presidency Project)"))
P("P35",
  satm(0, v(KRES, date="2025-06-01/2025-09-15", places=[KINZUADAM]), year=1966),
  photo("About six hundred Seneca", PH_KRES, "The Allegheny Reservoir today"))
P("P35b",
  photo(0, PH_CORNPL, "Cornplanter, Seneca leader (portrait after F. Bartoli, 1837)"),
  stat("Before the water came", "357", "graves moved from the Cornplanter cemetery to higher ground",
       "Warren County cemetery records (PAGenWeb)"))
P("P36",
  photo(0, "repo:episodes/northern-pennsylvania/media/kinzua_1949.jpg", "The valley at Kinzua on the USGS map of 1949"),
  satm("And here is the", v(near(-78.913, 41.887, 0.173), date="2025-06-01/2025-09-15")))
P("P37",
  photo(0, PH_KDAM2, "Kinzua Dam, Warren County"))
P("P38",
  m(0, v(WILDS, highlight=[REGN, ANF], routes=[line("us6", "US 6", "accent", 2.0, on=WILDS)], places=[KINZUADAM])))

# ================================================================== 6. What Came Instead
P("P39",
  m(0, v(FORV, highlight=[FOR], places=[MARIENVILLE]),
    step("In the 2020 census", callouts=[call(-79.2, 41.2, "38%", "OF THE PEOPLE COUNTED WERE INMATES", color="red")])))
P("P39b",
  stat(0, "4,320", "people in Forest County without the inmates, 2020", "Our calculation: US Census Bureau, 2020"))
P("P39c",
  chart(0, "People in Forest County", "people", FORESTLINE, "US Census Bureau", highlight=6, kind="line"))
P("P40",
  m(0, v(WILDS, highlight=[REGN]),
    step("We counted the state's", clear=True, highlight=[REGN, TL],
         callouts=[call(*SOUTH, "3,643", "SHALE GAS WELLS DRILLED", color="gold")]),
    step("most of them in", clear=True, view=GASV, highlight=[TL], places=[WILLIAMSPORT, WELLSBORO])))
P("P41",
  chart(0, "New shale gas wells in the twelve counties, 2008-2017", "wells a year", WELLS,
        "PA DEP SPUD data report; our count", highlight=3),
  stat("And every well needed", "~400", "people in 150 jobs to develop and drill one well",
       "Marcellus Shale Education & Training Center, 2011"))
P("P42",
  stat(0, "98%", "of those jobs end when the well is finished", "Marcellus Shale Education & Training Center, 2011"),
  chart("Between 2010 and 2025", "People in the twelve counties", "people", POPLINE[-3:],
        "US Census Bureau; our sum of the twelve counties", highlight=2, kind="line"))
P("P42b",
  stat(0, "$3 BILLION+", "paid out by the shale gas impact fee since 2012", "Pennsylvania Public Utility Commission, June 2026"))
P("P43",
  chart(0, "Births and deaths, 2020-2025", "people",
        [["Births", sum(int(POP[c]["births"]) for c in TWELVE)], ["Deaths", sum(int(POP[c]["deaths"]) for c in TWELVE)]],
        "US Census Bureau, Vintage 2025 estimates; our sum of the twelve counties", highlight=1),
  stat("In Cameron County, the", "398 vs 145", "deaths vs births in Cameron County, 2020-2025",
       "US Census Bureau, Vintage 2025 estimates"))
P("P44",
  photo(0, PH_MEADOW, "The Allegheny National Forest"))

# ================================================================== Ending: The Darkest Sky in the East
P("P45",
  m(0, v(NIGHT, layer="night", highlight=[REG]),
    step("at a park called", layer="night", places=[CHERRY])),
  photo("the night is dark", PH_NIGHT, "The Milky Way over Cherry Springs State Park", from_map=[-77.8236, 41.6627]),
  photo("Astronomers come from around", PH_SKYRIFT, "Cherry Springs State Park"))
P("P46",
  m(0, v(WILDS, highlight=[REGN]),
    step("The oil boom that", places=[PITHOLE]),
    step("The forests that were", highlight=[REGN, SFOR], places=[PITHOLE]),
    step("The dam that broke", highlight=[REGN, SFOR], places=[PITHOLE, AUSTIN]),
    step("the treaty land under", highlight=[REGN, SFOR], places=[PITHOLE, AUSTIN, KINZUADAM]),
    step("the prison and the", highlight=[REGN, SFOR, FOR, TL], places=[PITHOLE, AUSTIN, KINZUADAM, MARIENVILLE])))
P("P47",
  photo(0, PH_GORGE, "Pine Creek Gorge"),
  photo("the elk came back", PH_ELK, "Elk at Benezette"),
  m("The people never did", v(NIGHT, layer="night", highlight=[REG])))
P("P48",
  m(0, v(PAV, layer="night", highlight=[REG])))
