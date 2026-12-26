"""Frame-accurate long-form timeline: chapters -> paragraphs (narration) -> shots cut on anchor words.

All timing comes from the narration audio (paragraph durations + word timestamps). Consecutive map shots are
grouped into one map block ("unit") so the camera flies continuously from one paragraph to the next.
"""
import re

OUTRO_GAP = 0.6  # seconds between the last word and the closing shot

from config import (CARD_SEC, CARD_TRANSITION_FRAMES, CHAPTER_PAUSE, CUT_LEAD, END_PAD, FPS, HEIGHT, LEAD_IN,
                    MIN_SHOT, PARA_PAUSE, SHORT, TRANSITION_FRAMES, TTS_SAMPLE_RATE, UI_SCALE, WIDTH)
import devices
from media import own_drawing

# Deterministic Ken Burns variations: (zoom_from, zoom_to, pan_x_from, pan_x_to, pan_y_from, pan_y_to) in % of frame.
# A picture zoomed by z hangs over the frame by (z - 1) / 2 on each side; a pan further than that shows a black strip
# (up to 38 px for a second in every episode until New Jersey, 2026-12-23).
_KB = [
    (1.00, 1.14, 0, -2, 0, -1),
    (1.14, 1.045, -2, 2, -1, 1),
    (1.045, 1.14, 2, -2, 1, -1),
    (1.12, 1.02, -2, 0, 1, 0),
]
for _z0, _z1, *_pan in _KB:
    for _p0, _p1 in (_pan[:2], _pan[2:]):
        assert all(abs(_p0 + (_p1 - _p0) * u / 50) <= 50 * (_z0 + (_z1 - _z0) * u / 50 - 1) + 1e-9 for u in range(51)), "a pan leaves the picture"
TEXT_DELAY = 6  # frames after the transition before an on-screen label slides in
CHAPTER_TAG_FRAMES = 84  # the chapter title tag over a chapter's first picture (3.5 s)
# Seconds without a cut, a map step or a question card before prepare warns. Similar channels change the picture in
# 89-98 % of 10-s steps, ours did in 71-83 % (docs/channel-analysis-2026-11.md), so the bar is 8 s (was 12).
LONG_HOLD = 8.0

_NUM = re.compile(r"^(?P<pre>.*?)(?P<cur>[$€£]?)(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?P<post>.*)$")
_UNIT = re.compile(r"^\s?(%|percent|per cent|billion|million|trillion|thousand|bn|km|kilomet|mile|metre|meter|m\b|"
                   r"tons?|tonnes?|ships?|people|times|x\b)", re.IGNORECASE)
