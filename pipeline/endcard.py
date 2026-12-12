"""The end screen of every long video (user, 2026-12-12): turquoise neon tubes around the boxes YouTube draws there.

Every video gets the same Studio end screen (STUDIO_TEMPLATE: two videos + subscribe), so its boxes are always in the
same places: LAYOUT holds them as fractions of the frame, measured in the Studio end screen editor, and
remotion/src/components/EndCard.tsx draws the tubes around them over the last SECONDS of the video. The related
video's cover (script `end_screen_related`) and the channel picture are drawn inside as well, so a frame is never empty
where YouTube hides end screens (mobile web, viewers who hide them). Studio: the same related video in box 1,
"İzleyici için en iyisi" in box 2, the subscribe circle, all from `studio_time()` to the end (yt_upload.py prints it).
"""
import urllib.request
from pathlib import Path

SECONDS = 9.0  # the end screen: the last 9 s (outro_sec 12 = 0.6 s breath + ~2.4 s recap map + 9 s; YouTube allows 5-20)
LIGHT_UP = 6  # frames until the tubes are fully lit: the Studio elements start here
STUDIO_TEMPLATE = "Videodan içe aktar: New Mexico (ZWFjF4tT0jM); then box 1 = the related video"
# Studio's boxes as fractions of the frame: video (left, top, width, height); subscribe (centre x, centre y, diameter
# as a fraction of the frame width). Read 2026-12-12 from New Mexico's SAVED end screen (ZWFjF4tT0jM, element styles in
# the 479.5 x 270 editor preview): Studio accepted these places (no overlap warning) and kept them exactly after saving.
# New Mexico is the source for "Videodan içe aktar", so every later video gets these same places. The subscribe
# circle's hover card opens to its right; Studio refuses elements that overlap or sit too close.
LAYOUT = {
    "video1": (0.0985, 0.1476, 0.3228, 0.3228),
    "video2": (0.5798, 0.1476, 0.3228, 0.3228),
    "subscribe": (0.5005, 0.7101, 0.1544),
}
RELATED_FILE = "endcard_related.jpg"
PROFILE = "brand/profile.png"  # the channel picture (Videos/yt-pipeline/_relaunch-art/profile_na.png, our own art)


def cover(video_id: str, out: Path) -> bool:
    """Download a video's current YouTube thumbnail (largest available)."""
    for name in ("maxresdefault", "sddefault", "hqdefault"):
        try:
            with urllib.request.urlopen(f"https://i.ytimg.com/vi/{video_id}/{name}.jpg", timeout=20) as r:
                data = r.read()
        except Exception:
            continue
        if len(data) > 5000:  # YouTube answers a missing size with a tiny grey placeholder
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            return True
    return False


def spec(total_frames: int, fps: int, width: int, height: int, related: str | None) -> dict:
    """Timeline props (Remotion EndCardData): when the tubes light up and YouTube's boxes in pixels."""
    def box(b):
        return [round(b[0] * width), round(b[1] * height), round(b[2] * width), round(b[3] * height)]
    cx, cy, d = LAYOUT["subscribe"]
    return {"from": total_frames - round(SECONDS * fps), "video1": box(LAYOUT["video1"]), "video2": box(LAYOUT["video2"]),
            "subscribe": [round(cx * width), round(cy * height), round(d * width)], "related": related,
            "profile": PROFILE}


def studio_time(card: dict, fps: int) -> str:
    """Studio's end screen start (minutes:seconds:frames) for the card: once the tubes are lit."""
    sec, f = divmod(card["from"] + LIGHT_UP, fps)
    return f"{sec // 60}:{sec % 60:02d}:{f:02d}"
