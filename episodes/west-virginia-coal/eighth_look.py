"""Second round after the storyboard of 26 December 2026 (opening2.md, a-f): the coloured county map becomes a living map (55 counties, 1950 to 2025, panel on the
left), one name at Blair Mountain, two crops, the flood number in red. Ran ONCE on 26 December; it refuses to run twice.

    python episodes/west-virginia-coal/eighth_look.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATH = HERE / "script.json"
s = json.loads(PATH.read_text(encoding="utf-8"))


def shot(c: int, p: int, i: int) -> dict:
    return s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][i - 1]


pop = json.loads((HERE / "geo/county_population.json").read_text(encoding="utf-8"))
assert len(pop["values"]) == 55 and sum(v[-1] < v[0] for v in pop["values"].values()) == 40
grow = shot(7, 7, 1)
assert "living" not in grow["map"]["steps"][0], "already done"
view = {"lon": -81.6, "lat": 38.95, "span": 12.0}
washington = grow["map"]["steps"][1]["places"]
grow.pop("on_screen_text", None)  # the panel says it
grow["map"] = {"cut": True, "steps": [
    {"view": {"lon": -81.4, "lat": 38.95, "span": 14.0}, "living": {"file": "file:counties55.geojson", "key": "area", "years": pop["years"], "values": pop["values"], "title": "People in 55 counties", "side": "left"}},
    {"at": "In the far east,", "view": view},
    {"at": "within commuting reach", "year": 2025, "view": view, "places": washington, "callouts": [{"where": [-78.7, 40.3], "value": "4.6×", "label": "BERKELEY COUNTY SINCE 1950", "color": "teal"}]}]}
march = shot(3, 9, 2)["map"]["steps"][0]
march["places"] = [p for p in march["places"] if p["name"] != "Logan"]
assert len(march["places"]) == 1
shot(4, 2, 4)["photo_crop"] = [0.02, 0.055, 0.975, 0.945]
shot(3, 10, 2)["photo_crop"] = [0.035, 0.035, 0.985, 0.94]
flood = shot(6, 1, 3)["map"]["steps"][1]["callouts"][0]
assert flood["value"] == "HIGH"
flood["color"] = "red"
PATH.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("done")
