"""Michigan, second making (25 Dec 2026): the finished text of episodes/upper-peninsula with the new opening, rendered whole with
today's pipeline. The render of 13 Dec carried faults that were mended afterwards (Maryland in Africa, Montana in Bulgaria,
captions across the frame of a painting, "88,098PEOPLE"), so it is not patched but drawn again. No new voice: voice_recut.json.

    python episodes/upper-peninsula-2/build_script.py    # writes script.json and voice_recut.json
"""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD, OPEN = HERE.parent / "upper-peninsula", HERE.parent / "upper-peninsula-open"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))

s, first = load(OLD / "script.json"), load(OPEN / "script.json")
s["title"] = "Michigan's Upper Peninsula Is Hiding a Lost Fortune"
s["map_terrain"] = True
s["map_light"] = "bright"
s["chapters"][0] = first = json.loads(json.dumps(first["chapters"][0]))

# The opening's pictures (evening of 25 Dec, after the user's look at the first version): every word pops in when it is spoken and
# stands inside the frame, clear of faces and signs (films/*.json, tools/pop_film.py and slab_film.py); the copper has its colour.
MEDIA = "repo:episodes/upper-peninsula-2/media/"
film = lambda at, name: {"type": "film", "at": at, "film": MEDIA + name + ".mp4"}
for q, shots in zip(first["paragraphs"], (
        [film(0, "rise"), film("a single lump", "lump"), film("out of the woods", "river"), film("It weighed about thirty-seven", "weight")],
        [film(0, "bars"),
         film("no region in the", "no1"), film("Yet only three percent", "three")],
        [film(0, "snow"), film("But in 1910 the", "crowd"),
         film("and about a ninth", "ninth"), film("So why does almost", "sink")],
        [film(0, "unwanted")])):
    q["shots"] = shots

# The lump of copper is told in the opening now: chapter 3 goes on with the men who followed it.
p = s["chapters"][2]["paragraphs"][2]
words = len(p["text"].split())
p["text"] = p["text"][p["text"].index("Thousands of prospectors followed."):]
p["shots"] = [
    {"type": "photo", "at": 0, "photo": "File:Gfp-michigan-fort-wilkens-state-park-row-of-houses.jpg", "photo_wide": 0.55, "on_screen_text": "Fort Wilkins, built in 1844 for the copper rush"},
    p["shots"][2]]

# "From 1845 to 1887, no region in the United States produced more copper" is said in the opening too: not twice.
q = s["chapters"][2]["paragraphs"][4]
said = len(q["text"].split())
q["text"] = q["text"][q["text"].index("The biggest company was"):]
q["shots"] = q["shots"][1:]
q["shots"][0]["at"] = 0

# The western map was framed for a Montana that the old lookup found in Bulgaria: the view of the corrected test clip.
s["chapters"][2]["paragraphs"][11]["shots"][0] = load(HERE.parent / "upper-peninsula-fix" / "script.json")["chapters"][0]["paragraphs"][3]["shots"][0]

shot = lambda c, p, k: s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][k - 1]

# Today's rules on the old pictures (tools/episode_check.py): close maps are satellite pictures, wide ones bright relief (up to 30 degrees);
# a photograph stays long enough to be seen; a chart grows with the words; the words on a picture belong to that picture.
for ch in s["chapters"][1:]:
    for q in ch["paragraphs"]:
        for x in q["shots"]:
            views = [st["view"] for st in x["map"]["steps"] if "view" in st] if x["type"] == "map" else []
            if any(v["span"] < 0.5 for v in views):
                x["map"]["satellite"] = True
            for v in views:
                v["span"] = 21.6 if 21.6 < v["span"] < 37 else v["span"]  # up to 22 degrees the bright relief is the picture
shot(3, 3, 2)["at"] = "six years before the"
toledo = shot(2, 2, 2)["map"]["steps"]
toledo[0]["view"] = dict(toledo[1].pop("view"))  # one view for both armies: the town's name keeps its place
s["chapters"][1]["paragraphs"][1]["shots"].append({"type": "map", "at": "in a Toledo tavern", "on_screen_text": "Toledo, Ohio, today", "map": {"steps": [
    {"view": {"lon": -83.535, "lat": 41.650, "span": 0.13}, "date": "2025-06-01/2025-09-15"}], "cut": True, "satellite": True}})
