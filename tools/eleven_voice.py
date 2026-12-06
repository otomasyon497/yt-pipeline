"""ElevenLabs narration, generated ONCE on this PC and stored in the episode, so no render can spend credits.

    python tools/eleven_voice.py credits                          # characters left on the account
    python tools/eleven_voice.py voices                           # voice ids on the account
    python tools/eleven_voice.py cost   <slug>                    # characters the whole narration needs
    python tools/eleven_voice.py sample <slug> [--voice ID] [--model v4] [--paras 8] [--speed 1.0]
        reads the first paragraphs (the hook), measures the real pace and projects the video length against the
        16:12-19:48 band; writes episodes/<slug>/voice/pace.json (voice, model, settings); full reuses them.
        Default voice = the channel narrator (CHANNEL_VOICE), default model = eleven_v4
    python tools/eleven_voice.py full   <slug> [--voice ID] --yes [--only c02p03,c05p01] [--force]
        reads every paragraph that is missing or whose text changed; refuses to start when the projected length
        (from pace.json) is outside the band, unless --force
    python tools/eleven_voice.py check  <slug>                    # which paragraphs are stored, missing or stale

Storage: episodes/<slug>/voice/cXXpYY.flac (24 kHz mono) + cXXpYY.json {text, text_hash, words [[word, s, e]],
voice_id, model_id, settings}. pipeline/tts.py uses these files when script.json has "voice": "eleven:<voice_id>"
and STOPS the render if a paragraph is missing or its text changed: the API is never called from a render.

The API key comes only from the environment variable ELEVENLABS_API_KEY, which the user sets; it is never written to
a file by this tool. Pronunciation: episodes/<slug>/pronunciations.json entries may carry "eleven": "<respelling>"
(else "say"); only the text sent to ElevenLabs changes, captions and word timings keep the script's spelling.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import shutil
import subprocess
import wave

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
from config import CHAPTER_PAUSE, LONG_MAX_SEC, LONG_MIN_SEC, PARA_PAUSE, TTS_SAMPLE_RATE  # noqa: E402
from schema import load_script  # noqa: E402

API = "https://api.elevenlabs.io/v1"
MODELS = {"v2": "eleven_multilingual_v2", "v3": "eleven_v3", "v4": "eleven_v4"}
MODEL = MODELS["v4"]  # set per run from --model (full: from pace.json)
CHANNEL_VOICE = "UT7AugYlxWsVdrgk7TZr"  # "Ink & Orbit Narrator": v4 Voice Design ses4, chosen by the user 2026-12-06
RATE = 24000  # pcm_24000 = 16-bit mono 24 kHz, the pipeline's TTS rate
assert RATE == TTS_SAMPLE_RATE
DEFAULT_SETTINGS = {"stability": 0.5, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True, "speed": 1.0}


def key() -> str:
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not k:
        sys.exit("ELEVENLABS_API_KEY is not set. Set it yourself in this terminal (it is not stored by this tool).")
    return k


def text_hash(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


def paragraphs(slug: str) -> list[tuple[str, str, int]]:
    """[(id 'cXXpYY', text, chapter index)] in reading order, ids as the pipeline names its audio files."""
    script = load_script(ROOT / "episodes" / slug / "script.json")
    return [(f"c{ci + 1:02d}p{pi + 1:02d}", p.text, ci) for ci, ch in enumerate(script.chapters) for pi, p in enumerate(ch.paragraphs)]


def spoken(slug: str, text: str) -> str:
    """Text as sent to ElevenLabs: pronunciation respellings ("eleven", else "say") applied, longest key first."""
    table = {}
    for path in (ROOT / "pipeline" / "pronunciations.json", ROOT / "episodes" / slug / "pronunciations.json"):
        if path.exists():
            table.update(json.loads(path.read_text(encoding="utf-8")))
    table = {k: (v.get("eleven") or v.get("say")) for k, v in table.items() if v.get("eleven") or v.get("say")}
    if not table:
        return text
    pat = re.compile(r"(?<!\w)(" + "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True)) + r")(?!\w)")
    return pat.sub(lambda m: table[m.group(1)], text)


def tts(text: str, voice: str, settings: dict, prev: str = "", nxt: str = "") -> tuple[bytes, list]:
    """One paid call. Returns (16-bit mono PCM bytes, [[word, start, end], ...]) from the character alignment."""
    body = {"text": text, "model_id": MODEL, "voice_settings": settings}
    if prev:
        body["previous_text"] = prev
    if nxt:
        body["next_text"] = nxt
    r = requests.post(f"{API}/text-to-speech/{voice}/with-timestamps", params={"output_format": "pcm_24000"},
                      headers={"xi-api-key": key(), "Content-Type": "application/json"}, json=body, timeout=300)
    if r.status_code != 200:
        sys.exit(f"ElevenLabs error {r.status_code}: {r.text[:300]}")
    d = r.json()
    pcm = base64.b64decode(d["audio_base64"])
    al = d.get("alignment") or d.get("normalized_alignment") or {}
    words, cur, s0, e0 = [], "", None, None
    for ch, s, e in zip(al.get("characters", []), al.get("character_start_times_seconds", []), al.get("character_end_times_seconds", [])):
        if ch.isspace():
            if cur:
                words.append([cur, s0, e0])
            cur, s0 = "", None
            continue
        if not cur:
            s0 = s
        cur += ch
        e0 = e
    if cur:
        words.append([cur, s0, e0])
    return pcm, words


def project(slug: str, wps: float) -> float:
    """Projected video length in seconds at `wps` words per second while speaking (pauses as the pipeline adds them)."""
    paras = paragraphs(slug)
    words = sum(len(t.split()) for _, t, _ in paras)
    chapters = len({c for _, _, c in paras})
    return words / wps + len(paras) * PARA_PAUSE + chapters * CHAPTER_PAUSE


def mmss(sec: float) -> str:
    return f"{int(sec // 60)}:{int(sec % 60):02d}"


def secs(pcm: bytes) -> float:
    return len(pcm) / 2 / RATE


def write_wav(path: Path, pcm: bytes) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)


def write_flac(path: Path, pcm: bytes) -> None:
    """Lossless FLAC through ffmpeg (about half the size of WAV in the repo)."""
    exe = shutil.which("ffmpeg")
    if not exe:
        sys.exit("ffmpeg not found on PATH (needed to store FLAC)")
    subprocess.run([exe, "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-",
                    "-c:a", "flac", str(path)], input=pcm, check=True)


def store(vdir: Path, pid: str, text: str, pcm: bytes, words: list, voice: str, settings: dict) -> float:
    vdir.mkdir(parents=True, exist_ok=True)
    write_flac(vdir / f"{pid}.flac", pcm)
    meta = {"text": text, "text_hash": text_hash(text), "words": words, "voice_id": voice, "model_id": MODEL, "settings": settings}
    (vdir / f"{pid}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return secs(pcm)


def cmd_credits(_a) -> None:
    r = requests.get(f"{API}/user/subscription", headers={"xi-api-key": key()}, timeout=60)
    r.raise_for_status()
    d = r.json()
    print(f"tier {d.get('tier')}: {d['character_count']:,} of {d['character_limit']:,} characters used; "
          f"{d['character_limit'] - d['character_count']:,} left")


def cmd_voices(_a) -> None:
    r = requests.get(f"{API}/voices", headers={"xi-api-key": key()}, timeout=60)
    r.raise_for_status()
    for v in r.json().get("voices", []):
        print(f"{v['voice_id']}  {v.get('name')}  ({v.get('category')})")


def cmd_cost(a) -> None:
    paras = paragraphs(a.slug)
    chars = sum(len(spoken(a.slug, t)) for _, t, _ in paras)
    print(f"{a.slug}: {len(paras)} paragraphs, {chars:,} characters for the full narration "
          f"(the 8-paragraph hook sample: {sum(len(spoken(a.slug, t)) for _, t, _ in paras[:8]):,})")


def cmd_sample(a) -> None:
    paras = paragraphs(a.slug)[: a.paras]
    settings = {**DEFAULT_SETTINGS, "speed": a.speed}
    out = ROOT / "build" / "eleven" / a.slug
    out.mkdir(parents=True, exist_ok=True)
    talk, nwords, parts = 0.0, 0, []
    for i, (pid, text, _) in enumerate(paras):
        pcm, words = tts(spoken(a.slug, text), a.voice, settings, prev=paras[i - 1][1] if i else "")
        parts.append(pcm)
        talk += words[-1][2] - words[0][1] if words else secs(pcm)
        nwords += len(text.split())
    write_wav(out / f"sample_{a.voice}_{a.speed}.wav", b"".join(parts))
    wps = nwords / talk
    length = project(a.slug, wps)
    ok = LONG_MIN_SEC <= length <= LONG_MAX_SEC
    vdir = ROOT / "episodes" / a.slug / "voice"
    vdir.mkdir(parents=True, exist_ok=True)
    (vdir / "pace.json").write_text(json.dumps({"voice_id": a.voice, "model_id": MODEL, "settings": settings, "words_per_sec": round(wps, 3),
                                                 "projected_sec": round(length), "sample_words": nwords}, indent=1), encoding="utf-8")
    print(f"sample: {nwords} words in {talk:.1f}s of speech = {wps * 60:.0f} words/min -> projected video {mmss(length)} "
          f"(band {mmss(LONG_MIN_SEC)}-{mmss(LONG_MAX_SEC)}): {'OK' if ok else 'OUTSIDE THE BAND'}")
    if not ok:
        target = (LONG_MIN_SEC + LONG_MAX_SEC) / 2
        print(f"  for the middle of the band ({mmss(target)}) try --speed {a.speed * length / target:.2f} "
              f"(ElevenLabs allows 0.7-1.2) or change the text")
    print(f"  listen: {out / f'sample_{a.voice}_{a.speed}.wav'}")


def status(slug: str) -> list[tuple[str, str, str]]:
    vdir = ROOT / "episodes" / slug / "voice"
    res = []
    for pid, text, _ in paragraphs(slug):
        meta = vdir / f"{pid}.json"
        if not (meta.exists() and (vdir / f"{pid}.flac").exists()):
            res.append((pid, text, "missing"))
        elif json.loads(meta.read_text(encoding="utf-8"))["text_hash"] != text_hash(text):
            res.append((pid, text, "stale"))
        else:
            res.append((pid, text, "ok"))
    return res


def cmd_check(a) -> None:
    st = status(a.slug)
    for s in ("ok", "missing", "stale"):
        ids = [p for p, _, x in st if x == s]
        print(f"{s:8s} {len(ids):3d}  {' '.join(ids) if s != 'ok' else ''}")


def cmd_full(a) -> None:
    if not a.yes:
        sys.exit("Spends credits: add --yes after the user has approved the text and the sample.")
    pace = ROOT / "episodes" / a.slug / "voice" / "pace.json"
    if not pace.exists():
        sys.exit("No pace.json: run 'sample' first so the length is known before the full read.")
    p = json.loads(pace.read_text(encoding="utf-8"))
    global MODEL
    MODEL = p.get("model_id", MODELS["v2"])
    if p["voice_id"] != a.voice:
        sys.exit(f"pace.json was measured with voice {p['voice_id']}, not {a.voice}: run 'sample' with this voice.")
    length = project(a.slug, p["words_per_sec"])
    if not (LONG_MIN_SEC <= length <= LONG_MAX_SEC) and not a.force:
        sys.exit(f"Projected length {mmss(length)} is outside {mmss(LONG_MIN_SEC)}-{mmss(LONG_MAX_SEC)}: fix the text or the speed.")
    settings = p["settings"]
    st = status(a.slug)
    only = set(a.only.split(",")) if a.only else None
    todo = [(i, pid, text) for i, (pid, text, s) in enumerate(st) if (s != "ok" if only is None else pid in only)]
    chars = sum(len(spoken(a.slug, t)) for _, _, t in todo)
    print(f"reading {len(todo)} paragraph(s), {chars:,} characters, voice {a.voice}, model {MODEL}, settings {settings}")
    vdir = ROOT / "episodes" / a.slug / "voice"
    total = 0.0
    for i, pid, text in todo:
        prev = st[i - 1][1] if i else ""
        nxt = st[i + 1][1] if i + 1 < len(st) else ""
        pcm, words = tts(spoken(a.slug, text), a.voice, settings, prev, nxt)
        total += store(vdir, pid, text, pcm, words, a.voice, settings)
        print(f"  {pid}: {secs(pcm):.1f}s")
    print(f"done: {total:.0f}s of new narration in {vdir}")
    cmd_check(a)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("credits")
    sub.add_parser("voices")
    for name in ("cost", "check"):
        sub.add_parser(name).add_argument("slug")
    s = sub.add_parser("sample")
    s.add_argument("slug")
    s.add_argument("--voice", default=CHANNEL_VOICE)
    s.add_argument("--model", choices=MODELS, default="v4")
    s.add_argument("--paras", type=int, default=8)
    s.add_argument("--speed", type=float, default=1.0)
    f = sub.add_parser("full")
    f.add_argument("slug")
    f.add_argument("--voice", default=CHANNEL_VOICE)
    f.add_argument("--yes", action="store_true")
    f.add_argument("--only")
    f.add_argument("--force", action="store_true")
    a = ap.parse_args()
    global MODEL
    if getattr(a, "model", None):
        MODEL = MODELS[a.model]
    {"credits": cmd_credits, "voices": cmd_voices, "cost": cmd_cost, "sample": cmd_sample, "full": cmd_full, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
