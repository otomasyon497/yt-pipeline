"""A finished video put together again from parts: a new opening, a paragraph left out, one shot exchanged (Michigan, 2026-12-25).

    venv python tools/recut.py episodes/<slug>/recut.json [--upto 65] [--4k] [--out x.mp4]

recut.json: {"parts": [{"video": "build/<slug>-open/video.mp4", "audio": "build/<slug>-open/audio_new.m4a", "from": 0, "to": 921},
                       {"video": "@final", "from": 2063, "to": null, "fade": 0.2, "curve": "linear"}, ...], "final": "<slug>/<slug>.mp4"}
Frames are at 24 fps, "to" not included. "@final" is the finished 1080p file in ~/Videos/yt-pipeline. "fade": seconds the sound of two
parts overlaps at the joint before this part: "linear" when the same music runs on in phase, "power" (default) when not.
"lead": frames by which the sound of a part comes in before its picture (the joint of the sound lies in a pause, the picture's in a cut).
"voice": [a, b] on a part takes its picture as given but the sound from "@final" frames a-b (an exchanged shot under the old sound).
Everything is decoded once and encoded once; the sound is joined in numpy, sample exact.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
VIDEOS = Path.home() / "Videos" / "yt-pipeline"
FPS, SR = 24, 48000


def sound(path: Path, a: float, b: float) -> np.ndarray:
    """Seconds a-b of a file's sound (silence where it has none)."""
    lead = max(0.0, -a)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-ss", f"{max(0.0, a):.6f}", "-t", f"{b - max(0.0, a):.6f}", "-vn", "-ar", str(SR), "-ac", "2",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2)
    n = round((b - a) * SR)
    out = np.zeros((n, 2), np.float32)
    k = round(lead * SR)
    m = min(len(x), n - k)
    out[k:k + m] = x[:m]
    return out


