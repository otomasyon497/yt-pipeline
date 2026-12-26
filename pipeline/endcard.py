"""The end screen of every long video (user, 2026-12-12): turquoise neon tubes around the boxes YouTube draws there.

Every video gets the same Studio end screen (STUDIO_TEMPLATE: two videos + subscribe), so its boxes are always in the
same places: LAYOUT holds them as fractions of the frame, measured in the Studio end screen editor, and
remotion/src/components/EndCard.tsx draws the tubes around them over the last SECONDS of the video. Nothing is drawn
inside (user, 2026-12-13: a cover or channel picture baked into the video looks like a link but cannot be clicked):
YouTube fills the frames with its own clickable elements. Studio: the related video (script `end_screen_related`) in
box 1, "İzleyici için en iyisi" in box 2, the subscribe element in the ring, all from `studio_time()` to the end
(yt_upload.py prints it).
"""
SECONDS = 9.0  # the end screen: the last 9 s (outro_sec 12 = 0.6 s breath + ~2.4 s recap map + 9 s; YouTube allows 5-20)
LIGHT_UP = 6  # frames until the tubes are fully lit: the Studio elements start here
STUDIO_TEMPLATE = "Videodan içe aktar: West Virginia (iwClMflNnOw); then box 1 = the related video"
# Studio's boxes as fractions of the frame: video (left, top, width, height); subscribe (centre x, centre y, diameter
# as a fraction of the frame width). Read 2026-12-12 from New Mexico's SAVED end screen (ZWFjF4tT0jM, element styles in
# the 479.5 x 270 editor preview): Studio accepted these places (no overlap warning) and kept them exactly after saving.
# New Mexico's own boxes moved on 2026-12-17 (its ending has no neon frames), so West Virginia (checked the same day:
# exactly these places) is the source for "Videodan içe aktar" of every later video. Studio's limits, measured then: a
# video box cannot be smaller than 0.3228 and must stay inside x 0.0234-0.9777, y 0.1308-0.8473. The subscribe
# circle's hover card opens to its right; Studio refuses elements that overlap or sit too close.
LAYOUT = {
    "video1": (0.0985, 0.1476, 0.3228, 0.3228),
    "video2": (0.5798, 0.1476, 0.3228, 0.3228),
    "subscribe": (0.5005, 0.7101, 0.1544),
}
def spec(total_frames: int, fps: int, width: int, height: int, clear: bool = False) -> dict:
    """Timeline props (Remotion EndCardData): when the tubes light up and YouTube's boxes in pixels. clear: the map under it is a night of golden
    lights without names (pipeline/detail.py) and stays sharp behind the frames (the user, 2026-12-27: "gece haritası olarak bitiriyordun")."""
    def box(b):
        return [round(b[0] * width), round(b[1] * height), round(b[2] * width), round(b[3] * height)]
    cx, cy, d = LAYOUT["subscribe"]
    return {"from": total_frames - round(SECONDS * fps), "video1": box(LAYOUT["video1"]), "video2": box(LAYOUT["video2"]),
            "subscribe": [round(cx * width), round(cy * height), round(d * width)], **({"clear": True} if clear else {})}


def studio_time(card: dict, fps: int) -> str:
    """Studio's end screen start (minutes:seconds:frames) for the card: once the tubes are lit."""
    sec, f = divmod(card["from"] + LIGHT_UP, fps)
    return f"{sec // 60}:{sec % 60:02d}:{f:02d}"
