"""People per square mile of all New Jersey towns, 1930-2025, for the living map (venv python): towns_nj.geojson + living.json.

1930-1990: New Jersey Department of Labor, "Table 6. Resident Population by Municipality: 1930-1990" (from the U.S. censuses; web.archive.org,
nj.gov/labor/lpa/census/1990/poptrd6.htm); 2000, 2010: Census API; 2020 (base) and 2025: Census Bureau estimates; New York's boroughs and Philadelphia:
tools/county_series.py. Shapes: Census Bureau 2024. Towns that were split or joined share the people of the old town by land area.
"""
import io, json, re, zipfile
from pathlib import Path
import shapefile, shapely
from shapely.geometry import mapping, shape
HERE = Path(__file__).parent; G = HERE.parents[2] / ".cache/geo"; N = G / "njp"; POP = N / "pop"
rd = lambda f: json.loads((POP / f).read_text(encoding="utf-8"))
YEARS = [1930, 1940, 1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020, 2025]
CO = {"001": "Atlantic", "003": "Bergen", "005": "Burlington", "007": "Camden", "009": "Cape May", "011": "Cumberland", "013": "Essex", "015": "Gloucester", "017": "Hudson",
      "019": "Hunterdon", "021": "Mercer", "023": "Middlesex", "025": "Monmouth", "027": "Morris", "029": "Ocean", "031": "Passaic", "033": "Salem", "035": "Somerset",
      "037": "Sussex", "039": "Union", "041": "Warren"}
towns = {}  # GEOID -> (county, name, land sq mi, shape)
for r in shapefile.Reader(str(N / "cb_2024_34_cousub_500k.shp"), encoding="utf-8").iterShapeRecords():
    if r.record["ALAND"] > 0:
        towns[r.record["GEOID"]] = (CO[r.record["COUNTYFP"]], r.record["NAMELSAD"], r.record["ALAND"] / 2.589988e6, shapely.make_valid(shape(r.shape.__geo_interface__)))
norm = lambda s: re.sub(r"[^a-z]", "", s.lower().replace("saint", "st"))
old = {(c, norm(n)): [int(x.replace(",", "")) if re.match(r"[\d,]+$", x) else None for x in v] for c, n, v in rd("pop3090.json") if not n.startswith("=")}
# today's name -> its name(s) in the 1990 table: renamed or joined since; the table cuts names off after 22 characters
WAS = {("Ocean", "Toms River township"): ["dovertownship"], ("Mercer", "Robbinsville township"): ["washingtontownship"], ("Passaic", "Woodland Park borough"): ["westpatersonborough"],
       ("Monmouth", "Lake Como borough"): ["southbelmarborough"], ("Morris", "Long Hill township"): ["passaictownship"], ("Mercer", "Princeton"): ["princetonborough", "princetontownship"],
       ("Camden", "Pine Hill borough"): ["pinehillborough", "pinevalleyborough"], ("Warren", "Hardwick township"): ["hardwicktownship", "pahaquarrytownship"],
       ("Essex", "Caldwell borough"): ["caldwellboroughtowns", "caldwellborough"], ("Essex", "City of Orange township"): ["orangecitytownship"], ("Essex", "Verona township"): ["veronaboroughtownshi"]}
# towns younger than 1930: before their first census they glow like the town that they were cut out of
PARENT = {"Loch Arbour village": "Ocean township|Monmouth", "Audubon Park borough": "Haddon township|Camden", "Chester borough": "Chester township|Morris", "Buena borough": "Buena Vista township|Atlantic",
          "Winfield township": "Clark township|Union", "Tinton Falls borough": "Eatontown borough|Monmouth", "Victory Gardens borough": "Randolph township|Morris", "Medford Lakes borough": "Medford township|Burlington",
          "Roosevelt borough": "Millstone township|Monmouth"}
add = lambda rows: [sum(x or 0 for x in v) if any(x is not None for x in v) else None for v in zip(*rows)]
est = {r[0]: r for r in rd("cousubs.json")}; dec = {y: {g: p for g, n, p in rows} for y, rows in rd("towns0010.json").items()}
gone = {}  # towns of 2000/2010 that are part of another one today, by name
for y, rows in rd("towns0010.json").items():
    for g, n, p in rows:
        if g not in towns:
            gone.setdefault((CO.get(g[2:5]), norm(n)), {})[y] = p
