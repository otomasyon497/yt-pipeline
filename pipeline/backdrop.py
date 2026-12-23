"""The photograph behind a text card (number, quotation, clipping): `backdrop` of a shot, same picture sources and licence rules as photos.

A card on an empty dark ground says less than it could (New Jersey, 2026-12-23: seven number cards and four quotations in one film). A
landscape picture fills the screen, soft and dark enough for the letters; a portrait stands at the right, clearly recognisable, and fades
out towards the text (the speaker beside his words).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from config import HEIGHT, WIDTH

GROUND = (13, 17, 32)  # theme.ts colors.bg
PORTRAIT = 1.12  # narrower than this (width / height): beside the text instead of behind it
LEVEL = 74.0  # mean brightness (0-255) that a full-screen picture is brought down to: white and gold letters stay readable


def make(src: Path, out: Path, crop=None) -> str:
    """Writes the 16:9 ground to `out`; "side" = a portrait at the right (the text keeps to the left), "full" = behind everything."""
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        if crop:
            w, h = im.size
            im = im.crop((round(crop[0] * w), round(crop[1] * h), round(crop[2] * w), round(crop[3] * h)))
        im.load()
    if im.width / im.height < PORTRAIT:
        tall = ImageOps.fit(im, (min(860, round(HEIGHT * im.width / im.height)), HEIGHT), Image.LANCZOS, centering=(0.5, 0.35))
        a = np.asarray(ImageEnhance.Color(tall).enhance(0.8), np.float32) * 0.86
        ramp = np.clip(np.linspace(0, 1, tall.width) / 0.42, 0, 1) ** 1.3  # fades out towards the text
        full = np.ones((HEIGHT, WIDTH, 3), np.float32) * np.array(GROUND, np.float32)
        x0 = WIDTH - tall.width
        full[:, x0:] = a * ramp[None, :, None] + full[:, x0:] * (1 - ramp[None, :, None])
        mode = "side"
    else:
        wide = ImageOps.fit(im, (WIDTH, HEIGHT), Image.LANCZOS).filter(ImageFilter.GaussianBlur(4))
        a = np.asarray(ImageEnhance.Color(wide).enhance(0.75), np.float32)
        a *= min(0.62, LEVEL / max(1.0, float(a.mean())))
        x = np.linspace(0, 1, WIDTH)
        shade = np.interp(x, [0, 0.55, 1], [0.62, 0.8, 1.0])  # darker where the letters stand
        full = a * shade[None, :, None] + np.array(GROUND, np.float32) * (1 - shade[None, :, None]) * 0.9
        mode = "full"
    Image.fromarray(np.clip(full, 0, 255).astype(np.uint8)).save(out, "JPEG", quality=90)
    return mode
