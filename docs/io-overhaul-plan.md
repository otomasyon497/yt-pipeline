# Ink & Orbit overhaul plan (merged from the whole course, 2026-12-06)

Goal (user, 2026-12-06): "a completely different channel", made with the course's system in full. Old videos are
never edited. Sources: docs/course-notes/stage1-5, mastery notes, niche-playbook.md.
Status keys: DONE (in repo), USER (needs the user's decision), STUDIO (a YouTube-side change, needs approval),
VOICE (waits for ElevenLabs with the user at the PC), NEXT (Claude can do it without approval).

## 1. The old videos: DECIDED 2026-12-06 -> option A (same channel, new era; nothing hidden or deleted)
The user wanted to hide the old videos. The course is firm: deleting, hiding or unlisting videos hurts a channel
(broken links and engagement, reviewers still see hidden videos). Two clean options:
- **A. Same channel, new era:** keep every old video public; the new style takes over through a new banner, profile,
  About, channel trailer, new playlists on top, and 3 new videos ready before relaunch. Keeps the old videos' history
  and the subscribers; old mixed styles stay visible further down.
- **B. New channel:** a zero channel with the new system from video 1 (the course: an old channel full of unrelated
  videos is worse than a fresh one). Old I&O stays as it is. Costs the current subscribers and history.
Claude's lean: **A**, because our old videos are on-topic (geography "why") and the course's main harm comes from
mixed topics, not from old covers. B only if the user wants a different name or language.

## 2. Measure the niche first (NEXT, browser, read-only)
docs/rivals.md: ≥10 active rivals, new channels first, search filters (>20 min and 4-20 min, this month, by views),
autocomplete words, Google Lens on covers. Output: the length band (±10 %), upload pace, cover/title patterns, the
word list. Everything in sections 3-4 that says "from rivals" waits for this.

## 3. Brand system
| Item | Course rule | Status |
|---|---|---|
| Palette 60/30/10 + one font on banner, profile, covers, captions | one identity, recognisable in 1.5 s | USER picks from 2-3 proposals (after section 2) |
| Cover template frozen | same font/position/palette; 2-4 huge outlined words; real picture; varied image; bottom-right empty; no "subscribe" | rules DONE (script-rules.md); template NEXT after section 2 |
| Banner, profile, About | understood in 3 s; About's first lines from ~50 searched phrases | DONE (checked 2026-12-07: NA map banner, globe profile, new About) |
| Channel trailer + 3-4 SEO'd playlists with real descriptions | brand signals for viewers and reviewers | STUDIO (texts NEXT) |
| Narrator voice | Voice Design, ours alone, same speed forever | VOICE (blind test together) |
| Signature sound + fixed logo corner + branded hook line | fixed points in every video | rule DONE (hook-guide 16); sound/logo NEXT in renderer |
| One mood | curious, calm, authoritative "why" | DONE (hook-guide 21) |

## 4. Format and script
| Item | Status |
|---|---|
| Narrow frame: "why almost nobody lives in X / why X is empty", one region (North America) for 10 videos | DONE (user, 2026-12-06) |
| Length: 18 min ±10 % = 16:12-19:48 (config LONG_MIN/MAX_SEC) | DONE (user, 2026-12-06) |
| Tease early, pay late, re-tease (hook-guide 15) | DONE |
| Branded second at the end of the hook (16); first picture = cover palette/object (17) | DONE |
| Two-option questions, "but that's not all" bridges (18-19) | DONE |
| 2-minute human touch (20) | DONE (rule); applied per script |
| 5-s trailer of what the cover promises instead of a logo intro | test on video 1 of the new era |
| Captions burned in only at retention dips | DONE (rule) |
| Picture on its word (sync); stills always move; one transition style; eased moves | DONE / existing renderer |

## 5. Packaging (code)
| Item | Status |
|---|---|
| Description: summary -> chapters -> related -> 3 hashtags (pipeline/youtube_meta.py, schema `hashtags`, `related`) | DONE |
| Tags 3-8 + misspellings (warning above 12) | DONE |
| Upload file named after the title (tools/yt_upload.py; prints what YouTube recorded) | DONE |
| 5 typed title options, user picks | DONE (rule) |
| 3 covers + rival grid check (package.py, tools/rival_grid.py) | DONE 2026-12-07 |

## 6. Operations
docs/channel-ops.md (DONE): private upload -> checks -> publish; queue ≤3; link-only community post per video +
3-4 polls a week (STUDIO, user posts); comment replies; follow a breakout (analyse at 10 k+, skip a slot, related
video); never watch our own videos; no auto-dubbing.

## 7. Technical tests (NEXT, one video each)
- 4K upscale of the final render before upload (TV = 33 % of watch time).
- Mix: music ≈ -30 dB under the voice, voice peaks ≈ -3 dBFS, fades at seams.
- GPU upscale (Real-ESRGAN, moderate) for low-res archive photos; colour pass for uniform look.
- Check fps/bitrate (1080p, ~25 Mbps) to limit YouTube recompression.

## 8. Later (after the relaunch works)
Translated titles/descriptions/playlists for top audience languages (then drop tags on those); a monthly 1-h live
of a stitched "why nobody lives" run; a "sleep geography" format; a simple website with each video and its map;
a Spanish/German twin channel (niche-playbook.md).

## Order
1. User: section 1 (A or B) and the region frame. 2. Claude: rival pass (section 2). 3. User: palette/cover
template choice. 4. ElevenLabs voice together. 5. Banner/About/playlists texts -> user approves -> Studio.
6. 3 new videos ready, then relaunch: weekly on a fixed day, 2 a week once production is fast (user, 2026-12-06).
Rival pass 1: DONE (docs/rivals.md).
