"""Builds script.json for new-mexico-empty.  python build_script.py

STAGE 1 (2026-12-11): narration only, so the user-OK'd text can be voiced (tools/eleven_voice.py reads
script.json). Chapters and paragraphs come from drafts/narration.md in reading order (fact ids in [brackets] are
stripped; [ASK card: "..."] lines become the paragraph's `ask`). The voice files are named cXXpYY by this order,
so the shot stage keeps it: shots are added per paragraph key in SHOTS below, the order of paragraphs never changes.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
from schema import load_script  # noqa: E402

TITLE = "Why Almost Nobody Lives in New Mexico"

# ------------------------------------------------------------------ narration (drafts/narration.md)
chapters, keys = [], []
for line in (HERE / "drafts" / "narration.md").read_text(encoding="utf-8").splitlines():
    if line.startswith("## "):
        mt = re.match(r"## (?:\d+\. |Ending: )?(.+?) \((\w+)[^)]*\)\s*$", line)
        chapters.append({"title": mt.group(1), "mood": mt.group(2), "paragraphs": []})
        continue
    mp = re.match(r"(P\w+)(?: \([^)]*\))?: (.+)", line)
    if mp:
        text = re.sub(r"\s*\[[^\]]*\]", "", mp.group(2)).strip()
        if not text:
            sys.exit(f"{mp.group(1)}: no text on its line")
        chapters[-1]["paragraphs"].append({"text": text, "shots": []})
        keys.append(mp.group(1))
        continue
    ma = re.match(r'\[ASK card: "(.+)"\]', line)
    if ma:
        para = chapters[-1]["paragraphs"][-1]
        para["ask"] = {"at": 0, "text": ma.group(1)}  # anchor moves to the question's first words in the shot stage

# ------------------------------------------------------------------ shots (stage 2: views, photos, cards per key)
NMV = {"lon": -106.1, "lat": 34.4, "span": 8.0}  # all of New Mexico
SHOTS: dict[str, list] = {
    # stage 1 keeps only the opening view the schema needs (a picture at word 0); stage 2 replaces it with the
    # ON SCREEN plan in drafts/narration.md (Catron highway photo -> Catron red with Hawaii at true size -> cover view)
    "P0": [{"type": "map", "at": 0, "map": {"steps": [{"view": NMV}], "cut": True}}],
}
flat = [p for c in chapters for p in c["paragraphs"]]
for k, p in zip(keys, flat):
    p["shots"] = SHOTS.get(k, [])

script = {
    "title": TITLE,
    "voice": "eleven:UT7AugYlxWsVdrgk7TZr",  # Ink & Orbit Narrator (v4 design ses4), stored audio in voice/
    "voice_speed": 1.15,
    "music": "procedural",
    "map_style": "satellite",
    "look": "none",
    "photo_upscale": True,
    "photo_motion": "kenburns",  # user 2026-12-10: no 2.5D depth move
    "devices": True,  # documentary devices (user, 2026-12-07)
    "sources": ["episodes/new-mexico-empty/research.md and factcheck-draft.md"],
    "thumbnail": {"text": "MORE LAND THAN HAWAII"},
    "chapters": chapters,
    "youtube": {
        "title": TITLE,
        "title_candidates": [TITLE, "A County With More Land Than Hawaii, and 3,800 People"],
        "description": "New Mexico is America's fifth-largest state, yet about 2.1 million people live on all of it, two in "
                       "three of them along one river. Catron County alone has more land than Hawaii and about 3,800 "
                       "people. Why is New Mexico so empty? We follow who could live on this land, who could own it and "
                       "who could use its water: the Rio Grande and the Jornada del Muerto, El Camino Real and the "
                       "Pueblo Revolt, the land grants lost after 1848 and the Santa Fe Ring, 62 years of waiting for "
                       "statehood, White Sands, Los Alamos and the Trinity test, the Permian oil boom, a river running "
                       "dry and the 2022 Hermits Peak fire.",
        "tags": ["New Mexico", "why nobody lives in New Mexico", "Catron County", "Rio Grande", "land grants",
                 "Trinity test", "Hermits Peak fire", "New Mexico empty"],
        "hashtags": ["NewMexico", "Geography", "History"],
        "pinned_comment": "If you moved to New Mexico, would you pick Albuquerque by the river, or a quiet village in the mountains?",
    },
}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
load_script(out)  # validates
words = sum(len(p["text"].split()) for p in flat)
print(f"{words} words, {len(chapters)} chapters, {len(flat)} paragraphs")
for ci, c in enumerate(chapters):
    ids = [f"c{ci + 1:02d}p{pi + 1:02d}" for pi in range(len(c["paragraphs"]))]
    first = keys[sum(len(x["paragraphs"]) for x in chapters[:ci])]
    print(f"  {ids[0]}..{ids[-1]} ({first}..) {c['title']} [{c['mood']}]")
