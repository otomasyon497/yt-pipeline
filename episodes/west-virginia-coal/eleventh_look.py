"""Fifth round, 26 December 2026, after GitHub's storyboard of the whole film: fifteen cards and charts stood on an empty dark ground, and one number lay across the coast line.
Every card gets a photograph of its own subject as ground (public domain, CC0 or CC BY; place and time fit the words). Ran ONCE; it refuses to run twice.

    python episodes/west-virginia-coal/eleventh_look.py
"""
import json
from pathlib import Path

PATH = Path(__file__).resolve().parent / "script.json"
s = json.loads(PATH.read_text(encoding="utf-8"))
GROUNDS = {  # card: (photograph, part of it, why it fits)
    'c02p05s02': ('Welch, WV on an overcast morning.png', None,
                  'the town of the plan, squeezed between river and hill (CC0, 2023)'),
    'c03p04s03': ('Houses, coal cars, and church. Note that roofs are asbestos and are in good condition. U.S. Coal and Coke Company... - NARA - 540872.jpg', [0.03, 0.04, 0.95, 0.93],
                  'company houses at Gary, 1946'),
    'c03p05s03': ('Miners going into lamp house to get their safety lamps. U.S. Coal and Coke Company, Gary Mines, Gary, McDowell... - NARA - 540799.jpg', [0.03, 0.04, 0.95, 0.93],
                  'miners of the Pocahontas field, Gary, 1946'),
    'c03p07s03': ('Capels-coal-tipple-wv1.jpg', None,
                  "a mine of McDowell County, 1938; no company's name to be read"),
    'c04p03s01': ('COAL LOADER NEAR CHATTAROY IN THE SOUTHWESTERN PART OF WEST VIRGINIA, NEAR WILLIAMSON. THIS TYPE OF MACHINE IS USED... - NARA - 556430.jpg', [0.02, 0.03, 0.98, 0.97],
                  'one man and one machine, 1974'),
    'c04p04s02': ('McDowellCtyCourthouse WelchWV.jpg', None,
                  "Welch, today's street: the place, not the day"),
    'c04p07s02': ('Mountaintop Removal Mining.jpg', None,
                  "Kentucky's Appalachians from the air, 2012 (the study covers four states)"),
    'c04p08s03': ('Euniceblast10.JPG', None,
                  'a surface mine near Eunice, West Virginia'),
    'c05p02s02': ('West Virginia Fall 2022 Near Mt Storm Lake.jpg', None,
                  'the land itself'),
    'c05p03s02': ('Cleaning and sizing plant for coal. Koppers Coal Division, Kopperston Mine, Kopperston, Wyoming County, West Virginia. - NARA - 540896.jpg', [0.03, 0.04, 0.95, 0.93],
                  'Kopperston, a plant of a Pittsburgh company, 1946'),
    'c05p06s02': ('Kimball downtown from One Way.jpg', None,
                  'McDowell County: road, houses and hillside with nothing between them'),
    'c07p02s01': ('ALLEY BRANCH ROAD WHICH LEADS TO A NEW COAL MINE SITE NEAR CHATTAROY AND WILLIAMSON, WEST VIRGINIA. THERE HAS BEEN... - NARA - 556456.jpg', [0.02, 0.03, 0.98, 0.97],
                  'the way to a new mine in the boom, 1974'),
    'c07p06s01': ('Haystack Knob Sunset.jpg', None,
                  'a quiet landscape, no town and no people behind this number'),
    'c07p07s04': ('Wilcoe store.jpg', None,
                  'the closed company store of Wilcoe, Gary, 2020'),
    'c08p03s02': ('Hills near Logan, West Virginia.jpg', None,
                  'Logan County, where the trails run'),
}


def shot(key: str) -> dict:
    c, p, i = int(key[1:3]), int(key[4:6]), int(key[7:9])
    return s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][i - 1]


if any(shot(k).get("backdrop") for k in GROUNDS):
    raise SystemExit("already done")
for key, (name, crop, _) in GROUNDS.items():
    x = shot(key)
    assert x["type"] in ("stat", "document", "chart"), key
    x["backdrop"] = "File:" + name
    if crop:
        x["backdrop_crop"] = crop

# The agreement of 1950: its number stands on the open sea, not across the coast.
steps = shot("c04p01s01")["map"]["steps"]
for step in steps:
    step["view"] = {"lon": -79.2, "lat": 38.3, "span": 18.2}
steps[1]["callouts"][0]["where"] = [-72.9, 36.5]

PATH.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(GROUNDS), "grounds and one number written")
