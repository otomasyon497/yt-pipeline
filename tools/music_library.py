"""Add YouTube Audio Library tracks to the mood library, encrypted for the public repo.

    python tools/music_library.py add calm "C:/Users/<you>/Downloads/Some Track.mp3" [...]
    python tools/music_library.py list

Moods: calm, curious, tension (chapter moods in script.json). Use only tracks marked "attribution not required".
The plain copy stays on this PC in music/library/<mood>/ (git-ignored); the repo gets
music/library-enc/<mood>/<file>.enc (openssl aes-256-cbc, pbkdf2), which render.yml decrypts with the MUSIC_KEY
secret. The key lives only in %USERPROFILE%/.yt-pipeline/music.key; on first use it is made and sent to GitHub with
`gh secret set MUSIC_KEY` (read from the file, never printed).
"""
from __future__ import annotations

import secrets
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "music" / "library"
ENC = ROOT / "music" / "library-enc"
KEY = Path.home() / ".yt-pipeline" / "music.key"
MOODS = ("calm", "curious", "tension")
EXT = {".mp3", ".ogg", ".flac", ".wav"}  # pipeline/music.py LIB_EXT


def openssl() -> str:
    for cand in (shutil.which("openssl"), "C:/Program Files/Git/usr/bin/openssl.exe",
                 "C:/Program Files/Git/mingw64/bin/openssl.exe"):
        if cand and Path(cand).exists():
            return cand
    sys.exit("openssl not found (Git for Windows ships one)")


def ensure_key() -> None:
    if KEY.exists():
        return
    if any(ENC.rglob("*.enc")):
        # Second-PC guard (2026-12-12): the repo already holds tracks encrypted with the existing key. A new key would
        # overwrite the MUSIC_KEY secret and the runner could no longer decrypt any of them.
        sys.exit(f"{KEY} is missing but music/library-enc already has tracks: copy music.key from the main PC "
                 "(docs/new-pc-setup.md, step 2). A new key would break every render.")
    KEY.parent.mkdir(parents=True, exist_ok=True)
    KEY.write_text(secrets.token_hex(32), encoding="ascii")  # no newline: "file:" and "env:" must read the same string
    with KEY.open("rb") as f:
        subprocess.run(["gh", "secret", "set", "MUSIC_KEY"], stdin=f, cwd=ROOT, check=True)
    print(f"new key {KEY} (stays on this PC); MUSIC_KEY secret set on GitHub")


def add(mood: str, files: list[str]) -> None:
    if mood not in MOODS:
        sys.exit(f"mood must be one of {', '.join(MOODS)}")
    ensure_key()
    tool = openssl()
    for name in files:
        src = Path(name)
        if src.suffix.lower() not in EXT:
            sys.exit(f"{src.name}: not a track ({', '.join(sorted(EXT))})")
        plain = LIB / mood / src.name
        plain.parent.mkdir(parents=True, exist_ok=True)
        if src.resolve() != plain.resolve():
            shutil.copy2(src, plain)
        enc = ENC / mood / (src.name + ".enc")
        enc.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([tool, "enc", "-aes-256-cbc", "-pbkdf2", "-salt", "-pass", f"file:{KEY.as_posix()}",
                        "-in", plain.as_posix(), "-out", enc.as_posix()], check=True)
        back = subprocess.run([tool, "enc", "-d", "-aes-256-cbc", "-pbkdf2", "-pass", f"file:{KEY.as_posix()}",
                               "-in", enc.as_posix()], check=True, capture_output=True).stdout
        if back != plain.read_bytes():
            enc.unlink()
            sys.exit(f"{src.name}: encrypt/decrypt round trip failed, nothing added")
        print(f"{mood}: {src.name} ({plain.stat().st_size / 1e6:.1f} MB) -> {enc.relative_to(ROOT).as_posix()}")


def show() -> None:
    for mood in MOODS:
        names = sorted(p.name[:-4] for p in (ENC / mood).glob("*.enc"))
        print(f"{mood}: {len(names)} {'; '.join(names)}")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "add":
        add(sys.argv[2], sys.argv[3:])
    elif sys.argv[1:] == ["list"]:
        show()
    else:
        sys.exit(__doc__)
