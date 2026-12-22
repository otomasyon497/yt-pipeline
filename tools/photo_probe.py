"""Measure candidate Commons photos on a runner (the PC gets HTTP 429 from Wikimedia after a long session).

Reads tools/photo_probe.txt, one entry per line:
  c:Category name      every file of the category (long side >= 1400 px, at most 80)
  s:search words       the first 40 hits of a Commons file search
  f:File title         one file
  r:File title         one file, also rebuilt like Shot.photo_restore (Real-ESRGAN) at several sizes
  e:episode-slug       every photo shot of the episode's script.json, cropped, rebuilt and checked exactly as the render does
                       (a picture that the render would refuse says REFUSED); its number on the sheet = its line in the report
  e:slug c02p06s04,c08p08s02b3   only these shots (b3 = third picture of a board)
Writes out/report.txt (detail ratio, size, licence, title; OK = passes commons.check_quality) and out/sheet_NN.jpg,
contact sheets of the files that pass, numbered as in the report.
"""
import json
import sys
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import commons  # noqa: E402

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
OUT.mkdir(parents=True, exist_ok=True)
API = commons.API
UA = commons.UA


def get(params: dict) -> dict:
    """{"failed": why} when Commons never answered: an overloaded search is not an empty one (2026-12-22, five searches in a
    row reported "0 files"). Categories (c:) still answer then."""
    why = "no answer"
    for attempt in range(6):
        try:
            j = requests.get(API, params={**params, "format": "json"}, headers=UA, timeout=90).json()
            if "error" not in j:
                return j
            why = j["error"].get("code", why)
            print("api error", why)
        except (requests.RequestException, ValueError) as exc:
            print("api", exc)
        time.sleep(10 * (attempt + 1))
    return {"failed": why}


def sizes(titles: list[str]) -> dict[str, tuple[int, int, str]]:
    out = {}
    for i in range(0, len(titles), 40):
        j = get({"action": "query", "titles": "|".join(titles[i:i + 40]), "prop": "imageinfo",
                 "iiprop": "size|extmetadata"})
        for p in j.get("query", {}).get("pages", {}).values():
            if "imageinfo" in p:
                ii = p["imageinfo"][0]
                lic = commons._clean(ii["extmetadata"].get("LicenseShortName", {}).get("value", ""))
                code = ii["extmetadata"].get("License", {}).get("value", "")
                if commons._allowed(code, lic):
                    out[p["title"]] = (ii["width"], ii["height"], lic)
    return out


entries = [ln.strip() for ln in (ROOT / "tools" / "photo_probe.txt").read_text(encoding="utf-8").splitlines()
           if ln.strip() and not ln.startswith("#")]
