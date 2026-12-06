"""Weekly rival tracker: what the channels in docs/rivals.md uploaded, what broke out, what flopped.

    python tools/rival_tracker.py resolve        # once / after adding a rival: names -> channel ids in docs/rivals.json
    python tools/rival_tracker.py report         # docs/rival-report-<date>.md (+ prints it)
    python tools/rival_tracker.py report --days 14

Free stand-in for a paid rival tracker. Read-only, uses the analytics token (tools/yt_analytics.py).
Quota: `resolve` costs 100 units per new name (search.list); `report` about 3 units per channel.
A breakout = a video at 3x or more of that channel's median views (last 15 long uploads); a flop = under 0.3x.
Study both: the breakout's title/cover/topic, and why the flop did not travel (cover, title, topic).
Week-over-week subscriber and view changes come from the previous snapshot in .cache/rivals/.
Rivals' videos show what draws viewers; script, pictures and angle stay our own.
"""
import argparse
import datetime as dt
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import yt_analytics as t  # noqa: E402

RIVALS_MD = ROOT / "docs" / "rivals.md"
RIVALS_JSON = ROOT / "docs" / "rivals.json"
SNAP_DIR = ROOT / ".cache" / "rivals"
LONG = 180  # seconds: Shorts and clips below this are left out of medians
BREAKOUT, FLOP = 3.0, 0.3


def names_from_md() -> list[str]:
    """Channel names from the first column of the rival tables in docs/rivals.md."""
    names = []
    for line in RIVALS_MD.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*([^|]+?)\s*\|\s*[^|]*\|", line)
        if m and m.group(1) not in ("Channel", "---") and not set(m.group(1)) <= set("-: "):
            names.append(m.group(1))
    return list(dict.fromkeys(names))


def load_rivals() -> dict:
    return json.loads(RIVALS_JSON.read_text(encoding="utf-8")) if RIVALS_JSON.exists() else {}


def cmd_resolve(_a) -> None:
    yt, _ = t.services()
    rivals = load_rivals()
    for name in names_from_md():
        if name in rivals:
            continue
        r = yt.search().list(part="snippet", q=name, type="channel", maxResults=3).execute().get("items", [])
        if not r:
            print(f"  ? {name}: not found")
            continue
        best = next((i for i in r if i["snippet"]["channelTitle"].lower() == name.lower()), r[0])
        rivals[name] = {"id": best["snippet"]["channelId"], "title": best["snippet"]["channelTitle"]}
        flag = "" if best["snippet"]["channelTitle"].lower() == name.lower() else "  <- CHECK: title differs"
        print(f"  {name} -> {best['snippet']['channelTitle']} {best['snippet']['channelId']}{flag}")
    RIVALS_JSON.write_text(json.dumps(rivals, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(rivals)} rivals in {RIVALS_JSON.relative_to(ROOT)}")


def channel_videos(yt, cid: str, n: int = 50) -> tuple[dict, list[dict]]:
    ch = yt.channels().list(part="snippet,statistics,contentDetails", id=cid).execute()["items"][0]
    pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items = yt.playlistItems().list(part="contentDetails", playlistId=pl, maxResults=n).execute().get("items", [])
    ids = [i["contentDetails"]["videoId"] for i in items]
    vids = []
    for k in range(0, len(ids), 50):
        for v in yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(ids[k:k + 50])).execute()["items"]:
            vids.append({"id": v["id"], "title": v["snippet"]["title"], "published": v["snippet"]["publishedAt"],
                         "sec": t.iso_seconds(v["contentDetails"]["duration"]),
                         "views": int(v["statistics"].get("viewCount", 0))})
    return ch, vids


def mmss(s: int) -> str:
    return f"{s // 60}:{s % 60:02d}"


