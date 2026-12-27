"""Checks an episode on the PC before anything is rendered: length, wipes, picture holds, photo quality, close
satellite views that would be blurry (no NAIP photograph, Sentinel-2 stretched: close_views) and the spread of the
documentary devices (pipeline/devices.py: caps and spacing of from_map, now, year, sfx).

    python tools/episode_check.py neom-the-line          # a script.json
    python tools/episode_check.py --words 1650           # an outline's word budget -> estimated minutes

Once the episode's voice is recorded (episodes/<slug>/voice), its own word times are used (recorded_timings). Before that, timings
are estimated from the word count: every word takes SEC_PER_WORD, plus the pipeline's own pauses. Calibrated on neom-the-line (estimate within a few seconds of the rendered 10:10). prepare on GitHub Actions
repeats the length and wipe checks on the real narration and stops the render when they fail.
Exit code 1 when anything must change before rendering.
"""
import argparse
import datetime as dt
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))

from config import FPS, LONG_MAX_SEC, LONG_MIN_SEC, WIPE_CLEAR_SEC, WORDS_PER_SEC  # noqa: E402
from schema import load_script, words_of  # noqa: E402
import devices  # noqa: E402
import geo_clean  # noqa: E402
import timeline as tl  # noqa: E402

SEC_PER_WORD = 0.425  # speaking time per word at the episode pace (pauses come from timeline.layout)
# Stretches longer than this are printed as notes to review, not errors: pacing follows the story (a picture may stay
# while the narration stays on it and something moves), per the course; the fixed 6.5-s limit was dropped 2026-12-05.
HOLD_LIMIT = 6.5
REPEAT_GAP = 60.0  # seconds before the same photo or map view may come back
PHOTO_MAX_USES = 2  # times one photo may appear in an episode (3 until 2026-11-14: the user found repeats boring)
VIEW_MAX_USES = 2  # times one map view may appear in an episode (4 until 2026-11-14)
STAT_MIN_SEC = 2.5  # a stat card shorter than this is a flash: the label never becomes readable
CHART_LONG_SEC = 9.0  # a chart whose items do not come with the narration (reveal) stands still after ~5 s (Salton Sea 2:22)
RELIEF_MIN_SPAN = 0.5  # degrees: a closer relief map (map_terrain) has nothing to show but a flat green blur
STAT_LONG_SEC = 9.0  # a stat card held longer than this is a note: a still number card that long drags (Texas 5b)
# A photo shot shorter than this flashes past: its on-screen title waits for the transition and TEXT_DELAY and then
# needs ~0.9 s to be read, so it never appeared (Texas render 5b: rotunda 2.0 s, feedlot 1.6 s, wind farm 2.0 s).
PHOTO_MIN_SEC = 3.0
MAP_MIN_SEC = 3.5  # until the next picture begins, the cross-fade adds a third of a second: a map shorter than this "went by a little fast" (user, Ozarks 10:42: 1.8 s)
PHOTO_PLAIN_MIN_SEC = 2.4  # a photo without a title has nothing to read: a plain cut on its own words
# A close satellite stop left to Sentinel-2 (10 m pixels) and shown larger than this is refused by the render's map
# sharpness check (tools/map_sharpness.py), 20-45 min into the run: Upper Peninsula 2026-12-13, twice (the Soo Locks
# at 0.08 and 0.15 deg and Ontonagon at 0.10 deg, detail 0.44-0.50; both on a border or the open lake, so no NAIP
# photograph). Gay at 0.20 deg (1.1x) passed with 0.63.
S2_STRETCH_MAX = 1.2
# Moving picture kinds (user, 2026-12-22: "all six, each where the story asks for it, never piled up").
LIVING_EVEN = 1.5  # a living map's years run evenly: its fastest stretch at most this many times its slowest one
KIND_MAX = 2  # satellite years, storms, living maps and old-map wipes: at most this many of each per video
KIND_GAP = 25.0  # seconds between two of them
FILM_MAX, FILM_RUN = 14, 4  # film shots per video, and in a row
YEAR_MIN_SEC, YEAR_LONG_SEC = 0.3, 1.0  # seconds each year of a satellite time-lapse is on screen
LIVING_MIN_SEC, STORM_MIN_SEC = 7.0, 4.0


def fake_timings(script):
    durations, words = [], []
    for ch in script.chapters:
        d_ch, w_ch = [], []
        for p in ch.paragraphs:
            ws = words_of(p.text)
            w_ch.append([{"t": w, "s": i * SEC_PER_WORD, "e": (i + 1) * SEC_PER_WORD} for i, w in enumerate(ws)])
            d_ch.append(len(ws) * SEC_PER_WORD)
        durations.append(d_ch)
        words.append(w_ch)
    return durations, words


def recorded_timings(script, slug: str):
    """The real seconds of the recorded voice, as the render uses them (the estimate missed cuts by up to 2.5 s in Eastern
    Montana, 2026-12-22). None while a paragraph has no recording, or was read from another text."""
    import tempfile
    vdir = ROOT / "episodes" / slug / "voice"
    if not vdir.exists():
        return None
    try:
        import captions
        import tts
        durations, words = [], []
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "p.wav"
            for ci, ch in enumerate(script.chapters, 1):
                durations.append([])
                words.append([])
                for pi, p in enumerate(ch.paragraphs, 1):
                    dur, read, _ = tts.prerecorded(slug, f"c{ci:02d}p{pi:02d}", p.text, wav, script.voice_tempo)
                    durations[-1].append(dur)
                    words[-1].append(captions.word_timings(wav, p.text, read)[0])
        return durations, words
    except (RuntimeError, ImportError) as exc:
        print(f"  note: timings estimated, not the recorded voice's ({exc})")
        return None


def holds(script, durations, words) -> list[str]:
    out = []
    for ci, ch in enumerate(script.chapters, 1):
        for pi, p in enumerate(ch.paragraphs, 1):
            n = len(words_of(p.text))
            marks = set(p.anchor_indices())
            for idxs in p.step_indices():
                marks |= set(idxs)
            if p.ask_index() is not None:
                marks.add(p.ask_index())
            m = sorted(marks) + [n]
            at = [w["s"] for w in words[ci - 1][pi - 1]] + [durations[ci - 1][pi - 1]]
            for a, b in zip(m, m[1:]):
                sec = at[b] - at[a]
                if sec > HOLD_LIMIT:
                    out.append(f"c{ci:02d}p{pi:02d} words {a}-{b}: {sec:.1f}s on one picture")
    return out


