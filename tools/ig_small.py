"""Upload copies under 10 MB (the browser's limit) of the reels and stories: python tools/ig_small.py <slug> ...
Two passes of x264 at the bit rate that just fits, into <slug>/upload/; prints how close the copy is to the original (SSIM, 1 = the same)."""
import re
import subprocess
import sys
from pathlib import Path

LIMIT = 9.7e6
for slug in sys.argv[1:]:
    d = Path.home() / "Videos/yt-pipeline/instagram" / slug
    up = d / "upload"
    up.mkdir(exist_ok=True)
    for name in ("reel_mystery", "reel_number", "reel_zoom", "story"):
        src, out = d / f"{name}.mp4", up / f"{name}.mp4"
        if out.exists() and out.stat().st_mtime > src.stat().st_mtime:
            continue
        if src.stat().st_size < LIMIT:
            out.write_bytes(src.read_bytes())
            print(slug, name, "copied", f"{src.stat().st_size / 1e6:.1f} MB", flush=True)
            continue
        sec = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], capture_output=True, text=True, check=True).stdout)
        rate = int(LIMIT * 8 * 0.985 / sec - 128_000)
        log = str(up / f"pass_{name}")
        common = ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-c:v", "libx264", "-preset", "veryslow", "-b:v", str(rate), "-pix_fmt", "yuv420p", "-passlogfile", log]
        subprocess.run(common + ["-pass", "1", "-an", "-f", "null", "-"], check=True)
        subprocess.run(common + ["-pass", "2", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)], check=True)
        for f in up.glob(f"pass_{name}*"):
            f.unlink()
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-i", str(src), "-lavfi", "[0:v][1:v]ssim", "-f", "null", "-"], capture_output=True, text=True).stderr
        print(slug, name, f"{src.stat().st_size / 1e6:.1f} -> {out.stat().st_size / 1e6:.2f} MB, {rate / 1e6:.2f} Mbit/s, SSIM", re.findall(r"All:([\d.]+)", r)[-1], flush=True)
