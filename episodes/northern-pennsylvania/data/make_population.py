"""County population of northern Pennsylvania, 1900-2025, next to the state. Census counts and estimates only.
1900-1990: Forstall (Census Bureau 1995), pa190090.txt (Wayback copy); 2000/2010/2020: Census API; 2025: PEP v2025."""
import csv, os, re, sys
from pathlib import Path
import requests
ROOT = Path(__file__).resolve().parents[3]
FIPS = {"023": "Cameron", "053": "Forest", "105": "Potter", "113": "Sullivan", "047": "Elk", "083": "McKean", "123": "Warren",
        "117": "Tioga", "035": "Clinton", "081": "Lycoming", "033": "Clearfield", "065": "Jefferson", "031": "Clarion", "027": "Centre",
        "015": "Bradford", "115": "Susquehanna", "131": "Wyoming", "127": "Wayne", "103": "Pike"}
WILDS = ["023", "031", "033", "035", "047", "053", "065", "081", "083", "105", "117", "123"]  # the state's 12-county "Pennsylvania Wilds" (+ part of Centre)
key = os.environ.get("CENSUS_API_KEY", "")
pop = {f: {} for f in FIPS}; state = {}
urls = ["https://web.archive.org/web/2017id_/https://www.census.gov/population/cencounts/pa190090.txt",
        "https://web.archive.org/web/2015id_/http://www.census.gov/population/cencounts/pa190090.txt",
        "https://web.archive.org/web/2010id_/http://www.census.gov/population/cencounts/pa190090.txt"]
txt = ""
for u in urls:
    try:
        r = requests.get(u, timeout=90, headers={"User-Agent": "yt-pipeline research script"})
        if r.ok and "Cameron" in r.text: txt = r.text; print("1900-1990 from", u); break
    except requests.RequestException as e: print("miss", type(e).__name__)
years = None
for line in txt.splitlines():
    ys = re.findall(r"\b(19[0-9]0)\b", line)
    if "FIPS" in line and ys: years = ys; continue
    m = re.match(r"\s*(42\d{3})\s+(.*)", line)
    if m and years:
        nums = re.findall(r"\d[\d,]*", m[2])[:len(years)]
        vals = {int(y): int(n.replace(",", "")) for y, n in zip(years, nums)}
        if m[1] == "42000": state.update(vals)
        elif m[1][2:] in pop: pop[m[1][2:]].update(vals)
for y, ds, var in ((2000, "dec/sf1", "P001001"), (2010, "dec/sf1", "P001001"), (2020, "dec/pl", "P1_001N")):
    for geo in ("county:*&in=state:42", "state:42"):
        r = requests.get(f"https://api.census.gov/data/{y}/{ds}?get={var}&for={geo}&key={key}", timeout=90)
        if not r.ok: sys.exit(f"Census API {y}: HTTP {r.status_code}")  # never print the URL: it holds the key
        for row in r.json()[1:]:
            if geo.startswith("state"): state[y] = int(row[0])
            elif row[-1] in pop: pop[row[-1]][y] = int(row[0])
comp = {}
with open(ROOT / ".cache/geo/census/co-est2025-alldata.csv", encoding="latin-1") as f:
    for r in csv.DictReader(f):
        if r["STATE"] != "42": continue
        if r["COUNTY"] == "000": state[2025] = int(r["POPESTIMATE2025"])
        elif r["COUNTY"] in pop:
            pop[r["COUNTY"]][2025] = int(r["POPESTIMATE2025"])
            comp[r["COUNTY"]] = [sum(int(r[f"{k}{y}"]) for y in range(2020, 2026)) for k in ("BIRTHS", "DEATHS", "DOMESTICMIG", "INTERNATIONALMIG")]
ys = sorted(set(state) | {y for p in pop.values() for y in p})
with open(Path(__file__).parent / "population.tsv", "w", encoding="utf-8", newline="\n") as f:
    f.write("fips\tcounty\t" + "\t".join(map(str, ys)) + "\tbirths\tdeaths\tdomestic\tintl\n")
    for c in FIPS: f.write(f"42{c}\t{FIPS[c]}\t" + "\t".join(str(pop[c].get(y, "")) for y in ys) + "\t" + "\t".join(map(str, comp[c])) + "\n")
    f.write("42000\tPennsylvania\t" + "\t".join(str(state.get(y, "")) for y in ys) + "\t\t\t\t\n")
print(open(Path(__file__).parent / "population.tsv", encoding="utf-8").read())
for y in ys:
    v = [pop[c].get(y) for c in WILDS]
    if all(v) and state.get(y): print(y, "Wilds 12:", f"{sum(v):,}", f"{100*sum(v)/state[y]:.2f} % of Pennsylvania")
for c in FIPS:
    pk = max(pop[c], key=pop[c].get); print(FIPS[c], "peak", pk, pop[c][pk], "now", pop[c].get(2025), f"{100*(pop[c][2025]/pop[c][pk]-1):.1f} %")
