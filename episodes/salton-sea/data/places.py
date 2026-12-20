"""Census counts of Salton Sea shore places and the valleys around it (Census API, key from the user env; never printed)."""
import os, sys, requests
key = os.environ.get("CENSUS_API_KEY", "")
want = ["Salton City", "Bombay Beach", "Desert Shores", "Salton Sea Beach", "North Shore", "Niland", "Calipatria", "Mecca",
        "Thermal", "Oasis", "Brawley", "El Centro", "Calexico", "Imperial", "Westmorland", "Indio", "Coachella",
        "Palm Springs", "Palm Desert", "Cathedral City", "La Quinta", "Desert Hot Springs", "Indian Wells", "Rancho Mirage"]
for y, ds, var in ((2020, "dec/pl", "P1_001N"), (2010, "dec/sf1", "P001001"), (2000, "dec/sf1", "P001001")):
    r = requests.get(f"https://api.census.gov/data/{y}/{ds}?get=NAME,{var}&for=place:*&in=state:06&key={key}", timeout=90)
    if not r.ok: sys.exit(f"HTTP {r.status_code}")
    for name, pop, *_ in r.json()[1:]:
        short = name.split(",")[0].rsplit(" ", 1)[0]
        if short in want: print(y, name, pop)
for y, ds, var in ((2020, "dec/pl", "P1_001N"), (2010, "dec/sf1", "P001001"), (2000, "dec/sf1", "P001001")):
    r = requests.get(f"https://api.census.gov/data/{y}/{ds}?get=NAME,{var}&for=county:025,065&in=state:06&key={key}", timeout=90)
    for name, pop, *_ in r.json()[1:]: print(y, name, pop)
