"""2020 census counts of Mojave places (Census API, key from the user env; never printed)."""
import os, sys, requests
key = os.environ.get("CENSUS_API_KEY", "")
want = {"06": ["California City", "Barstow", "Needles", "Victorville", "Hesperia", "Apple Valley", "Lancaster", "Palmdale",
               "Ridgecrest", "Trona", "Boron", "Baker", "Twentynine Palms", "Mojave", "Adelanto", "Yucca Valley", "Searles Valley"],
        "04": ["Lake Havasu City", "Bullhead City", "Kingman"], "32": ["Las Vegas", "Henderson", "Pahrump", "Laughlin", "Mesquite"],
        "49": ["St. George"]}
for st, names in want.items():
    for y, ds, var in ((2020, "dec/pl", "P1_001N"), (2010, "dec/sf1", "P001001"), (2000, "dec/sf1", "P001001")):
        r = requests.get(f"https://api.census.gov/data/{y}/{ds}?get=NAME,{var}&for=place:*&in=state:{st}&key={key}", timeout=90)
        if not r.ok: sys.exit(f"HTTP {r.status_code}")
        for name, pop, *_ in r.json()[1:]:
            short = name.split(",")[0].rsplit(" ", 1)[0]
            if short in names: print(y, st, name, pop)
