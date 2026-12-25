"""'Where are we' mini map: a small locator image for photo shots and map close-ups (top-right window).

Land, the country around the point, a dot; since 2026-12-11 (user, Texas render 8: "people only see an empty map in
the corner, they cannot tell where it is") also the state / province borders, the home state brighter, its name, the
neighbours' names where they fit, and the home state's two biggest cities."""
import hashlib
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from shapely.geometry import Point, box
from shapely.ops import polylabel

import geo
from config import CACHE_DIR, ROOT

W, H = 660, 440  # drawn at 2x, shown at 330 x 220
SPAN = 34.0  # degrees of longitude across the inset: enough for continental context
BG = (11, 15, 26, 235)
LAND = (52, 64, 92, 255)
BORDER = (90, 104, 138, 255)
ACCENT = (245, 166, 35)
RIVER = (127, 178, 229, 255)
RIVERS = ("Nile", "Blue Nile", "White Nile")  # curated lines from lines.json drawn on every inset
STATE_COUNTRIES = {"USA", "CAN", "MEX", "AUS", "BRA", "IND", "ARG", "CHN", "RUS"}  # as maps.STATE_COUNTRIES
FONT = ROOT / "tools" / "assets" / "BebasNeue-Regular.ttf"  # the channel's display face
INK = (11, 15, 26, 235)  # dark outline under every name
MARGIN = 14  # px (at 2x) names keep from the window's edge
DOT_CLEAR = 46  # px (at 2x) names keep from the centre dot
CITY_GAP = 50  # px (at 2x; about 250 km) between the two cities named in the home state


@lru_cache(maxsize=1)
def _admin1() -> list:
    return geo.ne_geoms("ne_10m_admin_1_states_provinces")


@lru_cache(maxsize=1)
def _cities() -> list:
    return geo.ne_geoms("ne_10m_populated_places")


@lru_cache(maxsize=8)
def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT), size)


def make(lon: float, lat: float, out: Path) -> None:
    key = hashlib.sha1(f"{lon:.4f},{lat:.4f},{SPAN},v6".encode()).hexdigest()[:16]
    cache = CACHE_DIR / "locator" / f"{key}.png"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        _draw(lon, lat).save(cache)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(cache.read_bytes())


