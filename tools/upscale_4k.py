"""Upscale an audited 1080p render to 4K for upload (course test, 2026-12-07: TV is a third of our watch time, and
YouTube gives 4K uploads a better codec and bitrate even for viewers who watch at 1080p).

    python tools/upscale_4k.py <slug> [--seconds 20]

Reads %USERPROFILE%\\Videos\\yt-pipeline\\<slug>\\<slug>.mp4 (the file tools/frame_audit.py approved), writes
<slug>_4k.mp4 next to it: Lanczos scale to 3840x2160 on the CPU, HEVC on the GPU (NVENC, RTX 2050), ~40 Mbps VBR as
YouTube recommends for 4K SDR at 24-30 fps, audio copied bit for bit. Nothing in the picture changes, so the audit
carries over: audit/upscale.json records both fingerprints and tools/yt_upload.py accepts the 4K file only when its
source is the approved render. --seconds N makes a short test clip (<slug>_4k_test.mp4) without the record.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from video_fingerprint import fingerprint  # noqa: E402

VIDEOS = Path.home() / "Videos" / "yt-pipeline"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--seconds", type=float, default=0)
    a = ap.parse_args()
    folder = VIDEOS / a.slug
    src = folder / f"{a.slug}.mp4"
    if not src.exists():
        raise SystemExit(f"{src} not found")
    test = a.seconds > 0
    out = folder / (f"{a.slug}_4k_test.mp4" if test else f"{a.slug}_4k.mp4")
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostats", "-y", "-i", str(src)]
    if test:
        cmd += ["-t", str(a.seconds)]
    cmd += ["-vf", "scale=3840:2160:flags=lanczos,format=yuv420p",
            "-c:v", "hevc_nvenc", "-preset", "p6", "-tune", "hq", "-rc", "vbr", "-cq", "19",
            "-b:v", "40M", "-maxrate", "60M", "-bufsize", "80M", "-tag:v", "hvc1",
            "-c:a", "copy", "-movflags", "+faststart", str(out)]
    t0 = time.time()
    subprocess.run(cmd, check=True)
    mb = out.stat().st_size / 1e6
    print(f"4k: {out} ({mb:.0f} MB, {time.time() - t0:.0f} s)")
    if not test:
        rec = {"source": fingerprint(src), "out": fingerprint(out), "file": out.name}
        (folder / "audit").mkdir(exist_ok=True)
        (folder / "audit" / "upscale.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
        print("audit/upscale.json written: yt_upload.py accepts this file because its source is the audited render")
    return 0


if __name__ == "__main__":
    sys.exit(main())
