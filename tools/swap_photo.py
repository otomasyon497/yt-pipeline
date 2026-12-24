"""Swap ONE photograph in a finished render without rendering the episode again (the Mojave video showed a rock of the Golden Gate as Needles,
found after the upload, 2026-12-24). Only the shot's own frames are drawn, on this PC with the real Remotion code; the cross-fades into
and out of its neighbours are kept; every other frame and the sound stay as the user approved them.

    venv python tools/swap_photo.py <slug> <shot id> "File:Old.jpg" "File:New.jpg" "On-screen words" [--crop l,t,r,b] [--restore]

Reads %USERPROFILE%\\Videos\\yt-pipeline\\<slug>\\<slug>.mp4 and timeline.json, writes <slug>_swap.mp4 + timeline_swap.json + swap_sheet.jpg next to them.
Look at the sheet; after the user's yes `python tools/swap_use.py <slug> "note"` puts the new files in place (the old ones are kept), change script.json / shots.py too, and
make the 4K file again (tools/upscale_4k.py). --restore: Shot.photo_restore, for a soft old scan. The frames of the old picture are kept for a second run.
"""
import argparse
import copy
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import commons  # noqa: E402

ap = argparse.ArgumentParser()
for x in ("slug", "shot", "old", "new", "words"):
    ap.add_argument(x)
ap.add_argument("--crop")
ap.add_argument("--restore", action="store_true")
a = ap.parse_args()
folder = Path.home() / "Videos/yt-pipeline" / a.slug
master, work = folder / f"{a.slug}.mp4", ROOT / "build/swap" / f"{a.slug}_{a.shot}"
whole = json.loads((folder / "timeline.json").read_text(encoding="utf-8"))
raw = json.loads((ROOT / "episodes" / a.slug / "script.json").read_text(encoding="utf-8"))
i = next(n for n, s in enumerate(whole["shots"]) if s["id"] == a.shot)
shot, after = whole["shots"][i], whole["shots"][i + 1]
first, last, tin = shot["startFrame"], shot["startFrame"] + shot["durationFrames"] - 1, max(1, shot["transitionIn"])
fade_in, fade_out = range(first, first + tin), range(after["startFrame"], last + 1)
if shot["visual"] != "photo":
    raise SystemExit(f"{a.shot} is a {shot['visual']}, not a photo")


def draw(name: str, ref: str, words: str, look: dict, frames) -> tuple[Path, dict]:
    """The photo shot alone, fully opaque, as PNG frames."""
    pub, out = work / name / "public", work / name / "frames"
    if name == "old" and all((out / f"frame_{f:05d}.png").exists() for f in frames):
        return out, shot
    shutil.rmtree(work / name, ignore_errors=True)
    (pub / "media").mkdir(parents=True)
    shutil.copytree(ROOT / "remotion/public/brand", pub / "brand")
    path, credit = commons.fetch(ref)
    s = copy.deepcopy(shot)
    s["photoFit"] = commons.prepare(path, pub / "media" / s["media"], pub / "media" / s["media"].replace(".jpg", "_bg.jpg"), ref, strict=False,
                                    **commons.options(look, raw.get("photo_upscale", False)))
    s["photoSize"] = list(Image.open(pub / "media" / s["media"]).size)
    s["onScreenText"] = words
    s["texts"] = [{**t, "text": words} if not t.get("kind") else t for t in s["texts"]]
    f = work / name / "timeline.json"
    f.write_text(json.dumps({**whole, "shots": [s], "words": [], "chapters": []}), encoding="utf-8")
    subprocess.run(["node", "stills.mjs", str(f), str(out), ",".join(map(str, frames)), str(pub)], cwd=ROOT / "remotion", check=True,
                   env={**os.environ, "STILL_FORMAT": "png"}, stdout=subprocess.DEVNULL)
    print(f"{name}: {len(list(out.glob('*.png')))} frames, {s['photoFit']} {s['photoSize']}, {credit}", flush=True)
    return out, s


load = lambda d, f: np.asarray(Image.open(d / f"frame_{f:05d}.png").convert("RGB")).astype(np.float32)
crop = tuple(map(float, a.crop.split(","))) if a.crop else None
probe = (first + last) // 2
old, _ = draw("old", a.old, shot["onScreenText"], {}, sorted({*fade_in, *fade_out, probe}))
new, new_shot = draw("new", a.new, a.words, {"photo_crop": crop, "photo_restore": a.restore}, range(first, last + 1))
was, seg = work / "was", work / "seg"
for d in (was, seg):
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
subprocess.run(["ffmpeg", "-v", "error", "-i", str(master), "-vf", f"select=between(n\\,{first}\\,{last})", "-fps_mode", "passthrough", "-start_number", str(first),
                str(was / "frame_%05d.png")], check=True)
off = np.abs(load(old, probe) - load(was, probe)).mean()
print(f"the old picture drawn here against the render: {off:.2f} of 255 apart on average (under 3 = same look)", flush=True)
if off > 3:
    raise SystemExit("this PC draws the shot differently from the render: do not splice")
for f in range(first, last + 1):
    if f in fade_out:
        q = (f - after["startFrame"]) / max(1, after["transitionIn"])
        im = load(was, f) + (load(new, f) - load(old, f)) * (1 - q)
    elif f in fade_in:
        im = load(was, f) + (load(new, f) - load(old, f)) * ((f - first) / tin)
    else:
        im = load(new, f)
    Image.fromarray(np.clip(im + 0.5, 0, 255).astype(np.uint8)).save(seg / f"frame_{f:05d}.png", compress_level=1)
out = folder / f"{a.slug}_swap.mp4"
fps = whole["fps"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(master), "-framerate", str(fps), "-start_number", str(first), "-i", str(seg / "frame_%05d.png"), "-filter_complex",
                f"[1:v]setpts=PTS+{first}/{fps}/TB[s];[0:v][s]overlay=eof_action=pass:enable='between(n,{first},{last})'[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264",
                "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
whole["shots"][i] = new_shot
(folder / "timeline_swap.json").write_text(json.dumps(whole), encoding="utf-8")
picks = [first - 1, first + tin // 2, first + 2 * tin, probe, fade_out[0] - 1, fade_out[len(fade_out) // 2], last + 1, last + 40]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-vf", "select=" + "+".join(f"eq(n\\,{p})" for p in picks) + ",scale=640:-1,tile=4x2", "-frames:v", "1",
                str(folder / "swap_sheet.jpg")], check=True)
count = lambda p: subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip()
print(f"{out} ({out.stat().st_size / 1e6:.0f} MB), frames {count(master)} -> {count(out)}; frames {picks} on {folder / 'swap_sheet.jpg'}")
