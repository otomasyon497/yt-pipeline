"""Run ONCE (25 December 2026, 23:00): what the finished film of 22:33 still showed."""
import json
from pathlib import Path
P = Path(__file__).parent / "script.json"; s = json.loads(P.read_text(encoding="utf-8"))
shot = lambda c, p, x: s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][x - 1]
q = shot(3, 13, 4); assert q["on_screen_text"] == "The Quincy hoist house", "already done"
q["on_screen_text"] = "The shaft house over Quincy No. 2"  # the picture shows the shaft house, not the hoist's
shot(5, 10, 2).pop("year")                                  # the bell came up in 1995; the photograph is of today
q = shot(6, 5, 2); q.pop("year"); q["on_screen_text"] = "The Mackinac Bridge from above"
v = {"lon": -84.7285, "lat": 45.8185, "span": 0.27}
q["map"]["steps"] = [{"view": v, "date": "2025-06-01/2025-09-15",
                      "measures": [{"from": [-84.7352, 45.7868], "to": [-84.7212, 45.8515], "label": "about 5 miles", "unit": "mi"}]},
                     {"at": "and it is still", "view": {**v, "span": 0.235}, "date": "2025-06-01/2025-09-15"}]
shot(2, 1, 1)["map"]["steps"][1]["view"] = {"lon": -84.15, "lat": 41.85, "span": 9.6}  # the strip itself, when it is named
P.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8"); print("done")