def _picture_keys(shot) -> list[tuple]:
    """What a shot puts on screen, as comparable keys: the photo file, or each map step's camera."""
    if shot.type == "photo" and shot.photo:
        return [("photo", shot.photo + (" (negative)" if shot.photo_negative else ""))]
    if shot.type == "board" and shot.board:
        return [("photo", p.photo) for p in shot.board.panels]
    if shot.type == "film" and shot.film:  # the same few seconds of the same film
        return [("photo", f"{shot.film} at {shot.film_start // 4 * 4:.0f} s")]
    if shot.type == "map" and shot.map:
        keys = []
        for st in shot.map.steps:
            if st.view:
                keys.append(("view", round(st.view.lon, 2), round(st.view.lat, 2), round(st.view.span, 2)))
            elif st.focus:
                keys.append(("focus", tuple(sorted(str(f) for f in st.focus))))
            keys += [("photo", c.photo) for c in st.cards]  # photographs lying on the map
        return keys
    return []


def repeats(lay: dict, goes_on: set[str] = frozenset()) -> list[str]:
    """Photos and map views that come back too often or too soon, pictures held too long across shots, and stat
    cards too short to read. Ep 10-11 audits: one photo 8 times, five photos cycling 8-12 times each, the same map
    crop back within a minute, the same view held 10-23 s over several shots, a 1.5-s stat card."""
    out, last_seen, count = [], {}, {}
    shots = [s for s in lay["shots"] if s["src"] is not None]
    before: list[tuple] = []
    for s in shots:
        name = s["src"].photo or s["src"].film or "map view"
        keys = _picture_keys(s["src"])
        held = set()  # a map that runs on (keep): its last view and the photographs still lying on it are one picture with it
        if s["src"].map and (s["src"].map.keep or s["id"] in goes_on):  # goes_on: map_details `drawn`, the same view on another ground
            held = {k for k in before if k[0] == "photo"} | set([k for k in before if k[0] != "photo"][-1:])
        before = keys
        for key in [k for i, k in enumerate(keys) if (i == 0 or k != keys[i - 1]) and k not in held]:  # a held camera is one picture
            t = s["start"]
            count[key] = count.get(key, 0) + 1
            if key in last_seen and last_seen[key][1] != s["id"] and t - last_seen[key][0] < REPEAT_GAP:
                what = name if key[0] == "photo" else f"map view {key[1:]}"
                out.append(f"{s['id']}: {what} again after {t - last_seen[key][0]:.0f}s (shown in {last_seen[key][1]}; "
                           f"keep {REPEAT_GAP:.0f}s between repeats)")
            last_seen[key] = (t, s["id"])
    for key, n in count.items():
        limit = PHOTO_MAX_USES if key[0] == "photo" else VIEW_MAX_USES
        if n > limit:
            out.append(f"{key[1] if key[0] == 'photo' else 'map view ' + str(key[1:])} used {n} times (max {limit})")
    # One picture across consecutive shots: a photo followed by the same photo, or a map shot whose first camera is
    # the previous map shot's last one, is still the same picture on screen.
    run_start, prev_last = 0.0, None
    for i, s in enumerate(shots):
        keys = _picture_keys(s["src"])
        end = shots[i + 1]["start"] if i + 1 < len(shots) else lay["total_frames"] / FPS
        if not keys or keys[0] != prev_last:
            run_start = s["start"]  # a new picture
        n_steps = len(s["src"].map.steps) if s["src"].type == "map" and s["src"].map else 0
        if len(keys) > 1 or n_steps > 1:  # a multi-step map (new camera, places, a wipe) changes at its last step
            run_start = s["steps"][-1] if s["steps"] else s["start"]
        if keys and i + 1 < len(shots) and _picture_keys(shots[i + 1]["src"])[:1] == keys[-1:]:
            pass  # the next shot continues this picture: judge the run where it ends
        elif keys and s["src"].type != "film" and end - run_start > HOLD_LIMIT + 1.5:  # a note (see HOLD_LIMIT), marked for main() to split off
            out.append(f"NOTE {s['id']}: the same picture for {end - run_start:.1f}s across shots (does the narration "
                       f"stay on it and does something move?)")
        prev_last = keys[-1] if keys else None
        if s["src"].type in ("signs", "clock") and s["steps"]:  # the last sign, stamp or the clock's hands need a moment to be read
            need = 1.6 if s["src"].type == "clock" else 1.1
            if end - s["steps"][-1] < need:
                out.append(f"{s['id']}: the last {'stop of the clock' if need > 1.5 else 'sign or stamp'} is on screen {end - s['steps'][-1]:.1f}s (min {need}s)")
        if s["src"].type == "stat" and end - s["start"] < STAT_MIN_SEC:
            out.append(f"{s['id']}: stat card on screen {end - s['start']:.1f}s (min {STAT_MIN_SEC}s to read it)")
        if s["src"].type == "stat" and end - s["start"] > STAT_LONG_SEC:
            out.append(f"NOTE {s['id']}: stat card held {end - s['start']:.1f}s (over {STAT_LONG_SEC:.0f}s: cut to a "
                       f"picture of what the number is about)")
        if s["src"].type == "chart" and not s["src"].chart.reveal and end - s["start"] > CHART_LONG_SEC:
            out.append(f"{s['id']}: chart held {end - s['start']:.1f}s with everything drawn in the first seconds (max "
                       f"{CHART_LONG_SEC:.0f}s): give it 'reveal' anchors up to the end of the sentence, or start it later")
        if s["src"].type == "map" and s["src"].map:
            runs = lambda a, b: b["src"].type == "map" and b["src"].map and (not b["src"].map.cut or b["src"].map.keep or b["id"] in goes_on) and a["src"].type == "map"
            if not (i and runs(shots[i - 1], s)):
                last = i
                while last + 1 < len(shots) and runs(shots[last], shots[last + 1]):
                    last += 1
                off = shots[last + 1]["start"] if last + 1 < len(shots) else lay["total_frames"] / FPS
                spans = [st.view.span for q in shots[i:last + 1] for st in q["src"].map.steps if st.view]
                need = PHOTO_MIN_SEC if spans and max(spans) <= 0.5 else MAP_MIN_SEC  # a close view from above is looked at like a photograph with a title
                if off - s["start"] < need:
                    out.append(f"{s['id']}: map on screen {off - s['start']:.1f}s (min {need}s to be read): start it a few words earlier, let the next picture come a few "
                               f"words later, or let the map run on into the next paragraph (cut false)")
        plain = s["src"].type == "photo" and not (s["src"].on_screen_text or s["src"].from_map or s["src"].now)
        if s["src"].type == "photo" and end - s["start"] < (PHOTO_PLAIN_MIN_SEC if plain else PHOTO_MIN_SEC):
            out.append(f"{s['id']}: photo on screen {end - s['start']:.1f}s (min {PHOTO_PLAIN_MIN_SEC if plain else PHOTO_MIN_SEC}s: shorter, it flashes "
                       f"past and its title never appears; move the next shot's anchor later or drop the photo)")
    return out


