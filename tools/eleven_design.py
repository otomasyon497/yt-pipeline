"""Design an original channel voice with ElevenLabs Voice Design (text-to-voice), listen, then save the chosen one.

  python tools/eleven_design.py make [--model v4]   # (default v4; v2 runs live in build/voice-design itself)
  python tools/eleven_design.py make            # 5 descriptions -> build/voice-design/ses1..ses5.mp3 (+ extra/)
  python tools/eleven_design.py make --only 3   # redo one description
  python tools/eleven_design.py save ses3 --name "Ink & Orbit Narrator"   # adds that preview to the account

The key comes from ELEVENLABS_API_KEY, which the user sets; this tool never stores it. Previews are spoken on the
Texas Panhandle hook (P0-P4) so the voices are compared on our own material. Every preview the API returns is kept
(the first of each description as sesN.mp3, the others in extra/), with its generated_voice_id in voices.json; the
credit balance is printed before and after so the real cost is known.
"""
import argparse
import base64
import json
import os
import sys
from pathlib import Path

import requests

API = "https://api.elevenlabs.io/v1"
BASE = Path(__file__).resolve().parents[1] / "build" / "voice-design"
MODELS = {"v2": "eleven_multilingual_ttv_v2", "v3": "eleven_ttv_v3", "v4": "eleven_ttv_v4"}
OUT = BASE  # set per run: v2 -> BASE, v3/v4 -> BASE/<model>

TEXT = ("In 1882, Texas wanted the grandest capitol building in America, but it had almost no cash to pay for it. "
        "So it paid with land: three million acres at the top of the state, bigger than Delaware and Rhode Island "
        "together. It still stands, nearly fifteen feet taller than the US Capitol. The land became the Texas "
        "Panhandle, and almost nobody lives there today. So why is this corner of Texas so empty? And what did one "
        "building in Austin have to do with it?")

# The narrator is MALE only (user decision); never add a female description here.
DESCRIPTIONS = {
    1: "A warm, deep American male voice in his forties. Calm documentary narrator with clear diction and a measured, "
       "unhurried pace. Quietly curious, never theatrical. Studio-quality recording.",
    2: "A rich baritone American male voice in his fifties. Grounded, authoritative history-documentary narrator, "
       "steady and deliberate, with a hint of wonder in key lines. Studio-quality recording.",
    3: "An older American male voice in his sixties with a slight gravel. Thoughtful storyteller of the American West, "
       "steady and warm, trustworthy, natural pauses. Studio-quality recording.",
    4: "A young American male voice in his late twenties. Bright, engaged explainer for a geography channel, clear and "
       "friendly, moderate pace, not rushed. Studio-quality recording.",
    5: "A smooth, mid-range American male voice in his thirties. Intimate, conversational investigative narrator, as "
       "if telling a friend a surprising story; calm, precise, lightly intrigued. Studio-quality recording.",
}


def key() -> str:
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not k:
        sys.exit("ELEVENLABS_API_KEY is not set. Set it yourself in this terminal (it is not stored by this tool).")
    return k


def balance() -> int:
    r = requests.get(f"{API}/user/subscription", headers={"xi-api-key": key()}, timeout=30)
    r.raise_for_status()
    s = r.json()
    return int(s["character_limit"]) - int(s["character_count"])


def cmd_make(a) -> None:
    model = MODELS[a.model]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "extra").mkdir(exist_ok=True)
    meta_path = OUT / "voices.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    before = balance()
    print(f"credits left: {before:,}  (text {len(TEXT)} characters)")
    for n, desc in DESCRIPTIONS.items():
        if a.only and n != a.only:
            continue
        r = requests.post(f"{API}/text-to-voice/design", params={"output_format": "mp3_44100_128"},
                          headers={"xi-api-key": key(), "Content-Type": "application/json"},
                          json={"voice_description": desc, "text": TEXT, "model_id": model}, timeout=300)
        if r.status_code != 200:
            sys.exit(f"ses{n}: HTTP {r.status_code} {r.text[:400]}")
        previews = r.json()["previews"]
        for i, p in enumerate(previews):
            name = f"ses{n}" if i == 0 else f"ses{n}{'abcdefgh'[i]}"
            path = OUT / (f"{name}.mp3" if i == 0 else f"extra/{name}.mp3")
            path.write_bytes(base64.b64decode(p["audio_base_64"]))
            meta[name] = {"generated_voice_id": p["generated_voice_id"], "description": desc,
                          "duration_secs": p.get("duration_secs"), "model_id": model, "file": str(path.relative_to(OUT))}
            print(f"  {path.relative_to(OUT)}  {p.get('duration_secs', 0):.1f} s")
        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    after = balance()
    print(f"credits left: {after:,}  (spent {before - after:,} so far; the balance settles later at ~1 x text length per description)")


def cmd_save(a) -> None:
    meta = json.loads((OUT / "voices.json").read_text(encoding="utf-8"))
    m = meta[a.preview]
    others = [v["generated_voice_id"] for k, v in meta.items() if k != a.preview]
    r = requests.post(f"{API}/text-to-voice", headers={"xi-api-key": key(), "Content-Type": "application/json"},
                      json={"voice_name": a.name, "voice_description": m["description"],
                            "generated_voice_id": m["generated_voice_id"], "played_not_selected_voice_ids": others},
                      timeout=120)
    if r.status_code != 200:
        sys.exit(f"HTTP {r.status_code} {r.text[:400]}")
    print(f"saved '{a.name}': voice_id {r.json()['voice_id']}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    mk = sub.add_parser("make")
    mk.add_argument("--only", type=int)
    sv = sub.add_parser("save")
    sv.add_argument("preview")
    sv.add_argument("--name", required=True)
    for p in (mk, sv):
        p.add_argument("--model", choices=MODELS, default="v4", help="design model (folder build/voice-design/<model>)")
    a = ap.parse_args()
    global OUT
    OUT = BASE if a.model == "v2" else BASE / a.model
    {"make": cmd_make, "save": cmd_save}[a.cmd](a)


if __name__ == "__main__":
    main()
