"""Writes smokehouse_fire.geojson: the Smokehouse Creek fire (Feb-Mar 2024) final perimeter (venv python -I).

Input (.cache/geo): nifc_smokehouse_creek.geojson, from the NIFC WFIGS Interagency Perimeters service (US Government,
public domain), queried 2026-12-10:
  https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/WFIGS_Interagency_Perimeters/FeatureServer/0/query
  ?where=UPPER(poly_IncidentName) LIKE '%SMOKEHOUSE%'&outSR=4326&f=geojson
Only the 'Smokehouse Creek' feature (1,054,153 GIS acres) is kept; the other hit is a 143-acre Missouri fire.
"""
import json
from pathlib import Path

import shapely
from shapely.geometry import mapping, shape

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
src = json.loads((ROOT / ".cache/geo/nifc_smokehouse_creek.geojson").read_text(encoding="utf-8"))
f = next(f for f in src["features"] if f["properties"]["poly_IncidentName"] == "Smokehouse Creek")
g = shapely.make_valid(shape(f["geometry"]))
# drop the specks (unburned islands are holes; tiny outlying polygons are mapping noise at video scale)
parts = [p for p in getattr(g, "geoms", [g]) if p.area > 1e-4]
g = shapely.make_valid(shapely.MultiPolygon(parts).simplify(0.004))
feat = {"type": "Feature", "properties": {"name": "Smokehouse Creek fire, 2024", "credit": "NIFC WFIGS (public domain)"},
        "geometry": mapping(g)}
out = HERE / "smokehouse_fire.geojson"
out.write_text(json.dumps({"type": "FeatureCollection", "features": [feat]}), encoding="utf-8")
print(out.name, f"{out.stat().st_size / 1e3:.0f} kB", "bounds", [round(b, 3) for b in g.bounds],
      "parts", len(getattr(g, "geoms", [g])), "acres(GIS)", round(f["properties"]["poly_GISAcres"]))
