"""Salton Sea surface elevation (ft, NGVD29), USGS gauge 10254005 'Salton Sea NR Westmorland', daily since 1987-10.
USGS Water Data OGC API (public domain). Prints yearly means, max and min."""
import requests, collections
u = "https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items"
p = {"monitoring_location_id": "USGS-10254005", "parameter_code": "62614", "limit": 10000, "f": "json",
     "properties": "time,value"}
vals, url = [], u
while url:
    r = requests.get(url, params=p if url == u else None, timeout=180, headers={"User-Agent": "yt-pipeline research script"})
    d = r.json()
    vals += [(f["properties"]["time"], float(f["properties"]["value"])) for f in d["features"] if f["properties"]["value"]]
    url = next((l["href"] for l in d.get("links", []) if l["rel"] == "next"), None)
vals.sort()
yr = collections.defaultdict(list)
for t, v in vals: yr[t[:4]].append(v)
print(len(vals), vals[0], vals[-1])
for y, a in sorted(yr.items()): print(y, f"mean {sum(a)/len(a):.2f} max {max(a):.2f} min {min(a):.2f}")
hi = max(vals, key=lambda x: x[1]); print("highest", hi)
