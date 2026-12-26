# Exchange of the Michigan upload (only after the user has watched the new video and said yes)

Old upload: fHSIFTVqUKg (private, public 2026-12-27T23:00:00Z = Mon 28 Dec 02:00 TR). It has two wrong maps (0:10-0:16, 6:15-6:24).
Everything has to be done by the evening of 27 December. A new upload = a new link (NEW below).

1. `tools/upscale_4k.py` on the new render; look at three frames.
2. `youtube.txt`: new title "Michigan's Upper Peninsula Is Hiding a Lost Fortune", chapter times of the NEW render (timeline.json), captions of the new render.
3. Approved audit first (`tools/frame_audit.py`, the upload tool asks for it). `python tools/yt_upload.py upper-peninsula-2 --publish-at 2026-12-27T23:00:00Z` reads `Videos\yt-pipeline\upper-peninsula-2\` (mp4 or _4k.mp4, youtube.txt, cover.jpg, captions); `--force` if it finds the old title.
4. Studio, NEW: YouTube's own test with covers A, B, C (thumbnails only); end screen: import from iwClMflNnOw or fHSIFTVqUKg, box 1 = Northern Maine MaiFqokoUdM (the film's last sentence names it), times of the new ending; reopen and read back.
5. West Virginia iwClMflNnOw: end screen box 1 = NEW (its script.json and build_script.py `end_screen_related` too).
6. Community: the video card of 28 Dec 02:30 TR anew with NEW (a planned card's video cannot be exchanged). The quiz of 27 Dec 20:00 TR has no link: it stays.
7. Instagram, link stickers of the stories: 28 Dec 18:00 (story + link card), 29 Dec, 30 Dec, 31 Dec, 1 Jan, 2 Jan, each 18:00 TR: plan them anew with NEW, then take the old ones off the planner. 27 Dec carries the channel's link: it stays.
8. `python tools/yt_upload.py retire --video fHSIFTVqUKg` (no schedule, out of the playlists): right after the new upload is seen as private + scheduled, so that never both or neither go public.
9. The new id in: docs/playlists.json, docs/social-plan.md, episodes/upper-peninsula/community.md + instagram.md, tools/ig_reel.py (6 places), west-virginia-coal, memory.
10. After publishing (Mon 28 Dec, cron 08:47): pinned comment, live look at the end screen.
11. Permanent deletion of fHSIFTVqUKg and of the old planned posts: only after a clear yes (cannot be undone). Until then it stays private.

## Done, 26 December 2026 (the user's yes: 26 Dec 06:15, "videoyu ve güncellemen gereken herşeyi güncelle")
NEW = 99a8bZviW_8, private, public 2026-12-27T23:00:00Z, 4K, English captions, both playlists. Old fHSIFTVqUKg: private, no date, out of the playlists.
- Studio, read back: own test with covers A miners / B slice / C map (thumbnails only, starts when the video is public); end screen 18:13:09-18:22:03:
  Northern Maine, best for the viewer, subscribe.
- West Virginia: end screen box 1 = NEW. Titles (cover and its test left alone, `yt_upload.py repackage --title-only`): West Virginia "West Virginia Is
  Hiding Who Really Owns It", Northern California "Far Northern California Is Hiding a State That Never Was".
- Community: card of 28 Dec 02:30 TR with NEW; the old card moved to 30 Jun 2027. Instagram: see episodes/upper-peninsula/instagram.md.
- STILL OPEN: 28 Dec morning: is it public, pinned comment, end screen seen on the watch page. Permanent deletion (old upload, old card, seven old
  stories, the latter before 23 Jan 18:00): only after the user's yes.
- 26 Dec 13:12-13:20: old upload, old card and seven old stories deleted for good (user's yes 13:08). The user wants the Ozarks first: see episodes/ozarks/rush.md, Michigan moves to 8 March when the Ozarks are up.
