"""Internet Archive films for `film` shots: "archive:<identifier>" or "archive:<identifier>/<file name>".

Added 2026-12-12 (user: more real footage; Wikimedia Commons has few usable clips). The same licence rule as Commons:
the item's licenseurl must be public domain, CC0 or CC BY (CC BY-SA / NC / ND and items without a stated licence are
refused). US government films (DOE, Army, NASA) are often uploaded there with such a licence. Returns the local path
and a credit line, like commons.fetch_video.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path

import requests

from config import CACHE_DIR

UA = {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
ALLOWED = re.compile(r"publicdomain|/zero/|/licenses/by/", re.I)  # /licenses/by/ excludes by-sa, by-nc, by-nd
VIDEO_EXT = (".mp4", ".webm", ".ogv", ".mkv", ".mpeg", ".mpg", ".mov", ".m4v")


def _get(url: str, stream: bool = False, timeout: int = 60) -> requests.Response:
    for attempt in range(4):
        try:
            r = requests.get(url, headers=UA, timeout=timeout, stream=stream)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))
    raise RuntimeError("unreachable")


def _licence(url: str) -> str:
    if re.search(r"publicdomain/mark|licenses/publicdomain", url, re.I):
        return "Public domain"
    if "/zero/" in url:
        return "CC0"
    m = re.search(r"/licenses/by/([\d.]+)", url)
    return f"CC BY {m.group(1)}" if m else url


def fetch_video(ref: str) -> tuple[Path, str]:
    ident, _, name = ref.split(":", 1)[1].strip().partition("/")
    key = hashlib.sha1(ref.encode()).hexdigest()
    meta_path = CACHE_DIR / "archive" / f"{key}.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if Path(meta["path"]).exists():
            return Path(meta["path"]), meta["credit"]
    md = _get(f"https://archive.org/metadata/{ident}").json()
    m = md.get("metadata") or {}
    lic = m.get("licenseurl") or ""
    if not ALLOWED.search(lic):
        raise ValueError(f"archive:{ident}: licence {lic or 'not stated'!r} is not public domain / CC0 / CC BY - "
                         f"choose another film")
    files = [f for f in md.get("files", []) if f.get("name", "").lower().endswith(VIDEO_EXT)]
    if name:
        files = [f for f in files if f["name"] == name]
    if not files:
        raise ValueError(f"archive:{ident}: no video file{' named ' + name if name else ''}")
    # the tallest picture up to 1080 lines; mp4 (h.264) first, then the bigger file
    pick = max(files, key=lambda f: (min(int(f.get("height") or 0), 1080), f["name"].lower().endswith(".mp4"),
                                     int(f.get("size") or 0)))
    path = CACHE_DIR / "archive" / f"{key}{Path(pick['name']).suffix.lower()}"
    path.parent.mkdir(parents=True, exist_ok=True)
    with _get(f"https://archive.org/download/{ident}/{requests.utils.quote(pick['name'])}", stream=True,
              timeout=300) as resp:
        with open(path, "wb") as fh:
            for chunk in resp.iter_content(1 << 20):
                fh.write(chunk)
    title = m.get("title") or ident
    creator = m.get("creator") or "unknown author"
    creator = ", ".join(creator) if isinstance(creator, list) else creator
    credit = f"{title} - {creator} - {_licence(lic)} - https://archive.org/details/{ident}"
    meta_path.write_text(json.dumps({"credit": credit, "licence": _licence(lic), "path": str(path)}), encoding="utf-8")
    print(f"  archive film: {ident}/{pick['name']} ({_licence(lic)}, {pick.get('width')}x{pick.get('height')}), "
          f"{path.stat().st_size / 1e6:.1f} MB")
    return path, credit