def moving_kinds(lay: dict, slug: str) -> tuple[list[str], list[str]]:
    """Old film, satellite years, storms, living maps and old-map wipes: their data, their time on screen, their dose."""
    import moving
    from media import own_drawing
    problems, notes, seen, films = [], [], [], []
    shots = [s for s in lay["shots"] if s["src"] is not None]
    run = 0
    for i, s in enumerate(shots):
        src, sid = s["src"], s["id"]
        end = shots[i + 1]["start"] if i + 1 < len(shots) else lay["total_frames"] / FPS
        seconds = end - s["start"]
        run = run + 1 if src.type == "film" and src.film and not own_drawing(src.film) else 0
        if run == FILM_RUN + 1:
            problems.append(f"{sid}: more than {FILM_RUN} film shots in a row (put a map or a photo between them)")
        if src.type == "film" and src.film:
            films.append(sid)
            if src.film.lower().startswith("archive:") and not src.film_year:
                problems.append(f"{sid}: give the old film's own year (film_year): it must never pass for the story's year")
        if src.made:
            seen.append((s["start"], src.made.kind, sid))
            meta = moving.folder(src.made) / "meta.json"
            if not meta.exists():
                problems.append(f"{sid}: satellite pictures not collected: run 'python pipeline/moving.py {slug}' on the PC, look at the "
                                f"sheet and commit assets/made/{meta.parent.name}")
            elif subprocess.run(["git", "ls-files", "--error-unmatch", str(meta)], cwd=ROOT, capture_output=True).returncode:
                problems.append(f"{sid}: assets/made/{meta.parent.name} is not in git yet (the render needs it)")
            elif src.made.kind == "years":
                each = seconds / len(json.loads(meta.read_text(encoding="utf-8"))["pictures"])
                if each < YEAR_MIN_SEC:
                    problems.append(f"{sid}: {each:.2f}s a year (min {YEAR_MIN_SEC}): a longer shot or fewer years")
                elif each > YEAR_LONG_SEC:
                    notes.append(f"{sid}: {each:.1f}s a year: slow; add years or shorten the shot")
            if src.made.kind == "storm" and seconds < STORM_MIN_SEC:
                problems.append(f"{sid}: the storm runs {seconds:.1f}s (min {STORM_MIN_SEC:.0f}s to see it move)")
        for k, st in enumerate(src.map.steps if src.map else []):
            at = s["steps"][k] if k < len(s["steps"]) else s["start"]
            if st.living:
                seen.append((at, "living map", sid))
                if end - at < LIVING_MIN_SEC:
                    problems.append(f"{sid}: the living map has {end - at:.1f}s for {st.living.years[0]}-{st.living.years[-1]} (min {LIVING_MIN_SEC:.0f}s)")
                # the years: moved, stood still, then ran (Ozarks 0:50; the user, 2026-12-27)
                keys = [(at + 0.7, st.living.years[0])] + [(s["steps"][n], x.year) for n, x in enumerate(src.map.steps) if n > k and x.year is not None]
                if keys[-1][1] < st.living.years[-1]:
                    keys.append((end - 0.5, st.living.years[-1]))
                pace = [(b - a) / max(t - u, 0.1) for (u, a), (t, b) in zip(keys, keys[1:])]
                if pace and max(pace) > LIVING_EVEN * max(min(pace), 0.01):
                    problems.append(f"{sid}: the living map's years run unevenly ({', '.join(f'{p:.1f}' for p in pace)} years a second): "
                                    f"fewer steps with 'year', on words that keep one pace")
            if st.compare and "topo:" in st.compare.before + st.compare.after:
                seen.append((at, "old map", sid))
    if len(films) > FILM_MAX:
        problems.append(f"{len(films)} film shots in this video (max {FILM_MAX})")
    for kind in {k for _, k, _ in seen}:
        n = sum(k == kind for _, k, _ in seen)
        if n > KIND_MAX:
            problems.append(f"{n} pictures of the kind '{kind}' (max {KIND_MAX}: a device used again and again tires)")
    for (t0, a, _), (t1, b, sid) in zip(sorted(seen), sorted(seen)[1:]):
        if t1 - t0 < KIND_GAP:
            problems.append(f"{sid}: '{b}' {t1 - t0:.0f}s after '{a}' (keep {KIND_GAP:.0f}s apart: never piled up)")
    return problems, notes


def compares(script) -> list[str]:
    """Landsat before/after pairs: seasons must match (a summer 'before' against a winter 'after' shows a colour
    change, not the coast), and mid-latitude winter scenes render dormant marsh maroon (ep 11, 'March 2026')."""
    out = []
    for ci, ch in enumerate(script.chapters, 1):
        for pi, p in enumerate(ch.paragraphs, 1):
            for k, sh in enumerate(p.shots, 1):
                if sh.type != "map" or not sh.map:
                    continue
                for st in sh.map.steps:
                    c = st.compare
                    if not c or c.source == "modis" or "topo:" in c.before + c.after:  # an old map has no season
                        continue
                    months = [int(d.split("/")[0][5:7]) for d in (c.before, c.after)]
                    gap = abs(months[0] - months[1])
                    tropics = st.view is not None and abs(st.view.lat) < 23.5  # no winter there (Nusantara, -1 deg)
                    if min(gap, 12 - gap) > 2 and not tropics:
                        out.append(f"c{ci:02d}p{pi:02d}s{k:02d}: compare {c.before} vs {c.after}: seasons differ "
                                   f"by {min(gap, 12 - gap)} months (keep within 2)")
                    if c.source == "landsat" and abs(st.view.lat) > 25:
                        winter = {11, 12, 1, 2, 3} if st.view.lat > 0 else {5, 6, 7, 8, 9}
                        for d, m in zip((c.before, c.after), months):
                            if m in winter:
                                out.append(f"c{ci:02d}p{pi:02d}s{k:02d}: Landsat {d} is a winter scene "
                                           f"(dormant vegetation turns maroon); pick a growing-season day")
    return out


def route_ends(script) -> list[str]:
    """Every drawn line starts and ends inside its step's view (user, 2026-12-18, Northern California 2:50, 7:25, 9:25,
    10:23, 12:59: lines cut just outside the frame ran off the edge, and the viewer could not see where they came from
    or went). A line that runs off the frame (`cross`) or whose end lies outside the hand-picked view is refused: cut
    it inside the view, or widen the view to hold it."""
    import math
    out = []
    for ci, ch in enumerate(script.chapters, 1):
        for pi, p in enumerate(ch.paragraphs, 1):
            for k, sh in enumerate(p.shots, 1):
                if sh.type != "map" or not sh.map:
                    continue
                view = None
                for st in sh.map.steps:
                    view = st.view or view
                    for r in st.routes:
                        name = r.label or "a line"
                        if getattr(r, "cross", False):
                            out.append(f"c{ci:02d}p{pi:02d}s{k:02d}: {name} runs off the frame (cross): cut it inside the view")
                            continue
                        if view is None or r.from_ is None or r.to is None or isinstance(r.from_, str) or isinstance(r.to, str):
                            continue
                        hw = view.span / 2
                        hh = view.span * 0.5625 * math.cos(math.radians(view.lat)) / 2
                        for end, (x, y) in (("start", r.from_), ("end", r.to)):
                            if abs(x - view.lon) > hw * 0.97 or abs(y - view.lat) > hh * 0.97:
                                out.append(f"c{ci:02d}p{pi:02d}s{k:02d}: the {end} of {name} lies outside the view")
    return out