used, vals = set(), {}
stem = lambda k: re.sub(r"(city|town|township|borough|boroug|borou|boro|bor|townshi|townsh|towns|village|villag)$", "", k)
for gid, (c, n, sq, g) in towns.items():
    keys = [k for k in (c2 for c2 in ([norm(x) for x in WAS[(c, n)]] if (c, n) in WAS else [norm(n)])) if (c, k) in old]
    if not keys:  # the name cut off at 22 characters, or another kind of town by the same name (township -> borough)
        cut = [k for (cc, k) in old if cc == c and len(k) >= 14 and norm(n).startswith(k)]
        keys = cut or [k for (cc, k) in old if cc == c and stem(k) == stem(norm(n)) and stem(k) not in ("",)]
    keys = keys[:2] if (c, n) in WAS else keys[:1]
    used |= {(c, k) for k in keys}
    late = []
    for y in ("2000", "2010"):
        p = [dec[y].get(gid)] + [gone.get((c, norm(x)), {}).get(y) for x in WAS.get((c, n), [])]
        late.append(sum(x for x in p if x) or None)
    vals[gid] = (add([old[(c, k)] for k in keys]) if keys else [None] * 7) + late + [est[gid][3], est[gid][4]]
left = {k: v for k, v in old.items() if k not in used}
print("towns", len(towns), "| rows of the table not used:", left)
print("late rows not used:", {k: v for k, v in gone.items() if k[1] and not any(k[1] in map(norm, w) and k[0] == q[0] for q, w in WAS.items()) and "notdefined" not in k[1]})
for g, v in vals.items():
    if None in v: print("  hole", towns[g][:2], v)
tot = [sum(v[k] or 0 for v in vals.values()) for k in range(11)]
print(dict(zip(YEARS, tot)), "| official 1930-1990 and 2025: 4,041,334 4,160,165 4,835,329 6,066,782 7,168,164 7,364,823 7,730,188 ... 9,548,215")
byname = {f"{n}|{c}": g for g, (c, n, sq, _) in towns.items()}
dens = {}
for g, v in vals.items():
    c, n, sq, _ = towns[g]
    par = byname[PARENT[n]] if None in v else None
    dens[g] = [round((x / sq) if x is not None else vals[par][k] / towns[par][2], 1) for k, x in enumerate(v)]
feats, key = [], lambda g: f"{towns[g][1]}, {towns[g][0]} County"
for g, (c, n, sq, sh) in towns.items():
    q = shapely.set_precision(shapely.make_valid(sh.simplify(0.0025)), 1e-4)
    feats.append({"type": "Feature", "properties": {"area": key(g), "credit": "US Census Bureau (public domain)"}, "geometry": mapping(q)})
values = {key(g): v for g, v in dens.items()}
big = shapefile.Reader(**{e: io.BytesIO(zipfile.ZipFile(G / "cb_2023_us_county_5m.zip").read(f"cb_2023_us_county_5m.{e}")) for e in ("shp", "dbf", "shx")}, encoding="utf-8")
extra = {("36", "005"): ("Bronx", "ny.json"), ("36", "047"): ("Kings", "ny.json"), ("36", "061"): ("New York", "ny.json"), ("36", "081"): ("Queens", "ny.json"), ("36", "085"): ("Richmond", "ny.json"),
         ("42", "101"): ("Philadelphia", "pa.json")}
for r in big.iterShapeRecords():
    k = (r.record["STATEFP"], r.record["COUNTYFP"])
    if k in extra:
        nm, f = extra[k]
        feats.append({"type": "Feature", "properties": {"area": nm, "credit": "US Census Bureau (public domain)"}, "geometry": mapping(shapely.set_precision(shape(r.shape.__geo_interface__).simplify(0.0015), 1e-4))})
        values[nm] = [round(x / (r.record["ALAND"] / 2.589988e6), 1) for x in rd(f)["values"][nm]]
(HERE / "towns_nj.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}), encoding="utf-8")
(HERE / "living.json").write_text(json.dumps({"years": YEARS, "values": values, "total": tot}), encoding="utf-8")
print(len(feats), "areas", round((HERE / "towns_nj.geojson").stat().st_size / 1e3), "kB;", {k: values[k][::5] for k in ("Woodland township, Burlington County", "Toms River township, Ocean County", "New York", "Philadelphia")})
