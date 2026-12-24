"""Builds the fields of Instagram series without making anything: finds missing pictures early. python tools/ig_try.py <slug> ..."""
import sys
sys.path.insert(0, "tools")
slugs, sys.argv = sys.argv[1:], ["ig_series.py", "--silent"]
import ig_series as S
for slug in slugs:
    c = S.VIDEOS / "instagram" / slug / "cache"
    c.mkdir(parents=True, exist_ok=True)
    try:
        t = S.SERIES[slug](c)
        print(slug, "ok:", len(t["slides"]), "slides,", len(t["daily"]), "stories,", sum(len(x) for v in t["say"].values() for x in v), "characters to read", flush=True)
    except Exception as e:
        print(slug, "FAILED:", type(e).__name__, str(e)[:300], flush=True)
