"""Close the small gaps between the parts of a shape file (episodes/<slug>/geo/*.geojson).

Counties that are simplified one by one no longer share their borders exactly: joined, tiny holes stay between them, and the map draws the outline of
each hole too, a red dot in the middle of the shape (West Virginia, the southern coalfields, 27 December 2026).

  python tools/geo_clean.py episodes/<slug>/geo/<name>.geojson ...          what is wrong
  python tools/geo_clean.py episodes/<slug>/geo/<name>.geojson ... --write  joins the parts to one shape without the gaps (lines in the file stay)

`gaps()` is also the check of tools/episode_check.py. Holes that one part has by itself (private land in a national forest, islands in a lake) and holes
wider than WIDTH (a city that is a county of its own) are real and stay.
Venv python (shapely)."""
import json
import sys
from pathlib import Path

import shapely
from shapely.geometry import mapping, shape

WIDTH = 0.009  # degrees: a hole narrower than this everywhere is a gap between two borders


def _parts(data: dict) -> tuple[list, list, list]:
    feats = data["features"] if data.get("type") == "FeatureCollection" else [data]
    areas, polys = [], []
    for f in feats:
        g = f.get("geometry") or {}
        if g.get("type") in ("Polygon", "MultiPolygon"):
            areas.append(f)
            fixed = shapely.make_valid(shape(g))
            polys += [p for p in getattr(fixed, "geoms", [fixed]) if p.geom_type in ("Polygon", "MultiPolygon")]
    return areas, polys, [f for f in feats if f not in areas]


def _gap_test(polys: list):
    """True for a hole of the joined shape that no single part has: it lies between two of them."""
    own = [shapely.Polygon(r) for g in polys for p in getattr(g, "geoms", [g]) for r in p.interiors]
    tree = shapely.STRtree(own) if own else None

    def is_gap(ring) -> bool:
        hole = shapely.Polygon(ring)
        if not hole.buffer(-WIDTH / 2).is_empty:
            return False
        return tree is None or not any(own[i].contains(hole.representative_point()) for i in tree.query(hole))
    return is_gap


def gaps(path: Path) -> list[tuple[float, float]]:
    """Where the joined shape has a hole that is only a gap between two borders."""
    _, polys, _ = _parts(json.loads(path.read_text(encoding="utf-8")))
    if not polys:
        return []
    whole, is_gap = shapely.union_all(polys), _gap_test(polys)
    return [(round(r.centroid.x, 3), round(r.centroid.y, 3)) for p in getattr(whole, "geoms", [whole]) if p.geom_type == "Polygon" for r in p.interiors if is_gap(r)]


def close(path: Path) -> None:
    data = json.loads(path.read_text(encoding="utf-8"))
    areas, polys, rest = _parts(data)
    whole, is_gap = shapely.union_all(polys), _gap_test(polys)
    done = [shapely.Polygon(p.exterior, [r for r in p.interiors if not is_gap(r)]) for p in getattr(whole, "geoms", [whole]) if p.geom_type == "Polygon"]
    props = {k: v for f in reversed(areas) for k, v in (f.get("properties") or {}).items()}
    one = {"type": "Feature", "properties": props, "geometry": mapping(done[0] if len(done) == 1 else shapely.MultiPolygon(done))}
    path.write_text(json.dumps({"type": "FeatureCollection", "features": [one, *rest]}), encoding="utf-8", newline="\n")


def main() -> None:
    for a in (a for a in sys.argv[1:] if not a.startswith("--")):
        p = Path(a)
        found = gaps(p)
        print(f"{p.name}: {len(found)} gap(s) {found[:5]}")
        if found and "--write" in sys.argv:
            close(p)
            print(f"  joined to one shape, now {len(gaps(p))} gap(s)")


if __name__ == "__main__":
    main()
