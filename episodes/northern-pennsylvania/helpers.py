"""Narration parser and shot helpers for northern-pennsylvania (shots.py places the shots, build_script.py writes the script).

Narration: drafts/narration.md in reading order; fact ids in [brackets] are stripped; an [ASK card: "..."] line becomes the
paragraph's `ask`. The voice files are named cXXpYY in this order, so the order of paragraphs never changes.
"""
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
