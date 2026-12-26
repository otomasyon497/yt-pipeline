"""Cuts a person out of an old photograph for a cover (2026-12-26, West Virginia's miner): a rough outline drawn by hand, the exact edge found by
the picture itself (random walker in a band round the outline: the edge goes where the brightness jumps). No model, no download.

    %USERPROFILE%\\.yt-pipeline\\venv\\Scripts\\python.exe tools/cut_out.py episodes/<slug>/covers-new/<name>.cut.json

<name>.cut.json: {"photo": "File:... .jpg" (Commons, public domain only), "scale": 1000,      # the width the points below were read at
                  "outline": [[x, y], ...], "holes": [[[x, y], ...]], "band": 14, "crop": [x0, y0, x1, y1], "soft": 0.18}
Writes <name>.png (RGBA) and <name>_check.jpg (the figure on red and on green: look at the edge before using it) beside it.
A cover shows only adults who are no public figures, from a photograph of that very place, and says so in the film (rule of 24 December 2026).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy import sparse
from scipy.sparse.linalg import LinearOperator, cg

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import commons  # noqa: E402


def walker(img: np.ndarray, fore: np.ndarray, back: np.ndarray, beta: float = 260.0) -> np.ndarray:
    """Probability of belonging to the figure: 1 on `fore`, 0 on `back`, in between by a walk that dislikes steps of brightness."""
    h, w = fore.shape
    number = np.arange(h * w).reshape(h, w)
    rows, cols, vals = [], [], []
    for a, b, d in ((number[:, :-1], number[:, 1:], img[:, 1:] - img[:, :-1]), (number[:-1], number[1:], img[1:] - img[:-1])):
        k = np.exp(-beta * (d ** 2).sum(-1)) + 1e-4
        rows += [a.ravel(), b.ravel()]
        cols += [b.ravel(), a.ravel()]
        vals += [k.ravel(), k.ravel()]
    weights = sparse.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(h * w, h * w))
    free = ~(fore | back).ravel()
    degree = np.asarray(weights.sum(1)).ravel()
    laplace = sparse.diags(degree) - weights
    own = laplace[free][:, free]
    rhs = weights[free][:, fore.ravel()].sum(1)
    dia = own.diagonal()
    p, info = cg(own, np.asarray(rhs).ravel(), rtol=1e-4, maxiter=4000, M=LinearOperator(own.shape, lambda x: x / dia))
    if info:
        print(f"  the walk stopped after {info} rounds: look at the edge")
    out = fore.astype(np.float32).ravel()
    out[free] = p
    return out.reshape(h, w)


def main() -> None:
    path = Path(sys.argv[1])
    spec = json.loads(path.read_text(encoding="utf-8"))
    file, credit = commons.fetch(spec["photo"])
    full = Image.open(file).convert("RGB")
    k = full.width / spec["scale"]
    x0, y0, x1, y1 = (round(v * k) for v in spec.get("crop", (0, 0, spec["scale"], full.height / k)))
    pic = full.crop((x0, y0, x1, y1))
    half = pic.resize((pic.width // 2, pic.height // 2), Image.LANCZOS)  # the edge is found at half size
    at = lambda pts: [((x * k - x0) / 2, (y * k - y0) / 2) for x, y in pts]
    shape = Image.new("L", half.size, 0)
    d = ImageDraw.Draw(shape)
    d.polygon(at(spec["outline"]), fill=255)
    for hole in spec.get("holes", []):
        d.polygon(at(hole), fill=0)
    inside = np.asarray(shape) > 127
    band = spec.get("band", 14) * k / 2
    fore, back = ndi.distance_transform_edt(inside) > band, ndi.distance_transform_edt(~inside) > band
    # the picture's own rim is no edge of the figure: what the outline cuts there belongs to it
    img = ndi.gaussian_filter(np.asarray(half, np.float32) / 255, (0.8, 0.8, 0))
    p = walker(img, fore, back)
    label, n = ndi.label(p > 0.5)
    if n > 1:  # crumbs beside the figure go
        big = 1 + int(np.argmax(ndi.sum_labels(np.ones_like(p), label, range(1, n + 1))))
        p[(p > 0.5) & (label != big)] = 0
    soft = spec.get("soft", 0.18)
    alpha = np.clip((p - (0.5 - soft)) / (2 * soft), 0, 1)
    alpha = Image.fromarray((alpha * 255).astype(np.uint8)).resize(pic.size, Image.BICUBIC)
    out = pic.convert("RGBA")
    out.putalpha(alpha)
    dst = path.with_name(path.name.replace(".cut.json", ".png"))
    out.save(dst, optimize=True)
    sheet = Image.new("RGB", (2 * pic.width, pic.height))
    for n, colour in enumerate(((200, 30, 30), (40, 120, 60))):
        ground = Image.new("RGB", pic.size, colour)
        ground.paste(out, mask=alpha)
        sheet.paste(ground, (n * pic.width, 0))
    sheet.thumbnail((1500, 1500))
    sheet.save(dst.with_name(dst.stem + "_check.jpg"), quality=88)
    print(f"cut out: {dst} {out.size} | {credit}")


if __name__ == "__main__":
    main()
