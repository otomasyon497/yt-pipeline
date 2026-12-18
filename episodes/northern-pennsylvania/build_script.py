"""Builds script.json for northern-pennsylvania.  python build_script.py

STAGE 1 (2026-12-18, the user's text OK): narration only, from drafts/narration.md in reading order (helpers.py strips the fact
ids in [brackets] and turns the [ASK card: "..."] lines into question cards). The voice files are named cXXpYY in this order,
so the order of the paragraphs never changes after the voice is made.
STAGE 2 (after the full ElevenLabs read): shots.py places every picture by hand; then bring in the assembly, push-ins,
prefit_views() and hold_views() from episodes/northern-california/build_script.py, and set outro_region to the twelve counties.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
from schema import load_script  # noqa: E402

from helpers import chapters  # noqa: E402

TITLE = "Why Northern Pennsylvania Has Fewer People Than in 1900"

flat = [p for c in chapters for p in c["paragraphs"]]
# Stage 1: the schema wants a picture at word 0; stage 2 places the night-lights hook and the rest.
flat[0]["shots"] = [{"type": "map", "at": 0, "map": {"steps": [
    {"focus": ["Pennsylvania"], "highlight": ["Pennsylvania@red"]}]}}]
# the closing question (P48), worded for a comment that is read without the video
PINNED = ("What would it take to bring you to northern Pennsylvania: a good job, a real highway, or is the dark sky reason "
          "enough?")

script = {
    "title": TITLE,
    "voice": "eleven:UT7AugYlxWsVdrgk7TZr",  # Ink & Orbit Narrator, stored audio in voice/
    "voice_speed": 1.25,  # tunes episode_check's length estimate only (see upper-peninsula)
    "voice_tempo": 1.0,  # never a local stretch (user, 2026-12-12)
    "captions": False,
    "music": "auto",
    "outro_region": "Pennsylvania@red",  # stage 2: the twelve counties
    "outro_sec": 12.0,
    "end_screen_related": "iwClMflNnOw",  # west-virginia-coal: the Appalachian neighbour
    "map_style": "satellite",
    "map_terrain": True,
    "look": "none",
    "photo_upscale": True,
    "photo_motion": "kenburns",
    "devices": True,
    "sources": ["episodes/northern-pennsylvania/research.md and factcheck.md"],
    "thumbnail": {"text": "FEWER THAN 1900"},
    "chapters": chapters,
    "youtube": {
        "title": TITLE,
        "title_candidates": [TITLE, "Why Almost Nobody Lives in Northern Pennsylvania",
                             "Why Pennsylvania's Wild North Is Still Empty"],
        "description": "Pennsylvania has doubled its population since 1900, but its wild northern quarter has fewer people "
                       "today than it had back then. Why? We follow the ground first, a high plateau cut into steep valleys, "
                       "then Pithole, the oil boom town sold for $4.37, the Bradford field, the lumber boom at Williamsport and "
                       "the Austin dam that broke in 1911. Then the state bought the cut-over hills, the CCC planted them, and "
                       "the elk came back. Interstate 80 went south, Kinzua Dam flooded Seneca treaty land, and the jobs that "
                       "came later, a prison and the Marcellus gas wells, did not bring families. It ends under the dark sky "
                       "of Cherry Springs.",
        "tags": ["Northern Pennsylvania", "Pennsylvania Wilds", "Pithole", "Austin Dam", "Kinzua Dam", "Kinzua Bridge",
                 "Allegheny National Forest", "Cherry Springs", "Pennsylvania elk", "Marcellus Shale", "Williamsport",
                 "why nobody lives in northern Pennsylvania"],
        "hashtags": ["Pennsylvania", "PennsylvaniaWilds", "Geography"],
        "pinned_comment": PINNED,
    },
}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
load_script(out)  # validates
words = sum(len(p["text"].split()) for p in flat)
asks = sum(1 for p in flat if p.get("ask"))
print(f"{words} words, {len(chapters)} chapters, {len(flat)} paragraphs, {asks} question cards; pinned: {PINNED}")
