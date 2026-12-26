"""Keeps the runner's asset cache (.cache) small enough to be saved.

GitHub keeps 10 GB of caches for the whole repository and drops the least used one when a new one does not fit; a single
cache over 10 GB is not saved at all. On 2026-12-22 one episode took .cache from 3.1 to 5.3 GB. The oldest files go first
(a file's date is the day it was downloaded or made) until the folder is under the limit, so the episode being worked on
keeps its files; an old episode that is rendered again downloads its own once more.

    python tools/trim_cache.py [folder] [--limit GB] [--dry]
"""
import argparse
from pathlib import Path

KEEP = {"models", "geo", "etopo", "fonts", "ledger", "tts", "upscaled"}  # used by every episode, or slow to make again
LIMIT = 3.8  # GB: two of these fit beside the model, npm and pip caches, so that a run never pushes out what it needs


def trim(folder: Path, limit: float, dry: bool = False) -> tuple[int, int, int]:
    """(files removed, bytes removed, bytes left)."""
    files = [(p, p.stat()) for p in folder.rglob("*") if p.is_file()]
    total = sum(s.st_size for _, s in files)
    gone = freed = 0
    old_first = sorted((f for f in files if f[0].relative_to(folder).parts[0] not in KEEP), key=lambda f: f[1].st_mtime)
    for path, stat in old_first:
        if total - freed <= limit * 1e9:
            break
        if not dry:
            path.unlink()
        gone, freed = gone + 1, freed + stat.st_size
    return gone, freed, total - freed


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", default=".cache", type=Path)
    ap.add_argument("--limit", type=float, default=LIMIT)
    ap.add_argument("--dry", action="store_true", help="only say what would go")
    a = ap.parse_args()
    if a.folder.is_dir():
        n, freed, left = trim(a.folder, a.limit, a.dry)
        print(f"cache: {n} old files {'would go' if a.dry else 'removed'} ({freed / 1e9:.2f} GB), {left / 1e9:.2f} GB kept")
