"""Procedural sound effects (numpy only: no samples, so no licence terms and no Content ID matches).

Kinds: whoosh (camera flights), whoosh_long (globe dive), swoosh (lines drawing), pop (markers),
thump (highlights), hit (chapter / title cards), ticks (numbers counting up), sting (the channel's signature
sound, chosen by the user 2026-12-07 from tools/sting_lab.py: candidate 1 "orbit chime"; plays once, under the
branded "Ink & Orbit" line at the end of the hook, see timeline.card_sfx).
build_track() places them on one track that media.mix_audio() lays under the narration.

Documentary-device sounds (user, 2026-12-07; placed by devices.plan_sfx, never on every cut): air (a soft whoosh on
large map moves), paper (an archive print laid down), wind (dust storms, weather; opt-in per shot). They are set by
loudness against the narration (DEVICE_DB), well under the voice, not by peak like the others.

bank="earshot" (script.sfx_bank, 2026-11-19) takes the same kinds from earshot's bank of designed effects instead
(github.com/Leonxlnx/earshot, MIT, sounds made in code: no samples, no Content ID), in stereo, cycling through a few
members per kind so repeated flights do not sound identical. "ticks" stay procedural (a counter roll).
"""
from functools import lru_cache

import numpy as np
import soundfile as sf

from config import SFX_LEVEL_DB

SR = 48000
# Peak level of each kind relative to SFX_LEVEL_DB (dB).
BASE_DB = {"whoosh": -1.0, "whoosh_long": 0.0, "swoosh": -4.0, "pop": -5.0, "thump": -2.0, "hit": 0.0, "ticks": -7.0,
           "sting": 3.0}  # sting: peak ~12 dB under the voice's peaks, as the user heard it in sting_1.mp3
MIN_GAP = {"sting": 60.0, "pop": 0.12, "whoosh": 0.5, "swoosh": 0.4, "thump": 0.3, "hit": 1.0, "whoosh_long": 1.0, "ticks": 0.5,
           "air": 5.0, "paper": 3.0, "wind": 10.0}
# Device sounds: loudness of the sound's body (RMS of its louder half) in dB relative to the narration's LUFS.
FILM_DB = -9.0  # the sound of a film of our own, under the voice
DEVICE_DB = {"air": -28.0, "paper": -30.0, "wind": -31.0}


