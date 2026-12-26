"""Stage 1: script.json with the words only (one plain map per paragraph), so that the voice can be read before the pictures are placed.

    python episodes/ozarks/first_script.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "pipeline"))
from schema import load_script  # noqa: E402

from helpers import chapters  # noqa: E402

for c in chapters:
    for p in c["paragraphs"]:
        p["shots"] = [{"type": "map", "at": 0, "map": {"steps": [{"view": {"lon": -92.2, "lat": 36.8, "span": 9.0}}]}}]
script = {"title": "The Ozarks Are Hiding an Empty Middle", "voice": "eleven:UT7AugYlxWsVdrgk7TZr", "voice_speed": 1.25, "voice_tempo": 1.0, "captions": False,
          "music": "auto", "sources": ["episodes/ozarks/research.md"], "chapters": chapters}
out = HERE / "script.json"
out.write_text(json.dumps(script, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
load_script(out)
print(sum(len(p["text"].split()) for c in chapters for p in c["paragraphs"]), "words,", len(chapters), "chapters,", sum(len(c["paragraphs"]) for c in chapters), "paragraphs")
