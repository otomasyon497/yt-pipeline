"""Documentary devices (the user's toolkit, 2026-12-07): photo born from the map, then and now, year stamp and light
sound effects. The same fixed set in every video, spread through it: never one device again and again, never
clustered ("sıkmadan bunaltmadan").

Script fields (schema.py): Shot.from_map, Shot.now, Shot.year / Paragraph.year, Shot.sfx; Script.devices.
This module holds the spread rules. The pipeline places the automatic sounds by them (plan_sfx) and drops a year
stamp that repeats the year; tools/episode_check.py reports a script's explicit devices that break them (problems).
No numpy here: episode_check runs it on the PC with the layout only.
"""
from config import FPS, LONG_MIN_SEC

# Photo born from the map: the card pops in at its place (frames 0-8), holds, and grows to fill the screen by
# BORN_FRAMES (the photo shot's transitionIn; the map underneath is drawn that much longer).
BORN = False  # switched off since 2026-12-27: the user does not like photographs that open from a map and come closer ("onlar efektsiz kalsinlar");
# `from_map` of an older script is read and its photograph comes as any other
BORN_FRAMES = 42
BORN_GAP = 60.0  # seconds between two photos born from the map
BORN_RANGE = (4, 8)  # per long video
BORN_MIN_SHOT = BORN_FRAMES / FPS + 1.75  # the photo then stays at least 1.75 s on the full screen

# Then and now: a soft wipe from the archive photo to today's satellite view.
NOW_WIPE = 2.4  # seconds
NOW_BEFORE = 2.0  # the photo alone at least this long (after its own transition) ...
NOW_AFTER = 2.5  # ... and today's view after the wipe at least this long
NOW_GAP = 120.0
NOW_RANGE = (2, 4)
CROSS_GAP = 15.0  # a photo born from the map and a then-and-now at least this far apart

# Year stamp: only when the year changes, never close together.
YEAR_GAP = 30.0
YEAR_HOLD = 3.8  # seconds on screen before it fades
YEAR_MIN = 1  # per long video

# Sounds: soft, under the voice (sfx.DEVICE_DB), never on every cut.
# Flight length (maps.flight_length) a camera move, or a cut between two maps, needs for its whoosh: ~7x zoom or a
# long pan.
WHOOSH_MOVE = 1.6
WHOOSH_GAP = 15.0
PAPER_EVERY = 3  # at most one photo in three gets the paper sound (archive prints only)
PAPER_GAP = 20.0
WIND_GAP = 45.0


def now_start(shot: dict) -> float:
    """Seconds from a then-and-now photo shot's start to the start of its wipe (`now.at`, else a third in)."""
    if shot["steps"]:
        return shot["steps"][0] - shot["start"]
    dur = shot["frames"] / FPS
    return max(min(dur / 3, dur - NOW_WIPE - NOW_AFTER), NOW_BEFORE)


def _photo_units(lay: dict) -> list[tuple[int, dict, object]]:
    return [(i, u, u["subs"][0]["src"]) for i, u in enumerate(lay["units"])
            if u["kind"] == "photo" and u["subs"][0]["src"] is not None]


def year_candidates(lay: dict) -> list[dict]:
    """Every year the script asks for, in time order: {"t", "year", "shot" (id of a shot-level year or None)}."""
    out = [{"t": p["t0"], "year": p["year"], "shot": None} for p in lay["paragraphs"] if p.get("year")]
    out += [{"t": s["start"], "year": s["src"].year, "shot": s["id"]} for s in lay["shots"]
            if s["src"] is not None and s["src"].year]
    return sorted(out, key=lambda c: c["t"])


def year_stamps(lay: dict) -> tuple[list[dict], list[dict]]:
    """(stamps to show, stamps dropped because they repeat the year before). A then-and-now photo's year is its
    THEN tag: it counts as a stamp ("then": True) and is not drawn twice."""
    then_shots = {s["id"] for s in lay["shots"] if s["src"] is not None and s["src"].now is not None}
    shown, same, last = [], [], None
    for c in year_candidates(lay):
        if last is not None and c["year"] == last:
            same.append(c)
            continue
        shown.append({**c, "then": c["shot"] in then_shots})
        last = c["year"]
    return shown, same


