"""Videos of the U.S. National Park Service for `film` shots: "nps:<video id>" (user, 2026-12-22: real nature film).

The id is the one in the video's public page, nps.gov/media/video/view.htm?id=<id>. Works made by Park Service staff are
public domain (works of the U.S. government); the pages also carry films by partners, and every page says that its media
"should not be presumed to be public domain". So the credit decides: it must name NPS as the maker ("NPS", "NPS / Neal
Herbert") and nobody else, and the page must hold no other word about copyright or permission than that standard note.
Anything else is refused and the episode fails loudly. No key is needed.
`python pipeline/nps_media.py yell bison` lists a park's videos about a word (needs the DATA_GOV key on this computer).
"""
import hashlib
import html
import json
import re
import sys
from pathlib import Path

import requests

from config import CACHE_DIR

UA = {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
PAGE = "https://www.nps.gov/media/video/view.htm?id="
OURS = re.compile(r"^\s*(NPS|National Park Service|U\.?S\.? National Park Service)\b", re.I)
OTHERS = re.compile(r"©|copyright|courtesy|friends of|association|foundation|university|college|getty|shutterstock|used with permission", re.I)
# The note on every page, cut out before the rest of the usage text is read for words that ask for more.
STANDARD = re.compile(r"Multimedia made available by NPS should not be presumed to be public domain\..*?who owns the material\.", re.I | re.S)
ASKS = re.compile(r"copyright|permission|rights reserved|licen[cs]e|\u00a9", re.I)


def _text(pattern: str, page: str) -> str:
    m = re.search(pattern, page, re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))).strip() if m else ""


def check(credit: str, usage: str) -> str | None:
    """Why this video may not be used, or None."""
    if not OURS.match(credit):
        return f"credit {credit or 'not stated'!r} is not the Park Service's own"
    if OTHERS.search(credit):
        return f"credit {credit!r} names someone else"
    usage = STANDARD.sub(" ", usage)
    return f"usage note: {usage[:200]!r}" if ASKS.search(usage) else None


def fetch_video(ref: str) -> tuple[Path, str]:
    vid = ref.split(":", 1)[1].strip()
    if not re.fullmatch(r"[0-9A-Fa-f-]{32,36}", vid):
        raise ValueError(f"{ref}: not a Park Service video id")
    meta_path = CACHE_DIR / "nps" / f"{hashlib.sha1(vid.lower().encode()).hexdigest()}.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if Path(meta["path"]).exists():
            return Path(meta["path"]), meta["credit"]
    r = requests.get(PAGE + vid, headers=UA, timeout=60)
    r.raise_for_status()
    page = r.text
    page = re.sub(r"<script.*?</script>", " ", page, flags=re.S | re.I)
    by, title = _text(r'class="Multimedia__Credit">(.*?)</p>', page), _text(r'<h1[^>]*page-title[^>]*>(.*?)</h1>', page)
    usage = _text(r"Copyright and Usage Info(.*?)</small>", page)
    if not usage:
        raise ValueError(f"nps:{vid} ({title}): no usage note on its page - choose another film")
    why = check(by, usage)
    if why:
        raise ValueError(f"nps:{vid} ({title}): {why} - choose another film")
    files = {u: int(m.group(1)) for u in re.findall(r"https://www\.nps\.gov/[^\"'<> ]+\.mp4", page)
             if (m := re.search(r"(\d{3,4})p?\.mp4$|x(\d{3,4})\.mp4$", u) and re.search(r"(\d{3,4})p?\.mp4$", u))}
    if not files:
        raise ValueError(f"nps:{vid}: no video file on its page")
    url = max(files, key=lambda u: min(files[u], 1080))
    path = meta_path.with_suffix(".mp4")
    path.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, headers=UA, timeout=300, stream=True) as resp, open(path, "wb") as fh:
        resp.raise_for_status()
        for chunk in resp.iter_content(1 << 20):
            fh.write(chunk)
    credit = f"{title} - {by} - public domain - {PAGE}{vid}"
    meta_path.write_text(json.dumps({"credit": credit, "path": str(path)}), encoding="utf-8")
    print(f"  park film: {title} ({by}), {files[url]} lines, {path.stat().st_size / 1e6:.1f} MB")
    return path, credit


def find(park: str, words: str) -> None:
    import os
    import winreg
    names = [n for n in os.environ if "DATA_GOV" in n.upper()]
    key = os.environ[names[0]] if names else ""
    if not key:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            for i in range(winreg.QueryInfoKey(k)[1]):
                n, v, _ = winreg.EnumValue(k, i)
                key = v if "DATA_GOV" in n.upper() else key
    j = requests.get("https://developer.nps.gov/api/v1/multimedia/videos", params={"parkCode": park, "limit": 500}, headers={**UA, "X-Api-Key": key},
                     timeout=90).json()
    for v in j.get("data", []):
        if re.search(words, f"{v.get('title')} {v.get('description')}", re.I):
            top = max((int(float(x.get("heightPixels") or 0)) for x in v.get("versions") or []), default=0)
            why = check(v.get("credit") or "", "")
            print(f"{'ok ' if not why else 'NO '} nps:{v['id']} {float(v.get('durationMs') or 0) / 1000:5.0f} s {top:5d} lines  {v['title'][:60]} [{v.get('credit')}]")


if __name__ == "__main__":
    find(sys.argv[1], "|".join(sys.argv[2:]) or ".")
