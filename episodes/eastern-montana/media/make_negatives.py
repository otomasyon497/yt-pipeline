"""negative1/2.jpg: two public-domain photos by Evelyn Cameron as her glass plates showed them (inverted, cool glass tone, dark rim).

python episodes/eastern-montana/media/make_negatives.py   (needs the internet once)
"""
import io
import json
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageOps

UA = {"User-Agent": "yt-pipeline/1.0 (educational map videos)"}
HERE = Path(__file__).parent


def grey(title, width):  # a rendition just under the original's width: Wikimedia limits originals harder
    for wait in (0, 15, 40):
        time.sleep(wait)
        j = requests.get("https://commons.wikimedia.org/w/api.php", params={"action": "query", "titles": "File:" + title, "prop": "imageinfo",
                         "iiprop": "url", "iiurlwidth": width, "format": "json"}, headers=UA, timeout=40).json()
        r = requests.get(next(iter(j["query"]["pages"].values()))["imageinfo"][0]["thumburl"], headers=UA, timeout=60)
        if r.ok and r.headers["content-type"].startswith("image"):
            return Image.open(io.BytesIO(r.content)).convert("L")
        print(title, r.status_code, r.headers.get("retry-after"))
    raise SystemExit("no picture")


for name, title, year, trim, width in [("negative1", "1912photoEvelynCameronRanchLonetreeMT.jpg", 1912, 0, 960), ("negative2", "Cameron Alec Flower Montana 1898.jpg", 1898, 5, 600)]:
    im = grey(title, width)
    im = ImageOps.autocontrast(im.crop((trim, trim, im.width - trim, im.height - trim)), cutoff=0.5)
    im = im.resize((1600, round(1600 * im.height / im.width)), Image.LANCZOS)
    out = ImageOps.colorize(ImageOps.invert(im), black="#07090c", mid="#6f7f88", white="#e9f1f2", midpoint=128)
    d = ImageDraw.Draw(out)
    for k in range(14):
        d.rectangle((k, k, out.width - 1 - k, out.height - 1 - k), outline=(12 + k * 2, 15 + k * 2, 19 + k * 2))
    out.save(HERE / f"{name}.jpg", quality=93)
    (HERE / f"{name}.json").write_text(json.dumps({"licence": "Public domain", "source": "File:" + title,
        "credit": f"Evelyn Cameron, {year}, Public domain, via Wikimedia Commons (shown as a negative)"}, indent=1) + "\n", encoding="utf-8")
    print(name, out.size)
