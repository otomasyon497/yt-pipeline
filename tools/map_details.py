"""Roads and towns for an episode's maps, so that a wide map shows where people live (the user, 27 Dec 2026: a map that is one green field
says nothing; "yerleşim yerlerini gösteren net haritalar").

python tools/map_details.py <slug> --wide W S E N --close W S E N --states MO AR ...
    -> episodes/<slug>/geo/detail.json.gz: {"wide": roads, "close": roads, "towns": [[name, state, lon, lat, people], ...]}

wide roads: Natural Earth, North America (public domain); close roads: US Census Bureau, TIGER/Line primary and secondary roads (public domain);
towns: 2020 Census (public domain, tools/census_blocks.py). pipeline/detail.py cuts them to each map; script.json "map_details" says which maps."""
import argparse
import gzip
import json
import re
from pathlib import Path

import shapefile
from shapely.geometry import LineString, MultiLineString, box
from shapely.ops import linemerge

from census_blocks import fetch

ROOT = Path(__file__).resolve().parents[1]
ROADS, CENSUS = ROOT / ".cache" / "roads", ROOT / ".cache" / "census"
FIPS = {"AL": "01", "AK": "02", "AZ": "04", "AR": "05", "CA": "06", "CO": "08", "CT": "09", "DE": "10", "DC": "11", "FL": "12", "GA": "13", "HI": "15", "ID": "16",
        "IL": "17", "IN": "18", "IA": "19", "KS": "20", "KY": "21", "LA": "22", "ME": "23", "MD": "24", "MA": "25", "MI": "26", "MN": "27", "MS": "28", "MO": "29",
        "MT": "30", "NE": "31", "NV": "32", "NH": "33", "NJ": "34", "NM": "35", "NY": "36", "NC": "37", "ND": "38", "OH": "39", "OK": "40", "OR": "41", "PA": "42",
        "RI": "44", "SC": "45", "SD": "46", "TN": "47", "TX": "48", "UT": "49", "VT": "50", "VA": "51", "WA": "53", "WV": "54", "WI": "55", "WY": "56"}


def roads(name: str, url: str) -> Path:
    if not (ROADS / name).exists():
        ROADS.mkdir(parents=True, exist_ok=True)
        fetch(f"{url}/{name}", ROADS / name)
    return ROADS / name


def spoken(name: str) -> str:
    """The census writes a city that is one with its county in the words of the law ("Louisville/Jefferson County metro government (balance)"): on a map
    it is Louisville."""
    name = re.sub(r" \(balance\)$", "", name)
    name = re.sub(r" (city|urban county|(metro|metropolitan|unified|consolidated) government)$", "", name)
    name = re.sub(r"(/|, )[^/,]+ County$", "", name)
    return re.sub(r"-(Davidson|Fayette|Clarke|Richmond|Bibb|Silver Bow|Deer Lodge|Chattahoochee)( County)?$", "", name)


def lines(found: dict, frame, tol: float, least: float) -> list:
    """class -> merged, cut to the frame, thinned."""
    out = []
    for cls, parts in found.items():
        g = linemerge(MultiLineString(parts)) if len(parts) > 1 else LineString(parts[0])
        for ln in getattr(g, "geoms", [g]):
            cut = ln.intersection(frame).simplify(tol)
            for q in getattr(cut, "geoms", [cut]):
                if q.geom_type == "LineString" and q.length > least:
                    out.append([cls, [[round(x, 4 if tol > 0.001 else 5), round(y, 4 if tol > 0.001 else 5)] for x, y in q.coords]])
    return out


def pieces(shp) -> list:
    ends = [*shp.parts, len(shp.points)]
    return [shp.points[a:b] for a, b in zip(ends, ends[1:]) if b - a > 1]


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("slug"), a.add_argument("--wide", nargs=4, type=float, required=True), a.add_argument("--close", nargs=4, type=float, required=True)
    a.add_argument("--states", nargs="+", required=True), a.add_argument("--around", nargs="*", default=[])  # around: states whose bigger towns count on wide maps
    a = a.parse_args()
    wide, close = box(*a.wide), box(*a.close)
    found: dict = {}
    r = shapefile.Reader(str(roads("ne_10m_roads_north_america.zip", "https://naciscdn.org/naturalearth/10m/cultural")), encoding="latin-1")
    names = [f[0] for f in r.fields[1:]]
    for sr in r.iterShapeRecords():
        rec = dict(zip(names, sr.record))
        if (rec.get("country") or rec.get("COUNTRY") or "") not in ("United States", "USA", "U.S.A.") or not box(*sr.shape.bbox).intersects(wide):
            continue
        cls = {"Interstate": "I", "Federal": "U"}.get(rec.get("class") or rec.get("CLASS") or "")
        if cls:
            found.setdefault(cls, []).extend(pieces(sr.shape))
    out = {"wide": lines(found, wide, 0.004, 0.05)}
    found = {}
    for st in a.states:
        r = shapefile.Reader(str(roads(f"tl_2024_{FIPS[st]}_prisecroads.zip", "https://www2.census.gov/geo/tiger/TIGER2024/PRISECROADS")), encoding="latin-1")
        names = [f[0] for f in r.fields[1:]]
        for sr in r.iterShapeRecords():
            cls = dict(zip(names, sr.record)).get("RTTYP")
            if cls in ("I", "U", "S") and box(*sr.shape.bbox).intersects(close):
                found.setdefault(cls, []).extend(pieces(sr.shape))
    out["close"] = lines(found, close, 0.0004, 0.004)
    towns = []
    for st in [*a.states, *a.around]:
        for name, lon, lat, n in json.loads((CENSUS / f"places2020_{st.lower()}.json").read_text(encoding="utf-8")):
            x0, y0, x1, y1 = a.wide
            if x0 < lon < x1 and y0 < lat < y1 and (n >= 2500 or n >= 60 and st in a.states and close.contains(LineString([(lon, lat), (lon, lat + 1e-6)]))):
                towns.append([spoken(name), st, lon, lat, n])
    out["towns"] = sorted(towns, key=lambda t: -t[4])
    path = ROOT / "episodes" / a.slug / "geo" / "detail.json.gz"
    path.write_bytes(gzip.compress(json.dumps(out, separators=(",", ":"), ensure_ascii=False).encode(), 9, mtime=0))
    print(path.name, f"{path.stat().st_size / 1e3:,.0f} KB;", {k: len(v) for k, v in out.items()}, "points", sum(len(p) for k in ("wide", "close") for _, p in out[k]))


if __name__ == "__main__":
    main()