shot(6, 6, 1)["map"]["steps"][0]["view"].update(span=24.0, lat=42.75)  # Ironwood and Washington both clear of the edge
shot(2, 1, 1)["map"]["steps"][0]["view"]["lon"] = -86.8  # the chapter's title stands at the lower left: Ohio clear of it
shot(3, 13, 3)["at"] = "for almost nine thousand"
shot(5, 11, 1)["now"]["at"] = "for months every year,"
# Two pictures that stood for ten seconds get a second one on its word.
s["chapters"][2]["paragraphs"][3]["shots"].insert(1, {"type": "map", "at": "on the Keweenaw for thousands", "on_screen_text": "Dug by hand for thousands of years", "map": {
    "steps": [{"view": {"lon": -88.3, "lat": 47.12, "span": 5.6}, "highlight": ["file:copper3.geojson@accent"],
               "places": [{"name": "Keweenaw", "lon": -88.12, "lat": 47.36, "kind": "site", "label": "Keweenaw Peninsula", "icon": "mine"}]}], "cut": True}})
s["chapters"][2]["paragraphs"][12]["shots"].append({"type": "photo", "at": "In 1931, in the", "on_screen_text": "Quincy No. 8: the old shaft house laid over today's field",
    "photo": "File:Quincy Number 8 Shaft-Rockhouse (3dd3925c-1dd8-b71b-0bf4-3f9f8303833b).jpg"})
# The old winter photograph (1870s) stood under the words "Winter 1978-79": now the number stands there, the photograph is only its ground.
s["chapters"][4]["paragraphs"][2]["shots"][0] = {"type": "stat", "at": 0, "backdrop": shot(5, 3, 1)["photo"], "stat": {
    "value": "390 INCHES", "label": "of snow on the Keweenaw in the winter of 1978-79 (unofficial gauge)", "source": "Keweenaw County"}}
shot(8, 3, 3).update(photo="File:Traditional Yooper pasty, Munising, Michigan, June 2009.jpg", on_screen_text="A Yooper pasty, Munising: the Cornish miners' meat pie")
counties = json.loads(json.dumps(shot(7, 1, 1)))
del shot(7, 1, 1)["on_screen_text"]
counties["at"] = "All fifteen of its"
counties["map"]["steps"][0]["view"].update(span=11.4, lat=46.4)
chart = shot(7, 1, 2)["chart"]
chart.update(data=[["Deaths", 19427], ["Births", 12176]], highlight=0, reveal=["twelve thousand births."])
s["chapters"][6]["paragraphs"][0]["shots"].append(counties)
s["chapters"][3]["paragraphs"][10]["shots"].append({"type": "map", "at": "Only the Tilden, near", "on_screen_text": "The Tilden mine today", "map": {"cut": True, "satellite": True, "steps": [
    {"view": {"lon": -87.655, "lat": 46.485, "span": 0.14}, "date": "2025-06-01/2025-09-15"}, {"at": "is still digging.", "view": {"lon": -87.655, "lat": 46.485, "span": 0.11}, "date": "2025-06-01/2025-09-15"}]}})

# Every shot looked at on the evening of 25 Dec (review.md): wrong or dull pictures replaced, words clear of the picture under them.
photo = lambda name, words, **more: {"type": "photo", "at": 0, "photo": "File:" + name, "on_screen_text": words, **more}
def put(c, p, k, x):  # another picture at the same moment of the text
    q = s["chapters"][c - 1]["paragraphs"][p - 1]["shots"]
    q[k - 1] = {**{key: v for key, v in q[k - 1].items() if key in ("at", "question")}, **{key: v for key, v in x.items() if key != "at"}}
