"""West Virginia by today's rules (2026-12-25): rendered on 14 December, before framed photographs got their caption under the print
(18 December) and close maps became satellite pictures. The text and the recorded voice stay as they are; run once: script.json is rewritten."""
import json
from pathlib import Path

HERE = Path(__file__).parent
s = json.loads((HERE / "script.json").read_text(encoding="utf-8"))
s["map_light"] = "bright"
for ch in s["chapters"]:
    for q in ch["paragraphs"]:
        for x in q["shots"]:
            views = [st["view"] for st in x["map"]["steps"] if st.get("view")] if x["type"] == "map" else []
            if any(v["span"] < 0.5 for v in views):
                x["map"]["satellite"] = True
            for v in views:
                v["span"] = 21.6 if 21.6 < v["span"] < 37 else v["span"]
shot = lambda c, p, k: s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][k - 1]
shot(4, 6, 3)["map"]["steps"][0]["view"]["span"] = 0.58  # Landsat at its own pixel size
shot(7, 2, 2)["now"]["at"] = "of Welch, tore down"  # today's view long enough after the wipe
shot(7, 7, 3)["at"] = "the south, McDowell has"
(HERE / "script.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
print(sum(len(q["shots"]) for ch in s["chapters"] for q in ch["paragraphs"]), "shots")
