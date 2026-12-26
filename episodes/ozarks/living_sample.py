"""The first scene of chapter 1 (the ring and the hole) as a silent sample: 62 counties change colour from 1900 to 2025, the panel counts the two
patches that stay red. Writes the local sample episode ozarks-giris (never committed); text = draft, only for the timing.

    python episodes/ozarks/living_sample.py
"""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "ozarks-giris"
TEXT = ("This is the Ozarks: sixty-two counties in Missouri and Arkansas. Now color each one by a single question: are there more people today than in 1900, or fewer? "
        "Let the years run. The edge turns green. Benton County, Arkansas, has ten times as many people as it had then. But the middle turns red, and two patches stay red. "
        "Eleven counties, and every one of them has fewer people today than in 1900.")


def living() -> dict:
    d = json.loads((HERE / "geo/county_population.json").read_text(encoding="utf-8"))
    middle = [d["values"][k] for k in json.loads((HERE / "geo/core.json").read_text(encoding="utf-8"))]  # two patches; five more lie apart
    assert len(middle) == 11 and all(v[-1] < v[0] for v in middle)
    return {"file": "file:ozark_counties.geojson", "key": "area", "years": d["years"], "values": d["values"], "title": "The two red patches", "total": [sum(v[i] for v in middle) for i in range(len(d["years"]))]}


def main() -> None:
    s = json.loads((HERE.parent / "west-virginia-coal/script.json").read_text(encoding="utf-8"))
    near = {"lon": -90.62, "lat": 36.95, "span": 10.2}
    shot = {"type": "map", "at": 0, "map": {"cut": True, "steps": [
        {"view": {"lon": -90.0, "lat": 37.0, "span": 14.0}, "living": living()},
        {"at": "Let the years run.", "view": near},
        {"at": "But the middle turns", "year": 1970, "view": near, "highlight": ["file:ozark_core.geojson@neutral:quiet"]},
        {"at": "has fewer people today", "year": 2025, "view": near}]}}
    s.update(title="The Ozarks (sample)", chapters=[{"title": "THE RING AND THE HOLE", "mood": s["chapters"][0]["mood"], "paragraphs": [{"text": TEXT, "shots": [shot]}]}],
             test_clip=True, legacy_length=True, auto_outro=False, end_card=False, map_light="bright", sources=[])
    s.pop("end_screen_related", None)
    s.pop("outro_region", None)
    OUT.mkdir(exist_ok=True)
    (OUT / "script.json").write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.copytree(HERE / "geo", OUT / "geo", dirs_exist_ok=True)
    print("sample written", OUT)


if __name__ == "__main__":
    main()
