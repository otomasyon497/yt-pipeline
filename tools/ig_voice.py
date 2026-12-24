"""Voices of the Instagram series (tools/ig_series.py): one take per reel, cut into the narrator lines that ig_reel.say_clip looks for.

    python tools/ig_voice.py lines [slug ...]                     # every reel: characters, price, is it already voiced?
    python tools/ig_voice.py read <slug> [mystery number zoom]    # our API: one paid call per reel that is not voiced yet; prints the credits it took
    python tools/ig_voice.py take <slug> <reel> <file.mp3>        # a take made elsewhere (ElevenLabs MCP): cut at its pauses

Which way is cheaper was measured on 2026-12-24 (docs/social-plan.md). Run with the venv python and ELEVENLABS_API_KEY set (never printed)."""
from __future__ import annotations

import ast
import base64
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
VOICE = json.loads((ROOT / "docs/voice-pace.json").read_text(encoding="utf-8"))
VIDEOS = Path.home() / "Videos/yt-pipeline/instagram"
REELS = ("mystery", "number", "zoom")
RATE = 48000


def say_of() -> dict:
    """{slug: {reel: [lines]}} read from the source, without building any picture."""
    tree = ast.parse((ROOT / "tools/ig_series.py").read_text(encoding="utf-8"))
    out = {}
    for f in (n for n in tree.body if isinstance(n, ast.FunctionDef)):
        slug = next((n.value.value for n in ast.walk(f) if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "slug" and isinstance(n.value, ast.Constant)), None)
        for d in (n for n in ast.walk(f) if isinstance(n, ast.Dict)):
            for k, v in zip(d.keys, d.values):
                if slug and isinstance(k, ast.Constant) and k.value == "say":
                    out[slug] = ast.literal_eval(v)
    return out


def file_of(slug: str, line: str) -> Path:
    key = hashlib.sha1(f"{VOICE['voice_id']}|{sorted(VOICE['settings'].items())}|{line}".encode()).hexdigest()[:16]  # the same as ig_reel.say_clip
    return VIDEOS / slug / "cache" / f"voice_{key}.npy"


def store(slug: str, line: str, a: np.ndarray) -> float:
    a = a.astype(np.float32).copy()
    n = int(0.008 * RATE)
    a[:n] *= np.linspace(0, 1, n)
    a[-n:] *= np.linspace(1, 0, n)
    f = file_of(slug, line)
    f.parent.mkdir(parents=True, exist_ok=True)
    np.save(f, a)
    return len(a) / RATE


def read(slug: str, reel: str, lines: list) -> None:
    import requests
    import eleven_voice as ev
    text = "\n\n".join(lines)
    r = requests.post(f"{ev.API}/text-to-speech/{VOICE['voice_id']}/with-timestamps", params={"output_format": "pcm_24000"},
                      headers={"xi-api-key": ev.key(), "Content-Type": "application/json"},
                      json={"text": text, "model_id": VOICE["model_id"], "voice_settings": VOICE["settings"]}, timeout=600)
    if r.status_code != 200:
        sys.exit(f"ElevenLabs error {r.status_code}: {r.text[:300]}")
    cost, d = r.headers.get("character-cost"), r.json()
    raw = VIDEOS / slug / "cache" / f"take_{reel}.json"
    raw.parent.mkdir(parents=True, exist_ok=True)
    raw.write_text(json.dumps(d), encoding="utf-8")  # the paid take itself is kept: cutting it again costs nothing
    a = np.frombuffer(base64.b64decode(d["audio_base64"]), dtype="<i2").astype(np.float32) / 32768
    a = np.interp(np.arange(0, len(a), 0.5), np.arange(len(a)), a)
    al = d["alignment"]
    chars, s, e = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    assert "".join(chars) == text, "the alignment has other characters than the text"
    pos, spans = 0, []
    for line in lines:
        i = text.index(line, pos)
        pos = i + len(line)
        spans.append((s[i], e[pos - 1]))
    secs = []
    for k, (line, (x, y)) in enumerate(zip(lines, spans)):
        x0 = max(0.0 if k == 0 else (spans[k - 1][1] + x) / 2, x - 0.05)
        y1 = min(len(a) / RATE if k == len(lines) - 1 else (y + spans[k + 1][0]) / 2, y + 0.16)
        secs.append(store(slug, line, a[int(x0 * RATE):int(y1 * RATE)]))
    print(f"{slug} {reel}: {len(text)} characters, {cost} credits, {len(a) / RATE:.1f} s -> {[round(x, 1) for x in secs]}", flush=True)


def take(slug: str, reel: str, lines: list, file: str) -> None:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", file, "-f", "f32le", "-ac", "1", "-ar", str(RATE), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    hop = int(0.01 * RATE)
    db = 20 * np.log10(np.sqrt(np.mean(a[:len(a) // hop * hop].reshape(-1, hop) ** 2, axis=1)) + 1e-6)
    quiet, gaps, i = db < -38, [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]:
            j += 1
        if j - i >= 18 and i > 0 and j < len(quiet):
            gaps.append((i * 0.01, j * 0.01))
        i = max(j, i + 1)
    voiced = np.flatnonzero(~quiet)
    start, end = voiced[0] * 0.01, voiced[-1] * 0.01 + 0.01
    # the boundaries: long pauses near the places where the share of the characters expects them
    share = np.cumsum([len(x) + 6 for x in lines])[:-1] / sum(len(x) + 6 for x in lines)
    want = start + share * (end - start)
    cost = [[(((g[0] + g[1]) / 2 - w) / 0.9) ** 2 - 2.0 * (g[1] - g[0]) for g in gaps] for w in want]
    best, back = [cost[0]], []
    for k in range(1, len(want)):
        row, frm = [], []
        for j in range(len(gaps)):
            p = min(range(j), key=lambda q: best[-1][q], default=None)
            row.append(1e9 if p is None else best[-1][p] + cost[k][j])
            frm.append(p)
        best.append(row)
        back.append(frm)
    j = int(np.argmin(best[-1]))
    cuts = [j]
    for frm in reversed(back):
        j = frm[j]
        cuts.append(j)
    edges = [(None, start)] + [gaps[c] for c in reversed(cuts)] + [(end, None)]
    secs = []
    for k, line in enumerate(lines):
        x, y = max(0.0, edges[k][1] - 0.05), min(len(a) / RATE, edges[k + 1][0] + 0.12)
        secs.append(store(slug, line, a[int(x * RATE):int(y * RATE)]))
    pace = [len(line) / sec for line, sec in zip(lines, secs)]
    print(f"{slug} {reel}: {[round(x, 1) for x in secs]} s; characters per second {[round(p) for p in pace]}", flush=True)


def main() -> None:
    say, args = say_of(), sys.argv[1:]
    if args[0] == "lines":
        total = 0
        for slug in args[1:] or say:
            for reel in REELS:
                n, have = len("\n\n".join(say[slug][reel])), all(file_of(slug, x).exists() for x in say[slug][reel])
                total += 0 if have else n
                print(f"{slug:24} {reel:8} {n:4} characters  {'voiced' if have else 'missing'}")
        print(f"missing: {total} characters = about {round(0.4425 * total)} credits through the API, {round(0.5 * total)} through the MCP with its discount")
    elif args[0] == "read":
        for reel in args[2:] or REELS:
            if not all(file_of(args[1], x).exists() for x in say[args[1]][reel]):
                read(args[1], reel, say[args[1]][reel])
    elif args[0] == "take":
        take(args[1], args[2], say[args[1]][args[2]], args[3])


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "tools"))
    main()
