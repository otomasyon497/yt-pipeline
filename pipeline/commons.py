"""Archival images from Wikimedia Commons, licence-checked.

The script names exact files ("File:..."). We read the licence metadata and accept only public domain,
CC0 and CC BY (attribution); CC BY-SA, NC, ND, fair use and anything unclear are refused, so the episode
fails loudly instead of using an image we may not be allowed to use. Credits go to credits.txt.
"""
import hashlib
import html
import io
import json
import os
import re
import time
from pathlib import Path

import requests
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageStat

from config import CACHE_DIR, HEIGHT, WIDTH

API = "https://commons.wikimedia.org/w/api.php"
# Wikimedia asks API clients for a descriptive User-Agent with a contact.
UA = {"User-Agent": "yt-pipeline/1.0 (https://github.com/otomasyon497/yt-pipeline)"}
OK_EXACT = {"pd", "cc0", "cc-pd", "public domain"}


def _allowed(code: str, short: str) -> bool:
    c, s = code.lower().strip(), short.lower().strip()
    if c in OK_EXACT or s.startswith("public domain") or s == "cc0" or s == "no restrictions":
        return True
    # CC BY 1.0-4.0 only (attribution); reject share-alike, non-commercial and no-derivatives
    return bool(re.fullmatch(r"cc-by-\d(\.\d)?", c)) or bool(re.fullmatch(r"cc by \d(\.\d)?", s))


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", value or ""))).strip()


def fetch(title: str) -> tuple[Path, str]:
    """Download a Commons file (2400 px rendition) and return (local path, credit line).

    "File:X.tif#crop=l,t,r,b" cuts those fractions off the left, top, right and bottom edges (for glass-negative
    scans with black frames and a grey-scale strip); the cropped copy is cached under its own key.
    "repo:episodes/<slug>/media/x.jpg" is a picture kept in this repo (cut from a US government report, say); x.json beside it
    must state "licence" (public domain / CC0 / CC BY) and "credit"."""
    if title.startswith("repo:"):
        path = Path(__file__).resolve().parents[1] / title[5:]
        meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        if not path.exists() or not _allowed("", meta["licence"]):
            raise ValueError(f"{title}: missing, or licence {meta['licence']!r} is not public domain / CC0 / CC BY")
        return path, meta["credit"]
    title = title if title.startswith("File:") else f"File:{title}"
    key = hashlib.sha1(title.encode()).hexdigest()
    title, _, crop = title.partition("#crop=")
    img_path = CACHE_DIR / "commons" / f"{key}.jpg"
    meta_path = img_path.with_suffix(".json")
    if img_path.exists() and meta_path.exists():
        return img_path, json.loads(meta_path.read_text(encoding="utf-8"))["credit"]
    params = {"action": "query", "titles": title, "prop": "imageinfo", "iiprop": "url|extmetadata|mime|size",
              "iiurlwidth": 2400, "format": "json"}
    for attempt in range(4):
        try:
            r = requests.get(API, params=params, headers=UA, timeout=60)
            r.raise_for_status()
            break
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))
    page = next(iter(r.json()["query"]["pages"].values()))
    if "imageinfo" not in page:
        raise ValueError(f"Commons file not found: {title}")
    info = page["imageinfo"][0]
    meta = info.get("extmetadata", {})
    code = meta.get("License", {}).get("value", "")
    short = _clean(meta.get("LicenseShortName", {}).get("value", ""))
    if not _allowed(code, short):
        raise ValueError(f"{title}: licence {short or code!r} is not public domain / CC0 / CC BY - choose another file")
    artist = _clean(meta.get("Artist", {}).get("value", "")) or "unknown author"
    url = info.get("thumburl") or info["url"]
    for attempt in range(4):
        try:
            data = requests.get(url, headers=UA, timeout=120)
            data.raise_for_status()
            break
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))
    img = Image.open(io.BytesIO(data.content))
    img = img.convert("RGB")
    if crop:
        l, t, r, b = (float(x) for x in crop.split(","))
        img = img.crop((round(img.width * l), round(img.height * t), round(img.width * (1 - r)), round(img.height * (1 - b))))
    img_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(img_path, "JPEG", quality=92)
    name = re.sub(r"\.(jpe?g|png|tiff?|gif|webp)$", "", title[5:], flags=re.I)
    credit = f"{name} - {artist} - {short or code} - {info.get('descriptionurl', '')}"
    meta_path.write_text(json.dumps({"credit": credit, "licence": short or code}), encoding="utf-8")
    print(f"  commons: {title} ({short or code})")
    return img_path, credit


