"""Where people live, block by block (2020 Census, public domain): the ground of the golden lights (pipeline/moving.py, kind "lights").

python tools/census_blocks.py MO AR OK ...   -> .cache/census/blocks2020_<st>.npz with lon, lat, pop, county (blocks that have people)
                                             and .cache/census/places2020_<st>.json with [name, lon, lat, people] of every town (tools/map_details.py)

Source: the P.L. 94-171 redistricting files, one zip a state; only the geographic header is read (summary level 750 = block). The sum of the
blocks is held against the state's own line in the same file, so a broken download never gets through."""
import io
import json
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import requests

OUT = Path(__file__).resolve().parents[1] / ".cache" / "census"
BASE = "https://www2.census.gov/programs-surveys/decennial/2020/data/01-Redistricting_File--PL_94-171"
NAMES = {"MO": "Missouri", "AR": "Arkansas", "OK": "Oklahoma", "KS": "Kansas", "IL": "Illinois", "KY": "Kentucky", "TN": "Tennessee", "MS": "Mississippi", "IA": "Iowa", "IN": "Indiana",
         "TX": "Texas", "LA": "Louisiana", "AL": "Alabama", "NE": "Nebraska", "GA": "Georgia", "OH": "Ohio", "WV": "West_Virginia", "VA": "Virginia", "PA": "Pennsylvania", "MD": "Maryland",
         "MI": "Michigan", "WI": "Wisconsin", "MN": "Minnesota", "CO": "Colorado", "NM": "New_Mexico", "MT": "Montana", "WY": "Wyoming", "NC": "North_Carolina", "SC": "South_Carolina", "MA": "Massachusetts"}


def fetch(url: str, target: Path) -> None:
    """In pieces, and on from where it broke off."""
    part = target.with_suffix(".part")
    for attempt in range(8):
        have = part.stat().st_size if part.exists() else 0
        try:
            with requests.get(url, stream=True, timeout=60, headers={"User-Agent": "yt-pipeline/1.0 (documentary renderer)", **({"Range": f"bytes={have}-"} if have else {})}) as r:
                if r.status_code == 416:
                    break
                r.raise_for_status()
                with part.open("ab" if r.status_code == 206 else "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
            break
        except requests.RequestException as exc:
            if attempt == 7:
                raise
            print(f"{target.name}: {type(exc).__name__}, once more", flush=True)
            time.sleep(4 * (attempt + 1))
    part.replace(target)


def state(st: str) -> str:
    out, towns = OUT / f"blocks2020_{st.lower()}.npz", OUT / f"places2020_{st.lower()}.json"
    if out.exists() and towns.exists():
        return f"{st}: there already"
    zipped = OUT / f"{st.lower()}2020.pl.zip"
    if not zipped.exists():
        fetch(f"{BASE}/{NAMES[st]}/{st.lower()}2020.pl.zip", zipped)
    lon, lat, pop, county, whole, places = [], [], [], [], 0, []
    with zipfile.ZipFile(zipped) as z:
        name = next(n for n in z.namelist() if "geo2020" in n)
        with z.open(name) as raw:
            for line in io.TextIOWrapper(raw, encoding="latin-1"):
                f = line.rstrip("\r\n").split("|")
                if f[2] == "040" and f[4] == "00":
                    whole = int(f[-7])
                elif f[2] == "160" and f[4] == "00":  # a town or a named settlement
                    places.append([f[-11], round(float(f[-4]), 5), round(float(f[-5]), 5), int(f[-7])])
                elif f[2] == "750" and (n := int(f[-7])):
                    lat.append(float(f[-5])); lon.append(float(f[-4])); pop.append(n); county.append(int(f[12] + f[14]))
    if not whole or sum(pop) != whole:
        raise SystemExit(f"{st}: the blocks add up to {sum(pop):,}, the state's line says {whole:,}")
    np.savez_compressed(out, lon=np.array(lon, "f4"), lat=np.array(lat, "f4"), pop=np.array(pop, "i4"), county=np.array(county, "i4"))
    towns.write_text(json.dumps(sorted(places, key=lambda p: -p[3]), ensure_ascii=False), encoding="utf-8", newline="\n")
    zipped.unlink()
    return f"{st}: {len(pop):,} blocks with people, {whole:,} people, checked; {len(places):,} towns, the biggest {', '.join(p[0] for p in sorted(places, key=lambda p: -p[3])[:3])}"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        for line in pool.map(state, [s.upper() for s in sys.argv[1:]]):
            print(line, flush=True)
