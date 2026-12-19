"""Monthly retention analysis: every upload's curve mapped onto its own render timeline (hook-guide rule 26).

    python tools/retention_map.py            # system python (google libs + the read-only token of yt_analytics.py)
    python tools/retention_map.py --cached   # re-analyse build/retention-analysis/data.json without the API

Writes build/retention-analysis/report-YYYY-MM-DD.md:
- the overview (views, average %, 0:15 / 0:30 / 1:00 / 2:00, YouTube's comparison with similar videos);
- the opening type (first shot held, the one-map hook);
- the first 3 minutes of every video with 50+ views, point by point, with the words spoken there;
- chapter starts against the local trend, pooled over videos.

The timelines come from the renders that were uploaded (%USERPROFILE%/Videos/yt-pipeline/<slug>/timeline.json); the
first analysis (docs/retention-analysis-2026-12-19.md) found all of them within 1 s of the YouTube length. Few views
make late single drops noise: read the first 3 minutes and patterns that repeat across videos.
"""
import argparse
import datetime as dt
import json
import os
import statistics as S
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "retention-analysis"
RENDERS = Path(os.environ["USERPROFILE"]) / "Videos" / "yt-pipeline"
EXTRA_IDS = {"australia-west-coast": "WWbhhSVsT7Y"}  # uploaded before docs/playlists.json kept video ids


def mmss(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


def pull() -> list[dict]:
    sys.path.insert(0, str(ROOT / "tools"))
    sys.path.insert(0, str(ROOT / "pipeline"))
    import yt_analytics as A
    yt, ya = A.services()
    ids = json.loads((ROOT / "docs" / "playlists.json").read_text(encoding="utf-8"))["video_ids"] | EXTRA_IDS
    slug_of = {v: k for k, v in ids.items()}
    out = []
    for v in sorted(A.uploads(yt), key=lambda v: v["published"]):
        if v["views"] == 0:
            continue
        out.append({**v, "slug": slug_of.get(v["id"]), "stats": A.video_stats(ya, v["id"], v["published"]),
                    "curve": A.curve(ya, v["id"], v["published"])})
        print(f"  {v['id']} {out[-1]['slug']} {v['views']} views, {len(out[-1]['curve'])} points", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "data.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


def timeline(slug):
    f = RENDERS / (slug or "-") / "timeline.json"
    if not f.exists():
        return None
    t = json.loads(f.read_text(encoding="utf-8"))
    fps = t["fps"]
    return {"T": t["totalFrames"] / fps,
            "shots": [(s["startFrame"] / fps, (s["startFrame"] + s["durationFrames"]) / fps, s["visual"])
                      for s in t["shots"] if "startFrame" in s],
            "words": [(w["start"] / fps, w["text"]) for w in t["words"]],
            "chapters": [(c["startFrame"] / fps, c["title"]) for c in t["chapters"]]}


def at(curve, T, sec):
    return min(curve, key=lambda p: abs(p[0] * T - sec))[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cached", action="store_true")
    a = ap.parse_args()
    data = json.loads((OUT / "data.json").read_text(encoding="utf-8")) if a.cached else pull()
    vids = [v for v in data if v["curve"]]
    L = [f"# Retention map {dt.date.today().isoformat()}", "",
         f"{len(vids)} videos with a curve (YouTube gives none under ~20 views). Rules: docs/hook-guide.md 22-26.", "",
         "| Video | Published | Views | Avg % | 0:15 | 0:30 | 1:00 | 2:00 | vs similar | First shot held | Timeline |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    tls = {}
    for v in sorted(vids, key=lambda v: -v["views"]):
        T, c = v["seconds"], v["curve"]
        tl = tls[v["id"]] = timeline(v["slug"])
        held = f"{tl['shots'][0][1] - tl['shots'][0][0]:.0f} s ({tl['shots'][0][2]})" if tl and tl["shots"] else "-"
        ok = "-" if tl is None else ("ok" if abs(tl["T"] - T) < 2 else f"OFF by {T - tl['T']:+.0f} s")
        L.append(f"| {v['slug'] or v['title'][:40]} | {v['published']} | {v['views']} | "
                 f"{v['stats'].get('averageViewPercentage', 0):.1f} | " + " | ".join(f"{at(c, T, s):.0%}" for s in (15, 30, 60, 120))
                 + f" | {S.mean(p[2] for p in c):.2f} | {held} | {ok} |")
    # chapter starts against the local trend (the 2026-12-19 finding), pooled
    groups = {"0-20 s after a chapter start": [], "20-60 s": [], "60 s+": []}
    for v in vids:
        tl, T, c = tls[v["id"]], v["seconds"], v["curve"]
        if tl is None or abs(tl["T"] - T) >= 2:
            continue
        seg = [(r0 * T, r1 * T, (w0 - w1) / max(w0, .02) / ((r1 - r0) * T) * 60, w0)
               for (r0, w0, _), (r1, w1, _) in zip(c, c[1:])]
        for i, (s0, s1, h, w0) in enumerate(seg):
            if s0 < 45 or s1 > T - 30 or w0 < .05:
                continue
            nb = [x[2] for j, x in enumerate(seg) if 0 < abs(j - i) <= 5 and x[0] >= 45 and x[1] <= T - 30]
            if len(nb) < 4:
                continue
            since = min((s0 - ch for ch, _ in tl["chapters"] if ch <= s0 + 1), default=999)
            key = "0-20 s after a chapter start" if since < 20 else "20-60 s" if since < 60 else "60 s+"
            groups[key].append(h - S.median(nb))
    L += ["", "## Chapter starts (extra share of the remaining viewers lost per minute, against the local trend)", ""]
    L += [f"- {k}: {S.mean(x) * 100:+.1f} points/min (n={len(x)})" for k, x in groups.items() if x]
    L += ["", "## First 3 minutes, videos with 50+ views ('<<' = 8 %+ of the viewers present left)", ""]
    for v in sorted(vids, key=lambda v: -v["views"]):
        tl, T = tls[v["id"]], v["seconds"]
        if v["views"] < 50 or tl is None:
            continue
        L += [f"### {v['slug']} ({v['views']} views) {v['title']}", "", "```"]
        pts = [p for p in v["curve"] if p[0] * T <= 185]
        for p, q in zip(pts, pts[1:]):
            s0, s1 = p[0] * T, q[0] * T
            words = " ".join(x for s, x in tl["words"] if s0 <= s < s1)
            vis = "/".join(sorted({k for a, b, k in tl["shots"] if min(s1, b) - max(s0, a) > 1}))
            flag = "<<" if (p[1] - q[1]) / max(p[1], .01) > .08 else "  "
            L.append(f"{mmss(s0):>5} {p[1]:4.0%}->{q[1]:4.0%} {flag} [{vis}] {words[:140]}")
        L += ["```", ""]
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"report-{dt.date.today().isoformat()}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"report: {out}")


if __name__ == "__main__":
    main()
