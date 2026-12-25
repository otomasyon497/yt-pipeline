"""A plain car from the side, drawn for the scale of the copper lump (3,700 lb, about a mid-size car). python car.py"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

K, W, H = 4, 1040, 340


def curve(pts, n=14):
    p = np.array(pts, float)
    p = np.vstack([p[0], p, p[-1]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(v * K) for v in np.vstack([*out, p[-1:]]) + (20, 20)]


def layer(shapes):
    m = Image.new("L", (W * K, H * K), 0)
    d = ImageDraw.Draw(m)
    for kind, what, v in shapes:
        (d.polygon if kind == "p" else d.ellipse)(what, fill=v)
    return np.asarray(m.resize((W, H), Image.LANCZOS), np.float32) / 255


wheel = lambda x, r: ("e", [((x - r) + 20) * K, (236 - r + 20) * K, ((x + r) + 20) * K, (236 + r + 20) * K])
top = [(8, 206), (6, 165), (20, 128), (62, 112), (150, 104), (205, 84), (290, 34), (385, 10), (500, 6), (596, 20), (668, 62), (728, 98), (850, 112), (938, 132), (984, 164), (994, 202), (984, 226)]
body = layer([("p", curve(top) + [((984 + 20) * K, 240 * K + 20 * K), (28 * K, 260 * K), ((8 + 20) * K, (206 + 20) * K)], 255), (*wheel(212, 78), 0), (*wheel(792, 78), 0)])
glass = layer([("p", curve([(232, 92), (302, 44), (388, 24), (436, 21)]) + [((436 + 20) * K, 114 * K), ((226 + 20) * K, 114 * K)], 255),
               ("p", curve([(456, 20), (510, 20), (588, 34), (648, 68), (690, 96)]) + [((690 + 20) * K, 116 * K), ((456 + 20) * K, 114 * K)], 255)])
tyre = layer([(*wheel(212, 64), 255), (*wheel(792, 64), 255)])
rim = layer([(*wheel(212, 40), 255), (*wheel(792, 40), 255)])
hub = layer([(*wheel(212, 12), 255), (*wheel(792, 12), 255)])
door = layer([("p", [(466 * K, 114 * K), (470 * K, 114 * K), (474 * K, 236 * K), (470 * K, 236 * K)], 255), ("p", [(700 * K, 118 * K), (704 * K, 118 * K), (676 * K, 236 * K), (672 * K, 236 * K)], 255),
              ("p", [(20 * K, 176 * K), (1006 * K, 184 * K), (1006 * K, 187 * K), (20 * K, 179 * K)], 160)])
lamps = layer([("p", [(960 * K, 156 * K), (1000 * K, 172 * K), (1008 * K, 190 * K), (966 * K, 178 * K)], 255), ("p", [(26 * K, 150 * K), (44 * K, 148 * K), (42 * K, 182 * K), (26 * K, 184 * K)], 200)])
y = np.linspace(0, 1, H)[:, None, None]
img = np.array([226, 234, 244], np.float32) * (1.05 - 0.55 * y) * np.ones((H, W, 1), np.float32)
for m, c in ((door, (70, 82, 100)), (glass, (26, 38, 58)), (lamps, (255, 246, 214))):
    img = img * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]
wheels = np.maximum(tyre, 0)
img = img * (1 - wheels[..., None]) + np.array([24, 26, 32], np.float32) * wheels[..., None]
img = img * (1 - rim[..., None]) + np.array([176, 186, 200], np.float32) * rim[..., None]
img = img * (1 - hub[..., None]) + np.array([60, 66, 78], np.float32) * hub[..., None]
a = np.maximum(body, tyre)
Image.fromarray(np.dstack([img.clip(0, 255), a * 255]).astype(np.uint8), "RGBA").save(Path(__file__).with_name("car.png"))
