"""Builds script.json for west-virginia-coal.  python build_script.py

STAGE 1 (2026-12-14): narration only, from drafts/narration.md, in reading order. Fact ids in [brackets] are stripped.
[ASK card: "..."] lines become the paragraph's `ask`. The voice files are named cXXpYY in this order, so the order of
paragraphs never changes after the voice is made.
STAGE 2 (after the full ElevenLabs read): hand-placed shots per paragraph key with the terrain devices
(docs/plan-wv-style-integration-2026-12-13.md). terrain3d: 2-3 short shots in the whole video (user, 2026-12-14).
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
from schema import Paragraph, load_script  # noqa: E402

TITLE = "Why West Virginia Keeps Losing People (Not Just Coal)"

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


flat = [p for c in chapters for p in c["paragraphs"]]
# Stage 1: the schema wants a picture at word 0; stage 2 places the one-map hook (episodes/wv-hook-test) and the rest.
flat[0]["shots"] = [{"type": "map", "at": 0, "map": {"steps": [
    {"focus": ["West Virginia", "Ohio"], "highlight": ["West Virginia@red"]}]}}]
# the closing question (P59), worded for a comment that is read without the video
PINNED = ("If good jobs came back to West Virginia's coal valleys tomorrow, would people come back with them, or has the "
          "land already made its choice?")

script = {
    "title": TITLE,
    "voice": "eleven:UT7AugYlxWsVdrgk7TZr",  # Ink & Orbit Narrator, stored audio in voice/
    "voice_speed": 1.25,  # tunes episode_check's length estimate only (see upper-peninsula)
    "voice_tempo": 1.0,  # never a local stretch (user, 2026-12-12)
    "captions": False,
    "music": "auto",
    "outro_region": "West Virginia@red",
    "outro_sec": 12.0,
    "end_screen_related": "fHSIFTVqUKg",  # upper-peninsula: the last paragraph hands over to it
    "map_style": "satellite",
    "map_terrain": True,  # 3DEP height relief on US views (approved with the test clip, 2026-12-13)
    "look": "none",
    "photo_upscale": True,
    "photo_motion": "kenburns",
    "devices": True,
    "sources": ["episodes/west-virginia-coal/research.md and factcheck.md"],
    "thumbnail": {"text": "FEWER THAN 1950"},
    "chapters": chapters,
    "youtube": {
        "title": TITLE,
        "title_candidates": [TITLE, "Why West Virginia Has Fewer People Than in 1950",
                             "The Only State With Fewer People Than in 1950"],
        "description": "West Virginia is the only state with fewer people than it had in 1950, yet only Wyoming digs "
                       "more coal, and lately more people move in than move away. So why does it keep losing people? "
                       "We start with the land itself: only a fifth of the state is anywhere near flat. Then we follow "
                       "the railroad into the Pocahontas coalfield, the company towns, Matewan and Blair Mountain, the "
                       "1950 deal that let the machines in, mountaintop mines seen from orbit, the few owners who hold "
                       "most of McDowell County's private land, the Buffalo Creek flood of 1972 and the floods of 2016 and 2025, and the "
                       "quiet reason today: more deaths than births. It ends at the New River Gorge, one of America's "
                       "newest national parks.",
        "tags": ["West Virginia", "McDowell County", "Welch West Virginia", "Appalachia", "coal country",
                 "why West Virginia is losing people", "Blair Mountain", "Matewan", "Buffalo Creek flood",
                 "mountaintop removal", "New River Gorge", "West Virginia history"],
        "hashtags": ["WestVirginia", "Appalachia", "Geography"],
        "pinned_comment": PINNED,
    },
}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
load_script(out)  # validates
words = sum(len(p["text"].split()) for p in flat)
asks = sum(1 for p in flat if p.get("ask"))
print(f"{words} words, {len(chapters)} chapters, {len(flat)} paragraphs, {asks} question cards; pinned: {PINNED}")
