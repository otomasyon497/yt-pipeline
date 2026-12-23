"""The dark hole on a real photograph (venv python): NASA's ISS024-E-16051 (27 August 2010, from the Space Station) laid on the map.

fit.npz (homography + cubic correction, map pixel -> photo pixel) was measured on 2026-12-23 by matching the photograph's lights with NASA's
Black Marble (315 patches, median rest 0.1 map pixel = 25 m; city borders and the shore lie on the lights). Outside the photograph's frame NASA's
night map (Black Marble 2016) goes on in the photograph's colours, because Delaware and Maryland are not dark.
Writes night_photo.webp + night_photo.json: maps.py uses them for layer="night" in every view they cover.
"""
import json, math, io
from pathlib import Path
import numpy as np, requests
from PIL import Image
from scipy import ndimage as ndi
HERE = Path(__file__).parent; N = HERE.parents[2] / ".cache/geo/njp/night"; R = 6378137.0; E = 2 * math.pi * R
UA = {"User-Agent": "yt-pipeline/1.0 (documentary renderer)"}
merc = lambda lon, lat: (lon / 360 * E, math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R)
m = json.loads((N / "h.json").read_text()); fit = np.load(N / "fit.npz"); h, cu, cv = fit["h"], fit["cu"], fit["cv"]
X0, Y0 = merc(-79.4, 37.75); X1, Y1 = merc(-69.8, 42.45)  # room around the whole of New Jersey in a 16:9 picture
W = 6400; H = round(W * (Y1 - Y0) / (X1 - X0))  # about 125 m a pixel on the ground, twice as fine as the photograph
wide = N / "viirs_wide2.png"
if not wide.exists():
    r = requests.get("https://gibs.earthdata.nasa.gov/wms/epsg3857/best/wms.cgi", params=dict(
        SERVICE="WMS", REQUEST="GetMap", VERSION="1.3.0", LAYERS="VIIRS_Black_Marble", STYLES="", CRS="EPSG:3857", BBOX=f"{X0},{Y0},{X1},{Y1}",
        WIDTH=W // 2, HEIGHT=H // 2, FORMAT="image/png", TIME="2016-01-01"), timeout=90, headers=UA)
    Image.open(io.BytesIO(r.content)).convert("RGB").save(wide)
photo = np.asarray(Image.open(N / "iss024_orig.jpg").convert("RGB"), np.float32).copy(); photo[1066:] = 0  # the caption strip
planes = [ndi.spline_filter(photo[..., c], order=3) for c in range(3)]
pic, inside = np.zeros((H, W, 3), np.float32), np.zeros((H, W), bool)
for top in range(0, H, 256):  # in strips: the whole canvas at once does not fit into the memory
    yy, xx = np.mgrid[top:min(H, top + 256), 0:W].astype(np.float32)
    mx, my = X0 + (xx + .5) / W * (X1 - X0), Y1 - (yy + .5) / H * (Y1 - Y0)
    x = (mx - m["L0"]) / (m["L1"] - m["L0"]) * m["G"]; y = (m["A1"] - my) / (m["A1"] - m["A0"]) * m["H"]
    a, b = (x - m["G"] / 2) / 600, (y - m["H"] / 2) / 600
    near = (np.abs(a) < 1.25) & (np.abs(b) < 1.05)  # the correction was measured here; outside it is not carried on
    B = np.stack([np.ones_like(a), a, b, a * a, a * b, b * b, a ** 3, a * a * b, a * b * b, b ** 3], -1)
    x, y = x + B @ cu, y + B @ cv
    z = h[2, 0] * x + h[2, 1] * y + h[2, 2]; u, w = (h[0, 0] * x + h[0, 1] * y + h[0, 2]) / z, (h[1, 0] * x + h[1, 1] * y + h[1, 2]) / z
    ok = near & (u > 6) & (u < 1593) & (w > 6) & (w < 1060) & (z > 0)
    s_ = np.stack([ndi.map_coordinates(f, [w, u], order=3, cval=0, prefilter=False) for f in planes], -1)
    pic[top:top + 256] = np.where(ok[..., None], s_, 0).clip(0, 255); inside[top:top + 256] = ok
v = np.asarray(Image.open(wide).convert("L").resize((W, H), Image.BICUBIC), np.float32)
v = ndi.gaussian_filter(v, 4.5)  # its pixels are 500 m: a soft glow, never blocks
lum, ramp = [0, 75, 110, 160, 210, 255], np.array([[0, 0, 0], [0, 0, 0], [16, 8, 3], [64, 34, 14], [122, 67, 31], [170, 100, 52]], float)
out = np.stack([np.interp(v, lum, ramp[:, c]) for c in range(3)], -1)
edge = np.clip(ndi.distance_transform_edt(inside[::4, ::4]) * 4 / 130, 0, 1); alpha = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)[..., None] / 255
out = pic * alpha + out * (1 - alpha)
out = np.maximum(out - 3, 0) * 1.08  # sensor noise of the black sea down to black
im = Image.fromarray(out.clip(0, 255).astype(np.uint8)); im.save(HERE / "night_photo.webp", "WEBP", quality=88, method=6)
unit = lambda X, Y: (X / E + .5, .5 - Y / E)
(ux0, uy0), (ux1, uy1) = unit(X0, Y1), unit(X1, Y0)
(HERE / "night_photo.json").write_text(json.dumps({"x0": ux0, "y0": uy0, "x1": ux1, "y1": uy1, "credit": "NASA (ISS024-E-16051, 27 August 2010; edges: Black Marble 2016)"}), encoding="utf-8")
print(im.size, round((HERE / "night_photo.webp").stat().st_size / 1e6, 2), "MB")
