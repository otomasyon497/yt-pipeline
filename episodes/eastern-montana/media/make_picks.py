"""media/picks.json of eastern-montana: which Commons file stands behind each picture key of shots.py.

Rows: key | folder of build/media with the finder's list | number there (or "=" and the full title) | crop l,t,r,b (optional) | restore, unfade, negative, wide=0.4 (optional)
Run again after the finder has listed more: python episodes/eastern-montana/media/make_picks.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
ROWS = (HERE / "picks.txt").read_text(encoding="utf-8").splitlines()


def title(folder, n):
    for ln in (ROOT / "build/media" / folder / "candidates.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in ln.split("|")]
        if len(c) > 8 and c[1] == n:
            return re.search(r"`(File:.+?)`", ln).group(1)
    raise SystemExit(f"{folder} has no number {n}")


old = json.loads((HERE / "picks.json").read_text(encoding="utf-8")) if (HERE / "picks.json").exists() else {}
out = {}
for ln in ROWS:
    if not ln.strip() or ln.startswith("#"):
        continue
    c = [x.strip() for x in ln.split("|")]
    key, folder, n = c[:3]
    # a list of the finder may be gone later: the title already saved for the same row stays
    was = old.get(key, {})
    if folder == "=":
        file = "File:" + n.removeprefix("File:")
    elif folder == "repo":  # made here from a public-domain picture (its .json says from which)
        file = f"repo:episodes/{HERE.parent.name}/media/{n}"
    elif was.get("row") == f"{folder}#{n}":
        file = was["file"]
    else:
        file = title(folder, n)
    q = {"file": file, "row": f"{folder}#{n}"}
    if len(c) > 3 and c[3]:
        q["crop"] = [float(x) for x in c[3].split(",")]
    for word in (c[4].split() if len(c) > 4 else []):  # restore (soft scan) and/or unfade (pink slide)
        name, _, value = word.partition("=")  # wide=0.4: fill the screen with the band around that height
        q[name] = float(value) if value else True
    out[key] = q
(HERE / "picks.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(out), "pictures")
