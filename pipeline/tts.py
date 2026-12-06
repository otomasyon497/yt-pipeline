"""Kokoro TTS (Apache 2.0) on CPU with a content-addressed cache, or stored ElevenLabs narration.

ElevenLabs ("voice": "eleven:<voice_id>" in script.json) is never called here: tools/eleven_voice.py reads the
narration once on the user's PC into episodes/<slug>/voice/; prerecorded() only copies those files and stops the
render when a paragraph is missing or its text changed, so a render can never spend credits.

Also returns Kokoro's own word timestamps when the installed version provides them (Result.tokens with
start_ts/end_ts); otherwise None and captions fall back to faster-whisper.
"""
import json
import re
import shutil
from pathlib import Path

import numpy as np
import soundfile as sf

import voice_join
from cache import cache_path, digest
from config import TTS_SAMPLE_RATE, TTS_SPEED

_pipelines: dict = {}


def _pipeline(voice: str):
    from kokoro import KPipeline  # imported lazily: heavy

    lang = voice[0]  # 'a' = American, 'b' = British
    if lang not in _pipelines:
        _pipelines[lang] = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M")
    return _pipelines[lang]


def _parts(result):
    """Kokoro >= 0.9 yields Result objects; older versions yield (graphemes, phonemes, audio) tuples."""
    if hasattr(result, "audio"):
        return result.phonemes, result.audio, getattr(result, "tokens", None)
    _gs, phonemes, audio = result
    return phonemes, audio, None


def synth(text: str, voice: str, out_wav: Path, speed: float = TTS_SPEED) -> tuple[float, list | None, str]:
    """Synthesise `text` to `out_wav` (24 kHz mono). Returns (seconds, [[word, start, end], ...] or None, phonemes)."""
    key = digest(voice, speed, text)
    wav_c, meta_c = cache_path("tts", f"{key}.wav"), cache_path("tts", f"{key}.json")
    if not (wav_c.exists() and meta_c.exists()):
        chunks, words, phonemes, offset, timed = [], [], [], 0.0, True
        for result in _pipeline(voice)(text, voice=voice, speed=speed, split_pattern=r"\n+"):
            ps, audio, tokens = _parts(result)
            if audio is None:
                continue
            a = np.asarray(audio, dtype=np.float32)
            chunks.append(a)
            phonemes.append(ps or "")
            if tokens:
                for tok in tokens:
                    st, et, txt = getattr(tok, "start_ts", None), getattr(tok, "end_ts", None), getattr(tok, "text", "")
                    if st is not None and et is not None and re.sub(r"[^\w]", "", txt):
                        words.append([txt, offset + float(st), offset + float(et)])
            else:
                timed = False
            offset += len(a) / TTS_SAMPLE_RATE
        if not chunks:
            raise RuntimeError(f"Kokoro produced no audio for: {text[:60]!r}")
        sf.write(wav_c, np.concatenate(chunks), TTS_SAMPLE_RATE, subtype="PCM_16")
        meta_c.write_text(json.dumps({"words": words if timed and words else None, "phonemes": " | ".join(phonemes)}),
                          encoding="utf-8")
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(wav_c, out_wav)
    meta = json.loads(meta_c.read_text(encoding="utf-8"))
    info = sf.info(out_wav)
    return info.frames / info.samplerate, meta["words"], meta["phonemes"]


def prerecorded(slug: str, pid: str, text: str, out_wav: Path) -> tuple[float, list, str]:
    """Stored ElevenLabs paragraph `pid` (cXXpYY) -> `out_wav` (24 kHz mono). Same return shape as synth()."""
    import hashlib

    from config import ROOT

    vdir = ROOT / "episodes" / slug / "voice"
    meta_p, flac = vdir / f"{pid}.json", vdir / f"{pid}.flac"
    if not (meta_p.exists() and flac.exists()):
        raise RuntimeError(f"ElevenLabs narration missing for {pid}: run tools/eleven_voice.py full {slug} on the PC")
    meta = json.loads(meta_p.read_text(encoding="utf-8"))
    if meta["text_hash"] != hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]:
        raise RuntimeError(f"ElevenLabs narration for {pid} was read from another text: re-read it "
                           f"(tools/eleven_voice.py full {slug} --only {pid}) or restore the text")
    audio, rate = sf.read(flac, dtype="int16")
    if rate != TTS_SAMPLE_RATE:
        raise RuntimeError(f"{flac.name}: {rate} Hz, expected {TTS_SAMPLE_RATE}")
    audio, shift = voice_join.shape(audio, rate)  # joins sound like one continuous take (see voice_join.py)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out_wav, audio, TTS_SAMPLE_RATE, subtype="PCM_16")
    dur = len(audio) / TTS_SAMPLE_RATE
    return dur, voice_join.shift_words(meta["words"], shift, dur), ""
