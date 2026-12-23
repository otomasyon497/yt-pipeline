"""youtube.txt: title, ready-to-paste description (intro + chapters) and tags for an upload."""
from pathlib import Path

# Our own working names for a chapter. "CHAPTER 8 CLOSE" stood in Eastern Montana's finished video, and "00:00 Hook" in the
# chapter list of 23 of our 45 videos on YouTube (both seen 2026-12-23). run.py and tools/yt_upload.py refuse them.
WORKING_TITLES = {"close", "closing", "ending", "end", "outro", "conclusion", "intro", "introduction", "hook"}


def working_titles(titles) -> list[str]:
    return [t for t in titles if t.strip().lower() in WORKING_TITLES]


TITLE_SOFT_MAX = 50  # characters: a warning, not an error (yt-package scores the pairing)


def _stamp(sec: int, hours: bool) -> str:
    h, m, s = sec // 3600, sec % 3600 // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if hours else f"{m:02d}:{s:02d}"


def chapter_lines(chapters: list[dict], fps: int, total_frames: int) -> list[str]:
    """YouTube chapters need the first one at 00:00, at least 3 chapters and each at least 10 s long."""
    if len(chapters) < 3:
        return []
    starts = [0] + [c["startFrame"] // fps for c in chapters[1:]]
    ends = starts[1:] + [total_frames // fps]
    if any(e - s < 10 for s, e in zip(starts, ends)):
        return []
    hours = total_frames // fps >= 3600
    return [f"{_stamp(s, hours)} {c['title']}" for s, c in zip(starts, chapters)]


def write(path: Path, script, timeline: dict) -> list[str]:
    """Write youtube.txt and return a list of warnings (empty when everything is within YouTube's limits)."""
    warnings = []
    meta = script.youtube
    title = meta.title if meta else script.title[:100]
    chapters = chapter_lines(timeline["chapters"], timeline["fps"], timeline["totalFrames"])
    if not chapters and len(timeline["chapters"]) > 1:
        warnings.append("chapters left out: YouTube needs at least 3 chapters, each at least 10 s long")
    parts = []
    if meta and meta.description.strip():
        parts.append(meta.description.strip())
    if chapters:
        parts.append("Chapters:\n" + "\n".join(chapters))
    # Course template (2026-12, docs/io-overhaul-plan.md): summary -> chapters -> related videos -> 3 hashtags at the end.
    related = meta.related if meta else []
    if related:
        parts.append("Watch next:\n" + "\n".join(related))
    hashtags = ["#" + h.lstrip("#").replace(" ", "") for h in (meta.hashtags if meta else [])]
    if hashtags:
        parts.append(" ".join(hashtags))
    elif meta:
        warnings.append("no hashtags: add up to 3 matching the title and cover (youtube.hashtags)")
    if "#" in title:
        warnings.append("hashtags in the title add no search value (course): keep the keyword itself in the title")
    # No source list: the user's decision (2026-11-09), taken knowing CC BY and Copernicus ask for credit. credits.txt
    # still records every source for each episode.
    description = "\n\n".join(parts) + "\n"
    for label, text in (("title", title), ("description", description)):
        if "<" in text or ">" in text:
            warnings.append(f"YouTube rejects '<' and '>' in the {label}")
    # Similar channels' titles run 32-46 characters (median); desktop search cuts near 60, a phone feed near 40.
    if len(title) > TITLE_SOFT_MAX:
        warnings.append(f"title is {len(title)} characters; similar channels use 32-46 and search cuts near 60 "
                        f"(docs/channel-analysis-2026-11.md)")
    if len(description) > 5000:
        warnings.append(f"description is {len(description)} characters (limit 5000)")
    tags = meta.tags if meta else []
    tag_chars = sum(len(t) + (2 if " " in t else 0) for t in tags) + max(len(tags) - 1, 0)
    if tag_chars > 500:
        warnings.append(f"tags use {tag_chars} characters (limit 500)")
    if len(tags) > 12:
        warnings.append(f"{len(tags)} tags: the course uses ~3-8 core phrases plus misspellings of the key names")
    pinned = meta.pinned_comment if meta else None
    extra = f"\nPINNED COMMENT (post it under the video and pin it)\n{pinned}\n" if pinned else ""
    path.write_text(f"TITLE\n{title}\n\nDESCRIPTION\n{description}\nTAGS\n{', '.join(tags)}\n{extra}", encoding="utf-8")
    return warnings
