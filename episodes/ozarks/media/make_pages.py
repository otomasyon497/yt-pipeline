"""Two pages of the priest's own book (John J. Hogan, On the Mission in Missouri, 1892, public domain; Internet Archive onthemissionmiss00hogauoft, leaves 8 and 102):
the first page, and page 96 (its number stands at the foot) with the narrator's words marked.   python make_pages.py <folder with big_n8.jpg and big_n102.jpg>"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SRC, OUT = Path(sys.argv[1]), Path(__file__).parent
CREDIT = "John J. Hogan, On the Mission in Missouri, 1857-1868 (1892), Internet Archive (public domain)"
first = Image.open(SRC / "big_n8.jpg").convert("RGB")
w, h = first.size
first.crop((60, int(h * 0.135), w - 60, int(h * 0.135) + int((w - 120) * 0.78))).save(OUT / "book_first.jpg", quality=93)
page = Image.open(SRC / "big_n102.jpg").convert("RGB")
k = page.height / 1500  # the marks were measured on a 1500 px high copy
mark = Image.new("RGB", page.size, (255, 255, 255))
d = ImageDraw.Draw(mark)
for x0, x1, y in ((568, 890, 936), (102, 652, 978)):  # "broken and scattered;" / "all who could, having fled therefrom."
    d.rounded_rectangle((x0 * k, (y - 19) * k, x1 * k, (y + 19) * k), radius=8 * k, fill=(255, 226, 92))
page = ImageChops.multiply(page, mark.filter(ImageFilter.GaussianBlur(2)))
x0, x1, y0 = int(52 * k), int(940 * k), int(702 * k)
page.crop((x0, y0, x1, y0 + int((x1 - x0) * 0.5625))).save(OUT / "book_page.jpg", quality=93)
for n in ("book_first", "book_page"):
    (OUT / f"{n}.json").write_text(json.dumps({"licence": "public domain", "credit": CREDIT}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(n, Image.open(OUT / f"{n}.jpg").size)
