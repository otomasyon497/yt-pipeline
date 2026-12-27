"""Twelfth look (27 Dec 2026), after the user's remarks on the Ozarks film: the same rules for this film (docs/script-rules.md, "Maps that say something").
Ran ONCE on script.json: never again. The opening stays one map to the eye, in three blocks (the ground is ESA's clear composite only where no view is wider than 16 degrees):
A 0:00 clear ground, towns, roads | B the fifty states, then night with golden lights, one for every hundred people | C day again, the shape of the land from space."""
import json
from pathlib import Path

P = Path(__file__).with_name("script.json")
s = json.loads(P.read_text(encoding="utf-8"))
assert "map_details" not in s, "ran already"
shot = lambda c, p, i: s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][i - 1]
WV = "file:wv_state.geojson@red"
A_END, NIGHT = {"lon": -78.7, "lat": 37.95, "span": 11.5}, {"lon": -78.6, "lat": 38.6, "span": 15.0}

a = shot(1, 1, 1)["map"]
assert a["steps"][-1]["view"] == A_END
a["satellite"] = True

b = shot(1, 2, 1)["map"]
usa, why = b["steps"]
why.pop("layer")
b["cut"] = True
b["steps"] = [{"view": A_END, "highlight": [WV]}, {"at": "of all fifty", **usa}, {**why, "highlight": [WV]}]

c = shot(1, 3, 1)["map"]
c.update(cut=True, satellite=True, steps=[{"view": NIGHT, "highlight": [WV]}, {"at": "the one you can", "view": {"lon": -80.6, "lat": 38.75, "span": 9.0}}])
shot(2, 1, 1)["map"]["satellite"] = True  # goes on in C

for k in ((2, 1, 3), (2, 5, 1), (2, 5, 3), (3, 1, 1), (3, 2, 4), (3, 3, 1), (4, 6, 2), (6, 4, 1)):
    shot(*k)["map"]["satellite"] = True
ohio = shot(2, 5, 1)["map"]["steps"][1]
ohio["view"] = {"lon": -81.0, "lat": 39.95, "span": 15.9}  # all marks inside the safe frame, else the view is widened over 16 degrees and the ground turns flat green
ohio["callouts"][1]["where"] = [-80.6, 38.75]  # each number inside its own state
ohio["highlight"] = ["Ohio@neutral:quiet"]  # its big name stood in Pennsylvania; the small one stands under the number

BIG = ["Charleston, WV", "Huntington, WV", "Morgantown, WV", "Pittsburgh, PA", "Washington, DC", "Columbus, OH"]
s["map_details"] = {
    "c01p01s01": {"towns": 12, "also": BIG},
    "c01p02s01": {"towns": 8, "drawn": True, "also": BIG[:1] + BIG[3:], "nights": [{"lights": {"region": 2}, "start": 2, "lead": 0.3, "seconds": 2.2}]},
    "c01p03s01": {"towns": 11, "drawn": True, "also": BIG},
    "c02p01s03": {"towns": 9, "also": BIG}, "c02p05s01": {"towns": 10, "also": BIG}, "c02p05s03": {"towns": 8, "also": ["Welch, WV"]},
    "c03p01s01": {"towns": 9, "also": ["Charleston, WV", "Welch, WV"]}, "c03p02s04": {"towns": 7}, "c03p03s01": {"towns": 9, "also": ["Roanoke, VA", "Lynchburg, VA"]},
    "c04p06s02": {"towns": 8}, "c05p07s01": {"towns": 4}, "c06p03s02": {"towns": 4}, "c06p04s01": {"towns": 9, "also": ["Welch, WV", "Charleston, WV"]}, "c09p03s01": {"towns": 3},
    "outro": {"towns": 9, "also": BIG, "nights": [{"lights": {"region": 0}, "start": 0, "lead": -0.9, "seconds": 1.8, "note": ""}]},
}
# the close views that had no name on them (episode_check): the towns, and the creek the families went back to
WELCH, GARY, COALWOOD = ({"name": n, "lon": x, "lat": y, "kind": "pin", "label": n} for n, x, y in (("Welch", -81.5847, 37.4333), ("Gary", -81.5364, 37.3614), ("Coalwood", -81.6525, 37.3872)))
v = shot(5, 7, 1)["map"]["steps"]
v[0].update(view={"lon": -81.632, "lat": 37.372, "span": 0.12}, places=[COALWOOD])
v[1].update(places=[GARY])
v[2].update(places=[WELCH])
creek = json.loads((P.parent / "geo" / "creeks.json").read_text(encoding="utf-8"))["buffalo"]
part = [q for q in creek if -81.748 < q[0] < -81.674 and 37.77 < q[1] < 37.81]
low = shot(6, 3, 3)["map"]["steps"]
low[0].update(routes=[{"from": part[0], "via": part[1:-1], "to": part[-1], "mode": "line", "label": "Buffalo Creek", "color": "blue", "seconds": 2.2}])
for x in low:
    x["view"]["lat"] = 37.797  # the whole line stays in the frame
shot(9, 3, 1)["map"]["steps"][0]["places"] = [WELCH]
# the dams stood on the Middle Fork, above the village of Saunders (USGS river map; the pin was on the village)
shot(6, 3, 2)["map"]["steps"][0]["places"] = [{"name": "Buffalo Creek dams", "lon": -81.6638, "lat": 37.7972, "kind": "pin", "label": "The dams"}]
# a map needs four seconds (six had 2.7 to 3.4): the picture before or after gives up a second, one map runs on into the next paragraph
shot(4, 5, 2)["at"] = "residents, and McDowell"
shot(8, 3, 1)["map"]["cut"] = False
shot(8, 3, 1)["map"]["steps"][0]["view"]["lon"] = -82.0  # Smith Mountain Lake at the right edge looked like a blue arrow pointing at nothing
shot(8, 3, 1)["map"]["steps"][0].update(highlight=["file:coalfields.geojson@red:quiet"], places=[{"name": "Southern coalfields", "lon": -81.85, "lat": 38.16, "kind": "label", "label": "SOUTHERN COALFIELDS"}])  # found no room for its name by itself
shot(8, 3, 3)["at"] = "for the Hatfield-McCoy Trails"
shot(9, 1, 2)["at"] = "room to grow, and"
shot(9, 1, 5)["at"] = "for so many years"
shot(9, 1, 4)["map"]["steps"][0]["routes"][0]["seconds"] = 2.0  # the creek's name needs its time after the line
# four close relief maps that showed a green area and hardly a place (3:31, 5:22, 11:30, 12:33): clear ground with towns and roads
for c, q, i, det in ((3, 3, 3, {"towns": 4}), (3, 9, 2, {"towns": 8, "also": ["Charleston, WV", "Logan, WV", "Madison, WV"]}), (6, 1, 3, {"towns": 5}), (6, 5, 1, {"towns": 4})):
    shot(c, q, i)["map"]["satellite"] = True
    s["map_details"][f"c{c:02d}p{q:02d}s{i:02d}"] = det
s["map_details"] = dict(sorted(s["map_details"].items()))
shot(6, 5, 1)["map"]["steps"][1]["routes"][0]["seconds"] = 2.0  # Tug Fork: its name needs its time after the line
P.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print("written")
