"""New paragraphs out of recordings that exist: whole sentences moved or left out, no credits (Michigan's new opening, 2026-12-25).

    venv python tools/voice_recut.py <slug>        # reads episodes/<slug>/voice_recut.json, writes episodes/<slug>/voice/

voice_recut.json: {"c01p01": [["upper-peninsula", "c03p03", 0, 24]], "c01p02": [[..., first word, last word], [...]], "gap": 0.34}
Every piece is [episode, paragraph, first word, last word] (word numbers of that recording, both kept). A cut lies in the quietest
10 ms between two words; a paragraph that is not listed keeps its recording; pieces inside one paragraph are joined with `gap` seconds of silence, like a full stop of this voice.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]


def quiet(x: np.ndarray, rate: int, a: float, b: float) -> int:
    """Sample of the quietest 10 ms between two times."""
    n = rate // 100
    i0, i1 = max(0, int(a * rate)), min(len(x) - n, int(b * rate))
    if i1 <= i0:
        return max(0, min(len(x), i0))
    e = [float(np.mean(x[i:i + n].astype(np.float64) ** 2)) for i in range(i0, i1 + 1, n // 2)]
    return i0 + int(np.argmin(e)) * (n // 2) + n // 2


def piece(slug: str, pid: str, first: int, last: int) -> tuple[np.ndarray, list, int]:
    folder = ROOT / "episodes" / slug / "voice"
    x, rate = sf.read(folder / f"{pid}.flac", dtype="int16")
    words = json.loads((folder / f"{pid}.json").read_text(encoding="utf-8"))["words"]
    a = 0 if first == 0 else quiet(x, rate, words[first - 1][2], words[first][1])
    b = len(x) if last == len(words) - 1 else quiet(x, rate, words[last][2], words[last + 1][1])
    y = x[a:b].astype(np.float32)
    n = int(0.008 * rate)
    y[:n] *= np.linspace(0, 1, n)
    y[-n:] *= np.linspace(1, 0, n)
    return y.astype(np.int16), [[w, s - a / rate, e - a / rate] for w, s, e in words[first:last + 1]], rate


def main(slug: str) -> None:
    folder = ROOT / "episodes" / slug
    spec = json.loads((folder / "voice_recut.json").read_text(encoding="utf-8"))
    gap = spec.pop("gap", 0.34)
    script = json.loads((folder / "script.json").read_text(encoding="utf-8"))
    (folder / "voice").mkdir(exist_ok=True)
    for c, ch in enumerate(script["chapters"], 1):
        for p, para in enumerate(ch["paragraphs"], 1):
            pid = f"c{c:02d}p{p:02d}"
            if pid not in spec:  # its recording stays as it is
                continue
            sound, words, at = [], [], 0.0
            for k, src in enumerate(spec[pid]):
                y, ws, rate = piece(*src)
                if k:
                    sound.append(np.zeros(int(gap * rate), np.int16))
                    at += gap
                sound.append(y)
                words += [[w, max(0.0, s) + at, e + at] for w, s, e in ws]
                at += len(y) / rate
            sf.write(folder / "voice" / f"{pid}.flac", np.concatenate(sound), rate)
            meta = {"text": para["text"], "text_hash": hashlib.sha1(para["text"].encode()).hexdigest()[:16], "words": words, "recut": spec[pid], "seconds": round(at, 2)}
            (folder / "voice" / f"{pid}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
            said, written = len(words), len(para["text"].split())
            print(f"{pid}: {at:5.2f} s, {said} words ({written} written)  {para['text'][:70]}")


if __name__ == "__main__":
    main(sys.argv[1])