ASK_FIRST_BY = 4 * 60  # seconds: the first comment question comes by minute 2-4 (user, 2026-12-07: Texas's at 13 min was too late)


def asks(lay: dict, script, slug: str) -> tuple[list[str], list[str]]:
    """(problems, notes) for the engagement questions (paragraph `ask`) of a long video: the first by 4:00, then about
    one per chapter after the hook. Once the narration is recorded the text is locked, so a late first question is only
    a note there (it applies from the next episode)."""
    if script.format != "long":
        return [], []
    ts = sorted(q["t"] for q in lay["asks"])
    problems, notes = [], []
    if not ts:
        problems.append("no engagement question (paragraph 'ask'): the first comes by 4:00, then about one per chapter")
    elif ts[0] > ASK_FIRST_BY:
        problems.append(f"first engagement question at ~{int(ts[0]) // 60}:{int(ts[0]) % 60:02d}: bring one in by 2:00-4:00 "
                        f"(then about one per chapter)")
    chs = lay["chapters"]
    for i, c in enumerate(chs[1:], 1):  # the hook chapter is too short for one
        end = chs[i + 1]["start"] if i + 1 < len(chs) else lay["total_frames"] / FPS
        if not any(c["start"] <= t < end for t in ts):
            notes.append(f"chapter {i + 1} '{c['title']}' has no engagement question (about one per chapter)")
    voice = ROOT / "episodes" / slug / "voice"
    if problems and any(f.suffix in (".flac", ".mp3", ".wav") for f in voice.glob("*")):
        notes += [f"{p} - the narration is already recorded, so this applies from the next episode" for p in problems]
        problems = []
    return problems, notes


def flow_rules(script, slug: str) -> tuple[list[str], list[str]]:
    """Script rules the user chose on 2026-12-13 after the rival study (docs/style-study-coordinate-x-2026-12-13.md):
    3-4 numbers in the first minute, flowing sentences (17-20 words on average; every full stop is a voice pause), a
    line that points at the map, no worn teaser formula. Recorded narration is locked: for a voiced episode these are
    notes (they apply from the next script)."""
    if script.format != "long":
        return [], []
    sys.path.insert(0, str(ROOT / "tools"))
    import hook_check as hc
    text = " ".join(p.text for ch in script.chapters for p in ch.paragraphs)
    words = text.split()
    avg = len(words) / max(1, len(hc.sentences(text)))
    first = " ".join(words[:167])
    problems = []
    if avg < 16:
        problems.append(f"sentences average {avg:.1f} words (rule 17-20, rivals ~20): join related short sentences, keep "
                        f"short ones for punch")
    n = hc.count_numbers(first)
    if n > 4:
        problems.append(f"{n} numbers in the first minute (rule 3-4): numbers about a place go on the map, the rest to the body")
    if not hc.MAPLINE.search(first):
        problems.append("no line in the first minute points at the map ('look at the top of the map', 'follow the river')")
    if hc.WORN.search(text):
        problems.append("worn teaser formula 'Along the way, we will find ...': say the teasers a new way")
    # Retention analysis 2026-12-19 (docs/retention-analysis-2026-12-19.md, hook-guide rules 22-25, approved by the user)
    lst = hc.roadmap_list(" ".join(words[:260]))
    if lst:
        problems.append(f"roadmap list in the hook (rule 22: all 7 videos with one lost 9-22 points in ~20 s): "
                        f"'{lst[:90]}...' - keep one open loop at most, then start the first reason")
    sent = lambda p: hc.sentences(p.text)[:2]
    if len(script.chapters) > 1 and script.chapters[1].paragraphs:
        opening = " ".join(sent(script.chapters[1].paragraphs[0]))
        years = [int(y) for y in re.findall(r"\b(1[0-9]{3}|20[0-9]{2})\b", opening)]
        if any(y <= dt.date.today().year - 50 for y in years) or re.search(r"years ago|centur(y|ies)|ice age", opening, re.I):
            problems.append(f"reason one opens in the far past (rule 23: such openings lost ~2x the viewers in ~70 s): "
                            f"'{opening[:90]}...' - open on a present-day picture or physical cause, history second")
    for ci, ch in enumerate(script.chapters[1:], 2):
        if ch.paragraphs and re.fullmatch(r"(reason|the) \w+( reason)?\.", (sent(ch.paragraphs[0]) or [""])[0].strip(), re.I):
            problems.append(f"chapter {ci} opens on a bare '{sent(ch.paragraphs[0])[0]}' (rule 24): open on a picture "
                            f"line or a sentence that picks up the last chapter")
    first = script.chapters[0].paragraphs[0] if script.chapters and script.chapters[0].paragraphs else None
    if first is not None and first.shots:
        marks = [i for i in first.anchor_indices()[1:]] + [i for s in first.step_indices()[:1] for i in s if i > 0]
        change = min(marks) if marks else len(first.text.split())
        if change > 12:
            problems.append(f"the first picture change comes at word {change} (~{change / 2.9:.0f} s; rule 25: by ~4 s, "
                            f"about word 12): add a map step, a layer or a cut")
    voice = ROOT / "episodes" / slug / "voice"
    if problems and any(f.suffix in (".flac", ".mp3", ".wav") for f in voice.glob("*")):
        return [], [f"{x} - narration already recorded, applies from the next script" for x in problems]
    return problems, []


# Picture kinds the user rejected in the Texas final render (2026-12-10, docs/script-rules.md "Real pictures only"):
# false-colour satellite scenes, technical drawing sheets, grim tintype portraits. Only a note: a name cannot prove it.
# HABS/HAER photographs are fine; their measured drawings (elevations, sections, plans, "sheet N of M") are not.
RISKY_PICTURE = re.compile(r"MODIS|false[ -]?colou?r|burn scar|\bsheet \d+ of\b|\belevation\b|\bsection\b|floor plan|tintype", re.I)


def picture_rules(script) -> tuple[list[str], list[str]]:
    """(problems, notes): 2.5D photo motion is refused (rejected twice, 2026-12-10); risky picture kinds are listed."""
    problems = ["photo_motion 'parallax' (2.5D depth move): the user rejected it twice (2026-12-10); use 'kenburns'"] \
        if script.photo_motion == "parallax" else []
    notes, seen = [], set()
    for ci, ch in enumerate(script.chapters, 1):
        for pi, p in enumerate(ch.paragraphs, 1):
            for s in p.shots:
                if s.type == "photo" and s.photo not in seen and RISKY_PICTURE.search(s.photo or ""):
                    seen.add(s.photo)
                    notes.append(f"c{ci:02d}p{pi:02d}: {s.photo[:70]} - is it clear at a glance? (false-colour scenes, "
                                 f"drawing sheets and grim portraits were rejected on 2026-12-10)")
    return problems, notes


