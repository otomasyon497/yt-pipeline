"""Words, sentences and expected length of narration.md."""
import re
from pathlib import Path
t = (Path(__file__).parent / "narration.md").read_text(encoding="utf-8")
tot = sen = 0
for n, x in re.findall(r"^P(\d+): (.*)$", t, re.M):
    x = re.sub(r"\[[^\]]*\]", "", x).strip()
    w, s = len(x.split()), len(re.findall(r"[.!?]+[\"']?(?:\s|$)", x))
    tot += w
    sen += s
    print(f"P{n}:{w}/{s}", end="  ")
print(f"\nwords {tot}, sentences {sen}, mean {tot / sen:.1f}, voice about {tot / 3.132 / 60:.2f} min + 12 s end card")
