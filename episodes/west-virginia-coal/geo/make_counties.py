"""Writes counties55.geojson: West Virginia's 55 counties for the living map of chapter 6 (people, 1950 to 2025; numbers: tools/county_series.py).
Run with the venv python. Input: .cache/geo/cb_2023_us_county_5m.zip (Census cartographic boundary counties, public domain)."""
import io
import json
import zipfile
from pathlib import Path

import shapefile
import shapely
from shapely.geometry import mapping, shape

HERE = Path(__file__).parent
z = zipfile.ZipFile(HERE.parents[2] / ".cache/geo/cb_2023_us_county_5m.zip")
name = next(n for n in z.namelist() if n.endswith(".shp"))[:-4]
sf = shapefile.Reader(shp=io.BytesIO(z.read(name + ".shp")), dbf=io.BytesIO(z.read(name + ".dbf")), shx=io.BytesIO(z.read(name + ".shx")))
feats = [{"type": "Feature", "properties": {"name": "West Virginia", "area": r.record["NAME"], "credit": "US Census Bureau (public domain)"},
          "geometry": mapping(shapely.set_precision(shapely.make_valid(shape(r.shape.__geo_interface__)).simplify(0.002), 0.0005))} for r in sf.iterShapeRecords() if r.record["STUSPS"] == "WV"]
assert len(feats) == 55
(HERE / "counties55.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
print(",".join(sorted(f["properties"]["area"] for f in feats)))
