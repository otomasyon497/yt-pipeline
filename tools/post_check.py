"""Do two planned community posts ask the same thing? python tools/post_check.py  (reads docs/community-posts.md; run it before a post is planned)
On 27 December 2026 the California City question stood twice in one week, because the teaser was written down only in the episode's own file."""
import itertools
import re
from pathlib import Path

STOP = set("about after also been before bigger does down fewer from full have here many more most much only other people state story than that their them there they this today what when where which will with would write your answer comments post tomorrow county counties live lives population".split())
rows = [re.split(r"\s*\|\s*", l.strip().strip("|").strip(), maxsplit=3) for l in Path("docs/community-posts.md").read_text(encoding="utf-8").splitlines() if re.match(r"\| 20\d\d-", l)]
posts = [(r[0][:16], re.split(r" / ", r[2])[0], (re.search(r"([^/|]+?) \(CORRECT\)", r[2]) or [None, ""])[1].strip().lower()) for r in rows if len(r) > 2 and "card" not in r[1].lower()]
words = lambda t: {w for w in re.findall(r"[a-z0-9][a-z0-9,]{3,}", re.sub(r"https?:\S+|\S*\\\S*|\([^)]*\)|image:|red,", "", t.lower())) if w not in STOP}
bad = 0
for (d1, t1, a1), (d2, t2, a2) in itertools.combinations(posts, 2):
    a, b = words(t1), words(t2); share = len(a & b) / max(1, min(len(a), len(b)))
    if share >= 0.5 or (a1 and a1 == a2 and share >= 0.2):
        bad += 1; print(f"SAME QUESTION? {d1} / {d2}: {', '.join(sorted(a & b))}" + (f" | same answer: {a1}" if a1 == a2 else ""))
print(f"{len(posts)} posts looked at, {bad} pairs alike")
