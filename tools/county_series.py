"""County populations through the years for a living map (schema.Living) or a chart: every census from 1900 on and the newest
estimate, as JSON the build script reads.

    python tools/county_series.py MT "Big Horn,Carter,Custer" --from 1930 --out episodes/<slug>/geo/county_population.json

Sources: 1900-1990 censuses from the NBER copy of the Census Bureau's county counts, 2000 and 2010 from the Census API (key in the
CENSUS_API_KEY variable, never printed), 2020 and the newest year from the Bureau's county estimates file. Counties that did not
exist in the first year, or whose borders changed a lot, make the colours lie: start after the last border change.
"""
import argparse
import csv
import io
import json
import os
import re
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache" / "census"
UA = {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
NBER = "https://data.nber.org/census/population/cencounts/cencounts.csv"
PEP = "https://www2.census.gov/programs-surveys/popest/datasets/2020-{y}/counties/totals/co-est{y}-alldata.csv"
API = "https://api.census.gov/data/{y}/dec/sf1"


def _csv(url: str) -> list[dict] | None:
    path = CACHE / url.rsplit("/", 1)[1]
    if not path.exists():
        r = requests.get(url, headers=UA, timeout=180)
        if r.status_code == 404:
            return None
        r.raise_for_status()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(r.content)
    return list(csv.DictReader(io.StringIO(path.read_text(encoding="latin-1"))))


def _plain(name: str) -> str:
    return re.sub(r"\s+(county|parish|borough|census area|municipality)$", "", name.strip(), flags=re.I).lower()


def _key() -> str:
    key = os.environ.get("CENSUS_API_KEY", "")
    if not key and sys.platform == "win32":  # set for the user after this shell started
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            try:
                key = winreg.QueryValueEx(k, "CENSUS_API_KEY")[0]
            except OSError:
                pass
    return key


def series(state: str, counties: list[str], first: int, newest: int) -> dict:
    want = {_plain(c): c for c in counties}
    values: dict[str, dict[int, int]] = {c: {} for c in counties}
    for row in _csv(NBER):
        name = _plain(re.sub(rf"^{state}\s+", "", row["name"]))
        if row["name"].startswith(state + " ") and name in want:
            for y in range(1900, 2000, 10):
                v = (row.get(f"pop{y}") or "").strip()
                if y >= first and v.replace(".", "").isdigit():
                    values[want[name]][y] = int(float(v))
    pep = next(((y, r) for y in range(newest, 2020, -1) if (r := _csv(PEP.format(y=y)))), None)
    if pep is None:
        raise SystemExit("no county estimates file found")
    last, rows = pep
    fips = {}
    for row in rows:
        name = _plain(row["CTYNAME"])
        if row["COUNTY"] != "000" and name in want and _state(row["STNAME"]) == state:
            fips[row["COUNTY"]] = want[name]
            st = row["STATE"]
            values[want[name]][2020] = int(row["ESTIMATESBASE2020"])
            values[want[name]][last] = int(row[f"POPESTIMATE{last}"])
    missing = [c for c in counties if c not in fips.values()]
    if missing:
        raise SystemExit(f"not in the estimates file of {state}: {missing}")
    for y in (2000, 2010):
        r = requests.get(API.format(y=y), params={"get": "P001001", "for": "county:*", "in": f"state:{st}", "key": _key()}, headers=UA, timeout=90)
        if not r.ok or not r.text.startswith("["):
            raise SystemExit(f"Census API {y}: HTTP {r.status_code} (is CENSUS_API_KEY set?)")  # never print the URL: it holds the key
        for v, _, co in r.json()[1:]:
            if co in fips and y >= first:
                values[fips[co]][y] = int(v)
    years = sorted({y for v in values.values() for y in v})
    holes = [f"{c} {y}" for c, v in values.items() for y in years if y not in v]
    if holes:
        raise SystemExit(f"no count for: {', '.join(holes[:12])} (start later with --from)")
    return {"state": state, "years": years, "values": {c: [values[c][y] for y in years] for c in counties},
            "source": f"U.S. Census Bureau: censuses {years[0]}-2010 (NBER county file, Census API), 2020 base and {last} estimate ({PEP.format(y=last)})"}


def _state(name: str) -> str:
    abbr = {"Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
            "Florida": "FL", "Georgia": "GA", "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA", "Kansas": "KS", "Kentucky": "KY",
            "Louisiana": "LA", "Maine": "ME", "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
            "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM",
            "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
            "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX", "Utah": "UT", "Vermont": "VT",
            "Virginia": "VA", "Washington": "WA", "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY"}
    return abbr.get(name, "")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("state", help="two letters, e.g. MT")
    ap.add_argument("counties", help="names, comma separated")
    ap.add_argument("--from", dest="first", type=int, default=1930)
    ap.add_argument("--newest", type=int, default=2025)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    d = series(a.state.upper(), [c.strip() for c in a.counties.split(",") if c.strip()], a.first, a.newest)
    Path(a.out).write_text(json.dumps(d, indent=1), encoding="utf-8")
    tot = [sum(v[k] for v in d["values"].values()) for k in range(len(d["years"]))]
    print("total", dict(zip(d["years"], tot)))
    print("grew:", ", ".join(c for c, v in d["values"].items() if v[-1] > v[0]) or "none", "->", a.out)
