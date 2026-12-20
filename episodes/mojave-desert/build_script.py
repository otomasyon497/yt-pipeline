"""Builds script.json for mojave-desert.  python build_script.py

STAGE 2 (2026-12-18, after the full ElevenLabs read): helpers.py reads the narration (drafts/narration.md) and holds the shot
helpers, shots.py places every picture by hand (visuals.md), this file attaches them, adds the slow push-ins of long map
shots, fits the views and writes the script (as episodes/northern-california). Regions and lines: geo/make_regions.py,
geo/make_lines.py. Maps show the 3DEP height relief; blocks marked `satellite` do not.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
from schema import Paragraph, load_script  # noqa: E402

from helpers import PARA_KW, SHOTS, chapters, fresh, keys  # noqa: E402
import shots as _placed  # noqa: E402,F401  (fills SHOTS and PARA_KW)

TITLE = "Why Almost Nobody Lives in the Mojave Desert"

# ------------------------------------------------------------------ assemble in narration order
flat = [p for c in chapters for p in c["paragraphs"]]
missing = [k for k in keys if k not in SHOTS]
if missing:
    sys.exit(f"no shots for {missing}")
for k, p in zip(keys, flat):
    p["shots"] = SHOTS[k]
    for kk, vv in PARA_KW[k].items():
        p[kk] = vv

def push_span(span):
    if span > 2.5:
        return max(2.55, round(span * 0.85, 3))
    if span > 2.0:
        return max(2.05, round(span * 0.75, 3))
    return max(min(span, 0.08), round(span * 0.62, 3))  # never wider than the view itself


def word_at(text, at):
    if isinstance(at, int):
        return at
    ws, ph = text.split(), at.split()
    for i in range(len(ws)):
        if [w.strip(".,;:!?\"'()").lower() for w in ws[i:i + len(ph)]] == [w.strip(".,;:!?\"'()").lower() for w in ph]:
            return i
    raise ValueError(at)


BEAT_WORDS = 14
for para in flat:
    anchors = Paragraph.model_validate(para).anchor_indices()
    n = len(para["text"].split())
    for i, (sh, start) in enumerate(zip(para["shots"], anchors)):
        end = anchors[i + 1] if i + 1 < len(anchors) else n
        steps = (sh.get("map") or {}).get("steps", [])
        if sh["type"] != "map" or not steps or any(st.get("compare") for st in steps) or "view" not in steps[0]:
            continue
        # Numbers on the map stay with their place: a push-in carried the place out of view and left the number
        # pinned to the frame's edge (render 4, 1:36 "14.3 IN").
        if any(st.get(k) for st in steps for k in ("highlight", "routes", "arrows", "callouts")):
            continue
        marks = [start] + [word_at(para["text"], st["at"]) for st in steps[1:] if st.get("at") is not None] + [end]
        last = steps[-1].get("view") or steps[0]["view"]
        for a, b in list(zip(marks, marks[1:])):
            k = (b - a) // (BEAT_WORDS + 1)
            if k == 0:
                continue
            vw = dict(last)
            for j in range(1, k + 1):
                vw = {"lon": vw["lon"], "lat": vw["lat"], "span": push_span(vw["span"]) if j % 2 or vw["span"] > 2.5 else round(vw["span"] * 1.6, 3)}
                move = {"at": a + (b - a) * j // (k + 1), "view": vw}
                for key in ("date", "layer"):
                    if steps[0].get(key):
                        move[key] = steps[0][key]
                steps.append(move)
        steps[1:] = sorted(steps[1:], key=lambda st: word_at(para["text"], st["at"]) if st.get("at") is not None else 0)


def prefit_views():
    """Write the camera the pipeline would choose into the script (see scottish-highlands/build_script.py)."""
    import math
    import geo
    from maps import _arrow_hull, _inside_safe, _bounds_of, _span_for, fit, resolve_area, union_box, unit_pt, view_box

    def items_of(st):
        out = [("pt", (*unit_pt(pl["lon"], pl["lat"]), "site")) for pl in st.get("places", [])]
        for a in st.get("arrows", []):
            out.append(("line", _arrow_hull(unit_pt(*a["from"]), unit_pt(*a["to"]), a.get("bend", 0.2))))
        for r in st.get("routes", []):
            if r.get("cross"):
                continue
            out.append(("line", [unit_pt(*q) for q in [r["from"], *r.get("via", []), r["to"]]]))
        for h in st.get("highlight", []):
            area = resolve_area(h.split("@")[0], HERE)
            if area:
                out.append(("geom", area[2]))
        return out

    def to_view(t):
        lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * t["y"]))))
        return {"lon": round(t["x"] * 360 - 180, 3), "lat": round(lat, 3), "span": round(t["w"] * 360, 3)}

    n = 0
    for para in flat:
        for sh in para["shots"]:
            if sh["type"] != "map":
                continue
            cur = None
            for st in sh["map"]["steps"]:
                if st.get("compare"):
                    cur = None
                    continue
                if st.get("view"):
                    cur = {"x": float(geo.mx(st["view"]["lon"])), "y": float(geo.my(st["view"]["lat"])), "w": st["view"]["span"] / 360.0}
                items = items_of(st)
                if cur is None or not items or _inside_safe(_bounds_of(items), cur, True, slack=0.0):
                    continue
                span0 = cur["w"] * 360
                cur = fit(union_box([_bounds_of(items), view_box(cur, 0.4)]), True, min(_span_for(items), span0))
                old, st["view"] = st.get("view"), to_view(cur)
                n += 1
                if not old or st["view"]["span"] > old["span"] * 1.12:
                    print(f"  widened {keys[flat.index(para)]} at {st.get('at')!r}: {old and old['span']} -> {st['view']['span']}")
    print(f"prefit: {n} views widened to fit their content")
    j = 0
    for para in flat:
        for sh in para["shots"]:
            for st in (sh.get("map") or {}).get("steps", []):
                if st.get("view") and not st.get("compare") and st["view"]["span"] > 2.5:
                    nv = fresh(dict(st["view"]))
                    j += nv != st["view"]
                    st["view"] = nv
    print(f"prefit: {j} repeated wide frames reframed")


def hold_views():
    """A step that only adds marks keeps the camera where it is. Without its own view the pipeline fitted the camera to the
    new marks alone, and the map jumped out wide and back (storyboard 2026-12-14). P0 keeps the approved test clip's camera."""
    n = 0
    for para in flat[1:]:
        for sh in para["shots"]:
            cur = None
            for st in (sh.get("map") or {}).get("steps", []):
                if st.get("compare"):
                    cur = None
                elif st.get("view"):
                    cur = st["view"]
                elif cur is not None:
                    st["view"] = dict(cur)
                    n += 1
    print(f"hold: {n} steps keep the camera of the step before")