def place_stamps(lay: dict) -> tuple[dict[str, list[dict]], list[str]]:
    """Year stamps per unit id as screen texts ({"text", "from", "kind": "year", "hold"}), and notes."""
    from timeline import TEXT_DELAY  # timeline imports this module at load time
    units, out, notes = lay["units"], {}, []
    stamps, same = year_stamps(lay)
    for c in same:
        notes.append(f"year stamp {c['year']} at {c['t']:.1f}s left out: the year did not change")
    hold = round(YEAR_HOLD * FPS)
    for st in stamps:
        if st["then"]:
            continue
        f = round(st["t"] * FPS)
        k = next((i for i, u in enumerate(units) if u["startFrame"] <= f < u["startFrame"] + u["frames"]), None)
        if k is None:
            continue
        u = units[k]
        # A stamp asked for just before a cut belongs to the picture that comes (MIN_SHOT can push a cut back).
        if f + hold > u["startFrame"] + u["frames"] and k + 1 < len(units) and units[k + 1]["startFrame"] - f <= 1.5 * FPS:
            k, u = k + 1, units[k + 1]
            f = u["startFrame"]
        off = f - u["startFrame"]
        start = off + (u["transitionIn"] if off < u["transitionIn"] else 0) + TEXT_DELAY
        abs_from, abs_to = u["startFrame"] + start, u["startFrame"] + start + hold
        if any(round(a["t"] * FPS) - 12 < abs_to and abs_from < round(a["end"] * FPS) + 12 for a in lay.get("asks", [])):
            notes.append(f"year stamp {st['year']} at {st['t']:.1f}s left out: the question card holds that corner")
            continue
        out.setdefault(u["id"], []).append({"text": str(st["year"]), "from": start, "countUp": None, "kind": "year",
                                            "hold": min(hold, max(round(2.0 * FPS), u["frames"] - start - 16))})
    return out, notes


def problems(lay: dict, script) -> list[str]:
    """A script's explicit devices against the spread rules (FIX lines for tools/episode_check.py)."""
    from timeline import CHAPTER_TAG_FRAMES  # timeline imports this module at load time
    out = []
    units = lay["units"]
    long_video = script.format == "long" and lay["total_frames"] / FPS >= LONG_MIN_SEC
    want = script.devices and long_video  # the toolkit's per-video minimums

    def gaps(name: str, times: list[tuple[float, str]], gap: float, why: str) -> None:
        for (t0, a), (t1, b) in zip(times, times[1:]):
            if t1 - t0 < gap:
                out.append(f"{b}: {name} {t1 - t0:.0f}s after the one in {a} (keep {gap:.0f}s apart: {why})")

    def count(name: str, n: int, rng: tuple[int, int], field: str) -> None:
        if n > rng[1]:
            out.append(f"{n} {name} in this video (at most {rng[1]}: a device used again and again tires)")
        elif want and n < rng[0]:
            out.append(f"{n} {name} in this video (the toolkit asks for {rng[0]}-{rng[1]}: add '{field}' where it fits)")

    born, nows = [], []
    for i, u, src in _photo_units(lay):
        sid, t = u["subs"][0]["id"], u["startFrame"] / FPS
        seconds = u["frames"] / FPS
        if BORN and src.from_map is not None:
            prev = units[i - 1] if i else None
            if not u.get("born"):
                out.append(f"{sid}: from_map needs a map shot right before the photo (the card is pinned on that map)")
            elif src.from_map is True and not any(p.kind not in ("sea", "label") for s in prev["subs"]
                                                  for st in s["src"].map.steps for p in st.places):
                out.append(f"{sid}: from_map is true but the map shot before marks no place: give a name or [lon, lat]")
            if seconds < BORN_MIN_SHOT:
                out.append(f"{sid}: a photo born from the map needs {BORN_MIN_SHOT:.1f}s (has {seconds:.1f}s): "
                           f"move the next shot's anchor later")
            born.append((t, sid))
        if src.now is not None:
            a = now_start(u["subs"][0])
            if a - u["transitionIn"] / FPS < NOW_BEFORE:
                out.append(f"{sid}: then-and-now turns {a:.1f}s in; show the photo alone for {NOW_BEFORE:.0f}s first "
                           f"(move now.at later)")
            # a chapter's first picture carries the chapter title (timeline.to_timeline): no wipe under it
            title_off = (u["transitionIn"] + CHAPTER_TAG_FRAMES + 12) / FPS
            if a < title_off and any(i and not ch.get("card") and ch.get("firstFrame") == u["startFrame"]
                                     for i, ch in enumerate(lay["chapters"])):
                out.append(f"{sid}: then-and-now turns {a:.1f}s in, under the chapter title (gone at {title_off:.1f}s): "
                           f"open the chapter with another shot")
            if seconds - a - NOW_WIPE < NOW_AFTER:
                out.append(f"{sid}: today's view shows {seconds - a - NOW_WIPE:.1f}s after the wipe (needs {NOW_AFTER}s: "
                           f"move now.at earlier or the next shot's anchor later)")
            nows.append((t + a, sid))
    gaps("photo born from the map", born, BORN_GAP, "spread through the video")
    gaps("then-and-now", nows, NOW_GAP, "spread through the video")
    if BORN:
        count("photos born from the map", len(born), BORN_RANGE, "from_map")
    # An old map or picture that wipes to today's view on a map shot (MapStep.compare) is a then-and-now for the viewer too.
    wipes = [s["id"] for s in lay["shots"] if s["src"] is not None and s["src"].map is not None
             for st in s["src"].map.steps if st.compare is not None and st.compare.before.startswith("topo:")]
    if len(nows) > NOW_RANGE[1] or len(nows) + len(wipes) < NOW_RANGE[0]:
        count("then-and-now photos", len(nows), NOW_RANGE, "now")
    for tb, b in born:
        for tn, n in nows:
            if abs(tb - tn) < CROSS_GAP:
                out.append(f"{n}: then-and-now {abs(tb - tn):.0f}s from the photo born from the map in {b} "
                           f"(keep {CROSS_GAP:.0f}s apart: never two devices at once)")

    stamps, same = year_stamps(lay)
    for c in same:
        out.append(f"{c['shot'] or 'paragraph at %.0fs' % c['t']}: year {c['year']} again (a stamp only when the year changes)")
    gaps("year stamp", [(s["t"], s["shot"] or "the paragraph at %.0fs" % s["t"]) for s in stamps], YEAR_GAP,
         "a stamp marks a jump in time")
    for s in stamps:
        if any(a["t"] - 0.5 < s["t"] + YEAR_HOLD and s["t"] < a["end"] + 0.5 for a in lay.get("asks", [])):
            out.append(f"{s['shot'] or 'paragraph at %.0fs' % s['t']}: year stamp {s['year']} while the question card is up "
                       f"(same corner): move one of them")
    if want and len(stamps) < YEAR_MIN:
        out.append("no year stamp in this video (the toolkit asks for one where the story jumps in time: 'year')")

    shots = [s for s in lay["shots"] if s["src"] is not None]
    gaps("wind", [(s["start"], s["id"]) for s in shots if s["src"].sfx == "wind"], WIND_GAP, "a sound for real weather only")
    photo_ids = [u["subs"][0]["id"] for _, u, _ in _photo_units(lay)]
    papers = [photo_ids.index(s["id"]) for s in shots if s["src"].sfx == "paper" and s["id"] in photo_ids]
    for a, b in zip(papers, papers[1:]):
        if b - a < PAPER_EVERY:
            out.append(f"{photo_ids[b]}: paper sound only {b - a} photo(s) after the last one (at most one in {PAPER_EVERY})")
    return out


