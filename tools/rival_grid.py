"""Our covers among the real search results: one mock results page per cover, to see if ours stands out.

    python tools/rival_grid.py texas-panhandle "texas panhandle" ["why is the texas panhandle empty"]

For every query: YouTube search (relevance, videos over 4 min; search.list = 100 quota units per query), the top 11
results' thumbnails (public i.ytimg.com images, kept in .cache/rival_grid/, never published). Then one sheet per cover
(A, B, C from package.py in %USERPROFILE%\\Videos\\yt-pipeline\\<slug>\\) with our cover placed 3rd, at the sizes a
viewer sees: desktop grid (360 px) and phone (168 px). Our tile has a thin amber frame; everything else is as found.
Look for: a cover that blends with the rivals (same photo type, same colours, same words) -> change it before upload.
"""
import argparse
import html
import io
import sys
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import yt_analytics as t  # noqa: E402

VIDEOS = Path.home() / "Videos" / "yt-pipeline"
CACHE = ROOT / ".cache" / "rival_grid"
BG, FG, DIM, AMBER = (15, 15, 15), (241, 241, 241), (170, 170, 170), (232, 163, 23)


def ui_font(size: int) -> ImageFont.FreeTypeFont:
    for f in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def search(yt, q: str, n: int = 11) -> list[dict]:
    items = yt.search().list(part="snippet", q=q, type="video", maxResults=n, videoDuration="medium",
                             order="relevance", relevanceLanguage="en").execute().get("items", [])
    items += yt.search().list(part="snippet", q=q, type="video", maxResults=n, videoDuration="long",
                              order="relevance", relevanceLanguage="en").execute().get("items", [])
    ids, seen = [], set()
    for it in items:
        vid = it["id"]["videoId"]
        if vid not in seen:
            seen.add(vid)
            ids.append(vid)
    stats = {}
    for i in range(0, len(ids), 50):
        for v in yt.videos().list(part="statistics,snippet", id=",".join(ids[i:i + 50])).execute().get("items", []):
            stats[v["id"]] = v
    out = [stats[v] for v in ids if v in stats]
    out.sort(key=lambda v: -int(v["statistics"].get("viewCount", 0)))
    return out[:n]


def thumb(vid: str) -> Image.Image:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / f"{vid}.jpg"
    if not p.exists():
        for name in ("maxresdefault", "hqdefault"):
            r = requests.get(f"https://i.ytimg.com/vi/{vid}/{name}.jpg", timeout=30)
            if r.ok and len(r.content) > 5000:
                p.write_bytes(r.content)
                break
    img = Image.open(io.BytesIO(p.read_bytes())).convert("RGB")
    w, h = img.size  # hqdefault is 4:3 with bars: cut to 16:9
    if abs(w / h - 16 / 9) > 0.05:
        nh = round(w * 9 / 16)
        img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return img


def fmt_views(n: int) -> str:
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}K" if n >= 1e3 else str(n)


def page(tiles: list[tuple[Image.Image, str, str, bool]], tw: int, cols: int, title_size: int) -> Image.Image:
    th = round(tw * 9 / 16)
    pad, text_h = 16, title_size * 3 + 10
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (pad + cols * (tw + pad), pad + rows * (th + text_h + pad)), BG)
    d = ImageDraw.Draw(sheet)
    f1, f2 = ui_font(title_size), ui_font(max(11, title_size - 3))
    for i, (img, title, meta, ours) in enumerate(tiles):
        x, y = pad + (i % cols) * (tw + pad), pad + (i // cols) * (th + text_h + pad)
        sheet.paste(img.resize((tw, th), Image.LANCZOS), (x, y))
        if ours:
            d.rectangle([x - 3, y - 3, x + tw + 2, y + th + 2], outline=AMBER, width=3)
        line, lines = "", []
        for word in title.split():
            if d.textlength(f"{line} {word}".strip(), font=f1) > tw and line:
                lines.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        lines.append(line)
        d.text((x, y + th + 6), "\n".join(lines[:2]), font=f1, fill=FG, spacing=2)
        d.text((x, y + th + 8 + 2 * (title_size + 4)), meta, font=f2, fill=DIM)
    return sheet


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("queries", nargs="+")
    a = ap.parse_args()
    out = VIDEOS / a.slug
    covers = sorted(out.glob("cover_[ABC].jpg"))
    if not covers:
        raise SystemExit(f"no covers in {out}: run tools/package.py {a.slug} first")
    import json
    script = json.loads((ROOT / "episodes" / a.slug / "script.json").read_text(encoding="utf-8"))
    our_title = script.get("youtube", {}).get("title") or script.get("title", a.slug)
    yt, _ = t.services()
    for qi, q in enumerate(a.queries):
        found = search(yt, q)
        print(f"\n'{q}': {len(found)} results")
        rivals = []
        for v in found:
            sn, views = v["snippet"], int(v["statistics"].get("viewCount", 0))
            print(f"  {fmt_views(views):>6}  {sn['channelTitle'][:24]:24}  {html.unescape(sn['title'])[:70]}")
            rivals.append((thumb(v["id"]), html.unescape(sn["title"]), f"{sn['channelTitle']} · {fmt_views(views)} views", False))
        for c in covers:
            tiles = rivals[:2] + [(Image.open(c).convert("RGB"), our_title, "Ink & Orbit · new", True)] + rivals[2:]
            desk = page(tiles[:12], 360, 4, 17)
            phone = page(tiles[:6], 168, 2, 12)
            sheet = Image.new("RGB", (desk.width + phone.width + 20, max(desk.height, phone.height)), (40, 40, 40))
            sheet.paste(desk, (0, 0))
            sheet.paste(phone, (desk.width + 20, 0))
            p = out / f"rival_grid_q{qi + 1}_{c.stem[-1]}.jpg"
            sheet.save(p, quality=88)
            print(f"  sheet: {p}")


if __name__ == "__main__":
    main()