def _band_noise(n: int, centers: np.ndarray, width_oct: float, seed: int) -> np.ndarray:
    """White noise through a moving band-pass (Gaussian in log-frequency), done in the STFT domain."""
    rng = np.random.default_rng(seed)
    size, hop = 2048, 512
    x = np.concatenate([np.zeros(size), rng.standard_normal(n), np.zeros(size)])
    win = np.hanning(size)
    freqs = np.maximum(np.fft.rfftfreq(size, 1 / SR), 1.0)
    out = np.zeros_like(x)
    for i in range(0, len(x) - size, hop):
        fc = centers[min(max(i + size // 2 - size, 0), n - 1)]
        gain = np.exp(-0.5 * (np.log2(freqs / fc) / width_oct) ** 2)
        out[i:i + size] += np.fft.irfft(np.fft.rfft(x[i:i + size] * win) * gain) * win
    return out[size:size + n]


def _sweep(n: int, points: list[tuple[float, float]]) -> np.ndarray:
    """Piecewise log-linear frequency curve through (time fraction, Hz) points."""
    t = np.linspace(0, 1, n)
    xs, ys = zip(*points)
    return np.exp(np.interp(t, xs, np.log(ys)))


def _norm(x: np.ndarray) -> np.ndarray:
    return x / (np.max(np.abs(x)) + 1e-12)


def _whoosh(seconds: float, peak: float, lo: float, hi: float, end: float, seed: int, width: float = 0.9) -> np.ndarray:
    n = int(seconds * SR)
    t = np.linspace(0, 1, n)
    centers = _sweep(n, [(0, lo), (peak, hi), (1, end)])
    env = np.where(t < peak, np.sin(0.5 * np.pi * t / peak) ** 2, np.exp(-4.5 * (t - peak) / (1 - peak)))
    return _norm(_band_noise(n, centers, width, seed) * env)


def _tone(seconds: float, f0: float, f1: float, tau: float) -> np.ndarray:
    n = int(seconds * SR)
    t = np.arange(n) / SR
    freq = f1 + (f0 - f1) * np.exp(-t / (tau * 0.6))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t / tau) * np.minimum(1.0, t / 0.002)
    return np.sin(phase) * env


# kind -> earshot bank members (cycled), and a level offset (dB) against BASE_DB: the bank's sounds are denser than ours
EARSHOT = {
    "whoosh": (["whoosh_fast/crisp", "whoosh_fast/sleeve", "whoosh_fast/tight", "whoosh_fast/whistle"], -3.0),
    "whoosh_long": (["whoosh_big/deep", "whoosh_big/gust", "whoosh_big/swell"], -3.0),
    "swoosh": (["swish/soft", "swish/cane", "swish/stick"], -2.0),
    "pop": (["ui_pop/soft", "ui_pop/step", "ui_pop/wide"], -2.0),
    "thump": (["whoosh_big/thump_airy", "whoosh_big/thump"], -4.0),
    "hit": (["pro_impact/deep", "pro_impact/swell", "cut_hit/rumble"], -3.0),
}


@lru_cache(maxsize=None)
def _earshot(sound_id: str, seed: int) -> np.ndarray:
    """One take from earshot's bank as (n, 2) float64 at SR, peak 1."""
    from earshot.forge import bank  # imported only when the bank is used (pip: earshot, pinned in render.yml)
    y, _ = bank.render(sound_id, seed=seed, sr=SR)
    y = np.asarray(y, dtype=np.float64)
    if y.ndim == 1:
        y = np.stack([y, y], axis=1)
    return y / (np.max(np.abs(y)) + 1e-12)


def _sting() -> np.ndarray:
    """Signature 'orbit chime' (stereo, peak 1): a 0.55 s rise, then two FM bell notes a fifth apart (D5 at 0.5 s,
    A5 at 0.72 s) over a soft D3/A3 pad, in a 1.4 s room. Same maths as tools/sting_lab.py candidate 1: keep in step."""
    def adsr(n, a, d):
        t = np.arange(n) / SR
        return np.minimum(1.0, t / a) * np.exp(-np.maximum(0.0, t - a) / d)

    def bell(f, seconds, ratio=1.4, index=2.2, decay=0.9):
        n = int(seconds * SR)
        t = np.arange(n) / SR
        mod = index * np.exp(-t / (decay * 0.35)) * np.sin(2 * np.pi * f * ratio * t)
        return np.sin(2 * np.pi * f * t + mod) * adsr(n, 0.004, decay)

    def band(n, lo, hi, seed):
        spec = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
        fr = np.fft.rfftfreq(n, 1 / SR)
        spec[(fr < lo) | (fr > hi)] = 0
        return np.fft.irfft(spec, n)

    def place(total, part, at, gain):
        i = int(at * SR)
        seg = part[: len(total) - i]
        total[i:i + len(seg)] += gain * seg

    def room(x, seconds, mix, seed):
        n = int(seconds * SR)
        ir = np.random.default_rng(seed).standard_normal(n) * np.exp(-np.arange(n) / (seconds * SR / 6.0))
        ir[0] = 0
        m = len(x) + n
        wet = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir / np.abs(ir).sum() * 40, m), m)
        return np.concatenate([x, np.zeros(n)]) + mix * wet / (np.abs(wet).max() + 1e-9) * np.abs(x).max()

    total = np.zeros(int(2.2 * SR))
    n = int(0.55 * SR)
    t = np.linspace(0, 1, n)
    hi, lo = band(n, 300, 4500, 11), band(n, 150, 900, 12)
    rise = ((1 - t) * lo / (np.abs(lo).max() + 1e-9) + t * hi / (np.abs(hi).max() + 1e-9)) * np.sin(0.5 * np.pi * t) ** 3
    place(total, rise, 0.0, 0.22)
    place(total, bell(587.33, 1.6), 0.5, 0.55)
    place(total, bell(880.0, 1.6), 0.72, 0.5)
    m = int(1.6 * SR)
    tt = np.arange(m) / SR
    pad = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.7 * tt)) for f in (146.83, 220.0)) * adsr(m, 0.25, 0.6)
    place(total, pad, 0.5, 0.18)
    st = np.stack([room(total, 1.4, 0.55, 101), room(total, 1.4, 0.55, 151)], axis=1)
    fade = int(0.25 * SR)
    st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return st / np.abs(st).max()


