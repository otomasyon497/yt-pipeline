"""The three photographs of the draft opening cut to 16:9 (public domain; sources in films/*.json). venv python photos.py"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent


def cut(name, x0, x1, y0, gamma):
    im = Image.open(HERE / f"{name}_full.jpg").convert("RGB")
    w, h = im.size
    hh = (x1 - x0) * w * 9 / 16
    im = im.crop((round(x0 * w), round(y0 * h), round(x1 * w), round(y0 * h + hh))).resize((1920, 1080), Image.LANCZOS)
    v = np.asarray(im, np.float32) / 255
    lo, hi = np.percentile(v, 0.5), np.percentile(v, 99.6)
    v = np.clip((v - lo) / (hi - lo), 0, 1) ** gamma
    v = np.clip(v + (v - ndi.gaussian_filter(v, (5, 5, 0))) * 0.4, 0, 1)
    Image.fromarray((v * 255 + 0.5).astype(np.uint8)).save(HERE / f"{name}.jpg", quality=92)
    print(name, "ends at", round(y0 + hh / h, 3))


cut("washhouse", 0.03, 0.955, 0.205, 0.85)
cut("lewis", 0.045, 0.955, 0.13, 0.85)
cut("keystone", 0.0, 1.0, 0.08, 0.95)
