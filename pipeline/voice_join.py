"""Make separately read narration paragraphs join like one continuous take (numpy only, used by the render and
by tools/eleven_voice.py).

Measured on the Ink & Orbit Narrator (Texas Panhandle, 93 paragraphs, 2026-12-06): inside a paragraph the voice
pauses ~0.2 s at a comma and 0.4-0.6 s at a full stop, but the raw files ended with 0.0-0.92 s of silence, so the
joins (that silence + PARA_PAUSE 0.38 s) ran 0.38-1.30 s and sounded like separate recordings. shape():
  - drops a stray burst after the closing silence (onset of a next sound in the last ~40 ms);
  - keeps the natural lead-in but holds it to LEAD_MIN-LEAD_MAX;
  - holds the closing silence to TAIL_MIN-TAIL_MAX, so a join is 0.62-0.78 s: a little longer than a full stop,
    as a paragraph break is in a single take, with some natural variation;
  - matches the speech level to TARGET_DB (within +-MAX_GAIN_DB);
  - lifts words the narrator swallowed (ride: up to RIDE_MAX dB, speech only), as an engineer rides the fader;
  - fades the very edges so no join can click.
Word timings move by the lead-in change (returned as `shift`).
"""
import numpy as np

WIN = 0.01          # analysis window, s
ACTIVE_DB = -45.0   # speech / breath above this
LEAD_MIN, LEAD_MAX = 0.02, 0.06
TAIL_MIN, TAIL_MAX = 0.24, 0.40
TARGET_DB = -20.0   # speech RMS (active windows) of the channel voice, dBFS
MAX_GAIN_DB = 1.5
FADE = 0.008
# "and it might" at 15:00 of Salton Sea was read 8 dB under its own paragraph and dropped out over the music (user,
# 2026-12-22). Words more than RIDE_FROM dB under the paragraph's level come up by RIDE_SLOPE of the rest; louder ones,
# pauses and breaths (RIDE_OFF dB down and lower) stay as they are. Measured over the 50 paragraphs (runs of three words
# against their paragraph): that phrase was the quietest of the video at -9.6 dB; 3.5/0.8/6 left it at -6.2, still in the
# lowest 0.2 %; 2.0/0.9/8 brings it to -4.5 and moves ordinary speech by 0.4 dB (5th percentile -3.3 -> -2.9).
RIDE_FROM, RIDE_SLOPE, RIDE_MAX, RIDE_OFF = 2.0, 0.9, 8.0, 20.0
RIDE_WIN = 0.30     # s, about a word


def _levels(x: np.ndarray, rate: int) -> np.ndarray:
    w = int(rate * WIN)
    n = len(x) // w
    return 20 * np.log10(np.sqrt((x[: n * w].reshape(n, w) ** 2).mean(1)) + 1e-9)


def _drop_end_burst(x: np.ndarray, rate: int) -> np.ndarray:
    """A loud bit in the last 100 ms right after >= 200 ms of silence is not speech: cut it."""
    w = int(rate * 0.02)
    n = len(x) // w
    if n <= 20:
        return x
    rms = np.sqrt(np.mean(x[: n * w].reshape(n, w) ** 2, axis=1))
    quiet = rms < 0.003
    tail = n - 1
    while tail > n - 6 and not quiet[tail]:
        tail -= 1
    if tail < n - 1 and quiet[tail - 9: tail + 1].all():
        return x[: (tail + 1) * w]
    return x


