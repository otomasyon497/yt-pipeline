"""Do the words on the screen fit the photograph? For every Commons picture of an episode: its on-screen words against the file's own
name, description and categories, and the file's coordinates against the episode's region (the Mojave video said "Needles, on the
Colorado River" over File:Needles sf.jpg, a rock in the Golden Gate). Run it before every storyboard and render.

    python tools/photo_words.py <slug> [<slug> ...] [--all]      # only the doubtful ones; --all lists every picture
"""
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from statistics import median

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
API, UA = "https://commons.wikimedia.org/w/api.php?", {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
STOP = set("the and for with from this that was were are its his her their here into over near then now one two three four five first last"
           " only more than most about after before when where what who how still today old new big small out all not but had has have"
           " river lake county state national park city town north south east west northern southern eastern western usa america united states"
           " photo picture image view file jpg street road house people man men woman women part area land water".split())


def ask(titles: list[str]) -> dict:
    q = urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": 2, "redirects": 1, "titles": "|".join(titles), "prop": "imageinfo|categories|coordinates",
                                "iiprop": "extmetadata", "iiextmetadatafilter": "ImageDescription|ObjectName|DateTimeOriginal|GPSLatitude|GPSLongitude", "cllimit": "max", "colimit": "max"})
    for wait in (0, 20, 60, 120):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(API + q, headers=UA), timeout=60) as r:
                return json.load(r)["query"]
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
    raise SystemExit("Commons keeps answering 429")


def words(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{3,}|\d{4}", s.lower()) if w not in STOP}


def box(slug: str):
    f = ROOT / "episodes" / slug / "geo" / "region.geojson"
    if not f.exists():
        return None
    pts = [tuple(map(float, m)) for m in re.findall(r"\[\s*(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)", f.read_text(encoding="utf-8"))]
    return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)


def photos(slug: str):
    s = json.loads((ROOT / "episodes" / slug / "script.json").read_text(encoding="utf-8"))
    for c, ch in enumerate(s["chapters"], 1):
        for p, par in enumerate(ch["paragraphs"], 1):
            for x in par.get("shots", []):
                stack = [x]
                while stack:
                    o = stack.pop()
                    if isinstance(o, dict):
                        said = o.get("on_screen_text") or o.get("label") or o.get("caption") or o.get("text") or ""
                        for v in o.values():
                            for name in ([v] if isinstance(v, str) else [i for i in v if isinstance(i, str)] if isinstance(v, list) else []):
                                if name.startswith("File:"):
                                    yield f"c{c:02}p{p:02}", said if isinstance(said, str) else json.dumps(said), name.split("@")[0].strip(), par["text"]
                        stack += [v for v in o.values() if isinstance(v, (dict, list))]
                    elif isinstance(o, list):
                        stack += [v for v in o if isinstance(v, (dict, list))]


every, slugs = "--all" in sys.argv, [a for a in sys.argv[1:] if not a.startswith("--")]
for slug in slugs:
    shots, info = list(photos(slug)), {}
    names = sorted({n for _, _, n, _ in shots})
    for i in range(0, len(names), 40):
        q = ask(names[i:i + 40])
        back = {r["to"]: r["from"] for r in q.get("redirects", []) + q.get("normalized", [])}
        for pg in q["pages"]:
            m = (pg.get("imageinfo") or [{}])[0].get("extmetadata", {})
            get = lambda k: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(m.get(k, {}).get("value", ""))))).strip()
            try:
                at = (float(get("GPSLongitude")), float(get("GPSLatitude")))
            except ValueError:
                at = (pg["coordinates"][0]["lon"], pg["coordinates"][0]["lat"]) if pg.get("coordinates") else None
            d = {"text": get("ImageDescription"), "date": get("DateTimeOriginal"), "at": at, "missing": pg.get("missing", False),
                 "cats": " ".join(c["title"][9:] for c in pg.get("categories", []))}
            info[pg["title"]] = info[back.get(pg["title"], pg["title"])] = d
    b, shown = box(slug), 0
    if not b:                                                   # no region file: around the middle of the pictures that know where they are
        xy = [info[n]["at"] for n in names if n in info and info[n]["at"]]
        if len(xy) > 5:
            x, y = median(p[0] for p in xy), median(p[1] for p in xy)
            b = (x - 3, y - 2, x + 3, y + 2)
    for where, said, name, text in shots:
        d = info.get(name) or info.get(name.replace("_", " ")) or {"text": "?", "date": "", "at": None, "cats": "", "missing": True}
        far = bool(b and d["at"] and not (b[0] - 1 < d["at"][0] < b[2] + 1 and b[1] - 1 < d["at"][1] < b[3] + 1))
        alone = bool(said) and not (words(said) & words(f"{name} {d['text']} {d['cats']}"))
        only = bool(said) and not alone and not (words(said) & words(f"{d['text']} {d['cats']}"))   # the name alone fits: a namesake?
        if every or far or alone or only or d["missing"]:
            shown += 1
            flag = " ".join(f for f, on in (("FAR", far), ("NO-WORD", alone), ("NAME-ONLY", only), ("GONE", d["missing"])) if on)
            print(f"{slug[:12]} {where} [{flag}] \"{said}\" | {name[5:90]} | {d['text'][:150]} | {d['cats'][:130]} | {d['date'][:10]}" + (f" | {d['at'][1]:.2f},{d['at'][0]:.2f}" if d["at"] else ""))
    print(f"== {slug}: {len(shots)} Commons pictures, {shown} listed; region {tuple(round(v, 1) for v in b) if b else 'unknown'}")
