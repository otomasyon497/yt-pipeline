"""One picture of a whole Instagram series, to look at before scheduling: python tools/ig_sheet.py <slug> -> <series folder>/all.jpg"""
import sys
from pathlib import Path
from PIL import Image

for slug in sys.argv[1:]:
    d = Path.home() / "Videos/yt-pipeline/instagram" / slug
    rows = [Image.open(d / f"{n}_sheet.jpg").convert("RGB") for n in ("reel_mystery", "reel_number", "reel_zoom", "carousel", "story") if (d / f"{n}_sheet.jpg").exists()]
    day = sorted(d.glob("daily_*.jpg")) + ([d / "story_link.jpg"] if (d / "story_link.jpg").exists() else [])
    if day:
        r = Image.new("RGB", (216 * len(day), 384))
        for i, p in enumerate(day):
            r.paste(Image.open(p).convert("RGB").resize((216, 384)), (216 * i, 0))
        rows.append(r)
    w = 1560
    rows = [r.resize((w, round(r.height * w / r.width))) if r.width > w else r for r in rows]
    out = Image.new("RGB", (w, sum(r.height + 6 for r in rows)), (90, 90, 90))
    y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.height + 6
    out.save(d / "all.jpg", quality=84)
    print(d / "all.jpg", out.size)
