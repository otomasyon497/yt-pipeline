"""Keep an episode's aerial photo views in the repository, for a runner that neither photo source serves.

The USGS image service was down for hours on 2026-12-22, and the archive (Microsoft Planetary Computer) refused GitHub's
runners on 2026-12-06. A view in assets/naip/ needs neither: naip.mosaic() looks there before any download. The
photographs are public domain (USDA). Run after `run.py prepare <slug>` (a test clip with the same shots is enough):

    python tools/naip_store.py salton-fix            # copies the views used by that preparation, lists their sizes
    python tools/naip_store.py salton-fix --dry      # only lists them
"""
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
from config import CACHE_DIR, PUBLIC_MEDIA  # noqa: E402

STORE = ROOT / "assets" / "naip"


def used_keys(slug: str) -> dict[str, list[int]]:
    """Every aerial photo key in the map blocks of the prepared episode, with its flight years."""
    timeline = json.loads((ROOT / "build" / slug / "timeline.json").read_text(encoding="utf-8"))
    found: dict[str, list[int]] = {}
    for shot in timeline["shots"]:
        block = PUBLIC_MEDIA / (shot.get("media") or "")
        if block.suffix == ".json" and block.exists():
            text = block.read_text(encoding="utf-8")
            for m in re.finditer(r'"source": ?"naip", ?"key": ?"([0-9a-f]{40})", ?"years": ?\[([\d, ]*)\]', text):
                found[m[1]] = [int(y) for y in m[2].split(",") if y.strip()]
    return found


def main() -> None:
    slug, dry = sys.argv[1], "--dry" in sys.argv
    total = 0
    for key, years in used_keys(slug).items():
        src, out = Path(CACHE_DIR) / "naip" / f"{key}.jpg", STORE / f"{key}.jpg"
        if not src.exists():
            print(f"  {key[:10]}  {years}  {'already stored' if out.exists() else 'NOT in the cache'}")
            continue
        if not dry:
            STORE.mkdir(parents=True, exist_ok=True)
            Image.open(src).save(out, "JPEG", quality=86)
            shutil.copy(src.with_suffix(".json"), out.with_suffix(".json"))
        size = (out if out.exists() else src).stat().st_size
        total += size
        print(f"  {key[:10]}  {years}  {size / 1e6:.1f} MB{'' if not dry else ' (not copied)'}")
    print(f"{total / 1e6:.1f} MB in {STORE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