report, passing, n = [], [], 0
for e in entries:
    kind, _, arg = e.partition(":")
    if kind == "e":
        slug, _, names = arg.partition(" ")
        only = set(names.replace(",", " ").split())
        script = json.loads((ROOT / "episodes" / slug / "script.json").read_text(encoding="utf-8"))
        report.append(f"== {e}")
        for ci, ch in enumerate(script["chapters"], 1):
            for pi, para in enumerate(ch["paragraphs"], 1):
                pics = [(f"s{si:02d}", sh, None) for si, sh in enumerate(para["shots"], 1) if sh.get("type") == "photo"]
                pics += [(f"s{si:02d}b{bi}", b, commons.BOARD_PANEL[len(sh["board"]["panels"])]) for si, sh in enumerate(para["shots"], 1)
                         if sh.get("board") for bi, b in enumerate(sh["board"]["panels"], 1)]
                for si, sh, size in pics:
                    ref, where = sh["photo"], f"c{ci:02d}p{pi:02d}{si}"
                    if only and where not in only:
                        continue
                    n += 1
                    opts, out_jpg = commons.options(sh, script.get("photo_upscale")), OUT / "tmp.jpg"
                    try:
                        path, _ = commons.fetch(ref)
                        big = Image.open(path)
                        for strict in (True, False):  # as the render does it; a refused one is made anyway, for the sheet
                            try:
                                if size:
                                    fit = commons.panel(path, out_jpg, size, ref=ref, strict=strict, **opts) or "panel"
                                else:
                                    fit = commons.prepare(path, out_jpg, OUT / "tmp_bg.jpg", ref, strict=strict, **opts)
                                why = "" if strict else why
                                break
                            except ValueError as exc:
                                if not strict:
                                    raise
                                why = str(exc).partition(ref + ": ")[2][:60]
                        img = Image.open(out_jpg).convert("RGB")
                        img.load()
                        report.append(f"{n:4d} {'REFUSED ' + why if why else 'OK'} | {where} {fit:7} source {big.width}x{big.height} -> {img.width}x{img.height} {ref[:90]}")
                        passing.append((n, img))
                    except Exception as exc:  # noqa: BLE001
                        report.append(f"{n:4d} REFUSED {where} {ref[:90]}: {str(exc)[:200]}")
                    time.sleep(0.3)
        for f in ("tmp.jpg", "tmp_bg.jpg"):
            (OUT / f).unlink(missing_ok=True)
        continue
    j = {}
    if kind == "c":
        j = get({"action": "query", "list": "categorymembers", "cmtitle": f"Category:{arg}", "cmtype": "file",
                 "cmlimit": 500})
        titles = [m["title"] for m in j.get("query", {}).get("categorymembers", [])]
    elif kind == "s":
        j = get({"action": "query", "list": "search", "srsearch": f"{arg} filetype:bitmap", "srnamespace": 6,
                 "srlimit": 40})
        titles = [m["title"] for m in j.get("query", {}).get("search", [])]
    else:
        titles = [arg if arg.startswith("File:") else f"File:{arg}"]
    if "failed" in j:
        report.append(f"== {e}: NOT SEARCHED, Commons did not answer ({j['failed']}); ask again later or give a category (c:)")
        print(report[-1])
        continue
    info = sizes(titles)
    titles = [t for t in titles if t in info and max(info[t][:2]) >= 1400][:80]
    report.append(f"== {e} ({len(titles)} files)")
    for t in titles:
        try:
            path, _ = commons.fetch(t)
        except Exception as exc:  # noqa: BLE001
            report.append(f"   ERR {t[5:]}: {exc}")
            continue
        img = Image.open(path).convert("RGB")
        q = commons.quality(img)
        n += 1
        ok = q["detail"] >= commons.MIN_DETAIL and q["long"] >= commons.MIN_LONG_SIDE
        w, h, lic = info[t]
        report.append(f"{n:4d} {'OK  ' if ok else 'soft'} {q['detail']:.2f} {w}x{h} {lic[:14]:14} {t[5:]}")
        if ok:
            passing.append((n, img))
        if kind == "r":
            import photo_enhance
            for long_side in (*photo_enhance.RESTORE_LONG, 480):
                big = Image.open(photo_enhance.upscale(path, long_side)).convert("RGB")
                rq = commons.quality(big)["detail"]
                n += 1
                report.append(f"{n:4d} {'OK  ' if rq >= commons.MIN_DETAIL else 'soft'} {rq:.2f} restored from {long_side} px")
                passing.append((n, big))
        time.sleep(0.5)
    print(report[-1] if report else "")

(OUT / "report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
TW, TH, COLS, ROWS = 480, 300, 4, 4
for s in range(0, len(passing), COLS * ROWS):
    sheet = Image.new("RGB", (TW * COLS, TH * ROWS), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for k, (num, img) in enumerate(passing[s:s + COLS * ROWS]):
        im = img.copy()
        im.thumbnail((TW - 6, TH - 6))
        x, y = (k % COLS) * TW, (k // COLS) * TH
        sheet.paste(im, (x + (TW - im.width) // 2, y + (TH - im.height) // 2))
        d.rectangle((x, y, x + 54, y + 26), fill=(0, 0, 0))
        d.text((x + 6, y + 6), str(num), fill=(255, 255, 0))
    sheet.save(OUT / f"sheet_{s // (COLS * ROWS) + 1:02d}.jpg", quality=82)
print("\n".join(report))
