"""The photographs of the opening of 25 Dec 2026, evening, made from the originals on Commons (public domain / CC0, see the .json files):
the lump cut out of its museum corner, the copper bars of 1906 in copper colour, the miners with room for words, the winter picture lighter.
venv python -I photos2.py <Ontonagon Copper Boulder.jpg> <Copper for shipment ... 1.jpg> <Just Up ... tiff> <Shelldrake ... JPG> <Independence Day 1909 jpg>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
Image.MAX_IMAGE_PIXELS = None
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def mask_of(size, pts, blur):
    k = 2
    m = Image.new("L", (size[0] * k, size[1] * k), 0)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in pts], fill=255)
    return m.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))


def ramp(v, stops):
    """Grey 0..1 to a colour between the stops."""
    x = [s[0] for s in stops]
    return np.stack([np.interp(v, x, [s[1][c] for s in stops]) for c in range(3)], -1)


def keep(name, licence, credit):
    (HERE / f"{name}.json").write_text(json.dumps({"licence": licence, "credit": credit}), encoding="utf-8")


W = "https://commons.wikimedia.org/wiki/"
boulder, bars, miners, winter, crowd = (Image.open(p).convert("RGB") for p in sys.argv[1:6])

# 1. the lump: outline traced by hand; more light and local contrast, warmer, its copper stays where it shines in the original
edge = [(331, 606), (340, 570), (360, 536), (400, 511), (440, 489), (500, 445), (545, 413), (600, 406), (645, 385), (720, 384), (800, 366), (877, 331), (884, 340),
        (904, 337), (950, 301), (1000, 268), (1080, 270), (1120, 278), (1200, 267), (1260, 274), (1300, 286), (1345, 291), (1388, 304), (1412, 330), (1416, 372), (1450, 377),
        (1476, 378), (1490, 395), (1500, 425), (1510, 452), (1505, 490), (1491, 522), (1484, 550), (1489, 600), (1494, 650), (1484, 690), (1464, 706), (1430, 731), (1414, 770),
        (1400, 791), (1370, 811), (1344, 846), (1310, 871), (1290, 896), (1230, 909), (1150, 903), (1080, 911), (1000, 921), (940, 919), (880, 914), (830, 899), (800, 879),
        (740, 847), (700, 841), (660, 838), (610, 823), (580, 799), (550, 779), (536, 745), (515, 716), (480, 713), (430, 726), (400, 722), (375, 699), (350, 664), (340, 640)]
box = (310, 248, 1530, 940)
m = np.asarray(mask_of(boulder.size, edge, 1.0).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(1.8)).crop(box), np.float32) / 255
v = np.asarray(boulder.crop(box), np.float32) / 255
v = ndi.gaussian_filter(v, (0.7, 0.7, 0))
v = np.clip((v - 0.06) / 0.72, 0, 1) ** 0.82
v = np.clip(v + (v - ndi.gaussian_filter(v, (9, 9, 0))) * 0.9, 0, 1)
grey = v.mean(-1)
copper = ramp(grey, [(0, (0.06, 0.02, 0.01)), (0.3, (0.42, 0.17, 0.07)), (0.6, (0.90, 0.46, 0.21)), (0.85, (1.0, 0.76, 0.52)), (1, (1.0, 0.94, 0.84))])
v = v * 0.30 + copper * 0.70
yy, xx = np.mgrid[0:v.shape[0], 0:v.shape[1]].astype(np.float32)
v *= (0.62 + 0.62 * smooth(1.05, 0.0, np.hypot(xx / v.shape[1] - 0.62, (yy / v.shape[0] - 0.12) * 0.9)))[..., None]  # light from above right
Image.fromarray((np.dstack([np.clip(v, 0, 1), m]) * 255 + 0.5).astype(np.uint8), "RGBA").save(HERE / "lump.png")
keep("lump", "CC0", "Ontonagon Copper Boulder (cut out, warmer light) - Ian Shackleford - CC0 - " + W + "File:Ontonagon_Copper_Boulder.jpg")

# 2. the bars: only the copper gets its colour, the harbour stays grey
w, h = bars.size
pts = [(0, .604), (.15, .574), (.165, .545), (.25, .524), (.315, .502), (.333, .484), (.345, .452), (.365, .436), (.42, .438), (.43, .405), (.468, .40), (.474, .408), (.516, .406),
       (.523, .386), (.497, .372), (.515, .356), (.588, .352), (.602, .362), (.70, .352), (.72, .372), (.756, .412), (.754, .47), (.775, .50), (.779, .545), (.797, .565), (.819, .603),
       (.815, .616), (.705, .616), (.716, .634), (.72, .655), (.80, .659), (.862, .66), (.886, .72), (.903, .79), (.985, .82), (.985, .85), (.932, .832), (.946, .90), (.958, .965),
       (.957, 1), (.448, 1), (.47, .918), (.42, .967), (.37, .957), (.30, .946), (.25, .942), (.20, .921), (.10, .897), (0, .892)]
top = round(0.285 * h)
cut = (0, top, w, top + round(w * 9 / 16))
m = mask_of(bars.size, [(x * w, y * h) for x, y in pts], 3).crop(cut).resize((2560, 1440), Image.LANCZOS)
g = np.asarray(bars.crop(cut).resize((2560, 1440), Image.LANCZOS).convert("L"), np.float32) / 255
g = np.clip((g - 0.02) / 0.95, 0, 1)
m = np.asarray(m, np.float32) / 255
lit = np.clip(g ** 0.70 * 1.10 + (g - ndi.gaussian_filter(g, 12)) * 0.45, 0, 1)
copper = ramp(lit, [(0, (0.07, 0.02, 0.01)), (0.25, (0.38, 0.14, 0.05)), (0.5, (0.80, 0.37, 0.14)), (0.72, (1.0, 0.62, 0.33)), (0.9, (1.0, 0.84, 0.66)), (1, (1.0, 0.95, 0.88))])
cool = np.clip(g ** 1.08, 0, 1)[..., None] * np.array([0.72, 0.80, 0.90])
v = cool * (1 - m[..., None]) + copper * m[..., None]
Image.fromarray((np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8)).save(HERE / "bars.jpg", quality=93)
keep("bars", "Public domain", "Copper for shipment, Houghton, Mich. (the copper coloured) - Detroit Publishing Co., around 1906 - Public domain - " + W + "File:Copper_for_shipment,_Houghton,_Mich._1.jpg")


def develop(img, box, gamma, colour, grain, size=(2560, 1440)):
    W0, H0 = img.size
    img = img.crop(tuple(round(q * s) for q, s in zip(box, (W0, H0, W0, H0))))
    img = img.filter(ImageFilter.MedianFilter(3)) if grain else img
    v = np.asarray(img.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(grain)), np.float32) / 255
    lo, hi = np.percentile(v, 0.5), np.percentile(v, 99.6)
    v = np.clip((v - lo) / (hi - lo), 0, 1) ** gamma
    grey = v.mean(-1, keepdims=True)
    v = np.clip(grey + (v - grey) * colour, 0, 1)
    v = np.clip(v + (v - ndi.gaussian_filter(v, (8, 8, 0))) * 0.5, 0, 1)
    return v * v * (3 - 2 * v) * 0.4 + v * 0.6


wide = lambda im, x0, x1, y0: (x0, y0, x1, y0 + (x1 - x0) * im.width * 9 / 16 / im.height)
# 3. the miners on the left four fifths, the picture runs into the dark at the right: words stand there and touch nobody
part = 0.80
W0, H0 = miners.size
x0, x1, y0 = 0.150, 0.872, 0.385
high = (x1 - x0) * W0 / part * 9 / 16 / H0
v = np.zeros((1440, 2560, 3))
v[:, :round(2560 * part)] = develop(miners, (x0, y0, x1, y0 + high), 0.72, 1.3, 1.2, (round(2560 * part), 1440))
xx = np.linspace(0, 1, 2560)
v = v * (1 - smooth(0.585, 0.755, xx))[None, :, None] + np.array([0.045, 0.040, 0.022]) * smooth(0.585, 0.755, xx)[None, :, None]
Image.fromarray((np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8)).save(HERE / "miners.jpg", quality=93)
# 4. the winter picture, lighter
v = develop(winter, wide(winter, 0.336, 1.0, 0.285), 0.66, 1.0, 0.0)
v = np.clip(v * np.array([1.0, 1.01, 1.03]), 0, 1)
Image.fromarray((v * 255 + 0.5).astype(np.uint8)).save(HERE / "winter.jpg", quality=93)
keep("winter", "Public domain", "Shelldrake Historic Marker & Bldgs (cropped, lighter; falling flakes drawn) - Wpwatchdog - Public domain - " + W + "File:Shelldrake_Historic_Marker_%26_Bldgs.JPG")
# 5. the crowd of 1909, without the shop sign that stood under our caption
v = develop(crowd, wide(crowd, 0.10, 0.985, 0.345), 0.88, 0.9, 0.0)
Image.fromarray((v * 255 + 0.5).astype(np.uint8)).save(HERE / "crowd.jpg", quality=93)
for n in ("lump.png", "bars.jpg", "miners.jpg", "winter.jpg", "crowd.jpg"):
    print(n, Image.open(HERE / n).size)