# Ranges and comparisons ("500-1,300", "17% to 58%", "12 years -> 45 days") never count: counting only the first
# number puts a false figure on screen ("8% to 58%").
_RANGE = re.compile(r"\d\s*(?:%|[a-z]+)?\s*(?:[-\u2013\u2192]|to)\s*[$\u20ac\u00a3]?\d", re.IGNORECASE)
_DATE = re.compile(r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+\d", re.IGNORECASE)
# Tolls never count: a death toll running up through wrong numbers ("1,443 dead") is false on screen and grim.
_TOLL = re.compile(r"\b(?:dead|deaths?|died|killed|missing|victims?|injured|bodies)\b", re.IGNORECASE)
# Approximate or open-ended figures never count: "~100 m" passing "~90 m", "100+ homes" passing "97+ homes" and
# "up to 45 %" passing "up to 30 %" are all false on screen.
_APPROX = re.compile(r"[~≈+]|\bup to\b", re.IGNORECASE)
# A stat card's count (StatScene: 10 frames in, 30 to count) plus about 1.5 s to read the final figure and its label.
STAT_COUNT_FRAMES = 40 + round(1.5 * FPS)


def count_up(text: str | None, any_unit: bool = False) -> dict | None:
    """Animate a number in an on-screen label ("About $9.6 billion" counts up), but never a bare year.

    Labels count only with a currency or a known unit after the number; a stat card (`any_unit`) counts any
    number except a year on its own ("1963").
    """
    if text and re.search(r"\b(?:BC|BCE|AD|CE)\b", text):  # "500 BC" counted through "459 BC" (Netherlands, 2026-11-19)
        return None
    if not text or _DATE.search(text) or _RANGE.search(text) or _TOLL.search(text) or _APPROX.search(text):  # "May 15, 2026" would pass through "May 0, 2026"; "500-1,300" through "499-1,300"
        return None
    m = _NUM.match(text)
    if not m:
        return None
    num, cur, post = m["num"], m["cur"], m["post"]
    if not cur and re.search(r"(?:^|\s)[A-Z]{1,4}\.?\s?$", m["pre"]):  # an identifier, not an amount: "HB 2279", "M 5.2", "No. 7"
        return None
    if post.startswith(":") or (not cur and re.match(r"\s+[A-Z][a-z]", post) and not _UNIT.match(post)):
        return None  # a clock time ("09:00") or an address ("46000 Ocean Drive"), not an amount
    value = float(num.replace(",", ""))
    if any_unit:
        year = not cur and "," not in num and value.is_integer() and 1000 <= value <= 2100
        if year and not _UNIT.match(post):  # "1963", "since 1963", "2016 to 2022": years, not an amount
            return None
        if not cur and value.is_integer() and value < 10:  # "3 wars" would pass through "1 wars"
            return None
    elif not cur and not _UNIT.match(post):
        return None
    if value <= 0:
        return None
    decimals = len(num.split(".")[1]) if "." in num else 0
    return {"prefix": m["pre"] + cur, "value": value, "decimals": decimals, "commas": "," in num, "suffix": post}


def layout(script, durations: list[list[float]], words: list[list[list[dict]]]) -> dict:
    """durations[c][p]: narration seconds; words[c][p]: aligned words ({t, s, e} in paragraph seconds).

    Returns shots (with `src` = the script Shot, None for chapter cards), units (what is drawn: single shots or
    map blocks), paragraphs, words and chapters, all positioned in seconds and frames.
    """
    t, last_end = 0.0, 0.0
    shots, paras, all_words, chapters, asks = [], [], [], [], []
    for ci, ch in enumerate(script.chapters):
        chapters.append({"title": ch.title, "mood": ch.mood, "start": t, "card": script.has_card(ci)})
        first_shot = len(shots)
        if script.has_card(ci):
            shots.append({"id": f"c{ci + 1:02d}card", "src": None, "kind": "chapter_card",
                          "title": ch.title, "chapter": ci + 1, "start": t, "steps": []})
            t += CARD_SEC
        elif ci == 0:
            t += LEAD_IN
        for pi, para in enumerate(ch.paragraphs):
            start, ws = t, words[ci][pi]
            # t0: when the paragraph's first word lands on screen (a year stamp of the paragraph starts there)
            paras.append({"start": start, "chapter": ci, "year": para.year, "t0": start + ws[0]["s"] - CUT_LEAD})
            p_index = len(paras) - 1
            all_words += [{"text": w["t"], "s": start + w["s"], "e": start + w["e"], "p": p_index} for w in ws]
            step_idx = para.step_indices()
            for k, (shot, idx) in enumerate(zip(para.shots, para.anchor_indices())):
                shots.append({"id": f"c{ci + 1:02d}p{pi + 1:02d}s{k + 1:02d}", "src": shot, "kind": shot.type,
                              "start": start + ws[idx]["s"] - CUT_LEAD,
                              "steps": [start + ws[j]["s"] - CUT_LEAD for j in step_idx[k]]})
            if para.ask is not None:
                asks.append({"t": start + ws[para.ask_index()]["s"], "end": start + durations[ci][pi] + 1.2,
                             "text": para.ask.text})
            last_end = start + durations[ci][pi]
            t = last_end + PARA_PAUSE
        chapters[-1]["first_id"] = shots[first_shot]["id"] if len(shots) > first_shot else None
        t += CHAPTER_PAUSE

    end_pad = END_PAD
    if getattr(script, "outro", None) is not None:  # the closing shot, after a short breath
        o0 = last_end + OUTRO_GAP
        n = len(script.outro.map.steps) if script.outro.type == "map" and script.outro.map is not None else 0
        # one time per map step: with none the block found no camera and showed the whole world (Texas and New
        # Mexico renders, 2026-12-12); later steps spread over the first 60 % of the hold
        shots.append({"id": "outro", "src": script.outro, "kind": script.outro.type, "start": o0,
                      "steps": [o0 + script.outro_sec * 0.6 * i / max(1, n - 1) for i in range(n)]})
        end_pad = script.outro_sec
    shots.sort(key=lambda s: s["start"])
    shots[0]["start"] = 0.0
    for prev, cur in zip(shots, shots[1:]):
        if cur["start"] < prev["start"] + MIN_SHOT:
            print(f"  note: {cur['id']} moved {prev['start'] + MIN_SHOT - cur['start']:.2f}s later (min shot {MIN_SHOT}s)")
            cur["start"] = prev["start"] + MIN_SHOT
    for s in shots:
        s["steps"] = [max(x, s["start"]) for x in s["steps"]]

    total_frames = round((last_end + end_pad) * FPS)
    for s in shots:
        s["startFrame"] = round(s["start"] * FPS)
    by_id = {s["id"]: s for s in shots}
    for ch in chapters:
        ch["firstFrame"] = by_id[ch["first_id"]]["startFrame"] if ch.get("first_id") in by_id else None
    for i, s in enumerate(shots):
        s["frames"] = max(1, (total_frames if i + 1 == len(shots) else shots[i + 1]["startFrame"]) - s["startFrame"])
    units = group_units(shots, total_frames, [round(a["t"] * FPS) for a in asks])
    return {"shots": shots, "units": units, "paragraphs": paras, "words": all_words, "chapters": chapters,
            "total_frames": total_frames, "asks": asks}


def wipe_problems(lay: dict, clear_sec: float) -> list[str]:
    """Before/after wipes that the next cut would interrupt: each must end `clear_sec` before the next shot starts
    (a following map shot with `keep` continues the same picture and does not count as a cut)."""
    shots, out = lay["shots"], []
    end_of_video = lay["total_frames"] / FPS
    for k, s in enumerate(shots):
        if s["kind"] != "map":
            continue
        steps = s["src"].map.steps
        nxt = next((o for o in shots[k + 1:] if not (o["kind"] == "map" and o["src"].map.keep)), None)
        cut = nxt["start"] if nxt is not None else end_of_video
        for j, step in enumerate(steps):
            c = step.compare
            if c is None or j >= len(s["steps"]):
                continue
            t = s["steps"][j]
            if c.until is not None:
                begin = next((s["steps"][i] for i in range(j + 1, len(steps)) if steps[i].at == c.until and i < len(s["steps"])), t)
            elif c.hold is not None:
                begin = t + c.hold
            else:
                begin = s["steps"][j + 1] if j + 1 < len(s["steps"]) else t + 1.8
            done = begin + c.seconds
            if done + clear_sec > cut:
                out.append(f"{s['id']}: the wipe ends at {done:.1f}s but the next cut comes at {cut:.1f}s "
                           f"(needs {done + clear_sec - cut:.1f}s more: move the next shot's anchor later, start the wipe "
                           f"earlier or shorten 'seconds')")
    return out


def _last_view(unit: dict):
    for s in reversed(unit["subs"]):
        for st in reversed(s["src"].map.steps):
            if st.view is not None:
                return st.view
    return None


def _close_views(a, b) -> bool:
    """Two hand-picked views near enough for the camera to glide between them (no flight through coarse imagery)."""
    if a is None or b is None:
        return False
    r = a.span / b.span
    return 0.55 <= r <= 1.8 and ((a.lon - b.lon) ** 2 + (a.lat - b.lat) ** 2) ** 0.5 <= 0.45 * max(a.span, b.span)


def _continues(unit: dict, s: dict) -> bool:
    """A map shot right after a map unit of about the same view joins it even when it asks for a cut: a new block
    there reloaded the same map and drew its markings in again (user, 2026-12-07)."""
    st = s["src"].map.steps
    return bool(st) and st[0].compare is None and _close_views(_last_view(unit), st[0].view)


def group_units(shots: list[dict], total_frames: int, beats: list[int] | None = None) -> list[dict]:
    """Consecutive map shots -> one map block (a new block starts on `globe`). Adds transitions and draw lengths.

    `beats`: extra frames where the picture changes inside a unit (question cards), for the hold check.
    """
    units: list[dict] = []
    for s in shots:
        if (s["kind"] == "map" and units and units[-1]["kind"] == "map" and not s["src"].map.globe
                and units[-1]["subs"][-1]["src"].map.satellite == s["src"].map.satellite  # one picture per block
                and (not s["src"].map.cut or _continues(units[-1], s))):
            units[-1]["subs"].append(s)
            continue
        units.append({"id": ("m" + s["id"]) if s["kind"] == "map" else s["id"], "kind": s["kind"], "subs": [s],
                      "startFrame": s["startFrame"]})
    for i, u in enumerate(units):
        u["frames"] = (units[i + 1]["startFrame"] if i + 1 < len(units) else total_frames) - u["startFrame"]
        u["transitionIn"] = 0 if i == 0 else CARD_TRANSITION_FRAMES if u["kind"] == "chapter_card" else TRANSITION_FRAMES
        # Our own drawn films carry large words: in a cross-fade the old words lay over the next picture for a third of a second
        # (Michigan 0:11 and 0:18, 2026-12-25). They cut hard, on their sound.
        if i and any(v["kind"] == "film" and own_drawing(v["subs"][0]["src"].film) for v in (units[i - 1], u)):
            u["transitionIn"] = 0
        # A photo born from the map grows out of the map shot before it (off since 2026-12-27: devices.BORN).
        if devices.BORN and i and u["kind"] == "photo" and u["subs"][0]["src"].from_map is not None and units[i - 1]["kind"] == "map":
            u["transitionIn"], u["born"] = devices.BORN_FRAMES, True
    long_holds = 0
    for i, u in enumerate(units):
        u["drawFrames"] = u["frames"] + (units[i + 1]["transitionIn"] if i + 1 < len(units) else 0)
        # Longest stretch without a cut, a map step or a question card.
        end = u["startFrame"] + u["frames"]
        marks = sorted({u["startFrame"]} | {round(x * FPS) for s in u["subs"] for x in s["steps"]} |
                       {s["startFrame"] for s in u["subs"]} | {b for b in beats or [] if u["startFrame"] < b < end}) + [end]
        hold = max(b - a for a, b in zip(marks, marks[1:])) / FPS
        # Film, satellite time-lapses and living maps move all the time: nothing stands still in them.
        moves = u["kind"] == "film" or any(st.living for s in u["subs"] if s["kind"] == "map" and s["src"].map for st in s["src"].map.steps)
        if hold > LONG_HOLD and not moves:
            long_holds += 1
            print(f"  note: {u['id']} holds {hold:.1f}s without a cut, map step or question (add a beat by {LONG_HOLD:.0f}s)")
    if long_holds:
        print(f"  note: {long_holds} unit(s) hold one picture longer than {LONG_HOLD:.0f}s")
    return units


def to_timeline(lay: dict, script, media: dict, map_style: str, photo_fit: dict | None = None,
                locs: dict | None = None, card_bg: dict | None = None, docs: dict | None = None,
                photo_depth: dict | None = None, extra: dict | None = None) -> dict:
    """JSON props for the Remotion `Episode` composition. `extra`: unit id -> the devices' media from run.py
    ("born": the map card, "now": {"src", "year"} of today's satellite view)."""
    shots = []
    stamps, notes = devices.place_stamps(lay)
    for n in notes:
        print(f"  note: {n}")
    for i, u in enumerate(lay["units"]):
        first = u["subs"][0]
        src, kb = first["src"], _KB[i % len(_KB)]
        texts = []
        for s in u["subs"]:
            text = s["src"].on_screen_text if s["src"] is not None and s["kind"] in ("stock", "film", "ai_image", "photo", "map") else None
            if text:
                offset = s["startFrame"] - u["startFrame"]
                if SHORT and i == 0 and offset == 0:  # a Short's hook line is on screen from the very first frame
                    texts.append({"text": text, "from": 0, "countUp": None, "instant": True})
                    continue
                texts.append({"text": text, "from": offset + (u["transitionIn"] if offset == 0 else 0) + TEXT_DELAY,
                              "countUp": count_up(text)})
        for a in lay.get("asks", []):
            f = round(a["t"] * FPS)
            if u["startFrame"] <= f < u["startFrame"] + u["frames"]:
                texts.append({"text": a["text"], "from": f - u["startFrame"], "countUp": None, "kind": "question",
                              "hold": max(48, round(a["end"] * FPS) - f)})
        for ci, ch in enumerate(lay["chapters"]):
            first_f = ch.get("firstFrame")
            if ci == 0 or ch.get("card") or first_f is None:
                continue
            if u["startFrame"] <= first_f < u["startFrame"] + u["frames"]:
                off = first_f - u["startFrame"]
                texts.append({"text": ch["title"], "from": off + (u["transitionIn"] if off == 0 else 0), "countUp": None,
                              "kind": "chapter", "hold": CHAPTER_TAG_FRAMES, "n": ci})
        film_year = getattr(src, "film_year", None)
        if film_year:  # an old film carries its own year as long as it runs (its tag takes the year stamp's place)
            texts.append({"text": str(film_year), "from": u["transitionIn"] + 4, "countUp": None, "kind": "film", "hold": u["drawFrames"]})
        else:
            texts += stamps.get(u["id"], [])
        texts.sort(key=lambda x: x["from"])
        ex = dict((extra or {}).get(u["id"], {}))
        if "now" in ex:  # then and now: the wipe's timing and the THEN tag (the shot's year unless now.then says)
            ex["now"] = {**ex["now"], "at": round(devices.now_start(first) * FPS), "wipe": round(devices.NOW_WIPE * FPS),
                         "then": src.now.then or (str(src.year) if src.year else None), "label": src.now.label}
        shots.append({
            "id": u["id"],
            "visual": u["kind"],
            "startFrame": u["startFrame"],
            "durationFrames": u["drawFrames"],
            "transitionIn": u["transitionIn"],
            "media": media.get(u["id"]),
            "texts": texts,
            "onScreenText": first["title"] if src is None else src.on_screen_text,
            "subtitle": None if src is None else src.subtitle,
            "chart": ({**src.chart.model_dump(),
                       "reveal": [round(x * FPS) - u["startFrame"] for x in first["steps"][:len(src.chart.reveal)]],
                       **({"stress": {"labels": src.chart.stress.labels, "at": round(first["steps"][-1] * FPS) - u["startFrame"]}}
                          if src.chart.stress else {})}
                      if src is not None and src.chart else None),
            # No count on a toll, or on a card too short to finish counting and still be read (it showed "~90 m" with
            # no label before the cut).
            "stat": ({**src.stat.model_dump(), "countUp": None if _TOLL.search(src.stat.label or "")
                      or u["drawFrames"] - u["transitionIn"] < STAT_COUNT_FRAMES else count_up(src.stat.value, any_unit=True)}
                     if src is not None and src.stat else None),
            "document": (docs or {}).get(u["id"]),
            "signs": signs_spec(src.signs, [round(x * FPS) - u["startFrame"] for x in first["steps"]]) if src is not None and src.signs else None,
            "clock": clock_spec(src.clock, [round(x * FPS) - u["startFrame"] for x in first["steps"]], u["drawFrames"]) if src is not None and src.clock else None,
            "quote": None if src is None else src.quote,
            "author": None if src is None else src.author,
            "kenBurns": {"z0": kb[0], "z1": kb[1], "x0": kb[2], "x1": kb[3], "y0": kb[4], "y1": kb[5]},
            "chapterNumber": first.get("chapter"),
            "photoFit": (photo_fit or {}).get(u["id"]),
            "depth": (photo_depth or {}).get(u["id"]),
            "where": (locs or {}).get(u["id"]),
            "cardBg": (card_bg or {}).get(u["id"]),
            **ex,
        })
    words = []
    for w in lay["words"]:
        start = round(w["s"] * FPS)
        words.append({"text": w["text"], "start": start, "end": max(round(w["e"] * FPS), start + 1), "p": w["p"]})
    return {
        "fps": FPS, "width": WIDTH, "height": HEIGHT, "uiScale": UI_SCALE,
        "totalFrames": lay["total_frames"],
        "showCaptions": script.captions,
        "mapStyle": map_style,
        "look": getattr(script, "look", "none"),
        "shots": shots,
        "words": words,
        "chapters": [{"title": c["title"], "startFrame": round(c["start"] * FPS), "mood": c["mood"]} for c in lay["chapters"]],
    }


def signs_spec(signs, frames: list[int]) -> dict:
    """A row of signs (schema Signs) with the shot frame each sign and each stamp lands on; None = there from the start."""
    left = list(frames)
    row = []
    for s in signs.signs:
        row.append({"icon": s.icon, "label": s.label, "count": s.count, "tint": s.tint, "stamp": s.stamp,
                    "from": left.pop(0) if s.at is not None else None, "stampFrom": left.pop(0) if s.stamp_at is not None else None})
    return {"title": signs.title, "open": signs.open, "signs": row}


def clock_spec(clock, frames: list[int], total: int) -> dict:
    a, b = (int(h) * 60 + int(mi) for h, mi in (clock.start.split(":"), clock.end.split(":")))
    return {"start": a, "end": b if b > a else b + 24 * 60, "arrive": frames[0] if frames else max(24, total - 48), "label": clock.label}


def card_sfx(timeline: dict) -> list[tuple[float, str, float]]:
    """Sound effects for cards and counting numbers (map effects come from maps.build_block)."""
    events = []
    for s in timeline["shots"]:
        t = s["startFrame"] / FPS
        if s["visual"] == "chapter_card":
            events += [(max(0.0, t - 0.3), "whoosh", -2.0), (t + 0.05, "hit", 0.0)]
        elif s["visual"] == "title_card":
            events.append((t + 0.1, "hit", -3.0))
        elif s["visual"] == "document":  # the page slides in, the marker sweeps once the camera has closed in
            events += [(t + 0.05, "whoosh", -6.0), (t + 2.1, "swoosh", -6.0)]
        elif s["visual"] == "stat":
            events.append((t + 0.15, "hit", -3.0))
            if s["stat"] and s["stat"]["countUp"]:
                events.append((t + 0.45, "ticks", 0.0))
        elif s["visual"] == "chart" and s["chart"]:  # each item revealed with the narration grows with a soft pop
            events += [(t + f / FPS + 0.1, "pop", -6.0) for f in s["chart"]["reveal"]]
        elif s["visual"] == "board" and s.get("board"):  # every picture lands with a soft pop on its word
            events += [(t + p["from"] / FPS + 0.05, "pop", -7.0) for p in s["board"]["panels"]]
        elif s["visual"] == "signs" and s.get("signs"):  # a sign pops up on its word, a stamp comes down on its own
            events += [(t + p["from"] / FPS + 0.05, "pop", -6.0) for p in s["signs"]["signs"] if p["from"] is not None]
            events += [(t + p["stampFrom"] / FPS + 0.12, "hit", -7.0) for p in s["signs"]["signs"] if p["stampFrom"] is not None]
        elif s["visual"] == "clock" and s.get("clock"):
            events += [(t + 0.2, "ticks", -3.0), (t + s["clock"]["arrive"] / FPS + 0.05, "hit", -5.0)]
        for text in s["texts"]:
            if text.get("kind") == "question":
                events.append(((s["startFrame"] + text["from"]) / FPS, "pop", -1.0))
            if text["countUp"]:
                events.append(((s["startFrame"] + text["from"]) / FPS + 0.3, "ticks", 0.0))
    return events + brand_sting(timeline)


STING_LEAD = 0.5   # = sfx.STING_LEAD: the sting's first bell comes 0.5 s after it starts
STING_WITHIN = 180  # the branded line closes the hook (hook-guide rule 16): look only in the first 3 minutes


def brand_sting(timeline: dict) -> list[tuple[float, str, float]]:
    """The channel's signature sound, once: its first bell on the first "Ink & Orbit" the narrator says in the hook."""
    ws = timeline["words"]
    norm = [re.sub(r"[^a-z&]", "", w["text"].lower()) for w in ws]
    for i, w in enumerate(norm):
        if ws[i]["start"] / FPS > STING_WITHIN:
            break
        if w == "ink" and "orbit" in norm[i + 1:i + 3]:
            return [(max(0.0, ws[i]["start"] / FPS - STING_LEAD), "sting", 0.0)]
    return []


def build_narration_track(wavs: list, lay: dict, out_wav) -> float:
    """Place every paragraph's narration at its start time on one continuous mono track."""
    import numpy as np  # here, not at the top: tools/episode_check.py runs the layout on the PC without them
    import soundfile as sf
    total_sec = lay["total_frames"] / FPS
    track = np.zeros(int(total_sec * TTS_SAMPLE_RATE) + 1, dtype=np.float32)
    for wav, para in zip(wavs, lay["paragraphs"]):
        data, sr = sf.read(wav, dtype="float32")
        assert sr == TTS_SAMPLE_RATE
        start = int(round(para["start"] * sr))
        end = min(len(track), start + len(data))
        track[start:end] += data[: end - start]
    sf.write(out_wav, track, TTS_SAMPLE_RATE, subtype="PCM_16")
    return total_sec
