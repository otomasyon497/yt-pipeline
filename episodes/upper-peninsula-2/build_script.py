"""Michigan, second making (25 Dec 2026): the finished text of episodes/upper-peninsula with the new opening, rendered whole with
today's pipeline. The render of 13 Dec carried faults that were mended afterwards (Maryland in Africa, Montana in Bulgaria,
captions across the frame of a painting, "88,098PEOPLE"), so it is not patched but drawn again. No new voice: voice_recut.json.

    python episodes/upper-peninsula-2/build_script.py    # writes script.json and voice_recut.json
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD, OPEN = HERE.parent / "upper-peninsula", HERE.parent / "upper-peninsula-open"
load = lambda p: json.loads(p.read_text(encoding="utf-8"))

s, first = load(OLD / "script.json"), load(OPEN / "script.json")
s["title"] = "Michigan's Upper Peninsula Is Hiding a Lost Fortune"
s["map_terrain"] = True
s["chapters"][0] = first["chapters"][0]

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
                v["span"] = 29.9 if 29.9 < v["span"] < 37 else v["span"]
shot(3, 3, 2)["at"] = "six years before the"
shot(3, 13, 3)["at"] = "for almost nine thousand"
shot(5, 11, 1)["now"]["at"] = "for months every year,"
shot(8, 3, 3).update(photo="File:Traditional Yooper pasty, Munising, Michigan, June 2009.jpg", on_screen_text="A Yooper pasty, Munising: the Cornish miners' meat pie")
counties = json.loads(json.dumps(shot(7, 1, 1)))
del shot(7, 1, 1)["on_screen_text"]
counties["at"] = "All fifteen of its"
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
(HERE / "script.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
print(sum(len(c["paragraphs"]) for c in s["chapters"]), "paragraphs,", sum(len(q["shots"]) for c in s["chapters"] for q in c["paragraphs"]), "shots")
