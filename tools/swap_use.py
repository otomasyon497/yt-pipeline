"""Put the render of tools/swap_photo.py in the place of the old one, AFTER the user has said yes to the new file (first used for Mojave, 2026-12-24).

    python tools/swap_use.py <slug> "what the user said, and how the rest of the video was compared"

Nothing is thrown away: <slug>.mp4 -> <slug>_old.mp4, <slug>_4k.mp4 -> <slug>_old_4k.mp4, timeline.json -> timeline_old.json, the audit records -> audit/*_old.json.
The new audit record is the approved one carried over to the new file, with the shots that were drawn again named in it. Then: tools/upscale_4k.py <slug>, tools/yt_upload.py <slug>.
"""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from video_fingerprint import fingerprint  # noqa: E402


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    slug, note = sys.argv[1:3]
    d = Path.home() / "Videos" / "yt-pipeline" / slug
    master, new, big = d / f"{slug}.mp4", d / f"{slug}_swap.mp4", d / f"{slug}_4k.mp4"
    lines, new_lines, audit, up = d / "timeline.json", d / "timeline_swap.json", d / "audit/audit.json", d / "audit/upscale.json"
    for need in (master, new, lines, new_lines, audit):
        if not need.exists():
            sys.exit(f"missing {need}")
    if (d / f"{slug}_old.mp4").exists():
        sys.exit(f"{slug}_old.mp4 is there already: a swap was put in place before, look at it first")
    rec = json.loads(audit.read_text(encoding="utf-8"))
    if not rec.get("approved") or rec.get("fingerprint") != fingerprint(master):
        sys.exit("the render in place is not the approved one: nothing to carry over")
    was, now = (json.loads(p.read_text(encoding="utf-8")) for p in (lines, new_lines))
    drawn = [b["id"] for a, b in zip(was["shots"], now["shots"], strict=True) if a != b]
    if not drawn or was["totalFrames"] != now["totalFrames"]:
        sys.exit(f"shots that differ: {drawn}; frames {was['totalFrames']} -> {now['totalFrames']}: not a swap of single shots")
    at = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    fresh = {**rec, "fingerprint": fingerprint(new), "approved_at": at, "note": note, "swapped": {"from": rec["fingerprint"], "shots": drawn, "at": at, "note_before": rec.get("note")}}
    for old, kept in ((master, f"{slug}_old.mp4"), (big, f"{slug}_old_4k.mp4"), (lines, "timeline_old.json"), (audit, "audit/audit_old.json"), (up, "audit/upscale_old.json")):
        if old.exists():
            old.rename(d / kept)
    new.rename(master)
    new_lines.rename(lines)
    audit.write_text(json.dumps(fresh, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{slug}: in place, shots drawn again: {', '.join(drawn)}. Next: python tools/upscale_4k.py {slug}")


if __name__ == "__main__":
    main()
