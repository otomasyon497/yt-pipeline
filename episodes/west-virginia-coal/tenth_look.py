"""Fourth round, 26 December 2026: `tools/episode_check.py` marked one map view (-78.6, 38.6, 15 degrees) used six times after the numbers had been moved onto the sea. A picture may come back
once, so five of the six get a picture of their own. Ran ONCE; it refuses to run twice.

    python episodes/west-virginia-coal/tenth_look.py
"""
import json
from pathlib import Path

PATH = Path(__file__).resolve().parent / "script.json"
s = json.loads(PATH.read_text(encoding="utf-8"))


def shot(c: int, p: int, i: int) -> dict:
    return s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][i - 1]


def view(lon: float, lat: float, span: float) -> dict:
    return {"lon": lon, "lat": lat, "span": span}


assert shot(7, 8, 2)["type"] == "map", "already done"

# surface mines: Central Appalachia in the middle, not the state alone
mines = shot(4, 7, 1)["map"]["steps"]
for st in mines:
    st["view"] = view(-79.6, 37.3, 15.4)
mines[1]["callouts"][0].update(where=[-73.5, 36.2], label="CLEARED FOR COAL")

# "more people are moving in than moving out": where they come from. IRS, state migration data 2023-24, people on tax returns (n2),
# moved in minus moved out: Virginia 6,973 - 4,559 = +2,414, Maryland 4,488 - 2,649 = +1,839; all states together +4,705.
shot(6, 6, 3)["map"]["steps"] = [{
    "view": view(-78.9, 38.9, 9.0), "highlight": ["West Virginia@red"],
    "arrows": [{"from": [-77.45, 37.55], "to": [-80.3, 38.35], "color": "alt", "bend": 0.2, "label": "Virginia +2,414"},
               {"from": [-76.6, 39.3], "to": [-79.35, 39.2], "color": "alt", "bend": 0.2, "label": "Maryland +1,839"}]}]
shot(6, 6, 3)["on_screen_text"] = "Moved in minus moved out, 2023-24 (IRS)"

# "the lowest share in the country": the country
work = shot(7, 6, 2)["map"]["steps"][0]
work["view"] = view(-92.0, 38.0, 56.0)
work["callouts"][0]["where"] = [-70.5, 30.6]

# 1,500 people brought in against 47,920 more deaths than births: two bars to one scale say it at a glance
second = shot(7, 8, 2)
second.clear()
second.update({"type": "chart", "at": "and by the summer", "chart": {
    "type": "bar", "title": "People gained, people lost", "unit": "",
    "data": [["Brought in by the program since 2021", 1500], ["More deaths than births, 2020-25", 47920]],
    "source": "Ascend West Virginia; US Census Bureau", "highlight": 1, "reveal": ["deaths outnumbered births by"]}})

# "more visits than the whole state has people"
people = shot(8, 2, 4)["map"]["steps"][0]
people["view"] = view(-78.1, 38.7, 11.2)
people["callouts"][0]["where"] = [-73.9, 36.95]

PATH.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("done")
