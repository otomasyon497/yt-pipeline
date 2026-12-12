"""Builds script.json for new-mexico-empty.  python build_script.py

STAGE 1 (2026-12-11): narration from drafts/narration.md in reading order (fact ids in [brackets] stripped;
[ASK card: "..."] lines become the paragraph's `ask`). The voice files are named cXXpYY by this order, so the order
of paragraphs never changes; shots are added per paragraph key.
STAGE 2 (2026-12-11, after the full ElevenLabs read): hand-placed shots as in episodes/texas-panhandle (a photo or map
frame at most twice, 60 s apart; every chapter opens on a painted map). Photos: visuals.md (checked on Commons
2026-12-11: size, licence). Regions and true-size overlays: geo/make_regions.py (areas in geo/make_regions.txt).
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
from schema import Paragraph, load_script  # noqa: E402

TITLE = "Why Almost Nobody Lives in New Mexico"

# ------------------------------------------------------------------ narration (drafts/narration.md)
chapters, keys, TEXT = [], [], {}
for line in (HERE / "drafts" / "narration.md").read_text(encoding="utf-8").splitlines():
    if line.startswith("## "):
        mt = re.match(r"## (?:\d+\. |Ending: )?(.+?) \((\w+)[^)]*\)\s*$", line)
        chapters.append({"title": mt.group(1), "mood": mt.group(2), "paragraphs": []})
        continue
    mp = re.match(r"(P\w+)(?: \([^)]*\))?: (.+)", line)
    if mp:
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


# ------------------------------------------------------------------ helpers (as episodes/texas-panhandle)
def near(lon, lat, span):
    return {"lon": lon, "lat": lat, "span": span}


def place(name, lon, lat, label=None, kind="site", icon=None, tint=None):
    d = {"name": name, "lon": lon, "lat": lat, "kind": kind, "label": label if label is not None else name}
    if icon:
        d["icon"] = icon
    if tint:
        d["tint"] = tint
    return d


def m(at, *steps, text=None, cut=True, globe=False):
    s = {"type": "map", "at": at, "map": {"steps": list(steps)}}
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


def sat(at, lon, lat, span, label=None, date=None, **kw):
    return m(at, v(near(lon, lat, max(span, SAT_MIN_SPAN)), date=date or SU, **kw), text=label)


def photo(at, name, text=None, crop=None, **kw):
    """kw: the documentary devices (from_map, now, year, sfx; docs/script-rules.md)."""
    d = {"type": "photo", "at": at, "photo": name if name.startswith("File:") else "File:" + name, **kw}
    if text:
        d["on_screen_text"] = text
    if crop:
        d["photo_crop"] = list(crop)
    return d


def film(at, name, text=None, start=0.0, crop=None):
    """A public-domain / CC BY film clip from Commons (moving pictures; user 2026-12-11: rivals show ground and drone)."""
    d = {"type": "film", "at": at, "film": name if name.startswith(("File:", "archive:", "nasa:")) else "File:" + name,
         "film_start": start}
    if text:
        d["on_screen_text"] = text
    if crop:
        d["photo_crop"] = list(crop)
    return d


NMOSG_CROP = (0.075, 0.0, 0.925, 0.85)  # New Mexico Outdoor Sports Guide clips: their logo sits bottom left


def doc(at, text, source, highlight=None, title=None):
    d = {"text": text, "source": source}
    if highlight:
        d["highlight"] = highlight
    if title:
        d["title"] = title
    return {"type": "document", "at": at, "document": d}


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
NMV = near(-106.1, 34.2, 9.0)        # all of New Mexico
NMN = near(-106.0, 36.0, 4.2)        # the north: Santa Fe, Taos, Abiquiu, Mora
SOUTHV = near(-106.75, 32.55, 3.0)   # the south: Las Cruces, El Paso, Elephant Butte
JORNV = near(-106.85, 33.25, 2.8)    # the Jornada del Muerto between the river and the mountains
CAMINOV = near(-102.8, 27.6, 22.0)   # Mexico City to Santa Fe
USV = near(-96.0, 38.0, 48.0)        # the lower 48
SWV = near(-103.5, 30.5, 26.0)       # the Southwest and Mexico, 1848
PECOSV = near(-105.55, 35.5, 2.6)    # Santa Fe, Pecos, San Miguel del Bado, Las Vegas
MAXV = near(-104.95, 36.75, 2.8)     # the Maxwell grant country, into Colorado
TRINV = near(-106.2, 33.6, 3.6)      # Trinity and the towns downwind
SEV = near(-104.0, 32.7, 3.4)        # the Permian side: Lea and Eddy
FIREV = near(-105.4, 35.85, 2.6)     # Hermits Peak / Calf Canyon
TERESAV = near(-106.6, 32.05, 2.6)   # Santa Teresa, El Paso, Las Cruces
ABQV = near(-106.7, 35.1, 2.6)       # Albuquerque and Bernalillo County
LAV = near(-106.2, 35.75, 2.6)       # Los Alamos, Santa Fe

NM_RED = "file:nm.geojson@red"
NM_N = "file:nm.geojson@neutral"
CATRON = "file:county_catron.geojson@red"
HAWAII = "file:hawaii_by_catron.geojson@neutral"
BERN = "file:county_bernalillo.geojson@red"
MORA_C = "file:county_mora.geojson@red"
RIO_ARRIBA = "file:county_rio_arriba.geojson@red"
LOS_ALAMOS_C = "file:county_los_alamos.geojson@red"
LEA_EDDY = "file:lea_eddy.geojson@red"
LEA_EDDY_N = "file:lea_eddy.geojson@neutral"
RIVER9 = "file:river9.geojson@red"
EMPTY13 = "file:empty13.geojson@red"
PEOPLE = "file:people.geojson@red"
WSMR = "file:wsmr.geojson@red"
WSMR_N = "file:wsmr.geojson@neutral"
DRI = "file:dri_on_wsmr.geojson@neutral"
FED = "file:federal.geojson@red"
STATE_T = "file:state_trust.geojson@blue"
TRIBAL = "file:tribal.geojson@alt"
FORESTS = "file:forests_n.geojson@red"
FORESTS_N = "file:forests_n.geojson@neutral"
FIRE = "file:hermits.geojson@red"
ARIZONA = "Arizona@alt"

# ------------------------------------------------------------------ sources (research.md)
CEN = "US Census Bureau, Vintage 2025 estimates; 2020 Gazetteer; own sums"
OWN_AREA = "Own measurement: Census county boundaries (geo/make_regions.py)"
NPS_ELCA = "National Park Service, El Camino Real de Tierra Adentro"
SRCA = "New Mexico State Records Center and Archives"
GAO = "US GAO, GAO-04-59 (2004)"
HOUSE = "US House History, Art and Archives"
USCCR = "US Commission on Civil Rights"
CRS = "Congressional Research Service, Federal Land Ownership (FY2024)"
NMSU = "NMSU Range Improvement Task Force, New Mexico Land Status (PAD-US)"
NPS_TRIN = "National Park Service, Trinity Test Downwinders"
EIA = "US Energy Information Administration"
UNM = "UNM Geospatial and Population Studies (2024)"
FEMA = "FEMA Hermit's Peak/Calf Canyon Claims Office"
SMA_SRC = "BLM Surface Management Agency (map)"

# ------------------------------------------------------------------ photos (Commons, checked 2026-12-11: PD / CC0 / CC BY, >= 1,400 px)
PH_CATRON_WALK = "CATRON, THOMAS BENTON. DELEGATE FROM NEW MEXICO, 1885-1897; SENATOR, 1912-1917. WALKING LCCN2016864451.jpg"
PH_CATRON_SEN = "CATRON, T.B. SENATOR LCCN2016858197 (cropped).jpg"
PH_FIREBALL = "Trinity Test Fireball 16ms.jpg"
PH_DEVICE = "Trinity device readied.jpg"
PH_MCDONALD = "Trinity Test - Vital Components are loaded at the old McDonald Ranch for the trip to the test site.jpg"
PH_OPP_GROVES = "Trinity Test - Oppenheimer and Groves at Ground Zero 002.jpg"
PH_TRIN_CROWD = "Crowds gathering around the Ground Zero Obelisk at Trinity Site.jpg"
PH_FIRE_ANGEL = "The Hermit’s Peak - Calf Canyon Fire, as pictured from Angel Fire, NM.jpg"
PH_FIRE_0429 = "Calf Canyon Hermits Peak Fire Apr 29 2022.jpg"
PH_FIRE_0503 = "Calf Canyon Fire 2022 05 03-13.54.08.312-CDT.jpg"
PH_FIRE_BOTH = "Calf Canyon-Hermits Peak fires.jpg"
PH_HERMIT = "Hermit's Peak.jpg"
PH_CAMINO1 = "El Camino Real de Tierra Adentro NHT (9442764795).jpg"
PH_CAMINO2 = "El Camino Real de Tierra Adentro NHT (9445536658).jpg"
PH_CAMINO3 = "El Camino Real de Tierra Adentro National Historic Trail (46326935275).jpg"
PH_GORGE = "Rio Grande Gorge and Sangre de Cristos.jpg"
PH_ABQ_TRAIL = "Rio Grande River Trail Albuquerque NM 2023-10-16 16-22-34 1.jpg"
PH_CORRALES = "Corrales Sunset (38062677036).jpg"
PH_TORC = "Rio Grande River at Truth or Consequences NM.jpg"
PH_JORNADA = "Jornada del Muerto Plain - Flickr - aspidoscelis (3).jpg"
PH_DAM1916 = "Elephant Butte Dam in New Mexico, 1916.jpg"
PH_EB_RING = "Elephant Butte reservoir showing bathtub ring, December 2017.jpg"
PH_EB_2018 = "Elephant Butte Reservoir (48046893151).jpg"
PH_PALACE = "The Palace of the Governors at the Plaza in Santa Fe, NM (5f2409da-dba5-4060-ab49-47b36ce7753b).JPG"
PH_TAOS_PUEBLO = "Taos Pueblo (33890581268).jpg"
PH_MURAL = "Loren Mozley Pueblo Revolt 1680 installed 1936 ABQ NM.jpg"
PH_PECOS = "Pecos Mission Church Ruins.jpg"
PH_ABIQUIU1 = "Abiquiú (9109682979).jpg"
PH_ABIQUIU2 = "2-27-2014 Overlooking Abiquiú on 2-27-2014 - 007.jpg"
PH_TRUCHAS = "Truchas (31363590488).jpg"
PH_CATLIN = "War on the Plains Comanche vs Osage by George Catlin 1834.png"
PH_CHIMAYO = "El Santuario de Chimayó (33401363320).jpg"
PH_ACOMA_TODAY = "Acoma Sky City,Oct.06,2009 B.jpg"
PH_ACOMA_1886 = "Street view of the pueblo of Acoma, 1886 (CHS-4534).jpg"
PH_LA_CUEVA = "La Cueva, Mora County, New Mexico.JPG"
PH_ACEQUIA = "La Canova Acequia North.jpg"
PH_OBELISK = "The Plaza Obelisk in Santa Fe, NM (7bad75be-8469-43fb-a3a0-f2a190ea5d9a).JPG"
PH_HAALAND = "Deb Haaland visiting land grants in New Mexico 01.jpg"
PH_RAYADO = "The grounds at Lucien Maxwell House in Rayado, NM (bad15c0d2aea49359097369f3b26ec48).JPG"
PH_TIJERINA68 = "Reies Tijerina 1968.jpg"
PH_TIJERINA72 = "Reies Tijerina 1972.jpg"
PH_TAFT = "TAFT, WILLIAM HOWARD. SIGNING NEW MEXICO STATEHOOD BILL LCCN2016861538.jpg"
PH_PLAZA_HOTEL = "Las Vegas NM - Plaza Hotel.jpg"
PH_MELROSE = "Jack Delano - Santa Fe R.R. near Melrose, New Mexico.jpg"
PH_BEVERIDGE = "BEVERIDGE, ALBERT JEREMIAH, JR. SENATOR FROM INDIANA, 1899-1911 LCCN2016864052.jpg"
PH_HODGIN = "Hodgin Hall (University of New Mexico), 1904.jpg"
PH_SHAKESPEARE = "Shakespeare, New Mexico from SE 3.JPG"
PH_FORT_UNION = "Fort Union National Monument landscape.JPG"
PH_WSMR = "White Sands Missile Range 2012.jpg"
PH_COX = "Cox Range Control Center White Sands Missile Range.jpg"
PH_DUNES = "Gypsum dune field below the mountains, White Sands National Park, New Mexico.jpg"
PH_PIETOWN = "Russell Lee, Jim Norris, homesteader, Pie Town, New Mexico, 1940.jpg"
PH_GALLUP = "Gallup (14915119844).jpg"
PH_HOBBS = "Barton Motor Court, uptown on Route 180 and 62, Hobbs, New Mexico. The oil capital.jpg"
PH_MORA = "Mora, New Mexico.JPG"
PH_WAGON_MOUND = "Wagon Mound, Mora County, New Mexico (f68b77bd-155d-451f-6774-7590fa81c178).JPG"
PH_ROY = "Roy, New Mexico village limit sign.JPG"
PH_HARDING = "Harding County Courthouse (Mosquero, New Mexico).JPG"

# ------------------------------------------------------------------ places (Wikipedia / GNIS coordinates, rounded)
ALBUQUERQUE = place("Albuquerque", -106.65, 35.08, "Albuquerque", "city")
SANTA_FE = place("Santa Fe", -105.94, 35.69, "Santa Fe", "capital")
LAS_CRUCES = place("Las Cruces", -106.78, 32.32, "Las Cruces", "city")
EL_PASO = place("El Paso", -106.44, 31.76, "El Paso, Texas", "city")
SOCORRO = place("Socorro", -106.89, 34.06, "Socorro", "city")
TAOS = place("Taos", -105.57, 36.41, "Taos", "city")
FARMINGTON = place("Farmington", -108.21, 36.73, "Farmington", "city")
HOBBS = place("Hobbs", -103.14, 32.70, "Hobbs", "city")
CARLSBAD = place("Carlsbad", -104.23, 32.42, "Carlsbad", "city")
CLOVIS = place("Clovis", -103.21, 34.40, "Clovis", "city")
ROSWELL = place("Roswell", -104.52, 33.39, "Roswell", "city")
RESERVE = place("Reserve", -108.78, 33.71, "Reserve", "city")
TORC = place("Truth or Consequences", -107.25, 33.13, "Truth or Consequences", "city")
EB_DAM = place("Elephant Butte Dam", -107.19, 33.155, "Elephant Butte Dam", "site", icon="water")
ROBLEDO = place("Robledo", -106.93, 32.47, "Robledo's camp, 1598 (approx.)", "site")
JORNADA_L = place("Jornada del Muerto", -106.85, 33.15, "JORNADA DEL MUERTO", "label")
MEXICO_CITY = place("Mexico City", -99.13, 19.43, "Mexico City", "capital")
ZACATECAS = place("Zacatecas", -102.58, 22.77, "Zacatecas", "city")
CHIHUAHUA = place("Chihuahua", -106.09, 28.63, "Chihuahua", "city")
ABIQUIU = place("Abiquiu", -106.32, 36.21, "Abiquiú", "site")
TRUCHAS = place("Truchas", -105.81, 36.04, "Truchas", "site")
MORA = place("Mora", -105.33, 35.97, "Mora", "site")
LAS_VEGAS = place("Las Vegas", -105.22, 35.59, "Las Vegas, New Mexico", "city")
SAN_MIGUEL = place("San Miguel", -105.45, 35.37, "San Miguel del Bado", "site")
PECOS_P = place("Pecos", -105.68, 35.57, "Pecos", "site")
TIERRA_AMARILLA = place("Tierra Amarilla", -106.55, 36.70, "Tierra Amarilla", "site")
CIMARRON = place("Cimarron", -104.92, 36.51, "Cimarron", "site")
RAYADO = place("Rayado", -104.92, 36.37, "Rayado (Maxwell's house)", "site")
RATON = place("Raton", -104.44, 36.90, "Raton", "city")
STONEWALL = place("Stonewall", -105.03, 37.15, "Stonewall Valley, Colorado", "site", icon="conflict")
MAXWELL_L = place("Maxwell grant", -104.95, 36.75, "MAXWELL GRANT", "label")
WASHINGTON = place("Washington", -77.04, 38.90, "Washington", "capital")
LOS_ALAMOS = place("Los Alamos", -106.30, 35.88, "Los Alamos", "site")
TRINITY = place("Trinity", -106.4753, 33.6773, "Trinity Site", "site", icon="warning")
CARRIZOZO = place("Carrizozo", -105.88, 33.64, "Carrizozo", "city")
TULAROSA = place("Tularosa", -106.02, 33.07, "Tularosa", "city")
ALAMOGORDO = place("Alamogordo", -105.96, 32.90, "Alamogordo", "city")
RUIDOSO = place("Ruidoso", -105.67, 33.33, "Ruidoso", "city")
SANDIA_LABS = place("Sandia Labs", -106.54, 35.05, "Sandia National Laboratories", "site")
HERMITS_PEAK = place("Hermits Peak", -105.40, 35.74, "Hermits Peak", "site", icon="fire")
SANTA_TERESA = place("Santa Teresa", -106.68, 31.86, "Santa Teresa", "site", icon="factory")
LOS_LUNAS = place("Los Lunas", -106.73, 34.81, "Los Lunas", "city")
KEWA = place("Kewa Pueblo", -106.36, 35.51, "Kewa (Santo Domingo) Pueblo", "site")
PIE_TOWN = place("Pie Town", -108.135, 34.299, "Pie Town", "site")
COMANCHE_L = place("Comanche", -104.2, 35.4, "COMANCHE", "label")
UTE_L = place("Ute", -106.9, 37.25, "UTE", "label")
APACHE_L = place("Apache", -107.9, 33.3, "APACHE", "label")
PLAINS_L = place("Plains", -104.3, 35.9, "THE PLAINS", "label")

RIO = json.loads((HERE / "geo" / "rio_route.json").read_text(encoding="utf-8"))
RIO_ROUTE = [{"from": RIO[0], "via": RIO[1:-1], "to": RIO[-1], "mode": "line", "label": "Rio Grande", "color": "blue", "seconds": 3.0}]
RIO_SEEN = [{**RIO_ROUTE[0], "seconds": 1.0}]
CAMINO = [{"from": [-99.13, 19.43], "via": [[-100.39, 20.59], [-102.58, 22.77], [-104.66, 24.02], [-105.66, 26.93], [-106.09, 28.63],
                                             [-106.44, 31.76], [-106.93, 32.47], [-106.85, 33.2], [-106.89, 34.06], [-106.65, 35.08]],
           "to": [-105.94, 35.69], "mode": "line", "label": "El Camino Real de Tierra Adentro (approx.)", "color": "accent", "seconds": 4.0}]
CAMINO_SEEN = [{**CAMINO[0], "seconds": 1.2, "label": "El Camino Real (approx.)"}]
JORNADA_ROUTE = [{"from": [-107.03, 32.67], "via": [[-106.92, 33.0], [-106.85, 33.35]], "to": [-106.98, 33.72], "mode": "line",
                  "label": "The Jornada: ~90 miles, no water", "color": "red", "seconds": 2.5}]
RETREAT = [{"from": [-105.94, 35.69], "to": [-106.44, 31.76], "color": "red", "bend": 0.12, "label": "August 1680: ~400 miles south"}]
EAST = [{"from": [-106.0, 35.75], "to": [-105.4, 35.4], "color": "red", "bend": -0.2, "label": "Villages move east, after 1786"},
        {"from": [-105.9, 36.0], "to": [-105.35, 35.95], "color": "red", "bend": 0.2}]
GOVERNOR = [{"from": [-77.04, 38.90], "to": [-105.94, 35.69], "color": "red", "bend": 0.12, "label": "Governor appointed in Washington"}]
SURVEYOR = [{"from": [-77.04, 38.90], "to": [-105.94, 35.69], "color": "blue", "bend": -0.12, "label": "Surveyor General, 1854"}]
FALLOUT = [{"from": [-106.4753, 33.6773], "to": [-104.0, 35.4], "color": "red", "bend": 0.08, "label": "Fallout cloud, about 250 miles (direction approx.)"}]

chapters_out = None


# ================================================================== Hook
P("P0",
  m(0, v(NMV, highlight=[CATRON], places=[RESERVE]),
    step("more land than the", highlight=[CATRON, HAWAII]), text="Hawaii's islands at the same scale (moved closer together)"),
  stat("Only about thirty-eight hundred", "3,827 PEOPLE", "Catron County: 6,924 sq mi of land; Hawaii has 6,423", CEN),
  photo("It is named after", PH_CATRON_WALK, "Thomas Benton Catron", crop=(0.0, 0.02, 1.0, 0.62)),
  sat("Most people blame the", -107.75, 33.95, 0.45, "The Plains of San Agustin, Catron County"),
  m("So why does almost", v(NMV, highlight=[NM_RED], places=[ALBUQUERQUE, SANTA_FE])))
P("P1",
  stat(0, "121,313 SQ MI", "New Mexico's land area: fifth-largest state", CEN),
  m("About two point one", v(NMV, highlight=[NM_N, PEOPLE]), text="One dot per neighbourhood, sized by its people (2020 census)"))
P("P2",
  m(0, v(NMV, highlight=[NM_N, PEOPLE], routes=RIO_ROUTE, places=[ALBUQUERQUE, LAS_CRUCES, SANTA_FE]),
    step("About two in three", highlight=[RIVER9, PEOPLE]), text="The nine Rio Grande counties: 66 % of the people"),
  m("Thirteen counties, covering forty", v(NMV, highlight=[EMPTY13]), text="13 counties: 41 % of the land, 5 % of the people"))
P("P3",
  m(0, v(USV, highlight=["California@red", "Vermont@red", "Hawaii@red", "New Mexico@red", "West Virginia@red"])),
  stat("one of only five", "−1,276", "New Mexico's people, July 2024 → July 2025", CEN))
P("P4",
  m(0, v(near(-106.3, 32.95, 3.0), highlight=[WSMR, DRI], places=[ALAMOGORDO, LAS_CRUCES]), text="Delaware and Rhode Island at the same scale"),
  photo("Ranch families who lived", PH_MCDONALD, "The McDonald ranch house, 1945"),
  photo("And a fire the", PH_FIRE_ANGEL, "Hermits Peak / Calf Canyon fire, 2022"),
  photo("and burned through villages", PH_FIRE_0429, "29 April 2022"))
P("P5",
  m(0, v(near(-106.3, 34.6, 5.5), places=[ALBUQUERQUE, SANTA_FE]), step("a single river.", routes=RIO_ROUTE), globe=True))

# ================================================================== 1. One River in a High, Dry Land
P("P6",
  m(0, v(SOUTHV, places=[ROBLEDO, LAS_CRUCES, EL_PASO], routes=[{**CAMINO[0], "from": [-106.44, 31.76], "via": [], "to": [-106.93, 32.47], "seconds": 2.0}])),
  photo("He was the first", PH_CAMINO1, "El Camino Real de Tierra Adentro, southern New Mexico"),
  sat("the valley of the", -106.88, 34.06, 0.35, "The Rio Grande valley at Socorro", places=[SOCORRO]), year=1598)
P("P7",
  photo(0, PH_GORGE, "The Rio Grande Gorge and the Sangre de Cristo Mountains"),
  stat("less than fifteen inches", "< 15 IN", "Rain and snow a year, most of central and western New Mexico", "NOAA"))
P("P8",
  sat(0, -106.75, 34.62, 0.5, "The Rio Grande near Belen"),
  stat("are among the driest", "< 10 IN", "a year in the Rio Grande valley", "NOAA"),
  film("People did not settle", "Rio Grande River at Pilar, New Mexico August 2022.webm", "The Rio Grande near Pilar",
       start=55, crop=NMOSG_CROP))
P("P9",
  sat(0, -106.66, 35.08, 0.6, "The Rio Grande through Albuquerque", date="2025-06-15/2025-07-31"),
  m("The Rio Grande is", v(NMV, routes=RIO_ROUTE, places=[TAOS, SANTA_FE, ALBUQUERQUE, SOCORRO, TORC, LAS_CRUCES, EL_PASO]),
    step("and the towns sit", layer="night")),  # the towns as beads of light (VIIRS night lights)
  m("Bernalillo County, home to", v(ABQV, highlight=[BERN], places=[ALBUQUERQUE])),
  stat("holds almost a third", "31 % ON 1 %", "of New Mexicans live in Bernalillo County, on 1 % of the land", CEN))
P("P10",
  photo(0, PH_JORNADA, "The Jornada del Muerto"),
  m("South of Socorro, the", v(JORNV, places=[SOCORRO, JORNADA_L, LAS_CRUCES], routes=JORNADA_ROUTE)),
  sat("The Spanish called it", -106.85, 33.3, 0.5, "The Jornada del Muerto today"))
P("P11",
  m(0, v(near(-107.375, 33.25, 0.6), date="1987-09-10", places=[EB_DAM]),  # 0.6: Landsat 30 m ~ 1 screen px; centre west so the 1.5x raster stays in scene 034037
    text="Elephant Butte Lake, September 1987 (Landsat)"),
  stat("it was the largest", "2.2 MILLION ACRE-FEET", "Elephant Butte's capacity: once the world's largest irrigation reservoir", "National Park Service"),
  photo("Keep that lake in", PH_TORC, "The Rio Grande below the dam, Truth or Consequences"), year=1916)
P("P12",
  photo(0, PH_ABQ_TRAIL, "The bosque, Albuquerque"),
  sat("or open land with", -107.35, 34.25, 0.4, "Open range west of Socorro"))

# ================================================================== 2. The End of a 1,600-Mile Road
P("P13",
  m(0, v(CAMINOV, places=[MEXICO_CITY, ZACATECAS, CHIHUAHUA, EL_PASO, SANTA_FE], routes=CAMINO)))
P("P14",
  photo(0, "El Camino Real de Tierra Adentro NHT (9445542162).jpg", "El Camino Real, New Mexico"),
  stat("Eighty-three carts set out.", "83 → 61", "Carts that set out, and arrived, 1598", NPS_ELCA))
P("P15",
  m(0, v(near(-106.1, 35.4, 2.6), places=[SANTA_FE, ALBUQUERQUE])),
  photo("It is still the", PH_PALACE, "The Palace of the Governors, Santa Fe", from_map=[-105.938, 35.688]), year=1610)
P("P16",
  m(0, v(near(-105.2, 31.0, 13.0), places=[CHIHUAHUA, EL_PASO, SANTA_FE], routes=CAMINO_SEEN)),
  stat("Official supply caravans came", "EVERY 3-7 YEARS", "Official supply caravans to Santa Fe", NPS_ELCA),
  photo("A trip took about", PH_CAMINO2, "The Camino Real today (NPS)"))
P("P17",
  sat(0, -106.08, 36.03, 0.3, "The Rio Grande valley near Española"),
  photo("The Pueblo peoples already", PH_TAOS_PUEBLO, "Taos Pueblo"))
P("P18",
  photo(0, PH_MURAL, "The Pueblo Revolt of 1680 (mural, 1936)", crop=(0.18, 0.0, 0.82, 1.0)),
  photo("They burned the missions", PH_PECOS, "Ruins of the mission church at Pecos"),
  m("Nine days later, the", v(near(-106.2, 33.7, 5.6), places=[SANTA_FE, EL_PASO, ALBUQUERQUE], arrows=RETREAT)), year=1680)
P("P19",
  m(0, v(NMN, places=[SANTA_FE, ABIQUIU, TAOS, COMANCHE_L, UTE_L, PLAINS_L])),
  photo("At Abiquiú, northwest of", PH_ABIQUIU1, "Abiquiú"))
P("P20",
  sat(0, -106.32, 36.21, 0.15, "Abiquiú today", places=[ABIQUIU]),
  stat("They got sixteen thousand", "16,000 ACRES", "The Genízaro grant at Abiquiú, 1754", "Malcolm Ebright, land-grant historian"),
  photo("For them, the most", PH_ABIQUIU2, "Abiquiú and the Chama valley"), year=1754)
P("P21",
  photo(0, PH_TRUCHAS, "Truchas, a frontier village of the 1750s"),
  ask=(0, "Free land on the frontier, or safe by the river?"))
P("P22",
  photo(0, PH_CATLIN, "Comanche horsemen, painted by George Catlin (1834)"),
  m("Within a few years,", v(PECOSV, places=[SANTA_FE, SAN_MIGUEL, PECOS_P, MORA], arrows=EAST)))
P("P23",
  stat(0, "~60,000", "Spanish-speaking New Mexicans, 1848", USCCR),
  photo("After two and a", PH_CHIMAYO, "El Santuario de Chimayó, built 1813-1816"))
P("P24",
  sat(0, -106.36, 35.51, 0.12, "Kewa (Santo Domingo) Pueblo, on the Rio Grande", places=[KEWA]))

# ================================================================== 3. The Land Was Taken Twice
P("P25",
  m(0, v(SWV, highlight=[NM_RED], places=[MEXICO_CITY, SANTA_FE])),
  doc("Article Eight made a",
      "Mexicans now established in territories previously belonging to Mexico ... shall be free to continue where they "
      "now reside, or to remove at any time to the Mexican Republic, retaining the property which they possess in the "
      "said territories...",
      "Treaty of Guadalupe Hidalgo, Article VIII (US National Archives)", highlight="retaining the property which they possess",
      title="Treaty of Guadalupe Hidalgo (1848), Article VIII"), year=1848)
P("P26",
  photo(0, PH_LA_CUEVA, "La Cueva, Mora County"),
  photo("A village grant had", PH_ACEQUIA, "An acequia, the village ditch (La Canova)"),
  sat("and a huge common:", -105.78, 36.03, 0.3, "Truchas and the mountain land above it", places=[TRUCHAS]))
P("P27",
  m(0, v(USV, places=[WASHINGTON, SANTA_FE], arrows=SURVEYOR)),
  chart("He looked at about", "Surveyor General, from 1854", "claims", [["Claims studied", 180], ["Confirmed", 46]], SRCA,
        reveal=["and confirmed forty-six"]))
P("P28",
  chart(0, "Court of Private Land Claims, 1891-1904 (New Mexico)", "claims", [["Claims heard", 282], ["Confirmed", 82]], SRCA,
        reveal=["confirmed eighty-two."]))
P("P29",
  m(0, v(PECOSV, places=[SANTA_FE, PECOS_P, SAN_MIGUEL, LAS_VEGAS])),
  stat("The village claimed more", "315,300 ACRES", "Claimed by the San Miguel del Bado grant", "US v. Sandoval, 167 U.S. 278 (1897)"),
  sat("The Court held that", -105.45, 35.37, 0.2, "San Miguel del Bado, on the Pecos River", places=[SAN_MIGUEL]),
  film("Only the settlers' own", "Pecos River at Villanueva, New Mexico June 2022.webm",
       "Villanueva, a village of the San Miguel del Bado grant", start=140, crop=NMOSG_CROP), year=1897)
P("P30",
  m(0, v(NMN, highlight=[FORESTS], places=[TIERRA_AMARILLA, ABIQUIU, TRUCHAS, MORA, SANTA_FE, TAOS]),
    text="Carson and Santa Fe national forests"),
  photo("The houses stayed.", PH_TRUCHAS, "Truchas", from_map=[-105.81, 36.04]))
P("P31",
  stat(0, "5.3 MILLION ACRES", "Confirmed to New Mexico's village land grants", GAO),
  photo("Virtually all of it", PH_HAALAND, "Land-grant leaders on their old common land, 2021"))
P("P32",
  photo(0, PH_OBELISK, "The plaza, Santa Fe: the territorial capital"),
  stat("Its business was land", "BUY, INFLATE, SELL", "The Santa Fe Ring's land-grant business", HOUSE))
P("P33",
  photo(0, PH_CATRON_SEN, "Thomas Benton Catron"),
  stat("By one count, Catron", "~3 MILLION ACRES", "Owned or part-owned by Thomas B. Catron (one count)", "Albuquerque Journal"))
P("P34",
  m(0, v(MAXV, places=[MAXWELL_L, CIMARRON, RAYADO, RATON, STONEWALL])),
  chart("In 1887, the Supreme", "The Maxwell grant", "acres", [["Interior ruling, 1871", 97424], ["Supreme Court, 1887", 1714765]],
        "Cornell LII, 121 U.S. 325; Encyclopedia of the Great Plains", reveal=["one point seven million:"], highlight=1),
  photo("Hundreds of settlers, many", PH_RAYADO, "Rayado, on the Maxwell grant"),
  sat("In 1888, a fight", -105.03, 37.15, 0.3, "Stonewall Valley, Colorado", places=[STONEWALL]))
P("P35",
  photo(0, PH_PIETOWN, "Pie Town, Catron County, 1940",
        now={"lon": -108.135, "lat": 34.299, "span": 0.1, "at": "biggest new county", "label": "PIE TOWN", "then": "1940", "date": SU}))
P("P36",
  m(0, v(NMN, highlight=[RIO_ARRIBA], places=[TIERRA_AMARILLA, SANTA_FE])),
  sat("raided the courthouse at", -106.55, 36.70, 0.12, "Tierra Amarilla", places=[TIERRA_AMARILLA]),
  stat("They shot a state", "5 JUNE 1967", "Courthouse raid at Tierra Amarilla: two shot, hostages taken", "New Mexico history (research N63)"),
  m("and escaped into the", v(near(-106.3, 36.55, 2.6), highlight=[FORESTS], places=[TIERRA_AMARILLA]), text="Carson National Forest"), year=1967)
P("P37",
  photo(0, PH_HAALAND, "Land-grant leaders, 2021"),
  sat("or left for the", -106.65, 35.085, 0.1, "Downtown Albuquerque"),
  ask=(0, "Fight in court, or leave for the city?"))

# ================================================================== 4. Sixty-Two Years of "Not Yet"
P("P38",
  m(0, v(USV, highlight=[NM_RED], places=[WASHINGTON, SANTA_FE], arrows=GOVERNOR)))
P("P39",
  stat(0, "1850 → 1912", "From territory to state: almost 62 years", HOUSE),
  photo("It became a state", PH_TAFT, "President Taft signs New Mexico's statehood, 6 January 1912"), year=1912)
P("P41",
  photo(0, PH_MELROSE, "The Santa Fe railroad near Melrose, New Mexico"),
  photo("and cattle barons liked", PH_FORT_UNION, "Open range near Fort Union"),
  doc("But Congress's own historians",
      "...deferred initially because of the slavery issue and later because of longstanding prejudice against its "
      "Spanish-speaking, Roman Catholic inhabitants.", HOUSE, highlight="longstanding prejudice",
      title="US House of Representatives: History, Art and Archives"))
P("P43",
  m(0, v(near(-108.5, 34.2, 10.0), highlight=[NM_RED, ARIZONA], places=[SANTA_FE]), text="Joint statehood: one big state"),
  chart("Arizona voted no, by", "Arizona's vote on joint statehood, 1906", "votes", [["No", 16265], ["Yes", 3141]], USCCR))
P("P44",
  doc(0, "...the control of public affairs by people of a different race, many of whom do not speak the English language...",
      "Protest of Arizona against joint statehood, 1906 (quoted by the US Commission on Civil Rights)",
      highlight="people of a different race, many of whom do not speak the English language"))
P("P45",
  photo(0, PH_BEVERIDGE, "Senator Albert J. Beveridge", crop=(0.15, 0.0, 0.85, 0.75)),
  doc("complained about \"the curious",
      "...the curious continuance of the solidarity of the Spanish-speaking people.",
      "Senator Albert J. Beveridge, Senate Committee on Territories, 1910 (quoted by the USCCR)",
      highlight="the curious continuance of the solidarity of the Spanish-speaking people"))
P("P46",
  photo(0, PH_HODGIN, "Hodgin Hall, University of New Mexico, 1904"),
  doc("New Mexico answered in",
      "The right of any citizen of the state to vote, hold office, or sit upon juries, shall never be restricted, "
      "abridged or impaired on account of religion, race, language or color, or inability to speak, read or write the "
      "English or Spanish languages...",
      "Constitution of the State of New Mexico (1911), Art. VII, Sec. 3",
      highlight="inability to speak, read or write the English or Spanish languages"),
  stat("For its first twenty", "20 YEARS", "Every state law published in English and Spanish", "High Country News (2013)"))
P("P47",
  chart(0, "People in New Mexico (census)", "people", [["1850", 61547], ["1910", 327301]], "US Census (1850 count includes most of today's Arizona)",
        reveal=["By 1910, about"], highlight=1),
  photo("And by the time", PH_SHAKESPEARE, "Shakespeare, a territorial mining town"))

# ================================================================== 5. Land Nobody Can Settle
P("P48",
  m(0, v(NMV, highlight=[FED, STATE_T, TRIBAL]), text="Federal (red), state trust (blue) and tribal land (SMA)"))
P("P49",
  m(0, v(NMV, highlight=[FED]), text="Federal land"),
  chart("the Bureau of Land", "Federal land in New Mexico, FY2024", "million acres",
        [["Bureau of Land Management", 13.49], ["Forest Service", 9.23], ["Military", 1.06], ["Park Service", 0.47], ["Fish and Wildlife", 0.33]],
        CRS, reveal=["the Forest Service,", "the military,", "the Park Service,", "Fish and Wildlife Service."]))
P("P50",
  m(0, v(NMV, highlight=[FED, STATE_T]), step("and tribal lands, about", highlight=[FED, STATE_T, TRIBAL]),
    text="State trust land (blue), tribal land (teal)"),
  stat("only around forty-three percent", "~43 % PRIVATE", "Nearly 6 acres in 10 belong to a government or a tribe", NMSU))
P("P51",
  m(0, v(near(-106.35, 32.95, 2.8), highlight=[WSMR], places=[ALAMOGORDO, LAS_CRUCES, TRINITY]), text="White Sands Missile Range"),
  photo("It is the largest", PH_DUNES, "White Sands, inside the range's basin", from_map=[-106.30, 32.80]))
P("P53",
  m(0, v(LAV, places=[LOS_ALAMOS, SANTA_FE])),
  photo("General Leslie Groves saw", PH_OPP_GROVES, "Robert Oppenheimer and General Leslie Groves (1945)"),
  sat("Robert Oppenheimer proposed a", -106.30, 35.88, 0.2, "Los Alamos on its mesas", places=[LOS_ALAMOS]),
  stat("for four hundred and", "$440,000", "Paid for the Los Alamos Ranch School, November 1942", "National Park Service"), year=1942)
P("P54",
  m(0, v(TRINV, highlight=[WSMR_N], places=[TRINITY, SOCORRO, CARRIZOZO, JORNADA_L])),
  photo("At five thirty in", PH_DEVICE, "The bomb on its tower, July 1945", year=1945),
  # the real footage instead of today's view of the site (user 2026-12-12: more real film); the fireball flashes
  # 0.5 s after the cut (film brightness 45 -> 203 at 8:52.0)
  film("exploded there", "archive:youtube-oujy7AI1rac", "Trinity, 16 July 1945 (US Department of Energy film)",
       start=531.5))
P("P55",
  photo(0, PH_MCDONALD, "The McDonald ranch house, July 1945"),
  m("lived within fifty miles,", v(TRINV, places=[TRINITY, CARRIZOZO, TULAROSA, ALAMOGORDO, RUIDOSO, SOCORRO])),
  doc("The official story was",
      "A remotely located ammunition magazine containing a considerable amount of high explosives and pyrotechnics exploded.",
      "Alamogordo Army Air Base press release, 16 July 1945", highlight="ammunition magazine"),
  m("The fallout spread over", v(near(-105.3, 34.5, 5.0), places=[TRINITY], arrows=FALLOUT)))
P("P56",
  photo(0, PH_TRIN_CROWD, "Trinity Site today"),
  stat("In July 2025, Congress", "JULY 2025", "Radiation compensation (RECA) covers New Mexico's downwinders", NPS_TRIN),
  doc("\"This is a historic", "This is a historic event.", "Tina Cordova, Tularosa Basin Downwinders Consortium (2025)"),
  stat("New claims must be", "END OF 2027", "Deadline for new claims", "RECA as amended, 2025"))  # stamp dropped: 28 s after 1945 at tempo 1.08
P("P57",
  sat(0, -106.54, 35.05, 0.15, "Sandia National Laboratories, Albuquerque", places=[SANDIA_LABS]),
  stat("By one estimate, New", "~$3 FOR $1", "Federal money in for every dollar of federal taxes out (one estimate)", "Rockefeller Institute (2022 data)"),
  m("Los Alamos County has", v(LAV, highlight=[LOS_ALAMOS_C], places=[LOS_ALAMOS, SANTA_FE]), text="Los Alamos County: $147,100 median household income"))
P("P58",
  sat(0, -105.95, 34.55, 0.4, "Open land, Torrance County"),
  m("and much of it", v(NMV, highlight=[FED, STATE_T, TRIBAL])))
P("P59",
  photo(0, PH_COX, "Range control, White Sands Missile Range"),
  sat("or keep the family", -108.135, 34.299, 0.12, "Pie Town, Catron County", places=[PIE_TOWN]),
  ask=(0, "Lab job by the range, or the family ranch?"))

# ================================================================== 6. Rich Ground, Poor People, Less Water
P("P60",
  m(0, v(SEV, highlight=[LEA_EDDY], places=[HOBBS, CARLSBAD, ROSWELL])),
  sat("In 2025, New Mexico", -103.62, 32.28, 0.2, "Oil well pads, Lea County"),
  stat("sixteen percent of all", "16 %", "of all American oil, 2025: 2.2 million barrels a day", EIA),
  chart("Fifteen years earlier, New", "New Mexico crude oil", "million barrels a year", [["2010", 65.6], ["2025", 805.0]], EIA, highlight=1))
P("P61",
  m(0, v(SEV, highlight=[FED, LEA_EDDY_N], places=[HOBBS, CARLSBAD]), text="Federal land (red) around Lea and Eddy counties"),
  stat("its main school fund,", "$40.8 BILLION", "New Mexico's Land Grant Permanent Fund (May 2026)", "NM State Investment Council"))
P("P62",
  photo(0, PH_GALLUP, "Gallup, New Mexico"),
  stat("and it ranks forty-ninth", "49th OF 50", "for how its children are doing (KIDS COUNT 2026)", "Annie E. Casey Foundation"),
  photo("Oil can make a", PH_HOBBS, "Hobbs, 'the oil capital' (postcard)"))
P("P63",
  sat(0, -106.68, 35.06, 0.12, "The Rio Grande in Albuquerque"),
  stat("ran dry in Albuquerque", "1983 → 2022", "The Rio Grande runs dry in Albuquerque again", "NASA Earth Observatory"),
  stat("Farther south, another forty-four", "+44 MILES", "of riverbed dried farther south, July 2022", "NASA Earth Observatory"), year=2022)
P("P64",
  m(0, v(near(-107.17, 33.2, 0.4), places=[EB_DAM],
         compare={"before": "2019-06-01/2019-07-15", "after": "2025-08-01/2025-09-30", "seconds": 2.0}),
    text="Elephant Butte Lake"),
  stat("it was less than", "< 4 % FULL", "Elephant Butte, August 2025", "Inside Climate News"))
P("P65",
  m(0, v(SOUTHV, highlight=["Texas@alt"], places=[LAS_CRUCES, EL_PASO, EB_DAM])),
  sat("It said wells in", -106.80, 32.25, 0.25, "Farms and wells, Mesilla Valley"),
  stat("In May 2026, the", "MAY 2026", "Settlement approved: New Mexico must pump less groundwater", "US Supreme Court, Texas v. New Mexico"))
P("P67",
  m(0, v(FIREV, places=[HERMITS_PEAK, LAS_VEGAS, MORA, SANTA_FE])),
  photo("The plan had been", PH_FIRE_0503, "The fire, 3 May 2022"),
  photo("It merged with a", PH_FIRE_BOTH, "Hermits Peak and Calf Canyon, burning together"),
  m("By the time it", v(FIREV, highlight=[FIRE], places=[HERMITS_PEAK, LAS_VEGAS, MORA]), text="The fire's final perimeter (NIFC)"),
  stat("The largest wildfire in", "341,735 ACRES", "New Mexico's largest wildfire, started by the U.S. Forest Service", "USFS review (2022); NIFC"))
P("P68",
  m(0, v(near(-105.4, 35.9, 1.6), highlight=[FORESTS_N, FIRE], places=[MORA, LAS_VEGAS]), text="National forest land and the burned area"),
  photo("Now the fire came", PH_MORA, "Mora", from_map=[-105.33, 35.97]),
  m("and where more than", v(near(-105.42, 35.86, 0.3),
                               compare={"before": "2021-05-25/2021-06-14", "after": "2023-05-25/2023-06-30", "seconds": 3.0}),
    text="The burned slopes: before (2021) and after (2023)"),
  doc("One local lawyer called", "a real catastrophic loss", "Antonia Roybal-Mack, lawyer, to NBC News (2023)"),
  stat("Congress has set aside", "$5.45 BILLION", "Set aside for the fire's damage; about half paid by August 2025", FEMA))
P("P69",
  photo(0, PH_WAGON_MOUND, "Wagon Mound, Mora County"),
  ask=(0, "Rebuild in Mora, or take the check?"))

# ================================================================== Ending: Why It Stays Empty
P("P70",
  chart(0, "New Mexico: births minus deaths", "people", [["2021", -3305], ["2022", -4045], ["2023", -785], ["2024", -1225], ["2025", -1885]], CEN),
  photo("More people leave for", PH_ROY, "Roy, Harding County"),
  stat("Only newcomers from abroad", "+29,745", "Arrivals from abroad, 2020-2025: the only reason the total grew", CEN))
P("P71",
  chart(0, "New Mexico, projected people", "million", [["2025", 2.144], ["2035", 2.165], ["2050", 2.099]], UNM, kind="line", highlight=1),
  m("By 2050, they project", v(NMV, highlight=[MORA_C], places=[MORA])),
  stat("will have lost about", "4,185 → 1,497", "Mora County, 2020 → 2050 (projection)", UNM))
P("P72",
  m(0, v(TERESAV, places=[SANTA_TERESA, EL_PASO, LAS_CRUCES])),
  sat("a county has approved", -106.68, 31.86, 0.15, "Santa Teresa, by the Mexican border", places=[SANTA_TERESA]),
  stat("up to a hundred", "$165 BILLION", "Bonds approved for an AI data campus at Santa Teresa", "NPR (2026)"))
P("P73",
  m(0, v(NMV, highlight=[NM_RED], places=[ALBUQUERQUE, SANTA_FE])),
  sat("The desert is the", -106.66, 35.08, 0.6, "The Rio Grande, Albuquerque", date="2025-06-15/2025-07-31"),
  photo("The road to everything", PH_CAMINO1, "El Camino Real"),
  photo("After 1848, the villages", PH_LA_CUEVA, "La Cueva, Mora County"),
  photo("Sixty-two years without a", PH_TAFT, "Statehood, 1912"),
  m("Then federal, state and", v(NMV, highlight=[FED, STATE_T, TRIBAL])),
  sat("and oil was pumped", -103.62, 32.28, 0.2, "Well pads, Lea County"),
  photo("In 2022, a fire", PH_FIRE_ANGEL, "Hermits Peak / Calf Canyon, 2022"),
  sat("And now the river", -107.15, 33.18, 0.5, "Elephant Butte Lake, 2025", date="2025-08-01/2025-09-30"))
P("P74",
  photo(0, PH_ACOMA_1886, "Acoma Pueblo, 1886", year=1886,
        now={"lon": -107.5815, "lat": 34.8963, "span": 0.1, "at": "in the pueblos,", "label": "ACOMA PUEBLO", "date": SU}))
P("P75",
  photo(0, PH_CORRALES, "Corrales, by the river"),
  photo("or a quiet village", PH_ABIQUIU1, "Abiquiú"),
  ask=("if you moved to", "Albuquerque by the river, or a mountain village?"))

# ------------------------------------------------------------------ assemble in narration order
flat = [p for c in chapters for p in c["paragraphs"]]
missing = [k for k in keys if k not in SHOTS]
if missing:
    sys.exit(f"no shots for {missing}")
for k, p in zip(keys, flat):
    p["shots"] = SHOTS[k]
    for kk, vv in PARA_KW[k].items():
        p[kk] = vv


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
# no push-in where the imagery has no finer detail (render 5 sharpness check: Landsat 1987 at 0.25-0.40 deg 0.46-0.47,
# the flat Jornada at 0.31 deg 0.53)
# ... and there the beats PAN instead (user 2026-12-12): same width, the centre moves a share of the width per beat
# (the 1987 view west, inside its Landsat scene 034037; the Jornada north, along the valley)
PAN = {"Elephant Butte Lake, September 1987 (Landsat)": (-0.08, 0.0), "The Jornada del Muerto today": (0.0, 0.05)}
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
            pan = PAN.get(sh.get("on_screen_text"))
            for j in range(1, k + 1):
                if pan:
                    vw = {"lon": round(vw["lon"] + pan[0] * vw["span"], 4), "lat": round(vw["lat"] + pan[1] * vw["span"], 4),
                          "span": vw["span"]}
                else:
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
    "voice_speed": 1.15,
    "voice_tempo": 1.0,  # user 2026-12-12: the stretched read (1.08) sounded bad; the ElevenLabs read as it is
    "captions": False,  # user 2026-12-11: no burned-in captions; our own caption file goes to YouTube instead
    "music": "auto",  # the music library when it is there (user 2026-12-11), else procedural
    # 16 s after the last word for YouTube's end screen (user 2026-12-11): the recap map (pipeline/outro.py; user
    # 2026-12-12: "make the end map nicer"): the state in red, the places of the story labelled
    "outro_region": "file:nm.geojson@red",
    "outro_layer": "night",
    "outro_sec": 16.0,
    "map_style": "satellite",
    "look": "none",
    "photo_upscale": True,
    "photo_motion": "kenburns",  # user 2026-12-10: no 2.5D depth move
    "devices": True,  # documentary devices (user, 2026-12-07)
    "sources": ["episodes/new-mexico-empty/research.md and factcheck-draft.md", "Contains modified Copernicus Sentinel data 2021-2025",
                "Landsat imagery courtesy of the US Geological Survey",
                "Counties, population dots: US Census Bureau; land ownership: BLM Surface Management Agency; fire perimeter: NIFC; "
                "states and Hawaii: Natural Earth (geo/make_regions.py)",
                "Routes (El Camino Real, the Jornada, the 1680 retreat, the Trinity fallout direction) drawn through main points (approximate)"],
    "thumbnail": {"text": "MORE LAND THAN HAWAII"},
    "chapters": chapters,
    "youtube": {
        "title": TITLE,
        "title_candidates": [TITLE, "A County With More Land Than Hawaii, and 3,800 People"],
        "description": "New Mexico is America's fifth-largest state, yet about 2.1 million people live on all of it, two in "
                       "three of them along one river. Catron County alone has more land than Hawaii and about 3,800 "
                       "people. Why is New Mexico so empty? We follow who could live on this land, who could own it and "
                       "who could use its water: the Rio Grande and the Jornada del Muerto, El Camino Real and the "
                       "Pueblo Revolt, the land grants lost after 1848 and the Santa Fe Ring, 62 years of waiting for "
                       "statehood, White Sands, Los Alamos and the Trinity test, the Permian oil boom, a river running "
                       "dry and the 2022 Hermits Peak fire.",
        "tags": ["New Mexico", "why nobody lives in New Mexico", "Catron County", "Rio Grande", "land grants",
                 "Trinity test", "Hermits Peak fire", "New Mexico empty"],
        "hashtags": ["NewMexico", "Geography", "History"],
        "pinned_comment": "If you moved to New Mexico, would you pick Albuquerque by the river, or a quiet village in the mountains?",
    },
}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
load_script(out)  # validates
words = sum(len(p["text"].split()) for p in flat)
shots = [s for p in flat for s in p["shots"]]
kinds = {k: sum(1 for s in shots if s["type"] == k) for k in ("map", "photo", "stat", "document", "chart")}
print(f"{words} words, {len(chapters)} chapters, {len(flat)} paragraphs, {len(shots)} shots {kinds}")
