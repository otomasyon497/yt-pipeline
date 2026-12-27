# Exchange of the West Virginia upload (only after the user has watched the new film and said yes)

NEW upload (27 Dec 2026, 13:44 TR): 6QkXymXultM, private, public 2027-01-03T23:00Z; the old one is retired (no date, no playlist).

Old upload: iwClMflNnOw (private, public 2027-01-03T23:00:00Z = Mon 4 Jan 02:00 TR). Everything has to be done by the evening of 3 January.
Same slug as before, so FIRST keep the old files: move `west-virginia-coal.mp4`, `_4k.mp4`, `cover*.jpg`, `youtube.txt`, `captions.en.srt`, `timeline.json` in
`Videos\yt-pipeline\west-virginia-coal\` into a folder `eski\` (nothing is deleted).

**State 27 December:** the film is drawn ONCE MORE in the clear look (`twelfth_look.py`: towns, roads, golden lights, night ending); the film of 26 December (run 51954060996) goes into `eski\` with its date in the name when the new one is fetched. Cover A lies as `cover.jpg`. Left after the user's yes: steps 2 (look at the file), 3 to 11.

0. (DONE) After the yes: `opening_one_map.py apply` (venv python, once) -> compare the voice price (MCP / own API) -> read c01p01, c01p02 and the last paragraph -> `tools/eleven_voice.py seams` -> `python tools/chart_check.py` + `tools/episode_check.py` -> push -> one render.
1. (DONE in advance) `tools/upscale_4k.py`; look at three frames. The user watches the 1080p file.
2. `youtube.txt`: title "West Virginia Is Hiding Who Really Owns It", chapter times of the NEW timeline, captions of the new render.
3. Covers: the user's choice of `yeni\kapak_A/B/C.jpg` (specs covers-new/), main cover = cover.jpg.
4. Audit, then `python tools/yt_upload.py west-virginia-coal --publish-at 2027-01-03T23:00:00Z --force` (the old title exists).
5. Studio, NEW: own test with covers A, B, C (thumbnails only); end screen: import from the Ozarks, box 1 = the OZARKS 2Is-ASQZspY ( the film's last sentences name it since 26 Dec), times of the new ending; reopen and read back.
6. Northern Pennsylvania MIuwAvRDUgc: end screen box 1 = NEW (its script.json and build_script.py `end_screen_related` too).
7. Community: card of 4 Jan 02:30 TR anew with NEW, the old card far away (30 Jun 2027). The quiz of 3 Jan 20:00 TR has no link: it stays.
8. Instagram, SEVEN stories: 3 Jan 18:00 (channel link, but it shows the old cover; new picture ready), 4 Jan 18:02 (link card; new picture ready), 5, 6, 7, 8, 9 Jan 18:00 TR (only the link changes).
   New pictures drawn 27 December with cover A and the new title: `Videos\yt-pipeline\instagram\west-virginia-coal\story_link.jpg` + `daily_2027-01-03.jpg` (old ones in `eski\`); small copies for the upload: `tools/ig_small.py`. Of the last six (docs/instagram-2027.json, ids 4-story-01-04-link ... 01-09):
   plan them anew with NEW, then move the old ones 28 days ahead (they cannot be edited).
9. `python tools/yt_upload.py retire --video iwClMflNnOw` right after NEW is seen as private + scheduled.
10. The new id in: docs/playlists.json, docs/social-plan.md, docs/instagram-2027.json (6), community.md, tools/ig_series.py:267, pipeline/endcard.py (template), docs/script-rules.md:121 (template: use Michigan 99a8bZviW_8 there), northern-pennsylvania, memory.
11. Mon 4 Jan morning: public?, pinned comment, end screen on the watch page.
12. Permanent deletion of iwClMflNnOw and the old posts: only after a clear yes.

## If the film is drawn once more anyway (wishes of the user after watching)
- Names on the close views from above: 10:52 (c05p07s01, 9.9 s), 12:11 (c06p03s03, 7 s), 17:09 (c09p03s01, 3.9 s): rule `nameless_aerials` of tools/episode_check.py (26 December 2026).
- Something drawn on the nearly empty maps at 3:14, 7:41, 12:19 (rule `empty_maps`).
- Its big store on GitHub is gone: the preparing starts cold (about 25 min).

DONE 27 December 2026: upload, ids in every list, cover test A/B/C and end screen in Studio, Northern Pennsylvania's first box, card of 4 January 02:30 TR, seven Instagram stories (3-9 January); the old upload, its card and its seven stories are deleted for good (user's yes).
Open: Monday 4 January morning: public?, pinned comment, end screen.