def ride(x: np.ndarray, rate: int, level: float) -> np.ndarray:
    """Float speech with its quiet words lifted towards `level` (dB, active speech of the paragraph)."""
    w = int(rate * WIN)
    n = len(x) // w
    if n < 50:
        return x
    p = (x[: n * w].reshape(n, w) ** 2).mean(1)
    voiced = (10 * np.log10(p + 1e-12) > ACTIVE_DB).astype(np.float32)
    k = np.hanning(int(RIDE_WIN / WIN) + 2)[1:-1]
    seen = np.convolve(voiced, k, "same")
    short = 10 * np.log10(np.convolve(p * voiced, k, "same") / np.maximum(seen, 1e-6) + 1e-12)  # level of the word here
    deficit = level - short
    gain = np.clip((deficit - RIDE_FROM) * RIDE_SLOPE, 0.0, RIDE_MAX)
    gain *= np.clip((RIDE_OFF - deficit) / 6.0, 0.0, 1.0) * (seen > 0.15 * k.sum())
    s = np.hanning(17)[1:-1]
    gain = np.convolve(np.pad(gain, 7, mode="edge"), s / s.sum(), "valid")  # 150 ms: no step inside a word
    return x * 10 ** (np.interp(np.arange(len(x)) / w, np.arange(n) + 0.5, gain) / 20).astype(np.float32)


def shape(audio: np.ndarray, rate: int) -> tuple[np.ndarray, float]:
    """int16 paragraph audio -> (shaped int16 audio, shift in seconds to add to every word time)."""
    x = _drop_end_burst(audio.astype(np.float32) / 32768, rate)
    db = _levels(x, rate)
    act = np.where(db > ACTIVE_DB)[0]
    if len(act) == 0:
        return audio, 0.0
    w = int(rate * WIN)
    on, off = act[0] * w, (act[-1] + 1) * w          # first / last active sample
    lead = min(max(on / rate, LEAD_MIN), LEAD_MAX)
    tail = min(max((len(x) - off) / rate, TAIL_MIN), TAIL_MAX)
    start = on - int(lead * rate)                      # may be negative: pad with silence
    body = x[max(start, 0): off]
    pre = np.zeros(max(-start, 0), np.float32)
    keep_tail = x[off: off + int(tail * rate)]
    post = np.zeros(int(tail * rate) - len(keep_tail), np.float32)
    y = np.concatenate([pre, body, keep_tail, post])
    speech = db[act[0]: act[-1] + 1]
    level = 10 * np.log10(np.mean(10 ** (speech[speech > ACTIVE_DB] / 10)))
    gain = float(np.clip(TARGET_DB - level, -MAX_GAIN_DB, MAX_GAIN_DB))
    y *= 10 ** (gain / 20)
    y = np.clip(ride(y, rate, level + gain), -0.98, 0.98)
    f = min(int(rate * FADE), len(y) // 2)
    if f:
        ramp = np.linspace(0.0, 1.0, f, dtype=np.float32)
        y[:f] *= ramp
        y[-f:] *= ramp[::-1]
    shift = -(start / rate)                            # old time t -> new time t + shift
    return np.clip(np.round(y * 32768), -32768, 32767).astype(np.int16), shift


def shift_words(words: list, shift: float, duration: float) -> list:
    """[[word, s, e], ...] moved by `shift` and kept inside the clip."""
    out = []
    for w, s, e in words:
        s2 = min(max(s + shift, 0.0), duration)
        out.append([w, round(s2, 3), round(min(max(e + shift, s2), duration), 3)])
    return out


def f0(x: np.ndarray, rate: int) -> float:
    """Median pitch (Hz) of the voiced frames of a float segment; 0 if none (male voice range 65-300 Hz)."""
    n, hop = int(rate * 0.04), int(rate * 0.02)
    lo, hi = int(rate / 300), int(rate / 65)
    vals = []
    for i in range(0, len(x) - n, hop):
        fr = x[i: i + n] - x[i: i + n].mean()
        e = float(np.dot(fr, fr))
        if e < n * 10 ** (ACTIVE_DB / 10) * 4:
            continue
        spec = np.fft.rfft(fr, 2 * n)
        ac = np.fft.irfft(spec * np.conj(spec))[: hi + 1]
        k = lo + int(np.argmax(ac[lo: hi + 1]))
        if ac[k] / ac[0] > 0.5:
            vals.append(rate / k)
    return float(np.median(vals)) if vals else 0.0
