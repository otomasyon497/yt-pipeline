# Michigan is made whole again as `upper-peninsula-2` (state of 25 December 2026, evening)

The user watched the first new opening (joined onto the old render) and found a caption lying across a photograph's frame at 0:50.
The old part was rendered on 13 December, the caption rule was mended on 18 December. So nothing is joined any more: the whole
video is drawn anew with today's tools (`episodes/upper-peninsula-2/build_script.py` writes script.json from the old text, the
voice is cut from the recordings, no credits). The first minute alone: `upper-peninsula-minute` (kept out of git).

- Opening: nine films of our own, plans in `episodes/upper-peninsula-2/films/*.json` (tools/pop_film.py, tools/slab_film.py):
  words pop in when they are spoken, stand inside the frame and touch no face, sign or frame line.
- Wrong label mended: "Winter 1978-79: 390 inches" stood over a photograph of the 1870s; now the number itself on a card.
- After the user's yes: 4K, upload for 28 December 02:00 TR, new title, covers A/B/C in YouTube's cover test, end screen, captions,
  pinned comment; change the link in posts, stories, end screens and playlists; the old upload fHSIFTVqUKg goes only after a clear yes.
- Other scheduled videos, looked at on 25 December: **West Virginia** (public 4 January, rendered 14 December) has the same
  caption fault on about 30 framed photographs and 30 points that today's check refuses; Northern California onwards is right.
  Small blemish in bar charts with a worded unit ("379FEET"): Northern California 3:31, Northern Pennsylvania 15:12 and 16:03.

---

(Notes of the first way, joining a new opening onto the old render: given up.)

# Michigan: a new opening and two wrong maps (2026-12-25, before the video goes public on 28 December 02:00 TR)

**Found in the uploaded video fHSIFTVqUKg (rendered 13 Dec, before the name lookup was fixed on 22 Dec):**
- 0:10-0:16 "bigger than nine American states": Maryland stands in Liberia, so the map shows the whole Atlantic.
- 6:15-6:24 "Copper mines in the West": Montana stands in Bulgaria, same wide view.
- Checked all scheduled scripts with the old lookup: only this video has it (Eastern Montana was rendered after the fix).
YouTube's editor can only cut, so both need a corrected file and a new upload (the user decides).

**New opening, from the voice that is already recorded (no credits), first story at about 0:37 instead of 1:25:**
1. c03p03 0.00-10.72: "In 1843, a Detroit merchant hauled a single lump of pure copper out of the woods near the Ontonagon River. It weighed about thirty-seven hundred pounds."
2. c03p05 0.00-6.24: "From 1845 to 1887, no region in the United States produced more copper." + c01p01 12.80-15.68: "Yet only three percent of Michigan's people live there."
3. c01p01 16.16-27.12: "Most people blame the snow. But in 1910 the winters were just as long, and about a ninth of Michigan lived up here. So why does almost nobody live in Michigan's Upper Peninsula?"
4. c01p05 7.12-10.88: "The first reason is that Michigan never wanted this land at all." -> old video from frame 2058 (1:25.75) on.
In chapter 3 the lump is then told twice: cut c03p03 0.00-15.0 (three sentences) from the old part; "Thousands of prospectors followed" goes on from "The United States took the land, and its copper."
Pictures: cover-like map with the region in red (0-2.5 s), File:Ontonagon Copper Boulder.jpg (CC0), File:Copper for shipment, Houghton, Mich. 1.jpg (PD, 1906), the miners of "Just Up" (PD, 1906), night map with 3 %, snow, File:Independence Day, Keweenaw ... 1909 (PD), a ruin, map.
Music: the Hook bed must end at the track position it has at 1:25.75 in the old file (same crossfade into chapter 1).

**Covers:** tools/cover_pro.py; specs covers-new/kapak_A/B/C.json; the nine miners: covers-new/madenciler.png, cut from
File:Just Up, Hecla Shaft No. 2, Calumet, Mich (NYPL b12647398-68601).tiff (Detroit Publishing Co., 1906, public domain).

**State 25 Dec 17:35 (how it is made, step by step):**
1. `tools/voice_recut.py upper-peninsula-open` cuts the voice pieces (voice_recut.json); no credits.
2. `tools/slab_film.py upper-peninsula-open rise.json` = the first 3 s (the region rises out of the map; mp4 + its rumble as flac); `tools/cover_pro.py upper-peninsula-open three.json ninth.json --media` = the two number maps; `media/photos.py` = miners and crowd.
3. `pipeline/run.py prepare upper-peninsula-open`, then a local Remotion render (`--gl=angle`, about 2 min) -> build/upper-peninsula-open/video.mp4.
4. Music = the old Hook track (spaghettification.mp3) from second 47.578 on, so that at the joint it runs on in phase with the finished video; bed file music/library/_bed/up_hook.wav (git-ignored), gain -17.43 dB, rumble 9 dB under the voice, mixed with media.mix_audio(music_fade=0.25) -> audio_new.m4a.
5. `tools/recut.py episodes/upper-peninsula/recut.json` joins: picture joint new 921 = old 2063 (chapter "The Land Michigan Did Not Want"), sound joint 17 frames earlier in the pause; offset 1142 frames.

**Still to do for the final file (after the user's yes):** leave out old frames 5700-6064 (the lump is told a second time; the text runs on "...The United States took the land, and its copper. | Thousands of prospectors followed."), new picture for old 6064-6119 instead of the boulder
(File:Gfp-michigan-fort-wilkens-state-park-row-of-houses.jpg, public domain; Fort Wilkins, 1844: check the fact), corrected western map: new 1156-1352 = old 9015-9211 (sound from the old file), then 4K, captions, chapters, upload, links.
Second clip for the whole video (keep the first one as it is): paragraphs c02p01, "Thousands of prospectors followed." (Fort Wilkins photo, "Fort Wilkins, built in 1844 for the copper rush"; checked: Michigan History Center, NPS), old c03p11 with its funeral photo (so that the western map comes in from the same picture), old c03p12 with
`file:up.geojson@red` instead of copper3 (its long label ran across Montana). Then new map shot start..start+196 = old 9015-9211. Joints for the whole file: episodes/upper-peninsula/recut_whole.json.

**State 25 Dec 17:48:** covers, opening sample and the question ("upload the corrected Michigan with new opening, right maps, these three covers and the title 'Michigan's Upper Peninsula Is Hiding a Lost Fortune' for 28 Dec 02:00 TR and delete the old upload for good?") went to the user at 17:44; NO ANSWER YET.
Local work goes on meanwhile: `tools/recut.py episodes/upper-peninsula/recut_whole.json` -> ~/Videos/yt-pipeline/upper-peninsula/yeni/upper-peninsula.mp4 (26,606 frames, 18:28), `--texts` -> captions.en.srt + timeline.json, youtube.txt written by hand there (chapters 0:00, 0:38, 2:43, 6:38, 10:03, 12:34, 14:21, 16:41).
Then: look at the joints (38.4 s; 3:09.9; 3:12.5; 5:12.9; 5:21.0), 4K with tools/upscale_4k.py, and only after the yes: upload, covers A/B/C in YouTube's test, end screen, captions, then exchange the link in community posts, Instagram stories, end screens and playlists (as for Mojave), delete fHSIFTVqUKg last.