MATCH = "Diamond Match is America's oldest operating match company. It was active in Ontonagon County for many years, by 1883 employing (3c038899-1dd8-b71b-0b43-ccae52fdf596).jpg"
CHURCHES = 'Churches of Oak and Seventh Streets (3a432ea8-1dd8-b71b-0b82-b6fee0fbfe04).jpg'
HOTEL = "Beside Calumet's Michigan House is a small parking lot bordering Ash Lane (the alley). It's hard to fathom that two structures (3d60ead5-1dd8-b71b-0b37-d3bcf0706134).jpg"
put(3, 1, 2, photo("Douglass houghton from bentley.jpg", "Douglass Houghton, state geologist"))  # a steamer of the same name stood here
put(3, 14, 1, photo("Copper Country Trail - Calumet & Hecla Warehouse Number 1 - NARA - 7717778.jpg", "Calumet and Hecla's warehouse, still standing", photo_wide=0.5))
put(4, 5, 2, photo("Baseballspieler vor einem Stahlwerk in Cleveland 07-1973.jpg", "Cleveland, July 1973", photo_wide=0.55, photo_restore=True))
put(8, 1, 3, photo('STEEL PLANT. (FROM THE SITES EXHIBITION. FOR OTHER IMAGES IN THIS ASSIGNMENT, SEE FICHE NUMBERS 76, 77, 78, 79.) - NARA - 553891.jpg', "Steel works at Gary, Indiana, 1973", photo_wide=0.5, photo_restore=True))
put(4, 8, 3, photo(MATCH, "Burned in 1896: the match company's store, laid over today's street"))
put(5, 6, 1, photo("Copper Country Limited (24173081762).jpg", "Calumet, January 1967"))
put(5, 11, 1, {**photo("", "Marquette's ore docks, around 1908"), "photo": MEDIA + "harbor1908.jpg"})  # cut from the original: media/panoramas.py
s["chapters"][4]["paragraphs"][10]["shots"].append({**photo("ICE BREAKER DVIDS1076399.jpg", "Cutting a path through the ice, St. Marys River, 2004", photo_wide=0.5), "at": "for months every year,"})
put(8, 1, 6, photo("The Barsotti's store on Fifth Street in Calumet is now Bucko's Party Store. (776e03c7-1dd8-b71b-0bf5-d6821f4a3688).jpg", "Fifth Street, Calumet", photo_wide=0.55))
put(8, 4, 1, photo(HOTEL, "Calumet: the old house and sledge laid over today's snow"))
shot(3, 9, 1)["photo_framed"] = True  # the caption lay across the ship's decks
shot(3, 10, 2)["photo_crop"] = [0.025, 0.06, 0.965, 0.785]  # the writing on the print counts 74 dead; the memorial counts 73
# The snow sign at Mohawk has a photograph of its own: the map says where, the picture shows it.
sign = shot(5, 3, 2)
sign["map"]["steps"] = sign["map"]["steps"][:1]
sign["on_screen_text"] = "Mohawk, on the Keweenaw"
s["chapters"][4]["paragraphs"][2]["shots"].append({**photo("Copper Country Trail - Snow Chart - NARA - 7717791.jpg", "The snow sign: more than 32 feet", photo_restore=True), "at": "shows that much snow"})
# Views: the chapter titles (lower left) and the locator window (top right) clear of the names and the coloured region.
shot(4, 1, 1)["map"]["steps"][0]["view"].update(lat=45.95, span=7.2)
shot(7, 1, 1)["map"]["steps"][0]["view"].update(lat=45.3)
shot(8, 1, 1)["map"]["steps"][0]["view"].update(lat=45.4)
for st in shot(2, 8, 1)["map"]["steps"]:
    st["view"].update(lat=47.455, lon=-87.95)
for st in shot(4, 3, 2)["map"]["steps"]:
    st["view"]["lat"] = 46.488  # the locator showed Ontario
# The Tilden pit itself (the first view showed the town of Ishpeming): south of Tilden Lake (USGS names), the Empire's flooded pits east of it.
tilden = shot(4, 11, 2)["map"]["steps"]
tilden[0].update(view={"lon": -87.622, "lat": 46.452, "span": 0.125}, places=[
    {"name": "Tilden", "lon": -87.642, "lat": 46.4473, "kind": "site", "label": "Tilden", "icon": "mine"}, {"name": "Empire", "lon": -87.606, "lat": 46.4567, "kind": "site", "label": "Empire: idle"}])
tilden[1]["view"] = {"lon": -87.634, "lat": 46.450, "span": 0.1}
# Long pictures get a second one on its word.
def more(c, p, at, x, k=None):  # one more picture of the paragraph, from the words `at` on (k: its place in the row, else at the end)
    q = s["chapters"][c - 1]["paragraphs"][p - 1]["shots"]
    q.insert(len(q) if k is None else k - 1, {**x, "at": at})
more(3, 2, "The United States took", photo("Loading copper, Houghton, Michigan, c1905.jpg", "Loading copper at Houghton, around 1905"))
del shot(3, 7, 1)["now"]  # then and now: the workers' houses, not the stamp mill
more(3, 7, "it had put up", {**photo("", "Calumet, around 1900"), "photo": MEDIA + "calumet1900.jpg", "now": {
    "lon": -88.452, "lat": 47.247, "span": 0.045, "at": "a hospital and a", "label": "CALUMET", "then": "C. 1900", "date": "2025-06-01/2025-09-15"}})
