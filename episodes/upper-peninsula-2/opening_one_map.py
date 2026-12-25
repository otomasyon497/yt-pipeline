"""Michigan's opening on one map (user, 25 Dec 2026, 23:28), see opening-one-map.md. Voice and words stay, only the pictures are new.

    python episodes/upper-peninsula-2/opening_one_map.py sample   # writes the local sample episode upper-peninsula-giris (never committed)
    python episodes/upper-peninsula-2/opening_one_map.py apply    # puts the opening into script.json (after the user's yes)
"""
import json
import shutil
import sys
from pathlib import Path

from shapely.geometry import LineString

HERE = Path(__file__).resolve().parent
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
UP, LP, COPPER = "file:up.geojson", "file:lp.geojson", "file:copper3.geojson"
BOULDER = [-89.31, 46.70]  # the West Branch of the Ontonagon, near Victoria, where the lump lay
view = lambda lon, lat, span: {"lon": lon, "lat": lat, "span": span}


def river(name: str, label: str = "", seconds: float = 1.5) -> dict:
    line = LineString(load(HERE / "geo" / f"{name}.geojson")["features"][0]["geometry"]["coordinates"]).simplify(0.004)
    pts = [[round(x, 4), round(y, 4)] for x, y in line.coords]
    if pts[0][1] > pts[-1][1]:  # it draws itself from the woods down to the lake
        pts.reverse()
    return {"from": pts[0], "via": pts[1:-1], "to": pts[-1], "mode": "river", "label": label, "color": "blue", "seconds": seconds}


def opening() -> list[list[dict]]:
    boulder = {"photo": "File:Ontonagon Copper Boulder.jpg", "at": BOULDER, "where": [-90.25, 47.24], "width": 0.33, "crop": [0.14, 0.15, 0.83, 0.77],
               "caption": "The Ontonagon Boulder", "keep": True}
    bars = {"photo": "File:Copper for shipment, Houghton, Mich. 1.jpg", "at": [-88.569, 47.122], "where": [-87.0, 47.33], "width": 0.35, "crop": [0.03, 0.17, 0.97, 0.94],
            "caption": "Copper bars at Houghton, around 1906", "keep": True}
    winter = {"photo": "File:Ice along Lake Superior (1c79e9e3-cee2-42c8-9ca3-d4300b9991a8).JPG", "at": [-86.46, 46.56], "where": [-85.55, 47.35], "width": 0.34,
              "crop": [0.0, 0.06, 1.0, 0.9], "caption": "Winter on Lake Superior, at Pictured Rocks", "keep": True}
    crowd = {"photo": "File:Independence Day, Keweenaw National Historical Park, 1909. (97146159a2764afeb269acd23576f9bf).jpg", "at": [-88.454, 47.2466], "where": [-85.75, 47.32],
             "width": 0.34, "crop": [0.03, 0.10, 0.97, 0.94], "caption": "Calumet, July 4, 1909", "keep": True}
    detroit = {"name": "Detroit", "lon": -83.0458, "lat": 42.3314, "kind": "city", "label": "Detroit"}
    red = f"{UP}@red"  # the same outline from the first second to the end of the opening: it never draws itself twice
    one = [{"type": "map", "at": 0, "year": 1843, "map": {"cut": True, "steps": [
        {"view": view(-86.4, 44.95, 18.4), "highlight": [red], "places": [detroit]},
        {"at": "a Detroit merchant", "arrows": [{"from": [-83.0458, 42.3314], "to": BOULDER, "color": "accent", "bend": 0.18}]},
        {"at": "a single lump of", "clear": ["arrow"], "view": view(-89.05, 46.86, 5.0), "cards": [boulder]},
        {"at": "out of the woods", "routes": [river("ont_main", "Ontonagon River", 1.2), river("ont_west"), river("ont_south"), river("ont_middle"), river("ont_east")]},
        {"at": "about thirty-seven hundred", "callouts": [{"where": [-87.75, 46.38], "value": "3,700 LB", "label": "ONE PIECE OF PURE COPPER", "color": "gold"}]},
    ]}}]
    two = [{"type": "map", "at": 0, "map": {"names": False, "steps": [
        {"clear": True, "view": view(-88.35, 47.12, 5.9), "highlight": [f"{COPPER}@accent:quiet"], "cards": [bars]},
        {"at": "no region in the", "callouts": [{"where": [-90.0, 47.55], "value": "NO. 1", "label": "IN U.S. COPPER, 1845-1887", "color": "gold"}]},
        {"at": "Yet only three percent", "clear": True, "view": view(-86.35, 45.0, 16.2), "highlight": [red, f"{LP}@neutral:quiet"],
         "callouts": [{"where": [-86.0, 47.75], "value": "3%", "label": "LIVE UP HERE", "color": "red"}, {"where": [-84.35, 42.95], "value": "97%", "label": "LIVE DOWN HERE"}]},
    ]}}]
    three = [{"type": "map", "at": 0, "map": {"names": False, "steps": [
                 {"view": view(-87.0, 46.5, 9.4), "highlight": [red], "cards": [winter]},
                 {"at": "and about a ninth", "clear": ["card"], "cards": [crowd],
                  "callouts": [{"where": [-90.55, 47.38], "value": "1 IN 9", "label": "LIVED UP HERE IN 1910", "color": "gold"}]}]}},
             # the question stands on the map in the numbers' lettering: a text box would make every map of this block smaller (maps.fit)
             {"type": "map", "at": "So why does almost", "map": {"steps": [
                 {"clear": True, "layer": "night", "view": view(-86.0, 44.75, 15.5), "highlight": [red],
                  "places": [detroit, {"name": "Chicago", "lon": -87.6298, "lat": 41.8781, "kind": "city", "label": "Chicago"}],
                  "callouts": [{"where": [-85.2, 48.1], "value": "WHY?", "label": "ALMOST NOBODY LIVES HERE"}]}]}}]
    four = [{"type": "map", "at": 0, "map": {"steps": [
        {"clear": True, "layer": "day", "view": view(-86.2, 44.95, 15.0), "highlight": [red]},
        {"at": "Michigan never wanted this", "highlight": [f"{LP}@neutral"], "view": view(-86.4, 44.4, 16.5)}]}}]
    return [one, two, three, four]


def script(s: dict) -> dict:
    for p, shots in zip(s["chapters"][0]["paragraphs"], opening()):
        p["shots"] = shots
    s["chapters"][1]["paragraphs"][0]["shots"][0]["map"].pop("cut", None)  # the same map runs on into chapter 1
    return s


if __name__ == "__main__":
    s = script(load(HERE / "script.json"))
    if sys.argv[1] == "apply":
        (HERE / "script.json").write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    else:
        out = HERE.parent / "upper-peninsula-giris"
        if out.exists():
            shutil.rmtree(out)
        (out / "voice").mkdir(parents=True)
        shutil.copytree(HERE / "geo", out / "geo")
        for k in ("c01p01", "c01p02", "c01p03", "c01p04", "c02p01"):
            for e in ("flac", "json"):
                shutil.copy(HERE / "voice" / f"{k}.{e}", out / "voice" / f"{k}.{e}")
        shutil.copy(HERE / "pronunciations.json", out)
        s["chapters"] = [s["chapters"][0], {**s["chapters"][1], "paragraphs": s["chapters"][1]["paragraphs"][:1]}]
        s.pop("outro", None)
        s.update(legacy_length=True, auto_outro=False, end_card=False)
        (out / "script.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
        print("sample written", out)
