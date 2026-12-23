"""Prepare a local test clip and measure its close satellite views exactly as the render does, before the render.

    venv python tools/local_sharp.py <test slug>            prepare all maps, draw the stops, measure them
    venv python tools/local_sharp.py <test slug> --ready    the maps are prepared already: only draw and measure

The test clip is a copy of the episode's script without its photo shots ("test_clip": true, see docs/script-rules.md).
One test clip at a time: they share remotion/public/media. Exit code 1 = the render would stop at this check.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        print(__doc__)
        return 2
    slug = sys.argv[1]
    build = ROOT / "build" / slug
    stops = build / "mapcheck"

    def step(*command: str, where: Path = ROOT) -> None:
        if subprocess.run(command, cwd=where).returncode:
            raise SystemExit(f"stopped at: {' '.join(command[:4])[:120]}")

    if "--ready" not in sys.argv[2:]:
        step(sys.executable, "pipeline/run.py", "prepare", slug)
    step(sys.executable, "pipeline/run.py", "mapcheck", slug)
    for old in stops.glob("frame_*.jpg"):
        old.unlink()
    frames = (build / "mapcheck_frames.txt").read_text(encoding="utf-8").strip()
    if frames:
        step(shutil.which("node") or "node", "stills.mjs", str(build / "timeline.json"), str(stops), frames, where=ROOT / "remotion")
    done = subprocess.run([sys.executable, "tools/map_sharpness.py", str(build / "mapcheck.json"), str(stops)], cwd=ROOT).returncode
    print("sharpness check:", "OK" if done == 0 else "the render would stop here")
    return 1 if done else 0


if __name__ == "__main__":
    raise SystemExit(main())
