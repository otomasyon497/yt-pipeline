"""Height-coloured shaded relief: the map picture of script.map_terrain views (2026-12-13 style study).

USGS 3DEP elevation (public domain, US only) on the Web Mercator grid of a camera view, coloured by height with our
own ramp (valley floors deep green, plateaus olive and tan, high ridges pale stone) and lit from the north-west.
Outside the US the image is transparent, so the satellite picture under it shows there.

image(box, px_width, out)   one WebP for a unit-Mercator box -> its raster placement (layer "hypso") or None
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

import dem
import gibs

CREDIT = "Elevation: USGS 3D Elevation Program (public domain)."
# Height (m) -> colour. Fixed for every view, so a close view and the wide one under it never disagree in colour.
RAMP = [(-60, (34, 66, 50)), (120, (44, 86, 57)), (260, (80, 113, 64)), (420, (132, 137, 82)), (620, (172, 153, 102)),
        (860, (194, 170, 126)), (1150, (213, 197, 165)), (1600, (233, 225, 207)), (2600, (246, 243, 235)),
        (4500, (255, 255, 255))]
LIGHT_AZ, LIGHT_ALT = 315.0, 45.0  # sun from the north-west, the cartographers' convention (hills read raised)
MAX_PX = 4096


def colour(z: np.ndarray) -> np.ndarray:
    stops = np.array([h for h, _ in RAMP], dtype=np.float32)
    rgb = np.array([c for _, c in RAMP], dtype=np.float32)
    zz = np.nan_to_num(z, nan=0.0)
    return np.stack([np.interp(zz, stops, rgb[:, k]) for k in range(3)], axis=-1)


def exaggeration(ground_px_m: float) -> float:
    """Wide views flatten the relief (each pixel averages a whole hillside): lift it more the coarser the pixel."""
    return float(np.clip((ground_px_m / 8.0) ** 0.4, 1.3, 6.0))


def shade(z: np.ndarray, box, exaggerate: float) -> np.ndarray:
    """Light on the ground, 1.0 on flat land (up to ~1.4 on slopes facing the sun, 0 on the far side)."""
    x0, y0, x1, y1 = box
    H, W = z.shape
    px_m = (x1 - x0) * dem.EARTH / W  # Mercator metres per (square) pixel
    v = y0 + (np.arange(H) + 0.5) * (y1 - y0) / H
    ground = (px_m * np.cos(np.arctan(np.sinh(np.pi * (1 - 2 * v)))))[:, None]  # true size at each row's latitude
    filled = np.where(np.isfinite(z), z, np.nanmedian(z) if np.isfinite(z).any() else 0.0)
    gy, gx = np.gradient(filled)
    gx = gx / ground * exaggerate
    gy = gy / ground * exaggerate
    az, alt = math.radians(LIGHT_AZ), math.radians(LIGHT_ALT)
    lx, ly, lz = math.cos(alt) * math.sin(az), math.cos(alt) * math.cos(az), math.sin(alt)
    # normal of z over (east, north) is (-dz/dE, -dz/dN, 1); rows run south, so dz/dN = -gy
    d = (-gx * lx + gy * ly + lz) / np.sqrt(gx * gx + gy * gy + 1.0)
    return np.clip(d, 0.0, 1.0) / lz


def image(box, px_width: int, out: Path, mask=None, paint=None, layer: str = "hypso") -> dict | None:
    """mask(box, (w, h)) -> L image: land 255 (maps.land_mask); water left transparent.
    paint(z, box) -> RGB: other colours over the same relief (rain.py), NaN = transparent; default: by height."""
    x0, y0, x1, y1 = max(0.0, box[0]), max(0.0, box[1]), min(1.0, box[2]), min(1.0, box[3])
    if x1 - x0 <= 1e-9 or y1 - y0 <= 1e-9:
        return None
    W = int(min(max(px_width, 256), MAX_PX))
    H = max(64, round(W * (y1 - y0) / (x1 - x0)))
    if H > MAX_PX:
        W, H = round(W * MAX_PX / H), MAX_PX
    z = dem.fetch_merc((x0, y0, x1, y1), W, H)
    ok = np.isfinite(z)
    if ok.mean() < 0.02:  # nothing of the US in this view
        return None
    lat_mid = math.atan(math.sinh(math.pi * (1 - (y0 + y1))))
    ground = (x1 - x0) * dem.EARTH / W * math.cos(lat_mid)
    light = shade(z, (x0, y0, x1, y1), exaggeration(ground))
    rgb = colour(z) if paint is None else paint(z, (x0, y0, x1, y1))
    ok &= np.isfinite(rgb[..., 0])
    rgb = np.nan_to_num(rgb) * (0.45 + 0.55 * light)[..., None]
    a = np.where(ok, 255.0, 0.0)
    if mask is not None:
        a = a * np.asarray(mask((x0, y0, x1, y1), (W, H)), dtype=np.float32) / 255.0
    alpha = Image.fromarray(a.astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.5))
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    img.putalpha(alpha)
    img = gibs._feather(img)  # soft edges into the wider picture under it
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "WEBP", quality=86, method=4)
    return {"src": out.name, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "layer": layer, "px": W}
