"""Make one Landsat compare image on the PC and store it in assets/landsat/ for the render.

Planetary Computer refused SAS tokens to GitHub's runners on 2026-12-06 while the PC got them. When a render stops
with "landsat: download failed; make it on the PC: python tools/landsat_fetch.py X0 Y0 X1 Y1 WIDTH WHEN", run that
line here (venv python), commit assets/landsat/ and re-run the render: pipeline/landsat.py looks there first.

    %USERPROFILE%\\.yt-pipeline\\venv\\Scripts\\python.exe tools/landsat_fetch.py 0.21 0.39 0.22 0.40 2880 1986-08-17
"""
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))

import landsat  # noqa: E402
from config import CACHE_DIR  # noqa: E402


def main(argv: list[str]) -> int:
    if len(argv) != 6:
        print(__doc__)
        return 2
    x0, y0, x1, y1 = (float(a) for a in argv[:4])
    width, when = int(argv[4]), argv[5]
    with tempfile.TemporaryDirectory() as tmp:
        r = landsat.mosaic((x0, y0, x1, y1), width, Path(tmp) / "probe.webp", when)
    if r is None:
        print(f"no usable Landsat day for {when}: pick another date in build_script.py")
        return 1
    key = landsat.cache_key(x0, y0, x1, y1, width, when)
    landsat.STORE.mkdir(parents=True, exist_ok=True)
    for ext in (".png", ".json"):
        shutil.copyfile(CACHE_DIR / "landsat" / f"{key}{ext}", landsat.STORE / f"{key}{ext}")
    size = (landsat.STORE / f"{key}.png").stat().st_size / 1e6
    print(f"stored assets/landsat/{key}.png ({size:.1f} MB, {r['dates'][0]}): commit it, then re-run the render")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
