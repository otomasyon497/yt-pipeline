"""Keep an episode's aerial photo views in the repository, for a runner that neither photo source serves.

The USGS image service was down for hours on 2026-12-22, and the archive (Microsoft Planetary Computer) refused GitHub's
runners on 2026-12-06. A view in assets/naip/ needs neither: naip.mosaic() looks there before any download. The
photographs are public domain (USDA). Run after `run.py prepare <slug>` (a test clip with the same shots is enough):

    python tools/naip_store.py salton-fix            # copies the views used by that preparation, lists their sizes
    python tools/naip_store.py salton-fix --dry      # only lists them
    python tools/naip_store.py <slug> --collect      # the whole episode in a few minutes: its real camera stops (voice needed),
                                                     # no other picture is made; fetches and stores what is missing
"""
import json
import re
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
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


def collect(slug: str) -> dict[str, list[int]]:
    """Fetches every aerial view of the episode, three at a time; {key: flight years}."""
    import maps
    import naip
    import run
    run.prepare(slug, names_only=True)
    wants = list(dict.fromkeys((tuple(b), day) for b, day in maps.AERIAL_WANTS))
    print(f"{len(wants)} aerial views", flush=True)
    tmp = ROOT / "build" / slug / "names" / "aerial"

    def one(job):
        i, (box, day) = job
        for wait in (10, 30, 60, None):  # a break of the line must not cost a picture (one of 50, 2026-12-23)
            try:
                return naip.mosaic(box, round(1.5 * maps.WIDTH), tmp / f"{i}.webp", None, window=day)
            except Exception as exc:  # noqa: BLE001  (named below; the others go on)
                if wait is not None:
                    time.sleep(wait)
                    continue
                lon, lat = maps.geo.unmerc((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
                print(f"  FAILED ({lon:.4f}, {lat:.4f}) {day}: {type(exc).__name__}: {str(exc)[:160]}", flush=True)
        return None
    with ThreadPoolExecutor(3) as ex:
        got = list(ex.map(one, enumerate(wants)))
    print(f"{sum(g is not None for g in got)} of {len(wants)} have a photograph")
    shutil.rmtree(tmp, ignore_errors=True)
    return {g["key"]: g["years"] for g in got if g}


def main() -> None:
    slug, dry = sys.argv[1], "--dry" in sys.argv
    total = 0
    for key, years in (collect(slug) if "--collect" in sys.argv else used_keys(slug)).items():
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