shot(3, 8, 1)["at"] = "sixty-three men died in"
more(3, 8, 0, photo("Calumet and hecla no 2.jpg", "Miners at Calumet and Hecla's No. 2 shaft, around 1906"), 1)
street = shot(7, 2, 1)  # Houghton's main street in 1906 and today: "the shape it has today"
street["now"]["at"] = "copper mines had already"
put(6, 8, 1, street)
s["chapters"][6]["paragraphs"][1]["shots"] = [
    photo("Michigan Technological University - Michigan Tech (29562610467).jpg", "Michigan Tech, Houghton", photo_wide=0.4),
    {"type": "stat", "at": "about six thousand more", "stat": {"value": "6,000", "label": "more people aged 25 to 34 left than came, every decade", "source": "Michigan Tech"}},
    {**photo('Historic Walking Tour of Downtown Calumet with a Ranger (f7ccb134-1dd8-b71b-0b13-a83c26c7c683).jpg', "Downtown Calumet", photo_wide=0.5, photo_restore=True), "at": "The peninsula gained people"}]
s["chapters"][7]["paragraphs"][4]["shots"] = [
    photo("Colorful aurora borealis (Unsplash).jpg", "Northern lights at Houghton", photo_wide=0.7),
    {**photo("Copper Harbor Michigan-20251123.jpg", "Copper Harbor in November"), "at": "the lake and the"}]
# Second look (stills of 20:10): names under names, titles over the region, words over a picture.
shot(3, 4, 2)["map"]["steps"][0]["highlight"] = ["file:copper3.geojson@accent:quiet"]
shot(4, 1, 1)["map"]["steps"][0]["highlight"] = ["file:iron4.geojson@red:quiet"]
shot(4, 1, 1)["map"]["steps"][0]["view"].update(lat=45.75, span=7.4)
shot(3, 1, 1)["on_screen_text"] = "The Copper Country"
shot(3, 1, 1)["map"]["steps"][0]["view"]["lat"] = 45.75
shot(5, 1, 1)["on_screen_text"] = "The largest freshwater lake on Earth by area"
shot(5, 1, 1)["map"]["steps"][0]["view"].update(lat=45.9, span=21.0)
s["chapters"][2]["paragraphs"][13].pop("year", None)  # 1968 stood on today's picture of the warehouse
shot(4, 2, 2)["photo_crop"] = [0.0, 0.0, 1.0, 0.93]  # the postcard's own lettering, cut in half by the screen's edge
del tilden[1:]  # one steady view: the closer one pushed the Empire's pit under the locator window
for c, p, k in ((5, 11, 2), (7, 2, 3), (8, 1, 6), (8, 4, 1)):
    shot(c, p, k).pop("photo_wide", None)
    shot(c, p, k)["photo_framed"] = True
shot(8, 3, 1)["on_screen_text"] = "Marquette"
shot(8, 1, 3)["photo_unfade"] = True
shot(4, 3, 2)["map"]["steps"][1]["view"]["span"] = 0.31  # one kind of picture in both steps (below 0.3: aerial photograph)
for c, p, k in ((6, 3, 1), (8, 1, 5)):  # the postcard's own lettering stood cut in half at the top edge
    shot(c, p, k)["photo_crop"] = [0.008, 0.135, 0.992, 0.985]
# Third look (stills of 20:57)
shot(3, 8, 3).pop("year", None)  # the photograph is of 1900-1910, the strike of 1913
shot(3, 11, 1)["photo_crop"] = [0.025, 0.04, 0.975, 0.80]  # without the card's torn edge and its handwriting (74 victims, today 73)
quincy = shot(3, 13, 1)["map"]["steps"][0]
quincy["places"] = [x for x in quincy["places"] if x["name"] != "Houghton"]  # two markers on one spot
for q in s["chapters"][2]["paragraphs"][16:]:  # the counties' long name stood across the map
    for x in q["shots"]:
        for st in (x.get("map") or {}).get("steps", []):
            st["highlight"] = [h + ":quiet" if h.startswith("file:copper3") and not h.endswith(":quiet") else h for h in st.get("highlight", [])] or None
            if st["highlight"] is None:
                st.pop("highlight")
