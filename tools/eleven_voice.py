"""ElevenLabs narration, generated ONCE on this PC and stored in the episode, so no render can spend credits.

    python tools/eleven_voice.py credits                          # characters left on the account
    python tools/eleven_voice.py voices                           # voice ids on the account
    python tools/eleven_voice.py cost   <slug>                    # characters the whole narration needs
    python tools/eleven_voice.py sample <slug> [--voice ID] [--model v4] [--paras 8] [--speed 1.0]
        reads the first paragraphs (the hook), measures the real pace and projects the video length against the
        16:12-19:48 band; writes episodes/<slug>/voice/pace.json (voice, model, settings); full reuses them.
        Default voice = the channel narrator (CHANNEL_VOICE), default model = eleven_v4
    python tools/eleven_voice.py full   <slug> [--voice ID] --yes [--only c02p03,c05p01] [--force]
        reads every paragraph that is missing or whose text changed, ONE PARAGRAPH PER CALL (user's choice,
        2026-12-06), in reading order. Each call is stitched to the previous paragraphs' requests
        (previous_request_ids, up to 3, younger than 2 h) and gets the next paragraph's text, so tone, pace and
        energy run on as in one take. The length is projected from the channel pace (docs/voice-pace.json, the
        last full read; no paid sample); it refuses outside the band. sample is only for a NEW voice or model.
    python tools/eleven_voice.py seams  <slug>                    # join check: gaps, level, pitch, pace per join
    python tools/eleven_voice.py listen <slug>                    # build/eleven/<slug>/<slug>_full_listen.mp3
    python tools/eleven_voice.py check  <slug>                    # which paragraphs are stored, missing or stale

Storage: episodes/<slug>/voice/cXXpYY.flac (24 kHz mono) + cXXpYY.json {text, text_hash, words [[word, s, e]],
voice_id, model_id, settings, seconds, request_id, made}. pipeline/tts.py uses these files when script.json has "voice": "eleven:<voice_id>"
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
import time
import wave

import numpy as np
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
from config import CHAPTER_PAUSE, LONG_MAX_SEC, LONG_MIN_SEC, PARA_PAUSE, TTS_SAMPLE_RATE  # noqa: E402
from schema import load_script  # noqa: E402
import voice_join  # noqa: E402

API = "https://api.elevenlabs.io/v1"
MODELS = {"v2": "eleven_multilingual_v2", "v3": "eleven_v3", "v4": "eleven_v4"}
MODEL = MODELS["v4"]  # set per run from --model (full: from pace.json)
CHANNEL_VOICE = "UT7AugYlxWsVdrgk7TZr"  # "Ink & Orbit Narrator": v4 Voice Design ses4, chosen by the user 2026-12-06
RATE = 24000  # pcm_24000 = 16-bit mono 24 kHz, the pipeline's TTS rate
assert RATE == TTS_SAMPLE_RATE
PACE_FILE = ROOT / "docs" / "voice-pace.json"  # channel voice pace, measured from real full reads (no paid samples)
CREDITS_PER_CHAR = 0.4425  # eleven_v4 on our account, read from the usage history of three full reads (2026-12-14)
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


STITCH_MAX_AGE = 2 * 3600 - 300  # request ids older than 2 h cannot be stitched (ElevenLabs); keep a margin


def tts_raw(text: str, voice: str, settings: dict, prev: str = "", nxt: str = "",
            prev_ids: list | None = None, next_ids: list | None = None) -> tuple[bytes, dict, str]:
    """One paid call. Returns (16-bit mono PCM bytes, character alignment {characters, starts, ends}, request id).
    prev_ids / next_ids stitch this read to earlier / later reads (the API then ignores prev / nxt text)."""
    body = {"text": text, "model_id": MODEL, "voice_settings": settings}
    if prev:
        body["previous_text"] = prev
    if nxt:
        body["next_text"] = nxt
    if prev_ids:
        body["previous_request_ids"] = prev_ids[-3:]
    if next_ids:
        body["next_request_ids"] = next_ids[:3]
    url = f"{API}/text-to-speech/{voice}/with-timestamps"
    hdr = {"xi-api-key": key(), "Content-Type": "application/json"}
    r = requests.post(url, params={"output_format": "pcm_24000"}, headers=hdr, json=body, timeout=600)
    if r.status_code == 400 and (prev_ids or next_ids):  # an expired id: a refused call costs nothing, retry on text
        print(f"  stitching refused ({r.text[:120]}); using the neighbouring text instead")
        body.pop("previous_request_ids", None)
        body.pop("next_request_ids", None)
        r = requests.post(url, params={"output_format": "pcm_24000"}, headers=hdr, json=body, timeout=600)
    if r.status_code != 200:
        sys.exit(f"ElevenLabs error {r.status_code}: {r.text[:300]}")
    d = r.json()
    al = d.get("alignment") or d.get("normalized_alignment") or {}
    return base64.b64decode(d["audio_base64"]), {"characters": al.get("characters", []),
                                                  "starts": al.get("character_start_times_seconds", []),
                                                  "ends": al.get("character_end_times_seconds", [])}, \
        r.headers.get("request-id", "")


def words_of(chars: list, starts: list, ends: list, shift: float = 0.0) -> list:
    """[[word, start, end], ...] from a character alignment, times moved by -shift."""
    words, cur, s0, e0 = [], "", None, None
    for ch, s, e in zip(chars, starts, ends):
        if ch.isspace():
            if cur:
                words.append([cur, round(s0 - shift, 3), round(e0 - shift, 3)])
            cur, s0 = "", None
            continue
        if not cur:
            s0 = s
        cur += ch
        e0 = e
    if cur:
        words.append([cur, round(s0 - shift, 3), round(e0 - shift, 3)])
    return words


def tts(text: str, voice: str, settings: dict, prev: str = "", nxt: str = "",
        prev_ids: list | None = None, next_ids: list | None = None) -> tuple[bytes, list, str]:
    """One paid call for one paragraph. Returns (PCM bytes, [[word, start, end], ...], request id)."""
    pcm, al, rid = tts_raw(text, voice, settings, prev, nxt, prev_ids, next_ids)
    return pcm, words_of(al["characters"], al["starts"], al["ends"]), rid


def project(slug: str, wps: float) -> float:
    """Projected video length in seconds at `wps` words per second while speaking: pauses between paragraphs as the pipeline
    adds them, plus the ending after the last word (outro_sec; West Virginia: 18:12 projected and real)."""
    paras = paragraphs(slug)
    words = sum(len(t.split()) for _, t, _ in paras)
    chapters = len({c for _, _, c in paras})
    script = load_script(ROOT / "episodes" / slug / "script.json")
    ending = script.outro_sec if script.format == "long" and (script.outro or script.auto_outro) else 0.0
    return words / wps + (len(paras) - 1) * PARA_PAUSE + (chapters - 1) * CHAPTER_PAUSE + ending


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


def store(vdir: Path, pid: str, text: str, pcm: bytes, words: list, voice: str, settings: dict, rid: str = "") -> float:
    vdir.mkdir(parents=True, exist_ok=True)
    write_flac(vdir / f"{pid}.flac", pcm)
    meta = {"text": text, "text_hash": text_hash(text), "words": words, "voice_id": voice, "model_id": MODEL,
            "settings": settings, "seconds": round(secs(pcm), 3), "request_id": rid, "made": int(time.time())}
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
    print(f"{a.slug}: {len(paras)} paragraphs, {chars:,} characters = about {chars * CREDITS_PER_CHAR:,.0f} credits for the full narration "
          f"(the 8-paragraph hook sample: {sum(len(spoken(a.slug, t)) for _, t, _ in paras[:8]):,})")


def cmd_sample(a) -> None:
    paras = paragraphs(a.slug)[: a.paras]
    settings = {**DEFAULT_SETTINGS, "speed": a.speed}
    out = ROOT / "build" / "eleven" / a.slug
    out.mkdir(parents=True, exist_ok=True)
    talk, nwords, parts = 0.0, 0, []
    for i, (pid, text, _) in enumerate(paras):
        pcm, words, _ = tts(spoken(a.slug, text), a.voice, settings, prev=paras[i - 1][1] if i else "")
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


def channel_pace(voice: str) -> dict | None:
    if PACE_FILE.exists():
        p = json.loads(PACE_FILE.read_text(encoding="utf-8"))
        if p.get("voice_id") == voice:
            return p
    return None


def load_clip(path: Path) -> np.ndarray:
    exe = shutil.which("ffmpeg") or sys.exit("ffmpeg not found on PATH")
    raw = subprocess.run([exe, "-loglevel", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(RATE), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16)


def shaped(slug: str) -> list[tuple[str, int, np.ndarray]]:
    """Every stored paragraph as the render will play it (voice_join.shape): [(id, chapter, int16 audio)]."""
    vdir = ROOT / "episodes" / slug / "voice"
    return [(pid, c, voice_join.shape(load_clip(vdir / f"{pid}.flac"), RATE)[0]) for pid, _, c in paragraphs(slug)]


def update_channel_pace(slug: str, voice: str, settings: dict) -> None:
    """Real pace of a finished read (words / seconds as played after shaping), so no paid sample is needed."""
    words = sum(len(t.split()) for _, t, s in status(slug) if s == "ok")
    secs_total = sum(len(x) / RATE for _, _, x in shaped(slug))
    if words and secs_total:
        PACE_FILE.write_text(json.dumps({"voice_id": voice, "model_id": MODEL, "settings": settings,
                                         "words_per_sec": round(words / secs_total, 3), "measured_speed": settings.get("speed", 1.0), "measured_from": slug,
                                         "words": int(words), "seconds": round(secs_total, 1)}, indent=1), encoding="utf-8")
        print(f"channel pace updated: {words / secs_total * 60:.0f} words/min ({PACE_FILE.relative_to(ROOT)})")


def cmd_full(a) -> None:
    global MODEL
    if not a.yes:
        sys.exit("Spends credits: add --yes after the user has approved the text.")
    pace = ROOT / "episodes" / a.slug / "voice" / "pace.json"
    p = json.loads(pace.read_text(encoding="utf-8")) if pace.exists() else channel_pace(a.voice)
    if not p:
        sys.exit(f"No pace for voice {a.voice}: docs/voice-pace.json is for another voice. A new voice needs one "
                 f"'sample' run first.")
    if p["voice_id"] != a.voice:
        sys.exit(f"pace was measured with voice {p['voice_id']}, not {a.voice}.")
    MODEL = p.get("model_id", MODELS["v2"])
    # the pace was measured at measured_speed; a read at another ElevenLabs speed scales it (user 2026-12-11: from now on
    # the faster delivery comes from ElevenLabs itself, speed 1.08 in docs/voice-pace.json)
    wps = p["words_per_sec"] * p["settings"].get("speed", 1.0) / p.get("measured_speed", 1.0)
    length = project(a.slug, wps)
    print(f"projected length {mmss(length)} at {wps * 60:.0f} words/min (no paid sample)")
    if not (LONG_MIN_SEC <= length <= LONG_MAX_SEC) and not a.force:
        sys.exit(f"Projected length {mmss(length)} is outside {mmss(LONG_MIN_SEC)}-{mmss(LONG_MAX_SEC)}: fix the text "
                 f"(about {abs(length - (LONG_MIN_SEC + LONG_MAX_SEC) / 2) * wps:.0f} words) before spending credits.")
    settings = p["settings"]
    st = status(a.slug)
    only = set(a.only.split(",")) if a.only else None
    todo = {i for i, (pid, _, s) in enumerate(st) if (s != "ok" if only is None else pid in only)}
    chars = sum(len(spoken(a.slug, st[i][1])) for i in todo)
    print(f"reading {len(todo)} paragraph(s), {chars:,} characters, voice {a.voice}, model {MODEL}, settings {settings}")
    vdir = ROOT / "episodes" / a.slug / "voice"
    now = time.time()

    def fresh_id(k: int) -> str:
        """Request id of stored paragraph k if it can still be stitched (same voice and model, under 2 h)."""
        mp = vdir / f"{st[k][0]}.json"
        if not mp.exists():
            return ""
        m = json.loads(mp.read_text(encoding="utf-8"))
        ok = m.get("request_id") and m.get("voice_id") == a.voice and m.get("model_id") == MODEL \
            and now - m.get("made", 0) < STITCH_MAX_AGE and m["text_hash"] == text_hash(st[k][1])
        return m["request_id"] if ok else ""

    total, chain = 0.0, []
    for i in range(len(st)):
        if i not in todo:
            chain = [x for x in [*chain, fresh_id(i)] if x][-3:] if fresh_id(i) else []
            continue
        prev = st[i - 1][1] if i else ""
        nxt = st[i + 1][1] if i + 1 < len(st) else ""
        nid = fresh_id(i + 1) if i + 1 < len(st) and (i + 1) not in todo else ""
        pcm, words, rid = tts(spoken(a.slug, st[i][1]), a.voice, settings, prev, nxt, chain or None, [nid] if nid else None)
        total += store(vdir, st[i][0], st[i][1], pcm, words, a.voice, settings, rid)
        chain = [*chain, rid][-3:] if rid else []
        print(f"  {st[i][0]}: {secs(pcm):.1f}s" + ("  (stitched)" if rid and len(chain) > 1 else ""))
        now = time.time()
    print(f"done: {total:.0f}s of new narration in {vdir}")
    cmd_check(a)
    if all(s == "ok" for _, _, s in status(a.slug)):
        if only is None:
            update_channel_pace(a.slug, a.voice, settings)
        cmd_seams(a)


def cmd_seams(a) -> None:
    """Every join as it will sound, measured against the voice's own sentence breaks inside paragraphs (a pitch
    reset and a small level change are normal at every new sentence, so only steps beyond what the voice does
    inside one take are flagged). Times refer to the listening file / the narration track."""
    W = 240
    lvl = lambda seg: 10 * np.log10(np.mean(seg ** 2) + 1e-12)
    step = lambda x, y: (y / x - 1) * 100 if x and y else 0.0
    inner, joins, t, prev = [], [], 0.0, None
    for pid, c, x in shaped(a.slug):
        y = x.astype(np.float32) / 32768
        db = 20 * np.log10(np.sqrt((y[: len(y) // W * W].reshape(-1, W) ** 2).mean(1)) + 1e-9)
        act = db > voice_join.ACTIVE_DB
        idx = np.where(act)[0]
        on, off = idx[0] * W, (idx[-1] + 1) * W
        run = 0
        for k in range(idx[0], idx[-1] + 1):  # sentence-like breaks (>= 0.3 s) inside this paragraph
            if not act[k]:
                run += 1
                continue
            if run >= 30:
                p1, q1 = y[max(0, (k - run) * W - RATE):(k - run) * W], y[k * W:k * W + RATE]
                inner.append((lvl(q1) - lvl(p1), step(voice_join.f0(p1, RATE), voice_join.f0(q1, RATE))))
            run = 0
        if prev is not None:
            t += PARA_PAUSE + (CHAPTER_PAUSE if c != prev["ch"] else 0)
            p1, q1 = prev["y"][max(0, prev["off"] - RATE):prev["off"]], y[on:on + RATE]
            gap = (len(prev["y"]) - prev["off"]) / RATE + PARA_PAUSE + on / RATE + (CHAPTER_PAUSE if c != prev["ch"] else 0)
            joins.append({"a": prev["id"], "b": pid, "same": c == prev["ch"], "t": t, "gap": gap,
                          "lev": lvl(q1) - lvl(p1), "f0": step(voice_join.f0(p1, RATE), voice_join.f0(q1, RATE))})
        prev = {"id": pid, "ch": c, "y": y, "off": off}
        t += len(y) / RATE
    lim_l = float(np.percentile(np.abs([d for d, _ in inner]), 95))
    lim_p = float(np.percentile(np.abs([f for _, f in inner]), 95))
    same = [j for j in joins if j["same"]]
    print(f"{len(inner)} sentence breaks inside paragraphs: 95 % of them step under {lim_l:.1f} dB and {lim_p:.0f} % pitch")
    print(f"{len(same)} joins inside chapters: gap {min(j['gap'] for j in same):.2f}-{max(j['gap'] for j in same):.2f} s, "
          f"level step median {np.median([abs(j['lev']) for j in same]):.1f} dB (inner {np.median([abs(d) for d, _ in inner]):.1f}), "
          f"pitch step median {np.median([abs(j['f0']) for j in same]):.0f} % (inner {np.median([abs(f) for _, f in inner]):.0f} %)")
    flags = []
    for j in same:
        why = [w for w, bad in ((f"gap {j['gap']:.2f}s", not 0.55 <= j["gap"] <= 0.9),
                                (f"level {j['lev']:+.1f} dB", abs(j["lev"]) > lim_l),
                                (f"pitch {j['f0']:+.0f} %", abs(j["f0"]) > lim_p)) if bad]
        if why:
            flags.append(f"  {mmss(j['t'])}  {j['a']} -> {j['b']}: " + ", ".join(why))
    print(f"{len(flags)} join(s) beyond the voice's own sentence breaks, listen at:" if flags else "no join stands out")
    for line in flags:
        print(line)


def cmd_listen(a) -> None:
    """All paragraphs with the render's pauses, shaped as the render plays them, in one MP3 for the user."""
    parts, prev = [], None
    for _, c, x in shaped(a.slug):
        if prev is not None:
            parts.append(np.zeros(int(RATE * (PARA_PAUSE + (CHAPTER_PAUSE if c != prev else 0))), np.int16))
        parts.append(x)
        prev = c
    pcm = np.concatenate(parts)
    out = ROOT / "build" / "eleven" / a.slug / f"{a.slug}_full_listen.mp3"
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([shutil.which("ffmpeg"), "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1",
                    "-i", "-", "-b:a", "128k", str(out)], input=pcm.tobytes(), check=True)
    print(f"{mmss(len(pcm) / RATE)} -> {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("credits")
    sub.add_parser("voices")
    for name in ("cost", "check", "seams", "listen"):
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
    {"credits": cmd_credits, "voices": cmd_voices, "cost": cmd_cost, "sample": cmd_sample, "full": cmd_full, "check": cmd_check, "seams": cmd_seams, "listen": cmd_listen}[a.cmd](a)


if __name__ == "__main__":
    main()
