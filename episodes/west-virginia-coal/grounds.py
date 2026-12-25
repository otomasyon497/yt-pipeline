"""25 Dec 2026: the number cards of West Virginia get the fitting photograph behind them (pipeline/backdrop.py: dark and soft), as in
Michigan. Run once after redraw.py; the cards of the deaths in the mines, the overdoses and the counted counties stay plain.

    python episodes/west-virginia-coal/grounds.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "script.json"
s = json.loads(P.read_text(encoding="utf-8"))
shot = lambda c, p, k: s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][k - 1]
#   card -> the photograph of the shot (chapter, paragraph, place) that shows its subject
for card, of in (((2, 4, 2), (2, 4, 1)), ((3, 8, 4), (3, 8, 2)), ((4, 2, 3), (4, 2, 1)), ((4, 9, 2), (4, 9, 1)), ((5, 3, 3), (5, 3, 4)),
                 ((5, 5, 2), (5, 5, 1)), ((6, 2, 3), (6, 2, 2)), ((7, 5, 3), (7, 5, 1)), ((7, 8, 1), (7, 9, 1)), ((8, 2, 3), (8, 2, 1))):
    x, y = shot(*card), shot(*of)
    assert x["type"] == "stat" and y["type"] == "photo", (card, x["type"], y["type"])
    x["backdrop"] = y["photo"]
    if y.get("photo_crop"):
        x["backdrop_crop"] = y["photo_crop"]
P.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(sum(1 for c in s["chapters"] for q in c["paragraphs"] for x in q["shots"] if x.get("backdrop")), "cards with a photograph")