shot(6, 1, 1)["map"]["steps"][0]["view"]["lon"] = -89.7  # both halves right of the chapter's title
# A number on an empty dark ground says less than it could: the fitting photograph behind it, dark and soft (pipeline/backdrop.py).
for (c, p, k), name, crop in (
        ((3, 3, 2), "Gfp-michigan-fort-wilkens-state-park-row-of-houses.jpg", None), ((3, 5, 1), "Calumet and Hecla smelters, Lake Linden, Mich..jpg", None),
        ((3, 11, 2), MEDIA + "calumet1900.jpg", None), ((3, 13, 3), "Shaft No. 2, Quincy Copper Mine, Hancock, Mich..jpg", None),
        ((4, 4, 1), "Lower Harbor Ore Dock, 2025.jpg", None), ((4, 6, 3), "Fayette Blast Furnace Complex.jpg", None), ((4, 8, 2), MATCH, None),
        ((4, 10, 3), "North Country Scenic Trail Hiawatha National Forest.jpg", None), ((5, 1, 2), "Lake Superior - Whitefish Point (15437931986).jpg", None),
        ((5, 2, 2), CHURCHES, None), ((5, 3, 1), None, [0.112, 0.42, 0.486, 0.80]), ((5, 4, 2), "Soo Locks 2020-09-06.jpg", None),
        ((6, 7, 2), "Marquette Harbor Lighthouse in January 2025.jpg", None), ((7, 3, 2), "B-52H Nemesis Nose Art.jpeg", None),
        ((7, 6, 1), "Portage Lake on the Keweenaw Waterway, Michigan.jpg", None), ((7, 7, 2), "Pictured Rocks National Lakeshore, Michigan.jpg", None),
        ((7, 9, 1), "Michigan State Capitol Building.jpg", None)):
    x = shot(c, p, k)
    if x["type"] != "stat":  # the numbering of the opening of a paragraph changed above: the paragraph's own number card
        x = next(y for y in s["chapters"][c - 1]["paragraphs"][p - 1]["shots"] if y["type"] == "stat")
    if name:
        x["backdrop"] = name if name.startswith("repo:") else "File:" + name
    if crop:
        x["backdrop_crop"] = crop

s["youtube"].update(title=s["title"], title_candidates=[s["title"], "Why Almost Nobody Lives in Michigan's Upper Peninsula", "Where Did Michigan's Copper Fortune Go?"], description=(
    "In 1843 a single lump of pure copper, about 3,700 pounds, came out of the woods of Michigan's Upper Peninsula. From 1845 to 1887, no region in the United "
    "States produced more copper. Today only about 3 percent of Michigan's people live there. In 1910 it was about a ninth, and the winters were just as long. So "
    "where did the fortune go, and why does almost nobody live in the U.P.? " + s["youtube"]["description"][s["youtube"]["description"].index("We follow the copper"):]))
s["youtube"]["tags"][2:2] = ["Michigan copper", "Keweenaw copper rush"]

recut = load(OPEN / "voice_recut.json")
recut = {k: v for k, v in recut.items() if k == "gap" or k in ("c01p01", "c01p02", "c01p03", "c01p04")}
recut["c03p03"] = [["upper-peninsula", "c03p03", 39, words - 1]]
recut["c03p05"] = [["upper-peninsula", "c03p05", 13, said - 1]]
(HERE / "voice_recut.json").write_text(json.dumps(recut, indent=1), encoding="utf-8")
# The first minute alone, to watch before the whole video is rendered (kept out of git): pipeline/run.py prepare upper-peninsula-minute
clip = json.loads(json.dumps({**s, "chapters": [s["chapters"][0], {**s["chapters"][1], "paragraphs": s["chapters"][1]["paragraphs"][:2]}]}))
clip.update(title="Michigan: the first minute", legacy_length=True, auto_outro=False, end_card=False)
[clip.pop(k, None) for k in ("outro_region", "outro_sec")]
minute = HERE.parent / "upper-peninsula-minute"
shutil.rmtree(minute, ignore_errors=True)
shutil.copytree(HERE / "geo", minute / "geo")
(minute / "voice").mkdir()
for pid in ("c01p01", "c01p02", "c01p03", "c01p04", "c02p01", "c02p02"):
    for end in (".flac", ".json"):
        if (HERE / "voice" / (pid + end)).exists():
            shutil.copy(HERE / "voice" / (pid + end), minute / "voice")
(minute / "script.json").write_text(json.dumps(clip, ensure_ascii=False, indent=1), encoding="utf-8")
(HERE / "script.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
print(sum(len(c["paragraphs"]) for c in s["chapters"]), "paragraphs,", sum(len(q["shots"]) for c in s["chapters"] for q in c["paragraphs"]), "shots")
