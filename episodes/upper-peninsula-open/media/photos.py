"""The two old photographs of the new opening, cut to 16:9 and developed like the cover (public domain, see the .json files).
venv python -I photos.py <the miners' TIFF from Commons> <the 1909 crowd's JPEG from Commons>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent


def develop(img: Image.Image, box, gamma: float, colour: float, grain: float) -> Image.Image:
    w, h = img.size
    img = img.convert("RGB").crop(tuple(round(v * s) for v, s in zip(box, (w, h, w, h))))
    img = img.filter(ImageFilter.MedianFilter(3)) if grain else img
    img = img.resize((1920, 1080), Image.LANCZOS).filter(ImageFilter.GaussianBlur(grain))
    v = np.asarray(img, np.float32) / 255
    lo, hi = np.percentile(v, 0.5), np.percentile(v, 99.6)
    v = np.clip((v - lo) / (hi - lo), 0, 1) ** gamma
    grey = v.mean(-1, keepdims=True)
    v = np.clip(grey + (v - grey) * colour, 0, 1)
    v = np.clip(v + (v - ndi.gaussian_filter(v, (6, 6, 0))) * 0.5, 0, 1)
    v = v * v * (3 - 2 * v) * 0.4 + v * 0.6
    return Image.fromarray((v * 255 + 0.5).astype(np.uint8))


Image.MAX_IMAGE_PIXELS = None
miners, crowd = Image.open(sys.argv[1]), Image.open(sys.argv[2])
wide = lambda im, x0, x1, y0: (x0, y0, x1, y0 + (x1 - x0) * im.width * 9 / 16 / im.height)
develop(miners, wide(miners, 0.072, 0.885, 0.372), 0.72, 1.35, 1.0).save(HERE / "miners.jpg", quality=92)
develop(crowd, wide(crowd, 0.02, 0.985, 0.265), 0.92, 0.9, 0.0).save(HERE / "crowd.jpg", quality=92)
W = "https://commons.wikimedia.org/wiki/"
(HERE / "miners.json").write_text(json.dumps({"licence": "Public domain", "credit": "Just Up, Hecla Shaft No. 2, Calumet, Mich. (cropped) - Detroit Publishing Co., 1906; scan: New York Public Library - Public domain - "
                                              + W + "File:Just_Up,_Hecla_Shaft_No._2,_Calumet,_Mich_(NYPL_b12647398-68601).tiff"}), encoding="utf-8")
(HERE / "crowd.json").write_text(json.dumps({"licence": "Public domain", "credit": "Independence Day, Calumet, 1909 (cropped) - Keweenaw National Historical Park - Public domain - "
                                             + W + "File:Independence_Day,_Keweenaw_National_Historical_Park,_1909._(97146159a2764afeb269acd23576f9bf).jpg"}), encoding="utf-8")