def plan_sfx(lay: dict, script, photo_fit: dict, flights: list[tuple[float, float]],
             events: list[tuple[float, str, float]]) -> tuple[list[tuple[float, str, float]], list[str]]:
    """The devices' sounds (seconds, kind, gain dB) to add to `events` (the effects already placed, whose whooshes
    count for the spacing), and a note. `flights`: (seconds, flight length) of every map camera move.

    Explicit shot sounds always play. With script.devices: a soft whoosh ("air") on map moves longer than
    WHOOSH_MOVE, WHOOSH_GAP apart; paper on archive prints (framed photos, or with a year / then-and-now), at most one
    photo in PAPER_EVERY and PAPER_GAP apart. sfx "none" on a shot keeps its automatic sounds out.
    """
    shots = [s for s in lay["shots"] if s["src"] is not None]

    def shot_at(t: float):
        return next((s for s in reversed(shots) if s["start"] <= t + 1e-6), None)

    kind_of = {"wind": "wind", "paper": "paper", "whoosh": "air"}
    out = [(s["start"] + (0.15 if s["src"].sfx == "wind" else 0.05), kind_of[s["src"].sfx], 0.0)
           for s in shots if s["src"].sfx in kind_of]
    if not script.devices:
        return out, [f"devices: {len(out)} sound(s) asked for by the script"] if out else []
    whooshes = [t for t, k, _ in events + out if k in ("whoosh", "whoosh_long", "air")]
    kept = close = 0
    for t, size in sorted(flights):
        s = shot_at(t)
        if size < WHOOSH_MOVE or (s is not None and s["src"].sfx == "none"):
            continue
        if any(abs(t - w) < WHOOSH_GAP for w in whooshes):
            close += 1
            continue
        out.append((t, "air", 0.0 if size >= 2.5 else -2.0))
        whooshes.append(t)
        kept += 1
    papers, last, since = 0, -1e9, PAPER_EVERY
    for _, u, src in _photo_units(lay):
        t = u["startFrame"] / FPS
        if src.sfx == "paper":
            last, since = t, 0
            continue
        archive = photo_fit.get(u["id"]) == "contain" or src.year is not None or src.now is not None
        if src.sfx != "none" and archive and since >= PAPER_EVERY - 1 and t - last >= PAPER_GAP:
            out.append((t + (0.12 if u.get("born") else 0.05), "paper", 0.0))
            last, since = t, 0
            papers += 1
        else:
            since += 1
    return out, [f"devices: {kept} soft whoosh(es) on large map moves ({close} left out, too close to another), "
                 f"{papers} paper sound(s), {sum(1 for s in shots if s['src'].sfx in kind_of)} asked for by the script"]
