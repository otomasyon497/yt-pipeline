"""West Virginia's opening on one map (26 Dec 2026), see opening2.md: new words (80), our own look, no cut into chapter 1.

    python episodes/west-virginia-coal/opening_one_map.py sample   # writes the silent sample episode west-virginia-giris (never committed)
    python episodes/west-virginia-coal/opening_one_map.py apply    # puts text and pictures into script.json (only after the user's yes; then voice c01p01, c01p02)
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
view = lambda lon, lat, span: {"lon": lon, "lat": lat, "span": span}
WV, WYOMING, GREW = "file:wv_state.geojson", "file:county_wyoming.geojson", "file:states_grew.geojson"
GARY, WASHINGTON = [-81.5364, 37.3614], [-77.0369, 38.9072]
ONE = ("Who really owns West Virginia? Most people know it for one thing: coal. But in one of its counties, ten owners held three quarters of all the private land at the last count. "
       "The deal that let machines take the miners' jobs was signed by the miners' own union.")
TWO = ("And of all fifty states, this is the only one with fewer people today than in 1950. So how does a state that digs more coal than any other but Wyoming end up with so little left?")
LAST = "The first reason is the one you can see from space: the shape of the land."  # stays as recorded (the end of the old c01p02)


def opening() -> list[list[dict]]:
    # two photographs the film does not use anywhere else
    miners = {"photo": "File:Miners going into lamp house to get their safety lamps. U.S. Coal and Coke Company, Gary Mines, Gary, McDowell... - NARA - 540799.jpg",
              "at": GARY, "where": [-84.95, 38.78], "width": 0.36, "crop": [0.03, 0.16, 0.955, 0.90], "caption": "Miners going for their lamps, Gary, August 1946", "keep": True}
    lewis = {"photo": "File:Cameramen set stage for John L. Lewis before senate committee. Washington, D.C., Nov. 30. Amid the flashes of cameramen and while Senators listened attentively, "
                      "CIO head John L. Lewis today LCCN2016874446.jpg",
             "at": WASHINGTON, "where": [-75.45, 37.3], "width": 0.34, "crop": [0.10, 0.06, 0.90, 0.70], "caption": "John L. Lewis, the miners' union president, 1938", "keep": True}
    red = f"{WV}@red"  # the same outline from the first second to the end: it never draws itself twice
    one = [{"type": "map", "at": 0, "map": {"cut": True, "steps": [
        {"view": view(-80.4, 38.85, 13.0), "highlight": [red]},
        # what a step lists has to fit into its view: the state is not listed again where the camera goes close, it stays from the first step
        {"at": "Most people know it", "view": view(-82.6, 38.2, 8.2), "cards": [miners]},
        {"at": "But in one of its", "clear": ["card"], "view": view(-81.35, 37.62, 2.3), "highlight": [f"{WYOMING}@accent"],
         "callouts": [{"where": [-80.78, 37.72], "value": "76%", "label": "HELD BY TEN OWNERS, 2013", "color": "gold"}]},
        {"at": "The deal that let", "clear": True, "view": view(-78.7, 38.25, 11.5), "highlight": [red], "cards": [lewis]},
    ]}}]
    two = [{"type": "map", "at": 0, "map": {"names": False, "steps": [
        # every state that grew turns blue, one stays red: the sentence can be seen
        {"clear": True, "view": view(-96.0, 38.6, 58.0), "highlight": [f"{GREW}@blue:quiet", red],
         "callouts": [{"where": [-74.6, 29.6], "value": "THE ONLY ONE", "label": "SMALLER THAN IN 1950", "color": "red"}]},
        {"at": "So how does a", "clear": True, "layer": "night", "view": view(-78.6, 38.6, 15.0), "highlight": [red],
         "callouts": [{"where": [-73.4, 36.7], "value": "WHY?", "label": "SO MUCH COAL, SO LITTLE LEFT"}]},
    ]}}]
    three = [{"type": "map", "at": 0, "map": {"steps": [{"clear": True, "layer": "day", "view": view(-80.6, 38.75, 9.0), "highlight": [red]}]}}]
    return [one, two, three]


def script(s: dict) -> dict:
    ch = s["chapters"][0]
    ch["paragraphs"] = [{**ch["paragraphs"][0], "text": t, "shots": x} for t, x in zip((ONE, TWO, LAST), opening())]
    s["chapters"][1]["paragraphs"][0]["shots"][0]["map"].pop("cut", None)  # the same map runs on into chapter 1
    return s


if __name__ == "__main__":
    s = script(load(HERE / "script.json"))
    if sys.argv[1] == "apply":
        sys.exit("only after the user's yes; the voices c01p01.. move: see voice_recut in episodes/upper-peninsula-2")
    out = HERE.parent / "west-virginia-giris"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copytree(HERE / "geo", out / "geo")
    if (HERE / "pronunciations.json").exists():
        shutil.copy(HERE / "pronunciations.json", out)
    s["chapters"] = [s["chapters"][0], {**s["chapters"][1], "paragraphs": s["chapters"][1]["paragraphs"][:1]}]
    s.pop("outro", None)
    s.update(test_clip=True, legacy_length=True, auto_outro=False, end_card=False)
    (out / "script.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    print("sample written", out)