def texts(parts: list[dict], final: Path, out: Path) -> None:
    """Captions, chapter times and a merged timeline (words, chapters) of the new file, from the timelines of its parts."""
    sys.path.insert(0, str(ROOT / "pipeline"))
    import captions
    load = lambda path: json.loads(path.read_text(encoding="utf-8"))
    whole = load(final.with_name("timeline.json"))
    line = lambda p, own: whole if p["video"] == final or not own else load(p["video"].with_name("timeline.json"))
    words, chapters = [], []
    for k, p in enumerate(parts):
        first = p.get("voice", [p["from"]])[0]
        begin = p["at"] - (p.get("lead", 0) if k else 0)
        end = parts[k + 1]["at"] - parts[k + 1].get("lead", 0) if k + 1 < len(parts) else p["at"] + p["to"] - p["from"]
        shift = p["at"] - first
        words += [{**w, "start": round(w["start"] + shift), "end": round(w["end"] + shift)} for w in line(p, "voice" not in p)["words"] if begin <= w["start"] + shift < end]
        if "voice" in p and p["video"] != final:
            continue  # an exchanged shot: no chapter of its own
        t = line(p, True)["chapters"]
        chapters += [{"title": c["title"], "startFrame": c["startFrame"] + p["at"] - p["from"]} for c in t if p["from"] <= c["startFrame"] < p["to"]]
    seen, chapters = set(), [c for c in sorted(chapters, key=lambda c: c["startFrame"])]
    chapters = [c for c in chapters if not (c["title"] in seen or seen.add(c["title"]))]
    out.with_name("captions.en.srt").write_text(captions.srt_from_words(words, FPS), encoding="utf-8")
    total = parts[-1]["at"] + parts[-1]["to"] - parts[-1]["from"]
    out.with_name("timeline.json").write_text(json.dumps({"fps": FPS, "totalFrames": total, "words": words, "chapters": chapters, "parts": [{**p, "video": str(p["video"].name), "audio": None} for p in parts]}), encoding="utf-8")
    print("\n".join(f"{c['startFrame'] // FPS // 60:02d}:{c['startFrame'] // FPS % 60:02d} {c['title']}" for c in chapters))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--upto", type=float, help="only the first seconds (a sample to watch)")
    ap.add_argument("--4k", dest="big", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--texts", action="store_true", help="only captions.en.srt, timeline.json and the chapter times, beside the video")
    a = ap.parse_args()
    spec = json.loads((ROOT / a.spec).read_text(encoding="utf-8"))
    final = VIDEOS / spec["final"]
    parts, at = [], 0
    for p in spec["parts"]:
        video = final if p["video"] == "@final" else ROOT / p["video"]
        to = p["to"] or int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(video)],
                                           capture_output=True, text=True, check=True).stdout.strip().strip(","))
        if a.upto and at + to - p["from"] > a.upto * FPS:
            to = p["from"] + round(a.upto * FPS) - at
        parts.append({**p, "video": video, "to": to, "at": at, "audio": final if "voice" in p or p["video"] == "@final" else ROOT / p.get("audio", p["video"])})
        at += to - p["from"]
        if a.upto and at >= a.upto * FPS:
            break
    total = at
    out = Path(a.out) if a.out else VIDEOS / Path(spec["final"]).parent / "yeni" / (Path(spec["final"]).stem + ("_4k" if a.big else "") + ".mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    if a.texts:
        texts(parts, final, out)
        return
    track = np.zeros((round(total / FPS * SR), 2), np.float32)
    for k, p in enumerate(parts):
        first = p.get("voice", [p["from"]])[0]
        begin = p["at"] - (p.get("lead", 0) if k else 0)  # where this part's sound starts and ends in the new video
        end = parts[k + 1]["at"] - parts[k + 1].get("lead", 0) if k + 1 < len(parts) else p["at"] + p["to"] - p["from"]
        first, last = first + begin - p["at"], first + end - p["at"]
        before = p.get("fade", 0.12) / 2 if k else 0.0
        after = parts[k + 1].get("fade", 0.12) / 2 if k + 1 < len(parts) else 0.0
        x = sound(p["audio"], first / FPS - before, last / FPS + after)
        for side, half, rule in ((0, before, p.get("curve", "power")), (1, after, parts[k + 1].get("curve", "power") if k + 1 < len(parts) else "")):
            n = round(2 * half * SR)
            if n:
                ramp = np.linspace(0, 1, n, dtype=np.float32)
                ramp = (ramp if rule == "linear" else np.sin(ramp * np.pi / 2))[:, None]
                if side:
                    x[-n:] *= ramp[::-1]
                else:
                    x[:n] *= ramp
        i0 = round((begin / FPS - before) * SR)
        x = x[:len(track) - i0]
        track[i0:i0 + len(x)] += x
    if a.upto:
        n = round(1.0 * SR)
        track[-n:] *= np.linspace(1, 0, n, dtype=np.float32)[:, None]
    wav = out.with_suffix(".tmp.wav")
    sf.write(wav, np.clip(track, -1, 1), SR, subtype="PCM_24")
    cmd, graph = ["ffmpeg", "-y", "-loglevel", "error"], []
    for k, p in enumerate(parts):
        early = max(0, p["from"] - 48)  # decode from a little before the cut only
        cmd += ["-ss", f"{early / FPS:.6f}", "-i", str(p["video"])]
        graph.append(f"[{k}:v]trim=start_frame={p['from'] - early}:end_frame={p['to'] - early},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v{k}]")
    tail = "scale=3840:2160:flags=lanczos" if a.big else "null"
    graph.append("".join(f"[v{k}]" for k in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=0,fps={FPS},{tail}[v]")
    code = ["-c:v", "hevc_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "19", "-b:v", "0", "-tag:v", "hvc1"] if a.big else (["-c:v", "libx264", "-preset", "medium", "-crf", "16"] if total < 3000 else ["-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "15", "-b:v", "0", "-bf", "2"])
    subprocess.run([*cmd, "-i", str(wav), "-filter_complex", ";".join(graph), "-map", "[v]", "-map", f"{len(parts)}:a", *code, "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(out)], check=True)
    wav.unlink()
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout.strip().strip(","))
    print(f"{out}: {n} frames ({'as planned' if n == total else f'PLANNED {total}'}), {n / FPS / 60:.2f} min; joints at " + ", ".join(f"{p['at'] / FPS:.2f}" for p in parts[1:]))


if __name__ == "__main__":
    main()
