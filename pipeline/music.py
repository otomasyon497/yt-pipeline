"""Procedural background music per chapter (generator: tools/music_lab.py, numpy only).

Each chapter gets a bed in its mood (calm / curious / tension) that overlaps the next one by CROSSFADE
seconds; music_lab's master already fades every bed in and out, so the overlaps play as crossfades.
No samples are used, so there are no licence terms and nothing for Content ID to match.
"""
import importlib.util
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

from config import ROOT

CROSSFADE = 4.0  # seconds two chapter beds overlap: as long as music_lab's 4 s fade-out (2.0 left a ~9 dB hole at every chapter start, Texas 1:07, 2026-12-10)
BED_UNDER_VOICE_DB = 10.0  # bed loudness below the narration (sidechain ducking takes ~9 dB more while speaking)


@lru_cache(maxsize=1)
def _lab():
    spec = importlib.util.spec_from_file_location("music_lab", ROOT / "tools" / "music_lab.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses look the module up while the file executes
    spec.loader.exec_module(mod)
    return mod


def build(chapters: list[tuple[float, str]], total_sec: float, out_wav: Path, seed: int) -> None:
    """chapters: (start second, mood) in order. Writes one stereo 48 kHz bed for the whole video."""
    lab = _lab()
    sr = lab.SR
    track = np.zeros((2, int(total_sec * sr) + 1))
    for i, (start, mood) in enumerate(chapters):
        end = chapters[i + 1][0] if i + 1 < len(chapters) else total_sec
        a, b = max(0.0, start - CROSSFADE / 2), min(total_sec, end + CROSSFADE / 2)
        if b - a < 4.0:
            continue
        bed = lab.render(mood, b - a, seed + i)
        i0 = int(a * sr)
        n = min(bed.shape[1], track.shape[1] - i0)
        track[:, i0:i0 + n] += bed[:, :n]
        print(f"  music: chapter {i + 1} '{mood}' {b - a:.1f}s")
    peak = np.max(np.abs(track))
    if peak > 0.95:
        track *= 0.95 / peak
    sf.write(out_wav, track.T.astype(np.float32), sr, subtype="PCM_16")


LIBRARY = ROOT / "music" / "library"  # <mood>/*.mp3|ogg|flac|wav: YouTube Audio Library tracks (decrypted on the runner)
LIB_EXT = {".mp3", ".ogg", ".flac", ".wav"}  # mp3 = the Audio Library download; soundfile reads it (libsndfile >= 1.1)


BED_RMS_DB = -18.0  # every library bed starts from the same level (their own means differ by up to 5 dB)


def _body(y: np.ndarray, sr: int) -> np.ndarray:
    """The track without its quiet opening and ending. 7 of our 9 library tracks open with 9-30 s far below their own
    level, so the music vanished at every chapter change and for the first 17 s of the video (Salton Sea 15:00, user
    2026-12-22). Starts where 4 s in a row reach 6 dB under the track's mean, ends where they last reach 10 dB under it."""
    n = y.shape[1] // sr
    if n < 40:
        return y
    p = np.array([np.mean(y[:, k * sr:(k + 1) * sr] ** 2) for k in range(n)]) + 1e-12
    four = 10 * np.log10(np.convolve(p, np.ones(4) / 4, "valid") / p.mean())
    start = next((k for k, v in enumerate(four[:60]) if v >= -6.0), 0)
    end = max((k + 4 for k, v in enumerate(four) if v >= -10.0), default=n)
    return y[:, start * sr:end * sr] if end - start >= 30 else y


def _ride(y: np.ndarray, sr: int) -> np.ndarray:
    """Slow level riding (8-s window, at most +10 / -4 dB): ambient tracks swell and sink by 10-16 dB, and a bed that lies
    10 dB under the voice is gone in every trough. No pumping: the gain moves over seconds."""
    n = y.shape[1] // sr
    p = np.array([np.mean(y[:, k * sr:(k + 1) * sr] ** 2) for k in range(n)]) + 1e-12
    pad = np.pad(p, 4, mode="edge")
    level = 10 * np.log10(np.convolve(pad, np.ones(8) / 8, "same")[4:4 + n])
    gain = np.clip(BED_RMS_DB - level, -4.0, 10.0)
    return y * 10 ** (np.interp(np.arange(y.shape[1]) / sr, np.arange(n) + 0.5, gain) / 20)


REST_UNDER = 10.0  # dB under the bed's own mean: a rest of the track ...
REST_SEC = (0.2, 2.0)  # ... that lasts this long
REST_ECHO = 6.0  # dB under the mean: how loud the echo starts that fills it


def _rests(y: np.ndarray, sr: int) -> np.ndarray:
    """Short rests of the track ring out instead of falling silent. A half-second stop is fine in a song, but under the
    narrator the bed is lowered by some 20 dB more, and where both pause the film goes dead for a moment (West Virginia
    1:02.5, -55 dB, 2026-12-26). The 1.2 s before the rest are given a room's echo, which fills it up to the next note."""
    h = sr // 20
    n = y.shape[1] // h
    level = 10 * np.log10(np.mean(y[:, :n * h].reshape(2, n, h) ** 2, axis=(0, 2)) + 1e-12)
    mean = 10 * np.log10(np.mean(y ** 2) + 1e-12)
    low = np.concatenate([[False], level < mean - REST_UNDER, [False]])
    edges = np.flatnonzero(low[1:] != low[:-1])
    rng = np.random.default_rng(7)
    decay = np.exp(-np.arange(int(3.2 * sr)) / (0.9 * sr))
    out = y.copy()
    for a, b in zip(edges[::2], edges[1::2]):
        if not REST_SEC[0] <= (b - a) / 20 <= REST_SEC[1] or a < 24:
            continue
        i, j = a * h, min(y.shape[1], b * h + int(0.12 * sr))
        before = y[:, i - int(1.2 * sr):i]
        size = 1 << (before.shape[1] + len(decay)).bit_length()
        for c in range(2):
            echo = np.fft.irfft(np.fft.rfft(before[c], size) * np.fft.rfft(rng.standard_normal(len(decay)) * decay, size), size)
            part = echo[before.shape[1]:before.shape[1] + j - i]
            head = np.sqrt(np.mean(part[:max(1, int(0.1 * sr))] ** 2)) + 1e-12
            part = part * (10 ** ((mean - REST_ECHO) / 20) / head)
            k = min(len(part) // 2, int(0.06 * sr))
            env = np.ones(len(part))
            env[:k] = np.linspace(0, 1, k)
            env[-k:] = np.linspace(1, 0, k)
            out[c, i:j] += part * env
    return out


def _load_bed(path: Path, sr: int) -> np.ndarray:
    """A library track as (2, n) float at `sr`: its body (_body) held near BED_RMS_DB (_ride), short rests filled (_rests), peaks at most 0.9."""
    y, r = sf.read(path, always_2d=True)
    y = y.T.astype(np.float64)
    if y.shape[0] == 1:
        y = np.vstack([y, y])
    if r != sr:
        import soxr
        y = soxr.resample(y.T, r, sr).T
    y = _body(y, sr)
    rms = float(np.sqrt(np.mean(y ** 2))) + 1e-12
    y = _ride(y * (10 ** (BED_RMS_DB / 20) / rms), sr)
    return _rests(y * min(1.0, 0.9 / (np.max(np.abs(y)) + 1e-12)), sr)


def build_library(chapters: list[tuple[float, str]], total_sec: float, out_wav: Path, seed: int, sr: int = 48000) -> None:
    """Like build(), from music/library/<mood>/ tracks instead of the procedural beds (script.music = "library").

    Each chapter takes the next track of its mood (episodes start at a slug-dependent offset, so neighbours differ),
    looped with 3-s crossfades when the chapter is longer than the track, faded in and out at the chapter edges.
    """
    track = np.zeros((2, int(total_sec * sr) + 1))
    used: dict[str, int] = {}
    for i, (start, mood) in enumerate(chapters):
        files = sorted(p for p in (LIBRARY / mood).glob("*") if p.suffix.lower() in LIB_EXT)
        if not files:
            raise RuntimeError(f"music library has no '{mood}' tracks ({LIBRARY / mood})")
        k = used.get(mood, 0)
        used[mood] = k + 1
        path = files[(seed + k) % len(files)]
        end = chapters[i + 1][0] if i + 1 < len(chapters) else total_sec
        a, b = max(0.0, start - CROSSFADE / 2), min(total_sec, end + CROSSFADE / 2)
        n = int((b - a) * sr)
        if n < 4 * sr:
            continue
        src = _load_bed(path, sr)
        xf = int(3.0 * sr)
        bed = src.copy()
        while bed.shape[1] < n:  # loop with an equal-power crossfade
            ramp = np.linspace(0, 1, xf)
            tail = bed[:, -xf:] * np.cos(ramp * np.pi / 2) + src[:, :xf] * np.sin(ramp * np.pi / 2)
            bed = np.concatenate([bed[:, :-xf], tail, src[:, xf:]], axis=1)
        bed = bed[:, :n]
        fade = int(min(CROSSFADE, (b - a) / 4) * sr)
        env = np.ones(n)
        rise = fade if i else int(0.5 * sr)  # the first bed is there from the first second (the mix fades it in too)
        env[:rise] = np.sin(np.linspace(0, np.pi / 2, rise))  # equal power: no dip where two chapters' beds meet
        env[-fade:] = np.cos(np.linspace(0, np.pi / 2, fade))
        i0 = int(a * sr)
        m = min(n, track.shape[1] - i0)
        track[:, i0:i0 + m] += (bed * env)[:, :m]
        print(f"  music: chapter {i + 1} '{mood}' {b - a:.1f}s <- library/{mood}/{path.name}")
    peak = np.max(np.abs(track))
    if peak > 0.95:
        track *= 0.95 / peak
    sf.write(out_wav, track.T.astype(np.float32), sr, subtype="PCM_16")


def library_ready(moods) -> bool:
    """True when music/library/ has at least one track for every mood (script.music "auto" then uses it)."""
    return all(any(p.suffix.lower() in LIB_EXT for p in (LIBRARY / m).glob("*")) for m in set(moods))