def _look(img) -> list[bool]:
    """A picture's shape in 240 signs (is this spot brighter than its right neighbour?): the same photograph gives the same signs."""
    g = list(img.convert("L").resize((16, 15)).getdata())
    return [g[y * 16 + x] > g[y * 16 + (x + 1) % 16] for y in range(15) for x in range(16)]


def film_stills(script) -> list[str]:
    """A film shot that stands still: five seconds of a newsreel's title card while the voice spoke of the airship
    (New Jersey 7:29, 2026-12-23). Looks at the first four seconds of every film from its film_start."""
    import subprocess
    import archive_media
    import commons
    import nasa_media
    import nps_media
    from media import own_drawing
    out = []
    for ci, ch in enumerate(script.chapters, 1):
        for pi, p in enumerate(ch.paragraphs, 1):
            for si, s in enumerate(p.shots, 1):
                if s.type != "film" or s.made or not s.film:
                    continue
                low = s.film.lower()
                source = nasa_media if low.startswith("nasa:") else archive_media if low.startswith("archive:") else nps_media if low.startswith("nps:") else commons
                try:
                    path, _ = source.fetch_video(s.film)
                    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s.film_start), "-t", "4", "-i", str(path), "-vf", "fps=2,scale=64:36,format=gray",
                                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
                except Exception as exc:
                    out.append(f"c{ci:02d}p{pi:02d}s{si:02d}: film could not be read: {str(exc)[:160]}")
                    continue
                n = 64 * 36
                pics = [raw[k * n:(k + 1) * n] for k in range(len(raw) // n)][1:]  # the first one may still be fading in
                moved = sorted(sum(abs(a - b) for a, b in zip(x, y)) / n for x, y in zip(pics, pics[1:]))
                dark = sum(v < 30 for x in pics for v in x) / max(1, n * len(pics))  # white words on black: 0.75; every real scene so far: 0.10 at most
                drawn = own_drawing(s.film)  # dark on purpose (a lit thing on a stage); but it has to move as well
                if not moved or moved[len(moved) // 2] < (0.35 if drawn else 0.9) or (dark > 0.6 and not drawn):
                    out.append(f"c{ci:02d}p{pi:02d}s{si:02d}: the film shows a title card or stands still from {s.film_start:g} s: look at it and choose another film_start")
    return out


def photos(script) -> list[str]:
    import commons
    import nasa_media
    from PIL import Image
    out, seen, looks = [], set(), {}
    for ch in script.chapters:
        for p in ch.paragraphs:
            for s, panels in [(x, len(shot.board.panels) if shot.board else 0) for shot in p.shots
                              for x in (shot.board.panels if shot.board else [shot] if shot.type == "photo" else [])]:
                opts = commons.options(s, script.photo_upscale)
                if (s.photo, panels, str(opts)) in seen:
                    continue
                seen.add((s.photo, panels, str(opts)))
                # prepare crops AFTER the upscale and checks the cut-out (Texas render 7, 2026-12-10: a 1000x405
                # drawing -> 2400 px upscale -> a 0.54-wide crop of 1296 px was refused 30 min into the run)
                l, t, r, b = s.photo_crop or (0.0, 0.0, 1.0, 1.0)
                try:
                    path, _ = (nasa_media.fetch if s.photo.lower().startswith("nasa:") else commons.fetch)(s.photo)
                    img = Image.open(path).convert("RGB")
                    if s.photo not in looks:
                        looks[s.photo] = _look(img)
                        twin = next((n for n, h in looks.items() if n != s.photo and sum(a != b for a, b in zip(h, looks[s.photo])) <= 12), None)
                        if twin:
                            out.append(f"{s.photo[:70]} is the same picture as {twin[:70]} under another name (New Jersey 16:43, 2026-12-23): choose another one")
                    if s.photo_restore:
                        print(f"  photo restore: {s.photo[:60]} {img.width}x{img.height} -> rebuilt on the runner: TEST IT FIRST (tools.yml, photo_probe, e:<slug>)")
                        continue  # judged after the rebuild, in prepare
                    if script.photo_upscale and not opts["drawing"] and commons.UPSCALE_MIN_LONG <= max(img.size) < commons.MIN_LONG_SIDE:
                        # photo_enhance.upscale: 4x, then fitted into 2400 px; quality() measures edges at 1600 px
                        # WIDTH, so a portrait that stays narrower than that is always "soft" (Venice storyboard
                        # 2026-11-20: a 546x1024 diagram -> 1280 px wide failed prepare on the runner).
                        k = min(4.0, 2400 / max(img.size))
                        width_after = img.width * k * (r - l)
                        if width_after < 1600:
                            cut = " once photo_crop is applied" if s.photo_crop else ""
                            raise ValueError(f"{s.photo}: {img.width}x{img.height} px is only ~{width_after:.0f} px wide "
                                             f"after the upscale{cut} (quality is measured at 1600 px): choose a wider "
                                             f"file or a wider crop")
                        print(f"  photo upscale: {s.photo[:60]} {img.width}x{img.height} -> Real-ESRGAN 4x on the runner")
                        continue  # judged after the upscale, in prepare
                    # Judged by the render's own function, with crop, photo_wide and all: this check used to look at the uncropped
                    # picture and let five through that stopped New Jersey's render after 40 minutes (2026-12-23). A picture on a
                    # board fills a third of the frame: the same rule as commons.panel, not the full-frame one.
                    small = {"min_long": round(max(commons.BOARD_PANEL[panels]) * 1.15)} if panels else {}
                    commons.picture(path, s.photo, **{**opts, "upscale": False}, **small)
                    print(f"  photo ok: {s.photo[:60]}")
                except Exception as exc:  # report every photo, not just the first failure
                    out.append(str(exc))
    return out


def relief_close_ups(script) -> list[str]:
    """Relief maps closer than RELIEF_MIN_SPAN: the blurred green blobs that opened Salton Sea and stood at 15:43 (user,
    2026-12-22). Such a view belongs to a satellite block ("satellite": true: aerial photographs, 10 m imagery)."""
    if not script.map_terrain:
        return []
    out = []
    for ci, ch in enumerate(script.chapters, 1):
        for pi, p in enumerate(ch.paragraphs, 1):
            for si, s in enumerate(p.shots, 1):
                if s.type != "map" or not s.map or s.map.satellite:
                    continue
                for st in s.map.steps:
                    if st.view and not st.compare and st.layer != "night" and st.view.span < RELIEF_MIN_SPAN:
                        out.append(f"c{ci:02d}p{pi:02d}s{si:02d}: relief map only {st.view.span:g} degrees wide (min "
                                   f"{RELIEF_MIN_SPAN:g}): a flat blur; make the shot \"satellite\": true or widen it")
    return out


GREEN_SPAN = 2.5  # degrees


def green_nowhere(script) -> list[str]:
    """A close relief map without a marked area is a green field in which nobody can tell the place (the user on the Ozarks 3:07, 27 December 2026:
    "full yesil bir alan, nere nere belli degil, hicbir yerlesim yeri belli olmuyor"; West Virginia had four of them). A note, not an error: the same
    user liked three such maps in the middle of the Ozarks, where the words keep to one river or one town."""
    if not script.map_terrain:
        return []
    out = []
    for ci, ch in enumerate(script.chapters, 1):
        for pi, p in enumerate(ch.paragraphs, 1):
            for si, s in enumerate(p.shots, 1):
                if s.type != "map" or not s.map or s.map.satellite or s.map.keep:
                    continue
                views = [st.view.span for st in s.map.steps if st.view and st.layer != "night"]
                if views and max(views) <= GREEN_SPAN and not any(st.highlight or st.living or st.compare or st.cards for st in s.map.steps):
                    k = f"c{ci:02d}p{pi:02d}s{si:02d}"
                    out.append(f"{k}: a green relief map {max(views):g} degrees wide with no marked area: can one tell where it is? If not: \"satellite\": true and map_details \"{k}\": {{\"towns\": 5}}")
    return out


def joined_shapes(script, episode_dir: Path) -> list[str]:
    """A marked shape made of several counties whose borders do not meet exactly: every gap between them is drawn as a dot (West Virginia, 27 December 2026)."""
    names = {h.split("@")[0].split(":quiet")[0][5:] for ch in script.chapters for p in ch.paragraphs for s in p.shots if s.type == "map" and s.map
             for st in s.map.steps for h in st.highlight if h.startswith("file:")}
    out = []
    for n in sorted(names):
        f = episode_dir / "geo" / n
        if f.is_file() and (found := geo_clean.gaps(f)):
            out.append(f"{n}: {len(found)} gap(s) between its parts, each a dot on the map (first at {found[0]}): python tools/geo_clean.py {f.relative_to(ROOT).as_posix()} --write")
    return out


EMPTY_MAP_SEC, EMPTY_MAP_SPAN, EMPTY_MAP_MARKS = 3.0, 3.0, 3  # seconds; degrees; names, points and numbers that make a picture on their own
DRAWN = {"highlight": "highlight", "routes": "route", "arrows": "arrow", "cards": "card", "measures": "measure"}


def drawn_again(lay: dict, goes_on: set[str], episode_dir: Path) -> list[str]:
    """An outline that goes away and is drawn a second time a moment later (Ozarks, 1:28 and 1:31: three outlines went, and one outline of the same
    counties came; the user on 27 December 2026: "drawn once, it must not go and come again"). Compared by shape, not by name, and only between
    maps of about the same scale: a small outline on a map of the whole country and then the place itself is another picture."""
    shapes: dict[str, object] = {}

    def shape_of(mark: str):
        if mark not in shapes:
            from shapely.ops import unary_union

            import maps
            area = maps.resolve_area(mark.partition("@")[0], episode_dir, None)
            g = area[2] if area else None
            shapes[mark] = unary_union(g) if isinstance(g, (list, tuple)) else g
        return shapes[mark]

    def alike(new: list[str], old: list[str]) -> bool:
        from shapely.ops import unary_union
        a, b = ([g.buffer(0) for m in ms if (g := shape_of(m)) is not None] for ms in (new, old))
        if not a or not b:
            return False
        a, b = unary_union(a), unary_union(b)
        return a.intersection(b).area >= 0.6 * max(a.area, b.area) > 0

    out, on, gone, view, went = [], [], [], None, 0.0
    for u in lay["units"]:
        if u["kind"] != "map":
            on, gone, view = [], [], None
            continue
        for si, s in enumerate(u["subs"]):
            for k, (t, st) in enumerate(zip(s["steps"], s["src"].map.steps)):
                fresh = si == 0 and k == 0  # another map: everything on it is drawn anew
                if fresh or (k == 0 and not s["src"].map.keep) or st.clear is True or (st.clear and "highlight" in st.clear):
                    if on:
                        gone, went = on, t
                    on = []
                marks = [h.split(":quiet")[0] for h in st.highlight]
                stay = set() if fresh and s["id"] not in goes_on else set(gone) if t - went < 0.2 else set()  # listed again at once: they go on
                scale = view is None or st.view is None or 0.4 <= view.span / st.view.span <= 2.5
                for tint in {m.partition("@")[2] for m in marks}:
                    old = [m for m in gone if m.partition("@")[2] == tint]
                    new = [m for m in marks if m.partition("@")[2] == tint and m not in stay and m not in on]
                    if old and new and view is not None and st.view is not None and scale and t - went < 6 and alike(new, old):
                        out.append(f"{s['id']}: at {t // 60:.0f}:{t % 60:04.1f} {', '.join(new)} is drawn where {', '.join(old)} stood a moment ago: list the same outlines again "
                                   "(cut=False, they go on) and draw only the new place, or say map_details `drawn`")
                on += [m for m in marks if m not in on]
                view = st.view or view
    return out


def empty_maps(lay: dict) -> list[str]:
    """A height relief shows hills and nothing else: a lake, a river, a forest or a town is only there when it is drawn. The first Ozarks
    film (2026-12-26) spoke of a lake that fills up over bare green hills (0:28, 10:22, 11:20). So a close relief view never stands
    longer than EMPTY_MAP_SEC with no outline, line, photograph or a few names on it."""
    out, shapes, marks, span = [], {}, {}, None
    shots = [s for s in lay["shots"] if s["src"] is not None]
    for i, s in enumerate(shots):
        m = s["src"].map if s["src"].type == "map" else None
        if not m or m.satellite or any(st.living or st.layer in ("night", "rain") for st in m.steps):
            shapes, marks, span = {}, {}, None
            continue
        end = shots[i + 1]["start"] if i + 1 < len(shots) else lay["total_frames"] / FPS
        if not m.keep:
            shapes, marks, span = {}, {}, None
        since = None
        for k, st in enumerate(m.steps):
            at = s["steps"][k] if k < len(s["steps"]) else s["start"]
            till = s["steps"][k + 1] if k + 1 < len(s["steps"]) else end
            if st.clear is True:
                shapes, marks = {}, {}
            for kind in st.clear if isinstance(st.clear, list) else []:
                shapes.pop(kind, None)
                marks.pop(kind, None)
            for field, kind in DRAWN.items():
                if getattr(st, field):
                    shapes[kind] = True
            if st.compare or st.choropleth or st.true_size or st.streets:
                shapes["layer"] = True
            if st.places:
                marks["place"] = len(st.places)
            if st.callouts:
                marks["callout"] = len(st.callouts)
            if st.view:
                span = st.view.span
            bare = span is not None and span < EMPTY_MAP_SPAN and not shapes and sum(marks.values()) < EMPTY_MAP_MARKS
            since = (at if since is None else since) if bare else None
            if bare and till - since > EMPTY_MAP_SEC and (k + 1 == len(m.steps) or till == end):
                out.append(f"{s['id']}: the map stands {till - since:.1f}s from {int(since // 60)}:{since % 60:04.1f} with nothing drawn on it (max {EMPTY_MAP_SEC:.0f}s): "
                           "draw the lake, the river, the area, or lay a photograph on it")
    return out


AERIAL_SPAN = 0.3  # degrees: closer than this a satellite or aerial picture is roofs, fields and trees
NAMELESS_SEC = 3.0


def nameless_aerials(lay: dict) -> list[str]:
    """A bare close view from above bores ("only a bird's-eye view, nothing pointed out", the user on Texas, 2026-12-07), and green hills
    without a name say nothing (Ozarks, 2026-12-26: West Eminence, the Current River, Boxley Valley). So a close aerial view never stands
    longer than NAMELESS_SEC with no name, number, outline or photograph on it."""
    out = []
    shots = [s for s in lay["shots"] if s["src"] is not None]
    for i, s in enumerate(shots):
        m = s["src"].map if s["src"].type == "map" else None
        if not m or not m.satellite:
            continue
        end = shots[i + 1]["start"] if i + 1 < len(shots) else lay["total_frames"] / FPS
        marks, span, since = set(), None, None
        for k, st in enumerate(m.steps):
            at = s["steps"][k] if k < len(s["steps"]) else s["start"]
            till = s["steps"][k + 1] if k + 1 < len(s["steps"]) else end
            marks = set() if st.clear is True else marks - set(st.clear if isinstance(st.clear, list) else [])
            marks |= {"place"} if any(p.label != "" for p in st.places) else set()
            marks |= {"callout"} if st.callouts else set()
            marks |= {kind for field, kind in DRAWN.items() if getattr(st, field)}
            marks |= {"layer"} if st.compare or st.choropleth or st.true_size or st.streets or st.living else set()
            span = st.view.span if st.view else span
            bare = span is not None and span < AERIAL_SPAN and not marks
            since = (at if since is None else since) if bare else None
            if bare and till - since > NAMELESS_SEC and (k + 1 == len(m.steps) or till == end or (k + 1 < len(m.steps) and m.steps[k + 1].places)):
                out.append(f"{s['id']}: a close view from above stands {till - since:.1f}s from {int(since // 60)}:{since % 60:04.1f} without a name on it "
                           f"(max {NAMELESS_SEC:.0f}s): name the town, the river or the valley")
    return out


SCALE_BAR = (48, 904, 448, 968)  # MapBlock.tsx scaleBox at 1920 x 1080


def card_places(script) -> list[str]:
    """A photograph on a map keeps off the scale bar, and its caption stays inside the frame (Ozarks, 2026-12-26: the theater of 0:07 lay
    on "0 - 100 mi", the caption of 0:14 ran to the right edge). Sizes from the picture itself; a caption is about 13.7 px a letter (measured)."""
    import commons
    import nasa_media
    from PIL import Image
    merc = lambda lat: 0.5 - math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / (2 * math.pi)
    out = []
    for ci, ch in enumerate(script.chapters):
        for pi, par in enumerate(ch.paragraphs):
            for si, sh in enumerate(par.shots):
                if sh.type != "map" or not sh.map:
                    continue
                view, lying = None, []
                for st in sh.map.steps:
                    if st.clear is True or (isinstance(st.clear, list) and "card" in st.clear):
                        lying = []
                    view = st.view or view
                    lying = [c for c in lying if c.keep] + list(st.cards)
                    if not view:
                        continue
                    for c in lying:
                        try:
                            iw, ih = Image.open((nasa_media.fetch if c.photo.lower().startswith("nasa:") else commons.fetch)(c.photo)[0]).size
                        except OSError:  # not reachable now: photos() has already said so
                            continue
                        x0, y0, x1, y1 = c.crop or (0, 0, 1, 1)
                        w = c.width * 1920
                        h = w * (ih * (y1 - y0)) / (iw * (x1 - x0))
                        unit = 1920 / (view.span / 360)
                        px = 960 + (c.where[0] - view.lon) / 360 * unit
                        py = 540 + (merc(c.where[1]) - merc(view.lat)) * unit
                        px, py = min(max(px, 40 + w / 2), 1880 - w / 2), min(max(py, 40 + h / 2), 1040 - 62 - h / 2)  # PrintOnMap.tsx keeps it inside
                        left, top, right, low = px - w / 2, py - h / 2, px + w / 2, py + h / 2
                        if c.caption:
                            low, right = low + 62, max(right, left + 13.7 * len(c.caption) + 40)
                        where, what = f"c{ci + 1:02d}p{pi + 1:02d}s{si + 1:02d}", c.caption or c.photo
                        if right > 1928:  # surely cut off (the measure is a little generous)
                            out.append(f"{where}: the caption \"{what}\" runs to {right:.0f} px (the frame ends at 1920): move its card to the left")
                        a = SCALE_BAR
                        if view.span > 0.1 and left < a[2] and right > a[0] and top < a[3] and low > a[1]:
                            out.append(f"{where}: the card \"{what}\" lies on the scale bar (ends at {low:.0f} px, the bar begins at {a[1]})")
    return sorted(set(out), key=out.index)


def _stretched_compare(st, where: str) -> list[str]:
    """A then-and-now wipe keeps the satellite it names, at any width: the 2007 fire of New Jersey (Landsat, 30 m, at
    0.40 deg) was stretched 1.5x, passed every check on this PC and stopped the render after 27 minutes (2026-12-23)."""
    import math
    import maps
    from run import NATIVE_M
    kind = {"landsat": "ls", "modis": "modis", "naip": "naip"}.get(st.compare.source, "s2")
    mpp = st.view.span / 360 * 40075016.686 * math.cos(math.radians(st.view.lat)) / maps.WIDTH
    stretch = NATIVE_M[kind] / 1.15 / mpp
    if stretch <= S2_STRETCH_MAX:
        return []
    return [f"then-and-now {where} at ({st.view.lon:.3f}, {st.view.lat:.3f}), {st.view.span:g} deg: {st.compare.source} "
            f"would be stretched {stretch:.1f}x and the render's map sharpness check can stop the run; widen it to "
            f"{st.view.span * stretch:.2f} deg or more (its own pixel size) and look at it on a test clip first"]


def close_views(script) -> list[str]:
    """Close satellite map steps (push-ins included) that would show Sentinel-2, or Landsat before 2016, stretched past
    S2_STRETCH_MAX. maps.py gives an undated or season-window US view narrower than NAIP_MAX_SPAN NAIP's ~1 m
    photographs instead, except where more than naip.MAX_HOLES of the view has none (a border, open lake or sea); that
    is asked here the same way, from a small image."""
    import math
    import maps
    import naip
    from config import MAP_STYLE
    if (script.map_style or MAP_STYLE) != "satellite":
        return []
    out, covered = [], {}
    for ci, ch in enumerate(script.chapters, 1):
        for pi, p in enumerate(ch.paragraphs, 1):
            for si, s in enumerate(p.shots, 1):
                for st in (s.map.steps if s.type == "map" and s.map else []):
                    if not st.view or st.layer == "night":
                        continue
                    if st.compare:
                        out += _stretched_compare(st, f"c{ci:02d}p{pi:02d}s{si:02d}")
                        continue
                    v, day = st.view, st.date
                    landsat = bool(day) and day.split("/")[-1] < maps.S2_FIRST_DAY
                    mpp = v.span / 360 * 40075016.686 * math.cos(math.radians(v.lat)) / maps.WIDTH  # metres a pixel
                    stretch = (30.0 if landsat else 10.0) / 1.15 / mpp  # as run.py mapcheck: NATIVE_M / 1.15
                    if stretch <= S2_STRETCH_MAX:
                        continue
                    where = f"c{ci:02d}p{pi:02d}s{si:02d} at ({v.lon:.3f}, {v.lat:.3f}), {v.span:g} deg"
                    if v.span < maps.NAIP_MAX_SPAN and maps._season_or_recent(day):
                        x, y = maps.unit_pt(v.lon, v.lat)
                        box = maps.view_box({"x": x, "y": y, "w": v.span / 360}, 1.5)  # the box maps.py asks NAIP for
                        key = tuple(round(b, 8) for b in box)
                        if key not in covered:
                            try:
                                covered[key] = naip.coverage(box) >= 1 - naip.MAX_HOLES
                            except Exception as exc:  # the service down: the render's own check still runs
                                print(f"  close view {where}: NAIP not reachable ({type(exc).__name__}), not checked")
                                covered[key] = True
                        if covered[key]:
                            continue
                        why = "NAIP has no photograph for all of it (a border, open lake or sea)"
                    else:
                        why = "a dated view gets no NAIP photograph"
                    out.append(f"close view {where}: {why}, so {'Landsat' if landsat else 'Sentinel-2'} would be "
                               f"stretched {stretch:.1f}x and the render's map sharpness check stops the run; widen it to "
                               f"{v.span * stretch:.2f} deg or more (its own pixel size) or move it inland")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--words", type=int, help="estimate the length of an outline's word budget")
    ap.add_argument("--no-photos", action="store_true",
                    help="skip the downloads: photos for the quality check, NAIP coverage of close map views")
    a = ap.parse_args()
    lo, hi = LONG_MIN_SEC / 60, LONG_MAX_SEC / 60
    if a.words:
        minutes = a.words / WORDS_PER_SEC / 60
        need_lo, need_hi = round(LONG_MIN_SEC * WORDS_PER_SEC, -1), round(LONG_MAX_SEC * WORDS_PER_SEC, -1)
        ok = lo <= minutes <= hi
        print(f"{a.words} words -> about {minutes:.1f} min. {LONG_MIN_SEC // 60}:{LONG_MIN_SEC % 60:02d}-{LONG_MAX_SEC // 60}:{LONG_MAX_SEC % 60:02d} needs {need_lo:.0f}-{need_hi:.0f} words: "
              f"{'OK' if ok else 'CHANGE THE BUDGET'}")
        sys.exit(0 if ok else 1)
    if not a.slug:
        ap.error("give an episode slug or --words N")
    script = load_script(ROOT / "episodes" / a.slug / "script.json")
    global SEC_PER_WORD  # speech runs faster at a higher voice speed (Kansai: 0.365 s a word at 1.08, all pauses included)
    SEC_PER_WORD = 0.395 * 1.08 / (script.voice_speed or 1.08) / script.voice_tempo  # voice_tempo: stored ElevenLabs
    # reads played faster (New Mexico 2026-12-11: 1.08)
    problems = []
    n_words = sum(len(words_of(p.text)) for ch in script.chapters for p in ch.paragraphs)
    durations, words = recorded_timings(script, a.slug) or fake_timings(script)
    lay = tl.layout(script, durations, words)
    minutes = lay["total_frames"] / FPS / 60
    print(f"{a.slug}: {n_words} words, {len(script.chapters)} chapters -> about {minutes:.1f} min")
    if script.format == "long" and not lo <= minutes <= hi:
        msg = f"length {minutes:.1f} min is outside {lo:.0f}-{hi:.0f} min ({n_words} words; aim for " \
              f"{LONG_MIN_SEC * WORDS_PER_SEC:.0f}-{LONG_MAX_SEC * WORDS_PER_SEC:.0f})"
        (print("  legacy episode, not enforced: " + msg) if script.legacy_length else problems.append(msg))
    wipes = tl.wipe_problems(lay, WIPE_CLEAR_SEC)
    if script.legacy_length:
        for w in wipes:
            print("  legacy episode, not enforced: " + w)
    else:
        problems += wipes
    notes = holds(script, durations, words)
    problems += [h for h in notes if ": chart held" in h]  # the user saw a frozen picture (Salton Sea 2:22)
    notes = [h for h in notes if ": chart held" not in h]
    goes_on = {k for k, d in script.map_details.items() if d.drawn}
    rep = repeats(lay, goes_on)
    notes += [r[5:] for r in rep if r.startswith("NOTE ")]
    problems += [r for r in rep if not r.startswith("NOTE ")]
    ask_problems, ask_notes = asks(lay, script, a.slug)
    notes += ask_notes
    problems += ask_problems
    pic_problems, pic_notes = picture_rules(script)
    notes += pic_notes
    problems += pic_problems
    kind_problems, kind_notes = moving_kinds(lay, a.slug)
    notes += kind_notes
    problems += [] if script.test_clip else kind_problems
    flow_problems, flow_notes = flow_rules(script, a.slug)
    notes += flow_notes
    problems += flow_problems
    if script.format == "long" and script.end_card and not script.end_screen_related:  # pipeline/endcard.py
        problems.append("end screen: set end_screen_related to the YouTube id of a related video of ours (its cover fills "
                        "the first neon frame; the same video goes in Studio's first end screen box)")
    notes += green_nowhere(script)
    for n in notes:
        print("  note (review, not an error): " + n)
    problems += compares(script)
    problems += route_ends(script)
    problems += relief_close_ups(script)
    problems += joined_shapes(script, ROOT / "episodes" / a.slug)
    problems += empty_maps(lay) + nameless_aerials(lay) + drawn_again(lay, goes_on, ROOT / "episodes" / a.slug)
    problems += devices.problems(lay, script)  # caps and spacing of the documentary devices
    if not a.no_photos:
        problems += close_views(script)
        problems += photos(script) + film_stills(script) + card_places(script)
    for pr in problems:
        print("  FIX: " + pr)
    print("OK, ready to render" if not problems else f"{len(problems)} thing(s) to fix before rendering")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
