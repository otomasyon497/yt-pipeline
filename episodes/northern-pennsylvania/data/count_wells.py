"""Unconventional (Marcellus / Utica) gas wells per county, from PA DEP's SPUD Data Report (all wells with a reported spud date,
2000-01-01 to 2026-12-17, downloaded 2026-12-18 to .cache/np/spud.csv). Our own count."""
import csv, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
WILDS = {"Cameron", "Clarion", "Clearfield", "Clinton", "Elk", "Forest", "Jefferson", "Lycoming", "McKean", "Potter", "Tioga", "Warren"}
n = collections.Counter(); yr = collections.Counter(); tot = 0; first = {}
with open(ROOT / ".cache/np/spud.csv", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["UNCONVENTIONAL"].strip().lower() != "unconventional" or "Not Drilled" in r["WELL_STATUS"]: continue
        tot += 1; c = r["COUNTY"]; n[c] += 1; y = int(r["SPUD_DATE"].split("/")[-1])
        if c in WILDS or c == "Bradford" or c == "Susquehanna": yr[(c if c in ("Bradford", "Susquehanna") else "WILDS", y)] += 1
print("unconventional wells drilled, whole state:", tot)
for c, k in n.most_common(12): print(f"  {c}: {k}{'  (Wilds)' if c in WILDS else ''}")
print("Wilds 12 total:", sum(n[c] for c in WILDS), {c: n[c] for c in sorted(WILDS)})
for g in ("WILDS", "Bradford", "Susquehanna"):
    print(g, "by year:", {y: yr[(g, y)] for y in range(2005, 2027) if yr[(g, y)]})
