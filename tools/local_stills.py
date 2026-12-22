"""Stills of a silent test clip on the PC, without a voice and without GitHub: the narration's timing is guessed (2.9 words a
second), everything else is the real pipeline (pictures, maps, Remotion).

    venv python tools/local_stills.py <slug> 0:3,2:1.5     shot 0 at 3 s, shot 2 at 1.5 s after its start
    venv python tools/local_stills.py <slug> list          the shots with their times
    ... --keep                                             use the last prepare again (only Remotion code changed)

Only for scripts with "test_clip": true: prepare() empties build/<slug>. Writes build/<slug>/stills/.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402

RATE = 2.9  # words per second


def main(slug: str, what: str, keep: bool) -> None:
    raw = json.loads((ROOT / "episodes" / slug / "script.json").read_text(encoding="utf-8"))
    if not raw.get("test_clip"):
        raise SystemExit("only for test clips (\"test_clip\": true in script.json)")
    timeline = ROOT / "build" / slug / "timeline.json"
    if not keep:
        import run

        def synth(text, voice, out_wav, speed=1.0):
            seconds = len(text.split()) / RATE + 0.3
            sf.write(out_wav, np.zeros(int(24000 * seconds), np.float32), 24000)
            return seconds, None, ""

        def timings(wav, text, tts_words=None):
            return [{"t": w, "s": 0.1 + k / RATE, "e": 0.1 + (k + 0.9) / RATE} for k, w in enumerate(text.split())], "guessed"

        run.tts.synth, run.captions.word_timings = synth, timings
        run.prepare(slug)
    t = json.loads(timeline.read_text(encoding="utf-8"))
    for k, s in enumerate(t["shots"]):
        print(f"  shot {k}: {s['visual']:8s} {s['startFrame'] / t['fps']:6.1f} s, {s['durationFrames'] / t['fps']:4.1f} s long")
    if what == "list":
        return
    frames = []
    for part in what.split(","):
        k, sec = part.split(":")
        s = t["shots"][int(k)]
        frames.append(str(s["startFrame"] + min(s["durationFrames"] - 1, round(float(sec) * t["fps"]))))
    out = ROOT / "build" / slug / "stills"
    subprocess.run(["node", "stills.mjs", str(timeline), str(out), ",".join(frames)], cwd=ROOT / "remotion", check=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--keep"]
    main(args[0], args[1] if len(args) > 1 else "list", "--keep" in sys.argv)