def cmd_report(a) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    rivals = load_rivals()
    if not rivals:
        sys.exit("No docs/rivals.json: run `python tools/rival_tracker.py resolve` first.")
    yt, _ = t.services()
    now = dt.datetime.now(dt.timezone.utc)
    since = now - dt.timedelta(days=a.days)
    SNAP_DIR.mkdir(parents=True, exist_ok=True)
    prev_files = sorted(SNAP_DIR.glob("*.json"))
    prev = json.loads(prev_files[-1].read_text(encoding="utf-8")) if prev_files else {}
    snap, rows, breakouts, flops, fresh = {}, [], [], [], []
    for name, r in rivals.items():
        try:
            ch, vids = channel_videos(yt, r["id"])
        except Exception as exc:  # deleted / renamed channel: report it, keep going
            rows.append(f"| {name} | error: {exc.__class__.__name__} | | | | |")
            continue
        subs = int(ch["statistics"].get("subscriberCount", 0))
        total = int(ch["statistics"].get("viewCount", 0))
        snap[name] = {"subs": subs, "views": total}
        longs = [v for v in vids if v["sec"] >= LONG]
        med = statistics.median([v["views"] for v in longs[:15]]) if longs else 0
        recent = [v for v in longs if dt.datetime.fromisoformat(v["published"].replace("Z", "+00:00")) >= since]
        p = prev.get(name, {})
        dsubs = f"{subs - p['subs']:+,}" if p else "-"
        dviews = f"{total - p['views']:+,}" if p else "-"
        rows.append(f"| {name} | {subs:,} ({dsubs}) | {dviews} | {len(recent)} | {med:,.0f} | "
                    f"{mmss(int(statistics.median([v['sec'] for v in longs[:15]]))) if longs else '-'} |")
        for v in longs[:15]:
            age = (now - dt.datetime.fromisoformat(v["published"].replace("Z", "+00:00"))).days
            ratio = v["views"] / med if med else 0
            line = (f"- **{v['title']}** ({name}, {mmss(v['sec'])}, {age} d, {v['views']:,} views = {ratio:.2f}x) "
                    f"https://youtu.be/{v['id']}")
            if ratio >= BREAKOUT:
                breakouts.append((ratio, line))
            elif ratio <= FLOP and age >= 7:
                flops.append((ratio, line))
        for v in recent:
            fresh.append((v["published"], f"- {v['published'][:10]} **{v['title']}** ({name}, {mmss(v['sec'])}, "
                                          f"{v['views']:,} views) https://youtu.be/{v['id']}"))
    (SNAP_DIR / f"{now:%Y-%m-%d}.json").write_text(json.dumps(snap, indent=1), encoding="utf-8")
    out = [f"# Rival report {now:%Y-%m-%d} (last {a.days} days)", "",
           f"Changes since the previous snapshot ({prev_files[-1].stem if prev_files else 'none: first run'}). "
           f"Median = last 15 long uploads. Breakout >= {BREAKOUT:.0f}x median, flop <= {FLOP}x (7+ days old).", "",
           "| Channel | Subs (change) | Views change | Long uploads in window | Median views | Median length |",
           "|---|---|---|---|---|---|", *rows, "",
           "## Breakouts (study title, cover, topic, first 30 s)", *([l for _, l in sorted(breakouts, reverse=True)] or ["- none"]), "",
           "## Flops (why did they not travel? cover, title, topic)", *([l for _, l in sorted(flops)] or ["- none"]), "",
           "## New uploads in the window", *([l for _, l in sorted(fresh, reverse=True)] or ["- none"]), "",
           "## For us (Claude fills this in after reading the lists)",
           "- Topics / title patterns to consider:", "- Cover ideas (our own imagery only):", "- What to avoid:"]
    path = ROOT / "docs" / f"rival-report-{now:%Y-%m-%d}.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
    print(f"\nwritten: {path.relative_to(ROOT)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("resolve")
    rp = sub.add_parser("report")
    rp.add_argument("--days", type=int, default=7)
    a = ap.parse_args()
    {"resolve": cmd_resolve, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