prefit_views()
hold_views()

# the closing question, worded for a comment that is read without the video
PINNED = ("Most of the Mojave is federal land. If you could open part of it up for new towns, would you, or should it stay "
          "the way it is? Tell us below.")

script = {
    "title": TITLE,
    "voice": "eleven:UT7AugYlxWsVdrgk7TZr",  # Ink & Orbit Narrator, stored audio in voice/
    "voice_speed": 1.25,  # tunes episode_check's length estimate only
    "voice_tempo": 1.0,  # never a local stretch (user, 2026-12-12)
    "captions": False,
    "music": "auto",
    "outro_region": "file:region.geojson@red",
    "outro_sec": 12.0,
    "end_screen_related": "NRngddoDztk",
    "map_style": "satellite",
    "map_terrain": True,
    "look": "none",
    "photo_upscale": True,
    "photo_motion": "kenburns",
    "devices": True,
    "sources": ["episodes/mojave-desert/research.md and factcheck.md",
                "Contains modified Copernicus Sentinel data 2023-2025",
                "Ecoregion: US EPA; counties and places: US Census Bureau; land ownership: BLM Surface Management Agency; "
                "rivers and aqueducts: USGS NHD; roads and rail: US Census Bureau; heights: USGS 3DEP; parks: National Park "
                "Service; bases: USGS Federal Lands; city lights: NASA VIIRS"],
    "thumbnail": {"text": "BIGGER THAN PENNSYLVANIA"},
    "chapters": chapters,
    "youtube": {
        "title": TITLE,
        "title_candidates": [TITLE, "Why 90% of the Mojave's People Live on 2% of It", "The Desert Between LA and Vegas"],
        "description": "Between Los Angeles and Las Vegas lies a desert bigger than Pennsylvania, yet 90 percent of its "
                       "3.7 million people live on about 2 percent of its land. Why? We follow the rain that stops at the "
                       "San Gabriels, the ice-age lakes that turned to salt (Death Valley's twenty-mule teams, Boron and "
                       "Trona), the railroad and Route 66 towns built for people passing through (Amboy and Roy's, Baker on "
                       "I-15), the aqueducts that carry water straight across to the coast, the Mojave River that runs "
                       "underground, the federal land that covers more than four-fifths of the desert (tortoises, Fort "
                       "Irwin, China Lake, the Small Tract Act cabins), Goldstone, Edwards and the jet boneyards, and two "
                       "cities on empty ground: California City and Lake Havasu City with its London Bridge.",
        "tags": ["Mojave Desert", "Mojave", "Death Valley", "Las Vegas", "California City", "Lake Havasu City", "London Bridge",
                 "Amboy", "Route 66", "Fort Irwin", "Goldstone", "Wonder Valley", "Small Tract Act", "why nobody lives in the Mojave"],
        "hashtags": ["Mojave", "California", "Geography"],
        "pinned_comment": PINNED,
    },
}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
load_script(out)  # validates
words = sum(len(p["text"].split()) for p in flat)
placed = [s for p in flat for s in p["shots"]]
kinds = {k: sum(1 for s in placed if s["type"] == k) for k in ("map", "photo", "film", "stat", "chart", "document", "profile", "terrain3d")}
asks = sum(1 for p in flat if p.get("ask"))
print(f"{words} words, {len(chapters)} chapters, {len(flat)} paragraphs, {len(placed)} shots {kinds}, {asks} question cards")
