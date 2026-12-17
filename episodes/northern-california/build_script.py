"""Builds script.json for northern-california.  python build_script.py

STAGE 1 (2026-12-17, the user's text OK): narration only, from drafts/narration.md in reading order (helpers.py strips the fact
ids in [brackets] and turns the [ASK card: "..."] lines into question cards). The voice files are named cXXpYY in this order,
so the order of the paragraphs never changes after the voice is made.
STAGE 2 (after the full ElevenLabs read): shots.py places every picture by hand (outline.md, picture inventory); then bring in the
assembly, push-ins, prefit_views() and hold_views() from episodes/west-virginia-coal/build_script.py, and set outro_region to the
seven counties.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
from schema import load_script  # noqa: E402

from helpers import chapters  # noqa: E402

TITLE = "Why Only 1% of Californians Live in the Far North"

flat = [p for c in chapters for p in c["paragraphs"]]
# Stage 1: the schema wants a picture at word 0; stage 2 places the one-map hook and the rest.
flat[0]["shots"] = [{"type": "map", "at": 0, "map": {"steps": [
    {"focus": ["California"], "highlight": ["California@red"]}]}}]
# the closing question (P49), worded for a comment that is read without the video
PINNED = ("What would it take to bring you to far northern California: a better road, a steady job, or is the emptiness the "
          "best thing about it?")

script = {
    "title": TITLE,
    "voice": "eleven:UT7AugYlxWsVdrgk7TZr",  # Ink & Orbit Narrator, stored audio in voice/
    "voice_speed": 1.25,  # tunes episode_check's length estimate only (see upper-peninsula)
    "voice_tempo": 1.0,  # never a local stretch (user, 2026-12-12)
    "captions": False,
    "music": "auto",
    "outro_region": "California@red",  # stage 2: the seven counties
    "outro_sec": 12.0,
    "end_screen_related": "SLezbWJOSdw",  # eastern-oregon: the last paragraph hands over to it
    "map_style": "satellite",
    "map_terrain": True,
    "look": "none",
    "photo_upscale": True,
    "photo_motion": "kenburns",
    "devices": True,
    "sources": ["episodes/northern-california/research.md and factcheck.md"],
    "thumbnail": {"text": "1% LIVE HERE"},
    "chapters": chapters,
    "youtube": {
        "title": TITLE,
        "title_candidates": [TITLE, "Why Almost Nobody Lives in Far Northern California",
                             "In 1964, California's Far North Was Hit Twice"],
        "description": "The far north of California is bigger than West Virginia, yet only about one percent of Californians "
                       "live there. Why? In 1964 the ocean took much of downtown Crescent City in March, and just before "
                       "Christmas the Klamath River took a whole town in the same county. We follow Highway 1 to the place "
                       "where it leaves the coast, then the redwood mills that boomed and closed, the town under Shasta Lake, "
                       "the four Klamath dams that came out by 2024, the Tule Lake camp and the prisons that followed, the "
                       "fires that have burned more than a quarter of the region since 2000, and the State of Jefferson. It "
                       "ends at the mouth of the Klamath, where two concrete bears still guard a bridge that is gone.",
        "tags": ["Northern California", "far northern California", "Crescent City", "Lost Coast", "Klamath River",
                 "1964 tsunami", "Christmas flood of 1964", "Humboldt County", "Trinity County", "State of Jefferson",
                 "redwoods", "why nobody lives in northern California"],
        "hashtags": ["California", "NorthernCalifornia", "Geography"],
        "pinned_comment": PINNED,
    },
}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
load_script(out)  # validates
words = sum(len(p["text"].split()) for p in flat)
asks = sum(1 for p in flat if p.get("ask"))
print(f"{words} words, {len(chapters)} chapters, {len(flat)} paragraphs, {asks} question cards; pinned: {PINNED}")
