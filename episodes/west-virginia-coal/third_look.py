"""25 Dec 2026, evening: what the look through West Virginia's stills showed (run 51815181018). Run once after grounds.py.

    python episodes/west-virginia-coal/third_look.py"""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "script.json"
s = json.loads(P.read_text(encoding="utf-8"))
para = lambda c, p: s["chapters"][c - 1]["paragraphs"][p - 1]
shot = lambda c, p, k: para(c, p)["shots"][k - 1]


def split(c, p, k, at, first, second):
    """A map shot becomes two at the step `at`: relief before it, aerial photographs from it on (or the other way round)."""
    x = shot(c, p, k)
    steps = x["map"]["steps"]
    i = next(i for i, st in enumerate(steps) if st.get("at") == at)
    y = json.loads(json.dumps(x))
    y["at"], y["map"]["steps"] = at, steps[i:]
    y["map"]["steps"][0].pop("at")
    y["map"]["steps"][0].pop("clear", None)
    x["map"]["steps"] = steps[:i]
    for z, sat in ((x, first), (y, second)):
        z["map"].pop("satellite", None)
        if sat:
            z["map"]["satellite"] = True
    y["map"]["cut"] = True
    para(c, p)["shots"].insert(k, y)


# 0:00 the wide map of the opening stood dark because its last step is an aerial photograph: two shots, relief and photograph
split(1, 1, 1, "so why build", False, True)
# 3:02 the same at the start of "Coal Fills the Hollows"
split(3, 1, 1, "Look at the southern", False, True)
# 0:42 the words under 76 % lay across the county's border
st = shot(1, 2, 3)["map"]["steps"][0]
st["view"] = {"lon": -81.6, "lat": 37.496, "span": 1.75}
for c, where in zip(st["callouts"], ([-81.56, 37.63], [-81.66, 37.4])):
    c["where"], c["label"] = where, "OWNED BY TOP 10"
# the slides of 1974 have lost their blue: their colours come back (photo_unfade)
for at in ((2, 6, 2), (5, 3, 4), (6, 2, 2), (6, 3, 1)):
    assert "1974" in shot(*at)["on_screen_text"], at
    shot(*at)["photo_unfade"] = True
# 17:49 the sentence names the Upper Peninsula, the map showed all of Michigan with its lakes
shutil.copy(HERE.parent / "upper-peninsula-2" / "geo" / "up.geojson", HERE / "geo" / "up.geojson")
steps = shot(9, 5, 1)["map"]["steps"]
for st in steps:
    st["highlight"] = ["file:up.geojson@red" if h.startswith("Michigan") else h for h in st["highlight"]]
steps[0]["view"] = {"lon": -87.0, "lat": 45.4, "span": 17.0}
P.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(sum(len(q["shots"]) for c in s["chapters"] for q in c["paragraphs"]), "shots")
