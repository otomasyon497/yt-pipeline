"""Signature sound candidates for Ink & Orbit (numpy only, our own synthesis: no licence questions).

    %USERPROFILE%\\.yt-pipeline\\venv\\Scripts\\python.exe tools/sting_lab.py

Writes %USERPROFILE%\\Videos\\yt-pipeline\\channel\\sting_1.mp3 .. sting_3.mp3, each first alone and then under a
narration line (if build/eleven/texas-panhandle has the c01p08 paragraph) so the user hears it as in the video.
The chosen one moves into pipeline/sfx.py as sound("sting") and plays at the branded line of every hook (rule 16).
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000
ROOT = Path(__file__).resolve().parents[1]
OUT = Path.home() / "Videos" / "yt-pipeline" / "channel"


def env_adsr(n: int, a: float, d: float) -> np.ndarray:
    t = np.arange(n) / SR
    return np.minimum(1.0, t / a) * np.exp(-np.maximum(0.0, t - a) / d)


def bell(f: float, seconds: float, ratio: float = 1.4, index: float = 2.2, decay: float = 0.9) -> np.ndarray:
    """Soft FM bell: modulation fades faster than the tone, so it starts glassy and ends pure."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    mod = index * np.exp(-t / (decay * 0.35)) * np.sin(2 * np.pi * f * ratio * t)
    return np.sin(2 * np.pi * f * t + mod) * env_adsr(n, 0.004, decay)


def pluck(f: float, seconds: float, decay: float = 0.35) -> np.ndarray:
    n = int(seconds * SR)
    t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.08) \
        + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.04)
    return tone * env_adsr(n, 0.002, decay)


def pad(freqs: list[float], seconds: float, attack: float, decay: float) -> np.ndarray:
    n = int(seconds * SR)
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.7 * t)) for f in freqs)
    return x * env_adsr(n, attack, decay)


def noise_band(n: int, lo: float, hi: float, seed: int) -> np.ndarray:
    spec = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
    fr = np.fft.rfftfreq(n, 1 / SR)
    spec[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(spec, n)


def whoosh_in(seconds: float, seed: int) -> np.ndarray:
    n = int(seconds * SR)
    t = np.linspace(0, 1, n)
    x = noise_band(n, 300, 4500, seed)
    # brighter as it arrives: crossfade a low and a high band
    low = noise_band(n, 150, 900, seed + 1)
    y = (1 - t) * low / (np.abs(low).max() + 1e-9) + t * x / (np.abs(x).max() + 1e-9)
    return y * np.sin(0.5 * np.pi * t) ** 3


def reverb(x: np.ndarray, seconds: float, mix: float, seed: int) -> np.ndarray:
    n = int(seconds * SR)
    rng = np.random.default_rng(seed)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (seconds * SR / 6.0))
    ir[0] = 0
    m = len(x) + n
    wet = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir / np.abs(ir).sum() * 40, m), m)
    dry = np.concatenate([x, np.zeros(n)])
    return dry + mix * wet / (np.abs(wet).max() + 1e-9) * np.abs(x).max()


def place(total: np.ndarray, part: np.ndarray, at: float, gain: float) -> None:
    i = int(at * SR)
    seg = part[: len(total) - i]
    total[i:i + len(seg)] += gain * seg


def stereo(x: np.ndarray, seed: int) -> np.ndarray:
    """Slightly different reverbs left and right: width without phase tricks."""
    return np.stack([reverb(x, 1.4, 0.55, seed), reverb(x, 1.4, 0.55, seed + 50)], axis=1)


def candidate(k: int) -> np.ndarray:
    total = np.zeros(int(2.2 * SR))
    if k == 1:  # "Orbit chime": a short rise, then two bell notes a fifth apart (D5 -> A5)
        place(total, whoosh_in(0.55, 11), 0.0, 0.22)
        place(total, bell(587.33, 1.6), 0.5, 0.55)
        place(total, bell(880.0, 1.6), 0.72, 0.5)
        place(total, pad([146.83, 220.0], 1.6, 0.25, 0.6), 0.5, 0.18)
    elif k == 2:  # "Ink stroke": a pen-scratch, then a warm low chord and one high pluck
        n = int(0.32 * SR)
        scratch = noise_band(n, 2500, 9000, 21) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * np.arange(n) / SR)) \
            * np.sin(np.pi * np.arange(n) / n) ** 0.6
        place(total, scratch, 0.0, 0.16)
        place(total, pad([110.0, 164.81, 220.0], 1.7, 0.03, 0.55), 0.3, 0.32)
        place(total, pluck(659.26, 1.2, 0.45), 0.34, 0.42)
    else:  # "Map drum": a soft low thud, then three rising plucks (A major arpeggio)
        n = int(0.6 * SR)
        t = np.arange(n) / SR
        thud = np.sin(2 * np.pi * np.cumsum(55 + 65 * np.exp(-t / 0.05)) / SR) * env_adsr(n, 0.003, 0.18)
        place(total, thud, 0.0, 0.6)
        for i, f in enumerate((440.0, 554.37, 659.26)):
            place(total, pluck(f, 1.2, 0.4), 0.08 + 0.11 * i, 0.4)
    st = stereo(total, 100 + k)
    fade = int(0.25 * SR)
    st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return st / np.abs(st).max() * 0.7  # peak about -3 dBFS before the mix places it


def write_wav(p: Path, x: np.ndarray, sr: int = SR) -> None:
    pcm = np.clip(np.round(x * 32767), -32768, 32767).astype("<i2")
    with wave.open(str(p), "wb") as w:
        w.setnchannels(x.shape[1] if x.ndim == 2 else 1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def voice_line() -> np.ndarray | None:
    """The Texas branded line (c01p08) as the render plays it, resampled to 48 kHz stereo; None if not stored."""
    flac = ROOT / "episodes" / "texas-panhandle" / "voice" / "c01p08.flac"
    if not flac.exists():
        return None
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(flac), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    v = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768
    return np.stack([v, v], axis=1)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    v = voice_line()
    for k in (1, 2, 3):
        s = candidate(k)
        parts = [s, np.zeros((int(0.8 * SR), 2))]
        if v is not None:  # as in the video: the sting under the start of the branded line, ~-12 dB below the voice
            mix = np.zeros((max(len(v) + int(0.3 * SR), len(s)), 2))
            mix[: len(s)] += s * 10 ** (-12 / 20) * (np.abs(v).max() / 0.7)
            mix[int(0.3 * SR): int(0.3 * SR) + len(v)] += v
            parts.append(mix / max(1.0, np.abs(mix).max() / 0.9))
        wav = OUT / f"sting_{k}.wav"
        write_wav(wav, np.concatenate(parts))
        mp3 = wav.with_suffix(".mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-b:a", "192k", str(mp3)], check=True)
        wav.unlink()
        print(f"sting {k}: {mp3}")


if __name__ == "__main__":
    sys.exit(main())
