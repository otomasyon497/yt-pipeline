"""Narration parser and shot helpers for ozarks (shots.py places the shots, build_script.py writes the script).

Narration: drafts/narration.md in reading order; fact ids in [brackets] are stripped; an [ASK card: "..."] line becomes the
paragraph's `ask`. The voice files are named cXXpYY in this order, so the order of paragraphs never changes.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent

# ------------------------------------------------------------------ narration (drafts/narration.md)
chapters, keys, TEXT = [], [], {}
for line in (HERE / "drafts" / "narration.md").read_text(encoding="utf-8").splitlines():
    if line.startswith("## "):
        mt = re.match(r"## (?:\d+\. |Ending: )?(.+?) \((\w+)[^)]*\)\s*$", line)
        chapters.append({"title": mt.group(1), "mood": mt.group(2), "paragraphs": []})
        continue
    mp = re.match(r"(P\w+)(?: \([^)]*\))?: (.+)", line)
    if mp:
        if mp.group(1) in TEXT:
            sys.exit(f"{mp.group(1)}: key used twice in narration.md")
        text = re.sub(r"\s*\[[^\]]*\]", "", mp.group(2)).strip()
        if not text:
            sys.exit(f"{mp.group(1)}: no text on its line")
        chapters[-1]["paragraphs"].append({"text": text, "shots": []})
        keys.append(mp.group(1))
        TEXT[mp.group(1)] = text
        continue
    ma = re.match(r'\[ASK card: "(.+)"\]', line)
    if ma:
        chapters[-1]["paragraphs"][-1]["ask"] = {"at": 0, "text": ma.group(1)}



# ------------------------------------------------------------------ helpers (as episodes/upper-peninsula)
def near(lon, lat, span):
    return {"lon": lon, "lat": lat, "span": span}


def place(name, lon, lat, label=None, kind="site", icon=None, tint=None):
    d = {"name": name, "lon": lon, "lat": lat, "kind": kind, "label": label if label is not None else name}
    if icon:
        d["icon"] = icon
    if tint:
        d["tint"] = tint
    return d


def m(at, *steps, text=None, cut=True, globe=False, **kw):
    """kw: shot-level fields (year)."""
    s = {"type": "map", "at": at, "map": {"steps": list(steps)}, **kw}
    if cut:
        s["map"]["cut"] = True
    if globe:
        s["map"]["globe"] = True
    if text:
        s["on_screen_text"] = text
    return s


def step(at, **kw):
    return {"at": at, **kw}


_uses: dict = {}


def fresh(view):
    """Wide views come back with new content; frame each use a little differently so no map frame is seen twice."""
    if view["span"] <= 2.5:
        return view
    key = (view["lon"], view["lat"], view["span"])
    k = _uses.get(key, 0)
    _uses[key] = k + 1
    if k == 0:
        return view
    dx, dy = [(0.05, 0.02), (-0.05, -0.02), (0.03, -0.04), (-0.03, 0.04), (0.07, 0.0), (-0.07, 0.0), (0.0, 0.05), (0.0, -0.05)][(k - 1) % 8]
    zoom = [1.08, 1.16, 1.24, 1.12, 1.2, 1.04, 1.28, 1.32][(k - 1) % 8] * (1.03 ** ((k - 1) // 8))
    return {"lon": round(view["lon"] + dx * view["span"], 3), "lat": round(view["lat"] + dy * view["span"], 3), "span": round(view["span"] * zoom, 3)}


def v(view, at=None, **kw):
    d = {"view": fresh(view), **kw}
    if at is not None:
        d["at"] = at
    return d


SAT_MIN_SPAN = 0.08
SU = "2025-06-01/2025-09-15"  # summer 2025 for close views


def sat(at, lon, lat, span, label=None, date=None, year=None, **kw):
    extra = {"year": year} if year else {}
    return m(at, v(near(lon, lat, max(span, SAT_MIN_SPAN)), date=date or SU, **kw), text=label, **extra)


def photo(at, name, text=None, crop=None, **kw):
    """kw: the documentary devices (from_map, now, year, sfx; docs/script-rules.md)."""
    d = {"type": "photo", "at": at, "photo": name if name.startswith(("File:", "nasa:", "repo:")) else "File:" + name, **kw}
    if text:
        d["on_screen_text"] = text
    if crop:
        d["photo_crop"] = list(crop)
    return d


def stat(at, value, label, source, note=None):
    s = {"value": value, "label": label, "source": source}
    if note:
        s["note"] = note
    return {"type": "stat", "at": at, "stat": s}


def chart(at, title, unit, data, source, reveal=None, highlight=0, kind="bar"):
    c = {"type": kind, "title": title, "unit": unit, "data": data, "source": source, "highlight": highlight}
    if reveal:
        c["reveal"] = reveal
    return {"type": "chart", "at": at, "chart": c}


def route(a, b, label, color="accent", mode="air", via=(), seconds=2.5):
    return {"from": [a["lon"], a["lat"]] if isinstance(a, dict) else list(a), "via": [list(q) for q in via],
            "to": [b["lon"], b["lat"]] if isinstance(b, dict) else list(b), "mode": mode, "label": label,
            "color": color, "seconds": seconds}


SHOTS: dict = {}
PARA_KW: dict = {}


def P(key, *shots, ask=None, year=None):
    if key not in TEXT:
        sys.exit(f"{key}: not in narration.md")
    SHOTS[key] = list(shots)
    kw = {}
    if year:
        kw["year"] = year
    if ask:
        kw["ask"] = {"at": ask[0], "text": ask[1]}
    PARA_KW[key] = kw


PICKS = json.loads((HERE / "media" / "picks.json").read_text(encoding="utf-8")) if (HERE / "media" / "picks.json").exists() else {}
MISSING = []


# ------------------------------------------------------------------ helpers (as san-luis-valley)
def ph(at, key, text=None, **kw):
    q = PICKS.get(key)
    if not q:
        MISSING.append(key)
        return photo(at, "File:MISSING " + key, text, **kw)
    return photo(at, q["file"], text, crop=q.get("crop"), **({"photo_restore": True} if q.get("restore") else {}),
                 **({"photo_unfade": True} if q.get("unfade") else {}), **({"photo_wide": q["wide"]} if "wide" in q else {}), **({"photo_framed": True} if q.get("framed") else {}),
                 **({"photo_drawing": True} if q.get("drawing") else {}), **kw)


def board(at, *panels, leave=None):
    """panels: (key, label) or (key, label, word it appears on)."""
    out = []
    for key, label, *word in panels:
        q = PICKS.get(key) or MISSING.append(key) or {"file": "File:MISSING " + key}
        crop = q.get("panel") or q.get("crop")
        out.append({"photo": q["file"], "label": label, **({"photo_crop": crop} if crop else {}), **({"at": word[0]} if word else {}), **({"aspect": q["aspect"]} if q.get("aspect") else {}),
                    **{f"photo_{k}": True for k in ("restore", "unfade") if q.get(k)}})
    return {"type": "board", "at": at, "board": {"panels": out, **({"leave": leave} if leave else {})}}


def quote(at, text, author):
    return {"type": "quote", "at": at, "quote": text, "author": author}


def clip(at, text, highlight, source, title=None):
    return {"type": "document", "at": at, "document": {"text": text, "highlight": highlight, "source": source, **({"title": title} if title else {})}}


def film(at, name, start, year=None, **kw):
    return {"type": "film", "at": at, "film": name, "film_start": start, **({"film_year": year} if year else {}), **kw}


def over(card, key, crop=None):
    """The card on top of a photograph (pipeline/backdrop.py): a portrait stands at the right, any other picture fills the screen, dark and soft."""
    q = PICKS.get(key) or MISSING.append(key) or {"file": "File:MISSING " + key}
    crop = crop or q.get("crop")
    return {**card, "backdrop": q["file"], **({"backdrop_crop": crop} if crop else {})}


def sg(icon, label, **kw):
    return {"icon": icon, "label": label, **kw}


def signs(at, row, title=None, open=0):
    return {"type": "signs", "at": at, "signs": {"signs": row, "open": open, **({"title": title} if title else {})}}


def call(lon, lat, value, label=None, color="white", **kw):
    return {"where": [lon, lat], "value": value, "color": color, **({"label": label} if label else {}), **kw}


def arrow(a, b, color="blue", label=None, bend=0.2):
    return {"from": list(a), "to": list(b), "color": color, "bend": bend, **({"label": label} if label else {})}


RELIEF_FROM = 0.5  # degrees: every view of a block at least this wide -> the bright height relief of the Michigan film (the user, 26 Dec 2026:
# "izledim guzel olmus"); a wide satellite picture is dark, and its days show clouds and pink fields. Aerial photographs and forests stay satellite.


def satm(at, *steps, names=None, sat=None, **kw):
    """A map block. sat: True = satellite picture, False = height relief, None = by its narrowest view (RELIEF_FROM) and its dates.
    names: the quiet names of states and towns in the background (None: on relief yes, on a satellite picture no)."""
    cur = None
    for st in steps:  # an aerial photograph belongs to its view: a step that only adds marks to it keeps both
        cur = st.get("view") or cur
        if st.get("date") and not st.get("view"):
            st["view"] = dict(cur)
    s = m(at, *steps, **kw)
    spans = [v["span"] if "span" in v else v["east"] - v["west"] for v in (st.get("view") for st in s["map"]["steps"]) if v]
    if sat is None:
        sat = not spans or min(spans) < RELIEF_FROM or any(st.get("date") or st.get("compare") for st in s["map"]["steps"])
    if sat:
        s["map"]["satellite"] = True
    if not (names if names is not None else not sat):
        s["map"]["names"] = False
    return s


def way(points, label="", color="accent", seconds=3.0):
    q = [[round(x, 4), round(y, 4)] for x, y in points]
    return {"from": q[0], "via": q[1:-1], "to": q[-1], "mode": "line", "label": label, "color": color, "seconds": seconds}


def pin(name, lon, lat, label=None):
    return place(name, lon, lat, label, "pin")


def word(name, lon, lat, label=None):
    return place(name, lon, lat, label or name.upper(), "label")


def f(name, tint="red", quiet=True):
    return f"file:{name}.geojson@{tint}" + (":quiet" if quiet else "")
