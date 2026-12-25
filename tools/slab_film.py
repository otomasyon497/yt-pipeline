"""A region rises out of the map and shows what is in it: the first seconds of a video as a moving cover (Michigan, 2026-12-25).

    venv python tools/slab_film.py <slug> <spec.json> [--frame 0.0 --frame 2.4]     # stills to look at, or without --frame the film

The spec is a slab cover's (tools/cover_pro.py) plus "from" (the tilt at the start), "seconds" and "rise" [start, end] in seconds.
Writes episodes/<slug>/media/<spec name>.mp4 (1920x1080, 24 fps) with <spec name>.json and its sound <spec name>.flac beside it, for a shot
{"type": "film", "film": "repo:episodes/<slug>/media/<spec name>.mp4"}. The words stand still while the map moves.
"""
import argparse
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cover_pro as cp  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FPS, SIZE = 24, (1920, 1080)
STATE = {}


def ease(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def overlay(spec: dict) -> tuple[np.ndarray, np.ndarray]:
    """The words as colour and cover (0-1), found by drawing them once on black and once on white."""
    both = []
    for shade in (0, 255):
        img = Image.new("RGB", (cp.W * cp.SS, cp.H * cp.SS), (shade,) * 3)
        if spec.get("words"):
            cp.words(img, spec)
        both.append(np.asarray(img.resize(SIZE, Image.LANCZOS), np.float32))
    cover = np.clip(1 - (both[1] - both[0]).mean(-1, keepdims=True) / 255, 0, 1)
    return both[0], cover


def begin(spec: dict, ground: dict, over: tuple) -> None:
    STATE.update(spec=spec, ground=ground, over=over)


def frame(n: int) -> bytes:
    spec, t = STATE["spec"], n / FPS
    a, b = spec["rise"]
    u = ease((t - a) / (b - a))
    late = max(0.0, t - b) / 1.0  # afterwards the camera goes on closing in, slowly
    end, start = spec["tilt"], spec["from"]
    mix = lambda key, fall: (1 - u) * np.array(start.get(key, fall), float) + u * np.array(end.get(key, fall), float)
    tilt = {"turn": float(mix("turn", 0)), "squeeze": float(mix("squeeze", 0.72)), "scale": float(mix("scale", 1.0)) * (1 + 0.012 * late + 0.010 * t),
            "at": tuple(mix("at", (0.5, 0.5))), "lift": end.get("lift", 120)}
    low = spec.get("low", 0.10)
    fire = 0.55 + 0.45 * u + 0.07 * math.sin(t * 5.2)
    img = cp.finish(cp.slab(STATE["ground"], tilt, low + (1 - low) * u, fire), spec.get("vignette", 0.45)).resize(SIZE, Image.LANCZOS)
    colour, cover = STATE["over"]
    return np.clip(np.asarray(img, np.float32) * (1 - cover) + colour, 0, 255).astype(np.uint8).tobytes()


def rumble(spec: dict, rate: int = 48000) -> np.ndarray:
    """The sound of the block coming out of the ground: a deep rumble that swells while it rises, stops with a soft thud, and dies away."""
    n = round(spec["seconds"] * rate)
    t = np.arange(n) / rate
    a, b = spec["rise"]
    rng = np.random.default_rng(7)
    spectrum = np.fft.rfft(rng.normal(0, 1, (2, n)))
    f = np.fft.rfftfreq(n, 1 / rate)
    low = np.fft.irfft(spectrum * np.exp(-0.5 * (np.log2(np.maximum(f, 1) / 62) / 0.75) ** 2), n)
    grit = np.fft.irfft(spectrum[::-1] * np.exp(-0.5 * (np.log2(np.maximum(f, 1) / 420) / 0.9) ** 2), n)
    low, grit = low / np.abs(low).max(), grit / np.abs(grit).max()
    swell = np.clip((t + 0.12) / 0.35, 0, 1) * (0.45 + 0.55 * np.clip((t - a) / (b - a), 0, 1) ** 1.5) * np.where(t < b, 1, np.exp(-(t - b) / 0.28))
    shake = 0.75 + 0.25 * np.sin(2 * math.pi * 9.0 * t + 2 * np.sin(2 * math.pi * 1.7 * t))
    thud = np.where(t >= b - 0.05, np.sin(2 * math.pi * 48 * (t - b) * (1 + 0.5 * np.exp(-np.maximum(t - b, 0) / 0.05))) * np.exp(-np.maximum(t - b + 0.05, 0) / 0.22), 0)
    x = (low * 0.9 + grit * 0.16) * swell * shake + thud * 0.8
    x[:, -rate // 5:] *= np.linspace(1, 0, rate // 5)
    return (x / np.abs(x).max() * 0.7).T.astype(np.float32)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("spec")
    ap.add_argument("--frame", type=float, action="append", help="a still at this second, for a look before the film")
    ap.add_argument("--out", help="folder for the stills")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--sound", action="store_true", help="only its sound (<spec name>.flac)")
    a = ap.parse_args()
    path = ROOT / "episodes" / a.slug / a.spec
    spec = json.loads(path.read_text(encoding="utf-8"))
    sf.write(ROOT / "episodes" / a.slug / "media" / f"{path.stem}.flac", rumble(spec), 48000)
    if a.sound:
        return
    ground, over = cp.scene(a.slug, spec), overlay(spec)
    if a.frame:
        begin(spec, ground, over)
        for t in a.frame:
            out = Path(a.out or ".") / f"{path.stem}_{t:.2f}.jpg"
            Image.frombytes("RGB", SIZE, frame(round(t * FPS))).save(out, quality=90)
            print(out)
        return
    out = ROOT / "episodes" / a.slug / "media" / f"{path.stem}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    count = round(spec["seconds"] * FPS)
    ff = subprocess.Popen([os.environ.get("FFMPEG", "ffmpeg"), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % SIZE, "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "13", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-vf", "scale=out_color_matrix=bt709", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(a.workers, initializer=begin, initargs=(spec, ground, over)) as pool:
        for data in pool.map(frame, range(count)):
            ff.stdin.write(data)
    ff.stdin.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
    out.with_suffix(".json").write_text(json.dumps({"licence": "Public domain", "credit": "Relief: AWS Terrain Tiles; colours: NASA Blue Marble; drawn by Ink & Orbit"}), encoding="utf-8")
    print(f"film: {out} ({out.stat().st_size // 1024} KB, {count} frames)")


if __name__ == "__main__":
    main()
