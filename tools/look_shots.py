"""Look at photo and film shots of an episode on this PC, before the render: python tools/look_shots.py <slug> <shot id>...

Draws the first, middle and last moment of each shot with the render's own code (captions, frame, film rim) and puts them in
build/look/<slug>/sheet.jpg. Rule since 2026-12-23: every photo or film that was changed after the last render is looked at here."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import run  # noqa: E402
from schema import load_script  # noqa: E402

FPS, FRAMES = 24, 124
LOOKS = (14, 66, 118)  # frames of a shot


def main(slug: str, ids: list[str]) -> None:
    home = ROOT / "build" / "look" / slug
    pub = run.PUBLIC_MEDIA = home / "public" / "media"
    pub.mkdir(parents=True, exist_ok=True)
    script = load_script(ROOT / "episodes" / slug / "script.json")
    of = {f"c{c:02d}p{p:02d}s{s:02d}": shot for c, ch in enumerate(script.chapters, 1) for p, pa in enumerate(ch.paragraphs, 1) for s, shot in enumerate(pa.shots, 1)}
    wrong = [i for i in ids if i not in of or of[i].type not in ("photo", "film")]
    if wrong or not ids:
        sys.exit(f"photo or film shots only; not possible: {', '.join(wrong) or 'none given'}")
    units = [{"id": i, "kind": "shot", "subs": [{"src": of[i]}], "drawFrames": FRAMES} for i in ids]
    fits, _ = run.photos_first(script, units)
    shots = []
    for k, i in enumerate(ids):
        src = of[i]
        s = {"id": i, "visual": src.type, "startFrame": k * FRAMES, "durationFrames": FRAMES, "transitionIn": 0, "media": f"{i}.jpg", "texts": [], "onScreenText": src.on_screen_text,
             "kenBurns": dict(zip(("z0", "z1", "x0", "x1", "y0", "y1"), (1.14, 1.045, -2, 2, -1, 1))), "photoFit": fits.get(i)}
        if src.on_screen_text:
            s["texts"].append({"text": src.on_screen_text, "from": 6, "countUp": None})
        if src.type == "film":
            seconds = FRAMES / FPS
            path, _ = run.commons.fetch_video(src.film)
            crop = src.photo_crop or run.media.film_rim(path, src.film_start, seconds)
            size, clip = run.media.film_size(path, crop), pub / f"{i}.mp4"
            run.media.normalize_clip(path, clip, seconds, start=src.film_start, crop=crop, size=size)
            s["media"] = clip.name
            if size:
                run.media.film_backdrop(clip, pub / f"{i}_bg.jpg", seconds)
                s.update(photoFit="contain", photoSize=list(size))
            if src.film_year:
                s["texts"].append({"text": str(src.film_year), "from": 4, "countUp": None, "kind": "film", "hold": FRAMES})
        elif s["photoFit"] == "contain":
            with Image.open(pub / s["media"]) as im:
                s["photoSize"] = list(im.size)
        shots.append(s)
    timeline = {"fps": FPS, "width": 1920, "height": 1080, "uiScale": 1.0, "totalFrames": len(ids) * FRAMES, "showCaptions": False, "mapStyle": "satellite", "look": script.look or "none", "shots": shots, "words": [],
                "chapters": [], "endCard": None}
    (home / "timeline.json").write_text(json.dumps(timeline), encoding="utf-8")
    stills = home / "stills"
    for old in stills.glob("*.jpg"):
        old.unlink()
    frames = ",".join(str(k * FRAMES + x) for k in range(len(ids)) for x in LOOKS)
    subprocess.run(["node", "stills.mjs", str(home / "timeline.json"), str(stills), frames, str(pub.parent)], cwd=ROOT / "remotion", check=True)
    w, h = 640, 360
    sheet = Image.new("RGB", (w * len(LOOKS), h * len(ids)))
    for n, path in enumerate(sorted(stills.glob("*.jpg"))):
        with Image.open(path) as im:
            sheet.paste(im.resize((w, h)), ((n % len(LOOKS)) * w, (n // len(LOOKS)) * h))
    sheet.save(home / "sheet.jpg", quality=88)
    print(home / "sheet.jpg")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
