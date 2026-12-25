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
