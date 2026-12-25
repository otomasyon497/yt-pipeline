"""Run ONCE (25 December 2026, 23:10): Burt's compass at his sentence, the copper counties whole while iron and pine are named."""
import json
from pathlib import Path
P = Path(__file__).parent / "script.json"; s = json.loads(P.read_text(encoding="utf-8"))
par = lambda c, p: s["chapters"][c - 1]["paragraphs"][p - 1]
q = par(4, 1); assert len(q["shots"]) == 3, "already done"
q["shots"][1]["map"]["steps"][1:] = [{"at": "watched his compass needle", "view": {"lon": -87.58, "lat": 46.5, "span": 1.5}}]
q["shots"].insert(2, {"type": "photo", "at": "Burt had invented his", "photo": "File:William Burt Solar Compass.jpg", "on_screen_text": "Burt's solar compass"})
par(3, 18)["shots"][0]["map"]["steps"][1]["view"] = {"lon": -87.55, "lat": 46.42, "span": 7.6}
P.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8"); print("done")