def fetch_video(title: str) -> tuple[Path, str]:
    """Download a Commons video (archival film): same licence rules as images; a transcode of 480-1080 lines
    (720 preferred) when Commons has one, else the original. Returns (local path, credit line)."""
    if title.startswith("repo:"):  # a film we drew ourselves (tools/slab_film.py), its licence and credit beside it
        return fetch(title)
    title = title if title.startswith("File:") else f"File:{title}"
    key = hashlib.sha1(title.encode()).hexdigest()
    meta_path = CACHE_DIR / "commons" / f"{key}.video.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if Path(meta["path"]).exists():
            return Path(meta["path"]), meta["credit"]
    params = {"action": "query", "titles": title, "prop": "videoinfo", "viprop": "url|extmetadata|derivatives|mime",
              "format": "json"}
    for attempt in range(4):
        try:
            r = requests.get(API, params=params, headers=UA, timeout=60)
            r.raise_for_status()
            break
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))
    page = next(iter(r.json()["query"]["pages"].values()))
    if "videoinfo" not in page:
        raise ValueError(f"Commons video not found: {title}")
    info = page["videoinfo"][0]
    meta = info.get("extmetadata", {})
    code = meta.get("License", {}).get("value", "")
    short = _clean(meta.get("LicenseShortName", {}).get("value", ""))
    if not _allowed(code, short):
        raise ValueError(f"{title}: licence {short or code!r} is not public domain / CC0 / CC BY - choose another film")
    artist = _clean(meta.get("Artist", {}).get("value", "")) or "unknown author"
    derivs = [d for d in info.get("derivatives", []) if 480 <= int(d.get("height") or 0) <= 1080]
    url = min(derivs, key=lambda d: abs(int(d["height"]) - 720))["src"] if derivs else info["url"]
    ext = Path(url.split("?")[0]).suffix or ".webm"
    path = CACHE_DIR / "commons" / f"{key}{ext}"
    path.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(4):
        try:
            with requests.get(url, headers=UA, timeout=300, stream=True) as resp:
                resp.raise_for_status()
                with open(path, "wb") as fh:
                    for chunk in resp.iter_content(1 << 20):
                        fh.write(chunk)
            break
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))
    name = re.sub(r"\.(webm|ogv|ogg|mpe?g|mp4|mov)$", "", title[5:], flags=re.I)
    credit = f"{name} - {artist} - {short or code} - {info.get('descriptionurl', '')}"
    meta_path.write_text(json.dumps({"credit": credit, "licence": short or code, "path": str(path)}), encoding="utf-8")
    print(f"  commons film: {title} ({short or code}), {path.stat().st_size / 1e6:.1f} MB")
    return path, credit


# Photo quality (measured 2026-11-08 on the photos of episodes 5 and 6): sharp NASA renditions keep 0.71-0.85 of their
# edge detail when shown at 1600 px instead of 800 px; soft or upscaled ones keep about 0.53 and looked blurry on
# screen. Hazy astronaut photos (luminance spread under ~26) looked washed out: they get an automatic levels stretch.
MIN_DETAIL = 0.65
MIN_LONG_SIDE = 1400
UPSCALE_MIN_LONG = 600  # smaller than this stays refused even with photo_upscale: 4x of mush is still mush
HAZY = 26
# A sharp motif before a blurred background (a pine cone, 0.63) lands a hair under the line although it is crisp on screen: it gets
# the light sharpening of any photo print and is measured again. Really soft pictures (0.60 and less) stay refused (2026-12-23).
NEARLY = 0.03


