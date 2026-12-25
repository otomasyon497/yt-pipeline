"""Two pieces of very wide old panoramas (Library of Congress pictures stitched on Commons, public domain): the pipeline reads such files
only 3,840 px wide, so the piece is cut from the original here. Run with the venv python: panoramas.py <folder for the originals>"""
import json
import sys
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
HERE, KEEP = Path(__file__).resolve().parent, Path(sys.argv[1])
UA = {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
W = "https://commons.wikimedia.org/wiki/"
for name, title, box, who in (
        ("harbor1908", "The_Harbor,_Marquette_Michigan,_c1908.jpg", (0.655, 0.045, 0.9339, 1.0), "Detroit Publishing Co., about 1908"),
        ("calumet1900", "Calumet,_Michigan_panorama_c1900.jpg", (0.385, 0.05, 0.5985, 1.0), "Detroit Publishing Co., about 1900")):
    src = KEEP / title
    if not src.exists():
        KEEP.mkdir(parents=True, exist_ok=True)
        with requests.get("https://commons.wikimedia.org/wiki/Special:FilePath/" + title, headers=UA, stream=True, timeout=300) as r:
            r.raise_for_status()
            with open(src, "wb") as f:
                for part in r.iter_content(1 << 20):
                    f.write(part)
    im = Image.open(src)
    im.draft("L", (im.width // 2, im.height // 2))  # half size is still 3,300 px high
    im = im.convert("L")
    w, h = im.size
    im = im.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)))
    print(name, src.stat().st_size // 1_000_000, "MB", im.size, round(im.width / im.height, 3))
    im = im.resize((2560, 1440), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=2))
    a = np.asarray(im, np.float32)
    lo, hi = np.percentile(a, [0.5, 99.5])
    im = Image.fromarray(np.clip((a - lo) / (hi - lo) * 250 + 3, 0, 255).astype(np.uint8))
    im.save(HERE / f"{name}.jpg", quality=92)
    credit = f"{title[:-4].replace('_', ' ')} (cropped) - {who} - Public domain - {W}File:{title}"
    (HERE / f"{name}.json").write_text(json.dumps({"licence": "Public domain", "credit": credit}, indent=1), encoding="utf-8")
