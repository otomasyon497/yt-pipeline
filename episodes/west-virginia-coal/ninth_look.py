"""Third round, 26 December 2026: what `pipeline/run.py names west-virginia-coal` marked (numbers on a border, -61 % on -55 %). Ran ONCE; it refuses to run twice.

    python episodes/west-virginia-coal/ninth_look.py
"""
import json
from pathlib import Path

PATH = Path(__file__).resolve().parent / "script.json"
s = json.loads(PATH.read_text(encoding="utf-8"))
SEA, VIEW = [-73.4, 36.7], {"lon": -78.6, "lat": 38.6, "span": 15.0}


def steps(c: int, p: int, i: int) -> list[dict]:
    return s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][i - 1]["map"]["steps"]


def number(st: dict, value: str) -> dict:
    return next(c for c in st["callouts"] if c["value"] == value)


assert number(steps(4, 7, 1)[1], "2,300 SQ MI")["where"] == [-78.0, 36.2], "already done"
number(steps(2, 5, 1)[1], "19%")["where"] = [-74.2, 37.0]
for st in steps(4, 7, 1):
    st["view"] = dict(VIEW)
number(steps(4, 7, 1)[1], "2,300 SQ MI")["where"] = list(SEA)
number(steps(5, 1, 1)[1], "COAL + TIMBER")["where"] = [-83.0, 37.45]
for st in steps(5, 4, 1)[2:]:  # near enough for a whole number inside each county
    st["view"] = {"lon": -81.71, "lat": 37.613, "span": 2.3}
number(steps(5, 4, 1)[2], "76%")["where"] = [-81.55, 37.61]
number(steps(5, 4, 1)[3], "63%")["where"] = [-81.69, 37.355]
number(steps(5, 4, 1)[4], "61%")["where"] = [-81.94, 37.84]
number(steps(7, 4, 1)[1], "+22,451")["where"] = [-73.6, 36.7]
number(steps(7, 4, 1)[2], "132,923")["where"] = [-73.6, 37.7]  # the two to compare stand under each other
number(steps(7, 4, 1)[3], "85,003")["where"] = [-73.6, 35.7]
for st in steps(7, 7, 3):
    st["view"] = {"lon": -81.87, "lat": 37.613, "span": 2.4}
number(steps(7, 7, 3)[0], "−83%")["where"] = [-81.65, 37.385]
number(steps(7, 7, 3)[1], "−61%")["where"] = [-81.93, 37.85]
number(steps(7, 7, 3)[2], "−55%")["where"] = [-82.64, 37.72]  # Mingo is a narrow crescent: beside it
owned = s["chapters"][4]["paragraphs"][3]["shots"][0]
owned["on_screen_text"] = "Private land held by ten owners, 2013"
for st, name in zip(steps(5, 4, 1)[2:], ("WYOMING", "McDOWELL", "LOGAN")):  # short captions fit inside the counties; the names stand there once
    st["callouts"][0]["label"] = name
    st["highlight"] = [h + ":quiet" for h in st["highlight"]]
for st in steps(3, 6, 1):  # "Now watch McDowell County grow": its name was never on the picture
    st["callouts"][0]["label"] = st["callouts"][0]["label"].replace("PEOPLE IN", "McDOWELL COUNTY,")
    st["highlight"] = [h + ":quiet" for h in st["highlight"]]
PATH.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("done")
