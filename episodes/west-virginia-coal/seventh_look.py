"""Corrections after the storyboard of 26 December 2026 (opening2.md): numbers off the state's outline onto the sea, McDowell named once,
the march's arrow beside its label, two scans without their black strips. Ran ONCE on 26 December; it refuses to run twice.

    python episodes/west-virginia-coal/seventh_look.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATH = HERE / "script.json"
s = json.loads(PATH.read_text(encoding="utf-8"))
SEA, VIEW = [-73.4, 36.7], {"lon": -78.6, "lat": 38.6, "span": 15.0}  # the state on the left, the number on the dark sea (as WHY? in the opening)


def steps(c: int, p: int, i: int) -> list[dict]:
    return s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][i - 1]["map"]["steps"]


assert steps(5, 2, 3)[0]["callouts"][0]["where"] == [-80.6, 38.7], "already done"
for (c, p, i, k), value in {(5, 2, 3, 0): "0 OF 10", (6, 6, 3, 0): "+22,451", (7, 6, 2, 0): "53.8%", (7, 8, 2, 0): "~1,500", (7, 8, 2, 1): "−47,920", (8, 2, 4, 0): "1.77M"}.items():
    st = steps(c, p, i)[k]
    assert st["callouts"][0]["value"] == value, (c, p, i, k, st["callouts"][0]["value"])
    st["view"], st["callouts"][0]["where"] = dict(VIEW), list(SEA)
age = steps(7, 5, 2)[0]
assert age["callouts"][0]["value"] == "43.0"
age["callouts"][0]["where"] = [-71.4, 37.4]
for st in steps(7, 7, 3):  # the callout under each number says the county's name
    st["highlight"] = [h + ":quiet" for h in st["highlight"]]
march = steps(3, 9, 2)[0]["arrows"][0]
assert march["to"] == [-81.83, 37.89]
march["to"] = [-81.755, 37.958]
for (c, p, i), crop in {(4, 2, 4): [0.02, 0.05, 0.98, 0.98], (3, 10, 2): [0.035, 0.02, 0.985, 0.98]}.items():
    shot = s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][i - 1]
    assert shot["type"] == "photo" and "photo_crop" not in shot
    shot["photo_crop"] = crop
PATH.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("done")
