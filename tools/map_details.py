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

ROOT = Path(__file__).resolve().parents[1]
ROADS, CENSUS = ROOT / ".cache" / "roads", ROOT / ".cache" / "census"
FIPS = {"AL": "01", "AR": "05", "IL": "17", "IN": "18", "IA": "19", "KS": "20", "KY": "21", "LA": "22", "MI": "26", "MS": "28", "MO": "29", "NE": "31", "NJ": "34", "OH": "39", "OK": "40",
        "PA": "42", "TN": "47", "TX": "48", "VA": "51", "WV": "54", "MD": "24", "CA": "06", "CO": "08", "MT": "30"}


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
    r = shapefile.Reader(str(ROADS / "ne_10m_roads_north_america.zip"), encoding="latin-1")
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
        r = shapefile.Reader(str(ROADS / f"tl_2024_{FIPS[st]}_prisecroads.zip"), encoding="latin-1")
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