STING_LEAD = 0.5  # seconds from the start of the sting to its first bell: the bell lands on "Ink"


def _bandpass(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Soft band-pass (4th-order-like shoulders) in the frequency domain."""
    spec = np.fft.rfft(x)
    fr = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1.0)
    spec *= 1 / (1 + (lo / fr) ** 4) / (1 + (fr / hi) ** 4)
    return np.fft.irfft(spec, len(x))


def _paper(seed: int = 21) -> np.ndarray:
    """An archive print laid down (0.8 s): a soft slide of airy noise with a few small crinkles."""
    n = int(0.8 * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    slide = _norm(_band_noise(n, _sweep(n, [(0, 1600), (0.45, 3000), (1, 2200)]), 1.1, seed))
    slide *= np.minimum(1.0, t / 0.07) * np.exp(-np.maximum(0.0, t - 0.1) / 0.2)
    crinkle = np.zeros(n)
    tt = 0.03
    while tt < 0.55:
        i, m = int(tt * SR), int(rng.uniform(0.002, 0.006) * SR)
        burst = rng.standard_normal(m) * np.exp(-np.arange(m) / (0.0012 * SR))
        crinkle[i:i + m] += burst[: n - i] * rng.uniform(0.25, 1.0) * np.exp(-tt / 0.22)
        tt += rng.exponential(0.03)
    return _norm(slide + 0.45 * _norm(_bandpass(crinkle, 1800, 7000)))


def _wind(seconds: float = 6.5, seed: int = 31) -> np.ndarray:
    """Wind over open ground: low moving noise in slow gusts with a faint airy whistle, long fades."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    g = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi)) for a, f in ((1.0, 0.13), (0.6, 0.29), (0.3, 0.61)))
    g = 0.6 + 0.4 * g / np.max(np.abs(g))
    centers = 300.0 * np.exp(0.9 * (g - 0.6))
    low = _norm(_band_noise(n, centers, 1.4, seed))
    whistle = _norm(_band_noise(n, centers * 3.4, 0.3, seed + 1))
    x = low * g + 0.1 * whistle * g ** 2
    return _norm(x * np.minimum(1.0, t / 1.5) * np.minimum(1.0, (seconds - t) / 2.4))


@lru_cache(maxsize=None)
def _body_db(kind: str) -> float:
    """Loudness of a sound's body: RMS (dBFS) of its louder half, in 10-ms frames."""
    x = sound(kind)
    x = x.mean(axis=1) if x.ndim == 2 else x
    m = int(0.01 * SR)
    frames = (x[: len(x) // m * m].reshape(-1, m) ** 2).mean(axis=1)
    if kind.startswith("file:"):  # mostly silence between the hits of a film: only what sounds counts
        frames = frames[frames > frames.max() * 10 ** -2.5]
    top = np.sort(frames)[len(frames) // 2:]
    return float(10 * np.log10(top.mean() + 1e-12))


@lru_cache(maxsize=None)
def sound(kind: str) -> np.ndarray:
    if kind == "sting":
        return _sting()
    if kind.startswith("file:"):  # a film of our own that brings its sound along (tools/slab_film.py)
        x, rate = sf.read(kind[5:], dtype="float64")
        if rate != SR:
            raise ValueError(f"{kind[5:]}: {rate} Hz, needs {SR}")
        return x
    if kind == "air":  # the devices' soft whoosh: lower, slower and smoother than the flight whoosh
        return _whoosh(1.3, 0.5, 200, 1000, 360, seed=41, width=1.2)
    if kind == "paper":
        return _paper()
    if kind == "wind":
        return _wind()
    if kind == "whoosh":
        return _whoosh(0.85, 0.55, 260, 1900, 650, seed=1)
    if kind == "whoosh_long":
        return _whoosh(2.6, 0.72, 140, 2400, 420, seed=2, width=1.1)
    if kind == "swoosh":
        return _whoosh(1.1, 0.4, 900, 3200, 1500, seed=3, width=0.7)
    if kind == "pop":
        body = _tone(0.12, 1500, 620, 0.028)
        click = _band_noise(int(0.12 * SR), np.full(int(0.12 * SR), 4000.0), 1.0, 4) * np.exp(-np.arange(int(0.12 * SR)) / (0.002 * SR))
        return _norm(body + 0.25 * _norm(click))
    if kind == "thump":
        n = int(0.45 * SR)
        low = _tone(0.45, 120, 52, 0.11)
        air = _band_noise(n, np.full(n, 260.0), 1.0, 5) * np.exp(-np.arange(n) / (0.03 * SR))
        return _norm(low + 0.35 * _norm(air))
    if kind == "hit":
        n = int(1.8 * SR)
        boom = _tone(1.8, 70, 36, 0.42)
        crack = _band_noise(n, np.full(n, 900.0), 1.2, 6) * np.exp(-np.arange(n) / (0.025 * SR))
        tail = _band_noise(n, np.full(n, 320.0), 1.4, 7) * np.exp(-np.arange(n) / (0.55 * SR))
        return _norm(boom + 0.45 * _norm(crack) + 0.12 * _norm(tail))
    if kind == "ticks":  # a counter rolling and slowing down (0.9 s)
        n = int(0.9 * SR)
        out = np.zeros(n)
        click = _band_noise(int(0.006 * SR), np.full(int(0.006 * SR), 4200.0), 0.8, 8)
        click = _norm(click * np.exp(-np.arange(len(click)) / (0.0012 * SR)))
        t, k = 0.0, 0
        while t < 0.9 - 0.01:
            i = int(t * SR)
            seg = click[: n - i]
            out[i:i + len(seg)] += seg * (1.0 - 0.45 * t / 0.9)
            t += 1.0 / (30.0 - 22.0 * (t / 0.9))
            k += 1
        return _norm(out)
    raise ValueError(f"unknown sound effect {kind!r}")


def build_track(events: list[tuple[float, str, float]], total_sec: float, out_wav, voice_lufs: float = -14.0,
                bank: str = "procedural") -> int:
    """events: (seconds, kind, extra gain dB). Returns how many effects were placed.

    Levels are designed against a voice at -14 LUFS; `voice_lufs` (the measured narration) shifts them so the
    balance holds whatever level the TTS produced (Kokoro's raw narration is around -27 LUFS).
    bank="earshot" writes a stereo track from earshot's designed effects (see EARSHOT); otherwise mono procedural.
    """
    shift = voice_lufs + 14.0
    stereo = bank == "earshot"
    track = np.zeros((int(total_sec * SR) + 1, 2) if stereo else int(total_sec * SR) + 1, dtype=np.float64)
    last: dict[str, float] = {}
    uses: dict[str, int] = {}
    placed = 0
    for t, kind, gain in sorted(events):
        if t < 0 or t >= total_sec or t - last.get(kind, -1e9) < MIN_GAP.get(kind, 0.2):
            continue
        last[kind] = t
        db = SFX_LEVEL_DB + BASE_DB.get(kind, 0.0) + gain + shift
        level = FILM_DB if kind.startswith("file:") else DEVICE_DB.get(kind)
        if level is not None:  # by loudness against the measured narration
            s = sound(kind) * 10 ** ((voice_lufs + level + gain - _body_db(kind)) / 20)
            if stereo and s.ndim == 1:
                s = np.stack([s, s], axis=1)
            elif not stereo and s.ndim == 2:
                s = s.mean(axis=1)
        elif stereo and kind in EARSHOT:
            ids, offset = EARSHOT[kind]
            k = uses.get(kind, 0)
            uses[kind] = k + 1
            s = _earshot(ids[k % len(ids)], 1 + k // len(ids) % 3) * 10 ** ((db + offset) / 20)
        else:
            s = sound(kind) * 10 ** (db / 20)
            if stereo and s.ndim == 1:
                s = np.stack([s, s], axis=1)
            elif not stereo and s.ndim == 2:  # the stereo sting on a mono track
                s = s.mean(axis=1)
        i = int(t * SR)
        seg = s[: len(track) - i]
        track[i:i + len(seg)] += seg
        placed += 1
    peak = np.max(np.abs(track)) if placed else 0
    if peak > 0.9:  # many overlaps: keep the bed below clipping
        track *= 0.9 / peak
    sf.write(out_wav, track.astype(np.float32), SR, subtype="PCM_16")
    return placed