def quality(img: Image.Image, at: int | None = None) -> dict:
    """{"long": px, "detail": fine/coarse edge ratio, "contrast": luminance spread} of a picture. `at`: the width it is shown at,
    when that is not a full frame (a photograph lying on the map)."""
    g = img.convert("L")

    def edges(w: int) -> float:
        s = g.resize((w, max(1, round(g.height * w / g.width))), Image.LANCZOS)
        return ImageStat.Stat(s.filter(ImageFilter.FIND_EDGES)).mean[0]

    # Detail at 1600 px (a wide photo fills the frame), or at the width a narrower one is shown at, whichever is better: a
    # 4:5 portrait stands about 720 px wide in the 16:9 picture, and measured at 1600 only a sharp one read as blurry (2026-12-14).
    shown = max(400, min(1600, round(900 * g.width / g.height)))
    detail = max((edges(w) / c if (c := edges(w // 2)) > 0 else 0.0) for w in ({at} if at else {1600, shown}))
    small = g.resize((400, max(1, round(g.height * 400 / g.width))))
    return {"long": max(img.size), "detail": detail,
            "contrast": ImageStat.Stat(small).stddev[0]}


def check_quality(img: Image.Image, ref: str, min_long: int = MIN_LONG_SIDE) -> dict:
    """Raise for a photo that would look blurry on screen; returns its measurements."""
    q = quality(img)
    if q["long"] < min_long:
        raise ValueError(f"{ref}: {img.width}x{img.height} px is too small for a 1080p frame - choose a larger file")
    if q["detail"] < MIN_DETAIL:
        raise ValueError(f"{ref}: soft or upscaled (detail ratio {q['detail']:.2f} < {MIN_DETAIL}) - it looks blurry "
                         f"on screen; choose a sharper file (NASA originals are usually best)")
    return q


def unfade(img: Image.Image, strength: float = 0.85) -> Image.Image:
    """A colour slide faded to pink or red, with its colours evened out: each channel gets its full range back (0.5th to 99.5th
    percentile) and a gamma that brings its middle tone to the common one; `strength` keeps a little of the old slide's warmth."""
    import numpy as np
    a = np.asarray(img.convert("RGB"), dtype=np.float32) / 255
    lo, hi = np.percentile(a, 0.5, axis=(0, 1)), np.percentile(a, 99.5, axis=(0, 1))
    b = np.clip((a - lo) / np.maximum(hi - lo, 0.05), 0, 1) * 0.92 + 0.04
    mid = np.median(b, axis=(0, 1))
    gamma = np.clip(np.log(mid.mean()) / np.log(np.clip(mid, 0.06, 0.94)), 0.6, 1.7)
    out = a * (1 - strength) + b ** gamma * strength
    return Image.fromarray((np.clip(out, 0, 1) * 255).round().astype("uint8"))


def grey_and_dim(img: Image.Image) -> bool:
    """A black-and-white scan without any light tone (its brightest parts are mid-grey): it needs its levels stretched."""
    import numpy as np
    a = np.asarray(img.convert("RGB").resize((200, 150)), dtype=np.float32)
    return float(np.mean(a.max(axis=2) - a.min(axis=2))) < 8 and float(np.percentile(a.mean(axis=2), 99)) < 200


def line_drawing(img: Image.Image) -> Image.Image:
    """A line drawing or printed chart for the screen (Shot.photo_drawing): a small one is enlarged and its edges, wide after
    the enlargement, are narrowed again by a steeper step between ink and paper."""
    import numpy as np
    k = 2400 / max(img.size)
    if k < 1.05:
        return img
    a = np.asarray(img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS), dtype=np.float32)
    ink, paper = np.percentile(a, 1), np.percentile(a, 90)
    t = np.clip((a - ink) / max(paper - ink, 1), 0, 1)
    s = 1 / (1 + np.exp(-9 * (t - 0.5)))
    s = (s - 1 / (1 + np.exp(4.5))) / (1 - 2 / (1 + np.exp(4.5)))
    return Image.fromarray((ink + np.clip(s, 0, 1) * (paper - ink)).round().astype("uint8"))


def negative(img: Image.Image) -> Image.Image:
    """A photo as the glass plate it was printed from: light and dark turned round, cool glass tones, the plate's dark rim."""
    grey = ImageOps.autocontrast(img.convert("L"), cutoff=0.5)
    out = ImageOps.colorize(ImageOps.invert(grey), black="#07090c", mid="#6f7f88", white="#e9f1f2", midpoint=128)
    from PIL import ImageDraw
    d = ImageDraw.Draw(out)
    for k in range(max(round(out.width / 115), 4)):
        d.rectangle((k, k, out.width - 1 - k, out.height - 1 - k), outline=(12 + k, 15 + k, 19 + k))
    return out


RIM_MAX = 0.09  # a scanned negative's black film edge is never wider than this share of the picture


def film_rim(img: Image.Image) -> tuple[float, float, float, float] | None:
    """The part of a scanned negative inside its black film edge (often with a white number on it), as a crop, or None. Only a
    real rim counts: black from the edge on, then suddenly picture. A dark room or a night sky runs on and is left alone.
    (West Virginia's NARA negatives stood in our white frame with a black band and "MS-1697-L" under them, 2026-12-25.)"""
    import numpy as np
    n = 500
    a = np.asarray(img.convert("L").resize((n, n), Image.BOX), dtype=np.float32)

    def side(lines) -> int:
        lit = np.percentile(lines[: int(n * RIM_MAX) + 14], 75, axis=1)
        black = np.flatnonzero(lit[: int(n * RIM_MAX) + 1] < 52)
        if len(black) < 2 or black[0] > 6:  # a hair of the scanner's light may lie outside the film
            return 0
        k = int(black[-1]) + 1
        if len(black) < 0.6 * (k - black[0]) or k > n * RIM_MAX or np.median(lit[k + 2:k + 12]) < 80:
            return 0
        return k + 3  # the edge itself is soft

    l, r, t, b = side(a.T), side(a.T[::-1]), side(a), side(a[::-1])
    # one black side alone is a horizon, a night or space (Neptune, the Earth from the station), not a film's edge
    return (l / n, t / n, 1 - r / n, 1 - b / n) if sum(v > 0 for v in (l, r, t, b)) >= 2 else None


def picture(src: Path, ref: str = "", strict: bool = True, upscale: bool = False, crop: tuple[float, float, float, float] | None = None,
            restore: bool = False, faded: bool = False, plate: bool = False, wide: float | None = None, framed: bool = False,
            drawing: bool = False, min_long: int = MIN_LONG_SIDE) -> Image.Image:
    """The source photo cleaned for the screen: cropped, enlarged or rebuilt, its colours repaired, its quality checked.
    Blurry photos are refused (check_quality; only a note when not strict, for episodes made before the check);
    hazy ones get a levels stretch. upscale=True (script.photo_upscale): a photo under MIN_LONG_SIDE but at least
    UPSCALE_MIN_LONG is enlarged 4x with Real-ESRGAN first (photo_enhance.upscale), then checked like any other.
    crop (fractions left, top, right, bottom) keeps only that part, e.g. to cut a camera's date stamp off.
    restore=True (Shot.photo_restore): a soft large scan is shrunk and rebuilt 4x the same way, then checked.
    faded: Shot.photo_unfade. plate: Shot.photo_negative. wide: Shot.photo_wide. framed: Shot.photo_framed (see prepare). min_long: smallest long side allowed (px).
    drawing: Shot.photo_drawing: only its size is checked, because clean black lines on plain paper keep just half of their edges
    when shown twice as wide (0.50 by geometry), however sharp they are."""
    strict = strict and os.environ.get("YTP_PREVIEW") != "1"  # stills on a PC without torch: a soft picture is only noted
    img = Image.open(src).convert("RGB")
    if crop is None and not plate and not drawing:
        crop = film_rim(img)
        if crop:
            print(f"  photo {ref or src.name}: black film edge cut off ({', '.join(f'{v:.3f}' for v in crop)})")
    if restore:
        import photo_enhance
        l, t, r, b = crop or (0.0, 0.0, 1.0, 1.0)
        if max((r - l) * img.width, (b - t) * img.height) < 0.7 * max(img.size):
            # A small part of a big scan (one half of a stereo card): cut it out first, so that the rebuild works on the part.
            # Rebuilt as a whole, the part came out 908 px wide and was refused (Eastern Montana, 2026-12-22).
            src, crop, l, t, r, b = _part(src, img, (l, t, r, b)), None, 0.0, 0.0, 1.0, 1.0
        for long_side in photo_enhance.RESTORE_LONG:  # the softer the scan, the smaller it is made before the rebuild
            img = Image.open(photo_enhance.upscale(src, long_side)).convert("RGB")
            part = img.crop((round(l * img.width), round(t * img.height), round(r * img.width), round(b * img.height)))
            if quality(part)["detail"] >= MIN_DETAIL:
                break
    elif upscale and not drawing and UPSCALE_MIN_LONG <= max(img.size) < MIN_LONG_SIDE:
        import photo_enhance
        img = Image.open(photo_enhance.upscale(src)).convert("RGB")
    if crop:
        l, t, r, b = crop
        if not (0 <= l < r <= 1 and 0 <= t < b <= 1):
            raise ValueError(f"photo_crop {crop}: needs 0 <= left < right <= 1 and 0 <= top < bottom <= 1")
        img = img.crop((round(l * img.width), round(t * img.height), round(r * img.width), round(b * img.height)))
    if wide is not None and img.width / img.height < 1.6:
        h = round(img.width / 1.62)
        img = img.crop((0, round((img.height - h) * wide), img.width, round((img.height - h) * wide) + h))
    elif wide is not None and img.width / img.height > 1.95:
        w = round(img.height * 1.78)
        img = img.crop((round((img.width - w) * wide), 0, round((img.width - w) * wide) + w, img.height))
    if faded:  # Shot.photo_unfade
        img = unfade(img)
    elif grey_and_dim(img):  # old aerial scans whose snow came out mid-grey (Fort Peck, February 1936)
        img = ImageOps.autocontrast(img, cutoff=0.4)
    if drawing:
        if max(img.size) < UPSCALE_MIN_LONG:
            raise ValueError(f"{ref or src.name}: {img.width}x{img.height} px is too small, even for a drawing")
        return line_drawing(img)
    q = quality(img)
    if q["long"] >= min_long and MIN_DETAIL - NEARLY <= q["detail"] < MIN_DETAIL:
        img = img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=60, threshold=2))
        print(f"  photo {ref or src.name}: lightly sharpened (detail {q['detail']:.2f} -> {quality(img)['detail']:.2f})")
    try:
        q = check_quality(img, ref or src.name, min_long)
    except ValueError as e:
        if strict:
            raise
        print(f"  note: {e}")
        q = quality(img)
    if q["contrast"] < HAZY:
        img = ImageOps.autocontrast(img, cutoff=0.5)
        print(f"  photo {ref or src.name}: hazy (spread {q['contrast']:.0f}), levels stretched")
    return negative(img) if plate else img


def _part(src: Path, img: Image.Image, box: tuple[float, float, float, float]) -> Path:
    """The cropped area as a file of its own (cached): the enlarger works on files."""
    l, t, r, b = box
    out = CACHE_DIR / "upscaled" / f"{hashlib.sha1(src.read_bytes()).hexdigest()[:20]}_{'_'.join(str(round(v * 1000)) for v in box)}.jpg"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        img.crop((round(l * img.width), round(t * img.height), round(r * img.width), round(b * img.height))).save(out, "JPEG", quality=95)
    return out


BOARD_PANEL = {2: (820, 680), 3: (540, 680)}  # px of one picture on a board of two or three (remotion BoardScene)


def options(shot, upscale: bool) -> dict:
    """What picture() needs from a photo shot or a board panel (a schema object, or its dict in script.json). The render and
    tools/photo_probe.py both take it from here, so that they judge the same picture (2026-12-22: the probe passed seven
    pictures that the render refused)."""
    def of(name: str):
        return shot.get(name) if isinstance(shot, dict) else getattr(shot, name, None)
    return {"upscale": bool(upscale), "crop": of("photo_crop"), "restore": bool(of("photo_restore")),
            "faded": bool(of("photo_unfade")), "plate": bool(of("photo_negative")), "wide": of("photo_wide"),
            "drawing": bool(of("photo_drawing")), "framed": bool(of("photo_framed"))}


def panel(src: Path, out: Path, size: tuple[int, int], **kw) -> None:
    """One picture of a board (Shot.board): cleaned like any photo, then cut to the panel around its middle. It is smaller on
    screen than a photo shot, so a smaller picture is sharp enough."""
    wide, high = round(size[0] * 1.15), round(size[1] * 1.15)
    img = ImageOps.fit(picture(src, min_long=max(wide, high), **kw), (wide, high), Image.LANCZOS)
    img.save(out, "JPEG", quality=90)


def prepare(src: Path, out_main: Path, out_bg: Path, ref: str = "", **kw) -> str:
    """Write the photo (fit inside the frame, with headroom for a slow push-in) and a blurred, darkened
    full-frame background from the same picture. Returns "cover" for near-16:9 pictures, else "contain".
    `kw`: see picture()."""
    img = picture(src, ref, **kw)
    ratio = img.width / img.height
    mode = "cover" if 1.55 <= ratio <= 2.0 and img.width >= 1400 and not kw.get("framed") else "contain"
    main = img.copy()
    main.thumbnail((int(WIDTH * 1.25), int(HEIGHT * 1.25)), Image.LANCZOS)
    main.save(out_main, "JPEG", quality=90)
    # background: cover-crop to 16:9, small blur radius on a downscaled copy (cheap), darker
    bw, bh = 640, 360
    scale = max(bw / img.width, bh / img.height)
    bg = img.resize((max(bw, round(img.width * scale)), max(bh, round(img.height * scale))), Image.LANCZOS)
    left, top = (bg.width - bw) // 2, (bg.height - bh) // 2
    bg = bg.crop((left, top, left + bw, top + bh)).filter(ImageFilter.GaussianBlur(14))
    bg = ImageEnhance.Brightness(bg).enhance(0.45).resize((WIDTH, HEIGHT), Image.BICUBIC)
    bg.save(out_bg, "JPEG", quality=85)
    return mode