def _draw(lon: float, lat: float) -> Image.Image:
    cx, cy = float(geo.mx(lon)), float(geo.my(lat))
    w = SPAN / 360.0
    h = w * H / W
    x0, y0 = cx - w / 2, cy - h / 2
    k = W / w

    def px(lons, lats):
        return list(zip(((np.asarray(geo.mx(lons)) - x0) * k).tolist(), ((np.asarray(geo.my(lats)) - y0) * k).tolist()))

    # lon/lat window around the inset (a little wider so polygons run off the edges cleanly)
    lon0, lat1 = geo.unmerc(x0, y0)
    lon1, lat0 = geo.unmerc(x0 + w, y0 + h)
    window = box(lon0 - 2, lat0 - 2, lon1 + 2, lat1 + 2)

    def polys_of(g):
        return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon"]

    # drawn on an opaque base so translucent fills blend (on an RGBA image PIL writes them as see-through pixels:
    # the old inset let the satellite show through the home country); the window's own opacity is set at the end
    img = Image.new("RGB", (W, H), BG[:3])
    d = ImageDraw.Draw(img, "RGBA")
    home, home_code = None, None
    countries = geo.country_geoms("50m")
    pt = Point(lon, lat)
    # One home country: beside a border both sides reach the point (the Soo Locks came out as "Canada", 2026-12-25);
    # the channel tells of American places, so the United States win there.
    near = [code for code, g in countries.items() if g.buffer(0.05).contains(pt)]
    chosen = "USA" if "USA" in near else (near[-1] if near else None)
    others = []  # (code, clipped geometry) of the neighbour countries, for their names
    for code, g in countries.items():
        if not g.intersects(window):
            continue
        g = g.intersection(window)
        polys = polys_of(g)
        inside = code == chosen
        for p in polys:
            ring = px(*p.exterior.xy)
            if len(ring) > 2:
                d.polygon(ring, fill=(*ACCENT, 55 if code in STATE_COUNTRIES else 150) if inside else LAND, outline=BORDER, width=2)
        if inside:
            home, home_code = polys, code
        else:
            others.append((code, g))

    # States / provinces of the home country: thin borders, the one with the point brighter.
    states, home_state = [], None
    if home_code in STATE_COUNTRIES:
        for p, g in _admin1():
            if p.get("adm0_a3") != home_code or not g.intersects(window):
                continue
            g = g.intersection(window)
            if g.is_empty:
                continue
            states.append((p, g))
        close = min(states, key=lambda s: s[1].distance(pt), default=None)  # in a border river: the nearest state
        if close and close[1].distance(pt) < 0.1:
            home_state = close
            states = [s for s in states if s is not close]
        if home_state:
            for p in polys_of(home_state[1]):
                ring = px(*p.exterior.xy)
                if len(ring) > 2:
                    d.polygon(ring, fill=(*ACCENT, 205))
        for _, g in states + ([home_state] if home_state else []):
            for p in polys_of(g):
                d.line(px(*p.exterior.xy), fill=(255, 255, 255, 110), width=2)
        if home_state:
            for p in polys_of(home_state[1]):
                d.line(px(*p.exterior.xy), fill=(255, 255, 255, 235), width=3)
    if home:  # crisp accent outline on top of the neighbours' borders
        for p in home:
            d.line(px(*p.exterior.xy) + px(*p.exterior.xy)[:1], fill=(*ACCENT, 255), width=4)

    lines = json.loads((Path(__file__).with_name("lines.json")).read_text(encoding="utf-8"))
    for name in RIVERS:
        if name in lines:
            lons, lats = zip(*lines[name])
            d.line(px(lons, lats), fill=RIVER, width=4, joint="curve")

    # Names: the home state (or country) first, then its two biggest cities, then neighbours where they fit.
    taken = [(W / 2 - DOT_CLEAR, H / 2 - DOT_CLEAR, W / 2 + DOT_CLEAR, H / 2 + DOT_CLEAR)]

    def free(b) -> bool:
        if b[0] < MARGIN or b[1] < MARGIN or b[2] > W - MARGIN or b[3] > H - MARGIN:
            return False
        return not any(b[0] < t[2] and b[2] > t[0] and b[1] < t[3] and b[3] > t[1] for t in taken)

    def put(text: str, x: float, y: float, size: int, fill, stroke: int, anchor: str = "mm") -> bool:
        f = _font(size)
        b = d.textbbox((x, y), text, font=f, anchor=anchor, stroke_width=stroke)
        b = (b[0] - 4, b[1] - 2, b[2] + 4, b[3] + 2)
        if not free(b):
            return False
        d.text((x, y), text, font=f, anchor=anchor, fill=fill, stroke_width=stroke, stroke_fill=INK)
        taken.append(b)
        return True

    def area_name(g, names: list[str], size: int, fill, stroke: int, must: bool = False) -> None:
        """Write the first of `names` that fits inside the area's on-screen width, at its pole of inaccessibility;
        `must`: the home name, also tried above / below the dot when its own spot is taken."""
        part = max(polys_of(g), key=lambda q: q.area, default=None)
        if part is None:
            return
        (bx0, by0), (bx1, by1) = px([part.bounds[0], part.bounds[2]], [part.bounds[3], part.bounds[1]])
        spots = [px([q.x], [q.y])[0] for q in (polylabel(part, tolerance=0.05), part.representative_point(), part.centroid)]
        for text in names:
            text = text.upper().strip()
            if not text or d.textlength(text, font=_font(size)) > (bx1 - bx0) * 0.9:
                continue
            if any(put(text, lx, ly, size, fill, stroke) for lx, ly in spots):
                return
            if must:  # beside the dot instead: below, above, right, left
                half_w, half_h = d.textlength(text, font=_font(size)) / 2, size / 2
                for dx, dy in ((0, DOT_CLEAR + half_h + 8), (0, -DOT_CLEAR - half_h - 8),
                               (DOT_CLEAR + half_w + 8, 0), (-DOT_CLEAR - half_w - 8, 0)):
                    if put(text, W / 2 + dx, H / 2 + dy, size, fill, stroke):
                        return

    if home_state:
        p, g = home_state
        sname = p.get("name") or ""
        # its two biggest cities (100k+, clear of the dot and the edge); their dots are reserved before the state's
        # name is placed, so the name never sits on Dallas or Houston
        towns = []
        for c, cg in sorted(_cities(), key=lambda t: -(t[0].get("POP_MAX") or 0)):
            if len(towns) == 2 or (c.get("POP_MAX") or 0) < 100_000:
                break
            if c.get("ADM0_A3") != home_code or c.get("ADM1NAME") != sname or not g.contains(cg):
                continue
            (tx, ty), = px([cg.x], [cg.y])
            # a second city beside the first says nothing new and takes its room: "DENVER" and "AURORA" stood on one spot,
            # and Fort Collins pushed Denver's name off the map (2026-12-23)
            if any(math.hypot(tx - ox, ty - oy) < CITY_GAP for _, ox, oy in towns):
                continue
            if not (MARGIN + 8 < tx < W - MARGIN - 8 and MARGIN + 8 < ty < H - MARGIN - 8) or \
                    abs(tx - W / 2) < DOT_CLEAR and abs(ty - H / 2) < DOT_CLEAR:
                continue
            towns.append((" ".join((c.get("NAME_EN") or c.get("NAME") or "").split()).upper(), tx, ty))
            taken.append((tx - 9, ty - 9, tx + 9, ty + 9))
        area_name(g, [p.get("name_en") or p.get("name") or "", p.get("abbrev") or ""], 64, (255, 255, 255, 255), 5, must=True)
        for name, tx, ty in towns:
            if any(put(name, tx + dx, ty + dy, 40, (255, 255, 255, 245), 4, anchor)
                   for dx, dy, anchor in ((20, 0, "lm"), (-20, 0, "rm"), (0, -18, "mb"), (0, 18, "mt"))):  # clear of its own dot
                d.ellipse([tx - 7, ty - 7, tx + 7, ty + 7], fill=(255, 255, 255, 255), outline=INK, width=3)
        near = home_state[1].buffer(0.1)  # only the states that touch the home state: few names, readable at 330 px
        for p, g in sorted((s for s in states if s[1].intersects(near)), key=lambda s: -s[1].area)[:4]:
            area_name(g, [p.get("name_en") or p.get("name") or "", p.get("abbrev") or ""], 38, (255, 255, 255, 215), 4)
    elif home:  # a country without state names: the country itself is the bright area (filled above)
        name = next((p.get("NAME_EN") or p.get("NAME") for p, _ in geo.ne_geoms("ne_50m_admin_0_countries")
                     if p.get("ADM0_A3") == home_code), "")
        area_name(countries[home_code].intersection(window), [name or ""], 64, (255, 255, 255, 255), 5, must=True)
    names = {p.get("ADM0_A3"): p.get("NAME_EN") or p.get("NAME") or "" for p, _ in geo.ne_geoms("ne_50m_admin_0_countries")}
    for code, g in sorted(others, key=lambda o: -o[1].area)[:3]:
        area_name(g, [names.get(code, "")], 42, (230, 234, 245, 215), 4)

    # The dot: soft glow, white ring, accent core.
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W / 2 - 34, H / 2 - 34, W / 2 + 34, H / 2 + 34], fill=(*ACCENT, 140))
    img = img.convert("RGBA")
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(img)
    d.ellipse([W / 2 - 15, H / 2 - 15, W / 2 + 15, H / 2 + 15], fill=(255, 255, 255, 255))
    d.ellipse([W / 2 - 10, H / 2 - 10, W / 2 + 10, H / 2 + 10], fill=(*ACCENT, 255))

    # Rounded corners.
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=26, fill=255)
    img.putalpha(Image.fromarray(np.minimum(BG[3], np.asarray(mask)).astype(np.uint8)))
    return img


def card_background(block: dict, cam_index: int = 0) -> dict | None:
    """Placement of a map block's sharpest image around its first view, for a blurred chapter-card backdrop."""
    if not block.get("cams") or not block.get("rasters"):
        return None
    c = block["cams"][min(cam_index, len(block["cams"]) - 1)]
    hits = [r for r in block["rasters"] if r["layer"] in ("day", "s2") and r["x0"] <= c["x"] <= r["x1"] and r["y0"] <= c["y"] <= r["y1"]]
    if not hits:
        return None
    r = min(hits, key=lambda r: (r["x1"] - r["x0"]) * (r["y1"] - r["y0"]))  # the sharpest one
    k = 1920 / c["w"]
    left = (r["x0"] - c["x"]) * k + 960
    top = (r["y0"] - c["y"]) * k + 540
    return {"src": r["src"], "left": round(left, 1), "top": round(top, 1),
            "width": round((r["x1"] - r["x0"]) * k, 1), "height": round((r["y1"] - r["y0"]) * k, 1)}


if __name__ == "__main__":  # quick look: python pipeline/locator.py 35.09 11.21 out.png
    import sys
    make(float(sys.argv[1]), float(sys.argv[2]), Path(sys.argv[3]))
    print("written", sys.argv[3])
