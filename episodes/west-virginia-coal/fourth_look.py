"""Run ONCE (25 December 2026): the points of review.md that belong to the script."""
import json
from pathlib import Path
HERE = Path(__file__).parent; P = HERE / "script.json"; s = json.loads(P.read_text(encoding="utf-8"))
assert s.get("outro_region") == "West Virginia@red", "already done"  # a country or state name gives no recap: a file does
steps = lambda c, p, x: s["chapters"][c - 1]["paragraphs"][p - 1]["shots"][x - 1]["map"]["steps"]
a = steps(4, 8, 1); a[0]["view"]["span"], a[1]["view"]["span"] = 0.36, 0.31   # one kind of picture (satellite day), no strip of another flight
steps(5, 8, 1)[1]["view"]["span"] = 0.32                                      # the same: no aerial patch while the camera moves
steps(9, 1, 2)[0]["view"]["span"] = 0.33                                      # the pale corner of Virginia's flight
steps(7, 5, 2)[1]["view"]["span"] = 32.0                                      # stays in the bright relief
s["outro_region"] = "file:wv_state.geojson@red"
P.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8"); print("done")
