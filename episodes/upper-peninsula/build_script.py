"""Builds script.json for upper-peninsula.  python build_script.py

STAGE 1 (2026-12-12): narration only, from drafts/narration.md, in reading order. Fact ids in [brackets] are stripped.
[ASK card: "..."] lines become the paragraph's `ask`. The voice files are named cXXpYY in this order, so the order of
paragraphs never changes after the voice is made.
STAGE 2 (after the full ElevenLabs read, as in episodes/new-mexico-empty): hand-placed shots per paragraph key. A photo
or map frame appears at most twice, 60 s apart, and every chapter opens on a painted map. Photos come from the picture
inventory in research.md. Regions are made in geo/make_regions.py (geo/up.geojson for the U.P.).
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
from schema import load_script  # noqa: E402

TITLE = "Why Almost Nobody Lives in Michigan's Upper Peninsula"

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

flat = [p for ch in chapters for p in ch["paragraphs"]]

# The schema wants a picture at word 0. Opening A starts on the bill (openings.md); stage 2 adds the painted map
# (the U.P. turning red) and places every other shot.
flat[0]["shots"] = [{"type": "stat", "at": 0, "stat": {
    "value": "SB 1248", "label": "December 2026: a bill to make the Upper Peninsula the 51st state",
    "source": "Michigan Senate; Bridge Michigan / Michigan Public, 2026-12-09"}}]
# the closing question (P75), worded for a comment that is read without the video
PINNED = ("If you could live anywhere in Michigan's Upper Peninsula, would you go for the quiet, the lake and the "
          "forests? Or would the winters keep you away?")

script = {
    "title": TITLE,
    "voice": "eleven:UT7AugYlxWsVdrgk7TZr",  # Ink & Orbit Narrator (v4 design ses4), stored audio in voice/
    # Kokoro is not used for an ElevenLabs voice. voice_speed only tunes episode_check's length estimate here:
    # 0.395 s a word x 1.08 / 1.25 = 0.341 s, the measured channel pace at ElevenLabs speed 1.08 (docs/voice-pace.json:
    # 2.719 words/s at 1.0 -> 2.937 at 1.08). New Mexico used 1.15 for its read at speed 1.0.
    "voice_speed": 1.25,
    "voice_tempo": 1.0,  # never a local stretch (user, 2026-12-12); the speed comes from ElevenLabs itself
    "captions": False,  # user 2026-12-11: no burned-in captions; our own caption file goes to YouTube instead
    "music": "auto",  # the music library when it is there (user 2026-12-11), else procedural
    # 12 s after the last word (user, 2026-12-12): 3 s of the recap map, then the 9-s neon end screen
    "outro_region": "file:up.geojson@red",
    "outro_layer": "night",
    "outro_sec": 12.0,
    "end_screen_related": "MaiFqokoUdM",  # northern-maine-empty: the narration's last paragraph hands over to it
    "map_style": "satellite",
    "look": "none",
    "photo_upscale": True,
    "photo_motion": "kenburns",  # user 2026-12-10: no 2.5D depth move
    "devices": True,  # documentary devices (user, 2026-12-07)
    "sources": ["episodes/upper-peninsula/research.md and factcheck.md"],
    "thumbnail": {"text": "MICHIGAN DIDN'T WANT IT"},
    "chapters": chapters,
    "youtube": {
        "title": TITLE,
        "title_candidates": [TITLE, "Michigan Got This Land for Losing Toledo",
                             "Why Michigan's Upper Peninsula Stopped Growing"],
        "description": "Michigan's Upper Peninsula is bigger than nine American states and covers nearly a third of "
                       "Michigan's land, yet only about 3 percent of Michigan's people live there. In 1910 it was "
                       "about a ninth, and the winters were just as long. So why does almost nobody live in the U.P.? "
                       "We follow the copper, the iron and the lake: the Toledo War and the Frostbitten Convention, the "
                       "Keweenaw copper rush and Calumet and Hecla, the 1913 strike and the Italian Hall disaster, "
                       "iron ore and the Soo Locks, the white pine cutover, lake-effect snow and the Edmund "
                       "Fitzgerald, 120 years without a bridge across the Straits of Mackinac, and a population that "
                       "has held at about 300,000 for a century, up to the 2026 bill to make the peninsula the 51st "
                       "state.",
        "tags": ["Upper Peninsula", "Michigan", "why nobody lives in the Upper Peninsula", "Yoopers", "Keweenaw",
                 "Calumet", "Italian Hall", "Edmund Fitzgerald", "Mackinac Bridge", "Lake Superior",
                 "State of Superior", "Michigan history"],
        "hashtags": ["UpperPeninsula", "Michigan", "Geography"],
        "pinned_comment": PINNED,
    },
}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
load_script(out)  # validates
words = sum(len(p["text"].split()) for p in flat)
asks = sum(1 for p in flat if p.get("ask"))
print(f"{words} words, {len(chapters)} chapters, {len(flat)} paragraphs, {asks} question cards; pinned: {PINNED}")
