# The Ozarks move up to this week (user, 26 December 2026, 13:08)

User's words: "evet, eski michigan videosunu ve eski gönderileri kalıcı olarak sil. Ozarklar videosunu yetiştirebilirsen bugüne al. diğerlerini hafta hafta ertele veya bugün paylaşılması gereken videoyu son haftaya ekle ...
gönderiler anketler vs vs yeni video ile planla diğer videoların tarihleriyle beraber güncellemen gerekiyor." Reason: to see what the new style does with viewers.

**Chosen way (the smaller change): a swap.** Ozarks = Mon 28 Dec 02:00 TR (2026-12-27T23:00Z). Michigan 99a8bZviW_8 = Mon 8 March 2027 02:00 TR (2027-03-07T23:00Z), the place the Ozarks had. All other videos keep their dates.
Michigan is moved ONLY after the Ozarks upload stands with its date. If the Ozarks are not up by Sunday 27 Dec 22:00 TR, Michigan goes out as planned.

Steps
1. [x] old Michigan upload fHSIFTVqUKg deleted for good, its card of 30 Jun 2027 deleted, the seven old stories of 23 Jan deleted (26 Dec 13:12-13:20, list read back: none left)
2. [ ] opening A chosen by the user 26 Dec 13:21 ("evet ... girişiyle başla. rakiplerden yaptığınız analiz şeklinde videoyu oluşturacaksın unutma. herşeyi hazırla ve bana yerini bildir"; = go for text, voice and film; short Turkish summary of the text still goes to them before the voice); full text (~2,950 words) from research.md; fact check by a separate reader; Turkish summary -> user's OK -> voice (~7,400 credits; 33,550 left)
3. [ ] pictures per sentence (plan.md has the list), helper stills, names + episode_check + chart_check, one full render on GitHub, fetch, user watches (Sunday)
4. [ ] 4K, covers (3), upload with date, cover test, end screen, comment to pin on Monday
5. [ ] then Michigan -> 2027-03-07T23:00Z (`yt_upload.py reschedule`)
6. [ ] posts of this week with Michigan -> Ozarks: community card 28 Dec 02:30, quiz/polls of 27 Dec - 2 Jan, Instagram stories 27 Dec - 2 Jan (27 Dec 18:00 "NEW VIDEO TONIGHT" first), reel and carousel of the week; docs/instagram-2027.json + docs/social-plan.md;
   Michigan's pieces again for 7-13 March (weekly job; Meta plans 29 days ahead)
7. [ ] every place that points at Michigan as "watch next" before March: West Virginia's closing (c09p05 names it: read anew with the Ozarks, ~115 credits) and end screen, Northern California?, others: `git grep 99a8bZviW_8`, `end_screen_related`
8. [ ] Michigan before 8 March: the 51st-state bill of 2026, live facts
West Virginia's full render waits for step 7 (new closing), then runs at once; it must be up before 3 Jan evening.

## Faster renders (user's question, 26 Dec 13:21: "hata sonlara doğru geliyor ... sadece o ana müdahale edip renderdan zaman kazanma şansımız yok mu")
Measured: full film = prepare 12-15 min (warm cache; 40-98 min cold) + drawing 29-44 min in ONE piece + ~5 min. The five late failures of 20-25 Dec were all before the drawing: 3 x a soft photo refused at the END of prepare (once after 98 min), 2 x a blurry map stop right after it.
To build: (a) photos checked FIRST in prepare, all refusals named within minutes; (b) film drawn in pieces cut at shot starts, each piece kept in the cache under a hash of everything it shows; after a fix only changed pieces are drawn, then joined; pieces kept also when the run fails.

## User, 26 Dec 13:36: "youtubede gönderilerde ... instegramda paylaşılması gereken hikaye reels gibi şeyleri aksatma ve tarihlerini değiştirmeyi unutma. tr saatiyle pazartesi gece 02:00 ye yeni video yetişir ... planlamanı ona göre yap. değişiklikten dolayı paylaşımlarda aksaklıklar meydana gelmesin"
Michigan pieces that stand in the planners for this week and must be exchanged by Ozarks pieces of the same hour:
- YouTube: community card Mon 28 Dec 02:30 TR (link 99a8bZviW_8).
- Instagram stories 18:00 TR: Sun 27 Dec "NEW VIDEO TONIGHT" (link = channel: can go in before the upload), Mon 28 Dec story video 18:00 + link card 18:02, 29, 30, 31 Dec, 1 and 2 Jan (link = the video: after the upload).
- Instagram feed 20:00 TR: mystery reel 28 Dec (MAP MYSTERY #3), carousel 29 Dec, number reel 31 Dec, zoom reel 2 Jan.
- 26 and 27 Dec feed = Aral Sea (older video), stay. From 3 Jan on West Virginia, stays.
First one to go out is Sun 27 Dec 18:00: exchanged before that. Meta takes 29 days ahead at most, so Michigan's 13 pieces cannot be moved to March: take them out of the planner (files stay on the PC), plan again from 7 Feb on for 7-14 March.

## State 26 December, about 15:00 (Turkish time)
Done: text (draft 5, checked twice), voice (41 paragraphs, 16:57 + end card), West Virginia's closing re-read (288 characters), outlines (geo/make_*.py), pictures (media/picks.json), all scenes in shots.py (first draft, P0-P40).
Next: build_script.py -> names, episode_check, chart_check, photo_words -> prepare here -> stills -> push -> render; at the same time the piecewise render (see "Faster renders").
Open in shots.py (first draft): pictures without an entry yet: `mill`, `houses` (Commons "MLM Grandin mill.jpg" 533x400, "MLM houses-1910.jpg": tiny, so ONLY as small cards on the map of Grandin, P11), `train` (P15: too small for a full
picture, take another one), `elk_colorado` (P35 board: a public-domain elk from Colorado, else swap). build_script.py is still to be written (pattern: episodes/new-jersey-pines/build_script.py: prefit_views, hold_views, push-ins, script fields).
The user was told at 13:50: shares of the week are exchanged for the Ozarks at the same hours, first story Sunday 18:00, upload before that; question asked: may Michigan's 12 planned Instagram pieces be deleted for good (answer pending; only after the
Ozarks upload). Sinyal Koprusu 0.3.3 is packed and tagged (dist/SinyalKoprusu-0.3.3.exe, sha a9fc995a...): tell the user its place.

## State 26 December, 15:00 (Turkish time)
- build_script.py runs with the VENV python; episode_check + names are clean (see git log). Pictures were widened: Boxley Valley elk (CC BY 2.0), old Forest Service pictures, postcards of the river, two real pages of Hogan's book (media/make_pages.py).
- NEW, shared: `YTP_PREVIEW=1` lets the PC prepare stills without Real-ESRGAN (soft pictures are plainly enlarged, only for looking). `pipeline/pieces.py` + `remotion/pieces.mjs`: the film drawn in pieces
  (plan / join / keys); proved on west-virginia-fix: two pieces joined = 568 of 568 frames, no visible seam. Still to write: .github/workflows/film.yml (jobs prepare -> draw x8 -> join; cache `parts-<slug>-`).
- Next: `YTP_PREVIEW=1 run.py prepare ozarks` -> stills (build/kare_ciz.sh) -> fixes -> chart_check, photo_words, claim_log -> commit + push -> film.yml.

## State 26 December, 15:10 (Turkish time)
- Local `YTP_PREVIEW=1 run.py prepare ozarks` runs since 14:45 (media step, slow: first time for every map). GitHub: photo test run 51944112958 (tools.yml, photo_probe: 26 small or soft pictures).
- film.yml + .github/actions/tools written and pushed (never run yet). First run = whole film; later runs draw only changed pieces.
- COVERS done: Videos\yt-pipeline\ozarks\cover.jpg (farmer of 1935 + red map, "WHO EMPTIED IT?"), cover_B.jpg (lifted block, "WHO TOOK THIS?"), cover_C.jpg (the lake as a burning dragon, "A TOWN IS DOWN HERE"); specs in covers-new/.
- INSTAGRAM done: Videos\yt-pipeline\instagram\ozarks\ (8 stories, 3 reels with narration, 8 slides), texts in docs/instagram-2027.json ids "3-..." (link PENDING until the upload; tools/ig_series.py OZARKS_VIDEO too).
- COMMUNITY texts: community.md (four posts; the Toledo teaser quiz of 27 Dec 20:00 TR belongs to the swap as well).
- Open question to the user (asked ~13:50): may Michigan's 12 planned Instagram pieces be deleted for good? Without an answer: "Hikayeyi yeniden planla" to a late date.

## State 26 December, 15:20 (Turkish time)
- On-screen texts checked by the independent checker (14 corrections, all worked in; commit be6abee). episode_check: "OK, ready to render"; names: every name stands still.
- NEW: pipeline/maps.py `cached_block`: a finished map is kept in .cache/blocks and taken from there while nothing it is made of has changed (proved: same files, same result; one frame longer = made again).
- GitHub: film.yml run 51946458207 = first whole film (cold: about 1.5-2 h); photo test 51944112958. A second film.yml run after repairs draws only changed pieces.
- Local prepare restarted 15:18 (fills the block store); log build/oz_prepare.txt. Then stills: build/kare_ciz.sh.

## State 26 December, 15:37 (Turkish time)
- Photo test: 24 of 26 fine on the runner; two_men and lena refused (0.59): the reunion scene (P26) now uses sailboat 1973, foodline, a board embrace + wall, the roll-call card, candles.
- film.yml run 51948626720 (commit d65c7be) = the first whole film; the two runs before it were cancelled on purpose (their rebuilt photos are in the asset cache).
- The user was told at 15:20: film expected this evening, three covers, 0.3.3, the week's shares ready; question about Michigan's 12 Instagram pieces asked again (no answer yet).
- Next: local prepare ends (build/oz_prepare.txt) -> stills with build/kare_ciz.sh (all shots, three lists) -> repairs -> second film.yml run (only changed pieces) -> join check (24 frames around every join) -> fetch, tell the user the place and the measured time.
- 15:40: West Virginia's film started as well: film.yml run 51948778244 (its own asset store `assets-west-virginia-coal-...`). Old caches deleted; after both runs have restored theirs, `assets-51946458207` may go too (10 GB limit).
- film.yml since b822edd: asset store per film (`assets-<slug>-`), then `assets-5...`, then any.
- 15:45: ready for the hour after the upload: `python build/oz_swap.py <id> --write` (all links, West Virginia's end screen, social plan), "ozarks" stands in docs/playlists.json, tools/join_check.py (every join against a fresh drawing; venv python), plan file updated.

## State 26 December, 16:07 (Turkish time)
- Stills seen (all photographs, cards, charts; maps of chapters 0-2 and 6). Found: 54 of 54 maps were satellite pictures (dark, clouds, pink fields), the Michigan film the user liked had 57 relief + 13 satellite. Now `satm()` in helpers.py
  decides by the narrowest view (RELIEF_FROM 0.5 degrees): 43 relief, 12 satellite (aerials, the forest of P5, Linn Creek). Also: cave card lower right, the living map moves clear of its panel for "10 TIMES", the three patches are red at once,
  no caption over the book page, "400 LANDOWNERS" off the lake, 3D block says miles.
- film.yml run 51951916565 (commit 5c6cb9b) = first whole film with these maps; run 51948626720 cancelled. Local prepare: build/oz_prepare3.txt -> then stills of all maps (still to be looked at: relief maps, chapters 3-9).
- West Virginia: run 51948778244 is drawing (10 machines).
- Wish: a colour picture of the Lake of the Ozarks for the first card (dragon = pale black and white); Commons search was "too busy" at 16:03.

## State 26 December, 16:27 (Turkish time)
- FIRST FILM IN PIECES: West Virginia, run 51948778244: 40.6 min in all = prepare 24.4 (cold), drawing 8.5 (10 machines, before: 30-44 min in one go), joining 7.2. 25 pieces, 24 joins checked in the film: no jump (build/wv_joins.py). Fetched; opening, closing and
  both map sheets seen: good, bright relief. One fault: 0.5 s of dead silence at 1:02.5 (the track's own rest under the ducking) -> pipeline/music.py `_rests` (rests ring out). Second run 51954060996 started 16:25 with it (and "miles" on the 3D block).
  The user has NOT been told the place yet: tell them after the second run (Videos\yt-pipeline\west-virginia-coal\west-virginia-coal.mp4); they watch, choose the cover (yeni\kapak_A|B|C.jpg), then upload-plan.md.
- Ozarks: run 51951916565 (commit 5c6cb9b) in prepare; local prepare build/oz_prepare3.txt at chapter 4 of 9 (16:24). Later repairs so far: picks.json (3 slides unfaded), music rests.
- 16:32: first cards in colour (lake_dam CC0, cave_color CC BY 3.0), committed; a second film.yml run for the Ozarks is needed anyway (picks, music, cards): start it when the maps have been looked at.

## State 26 December, 16:45 (Turkish time)
- User 16:38: "tamam, bitince haber ver, videoların yerini söyle" (= tell the places of BOTH films, Ozarks and West Virginia, when finished). They were told the measured times (41 min instead of 50-68; drawing 8.5 instead of 30-44).
- FIRST WHOLE OZARKS FILM: run 51951916565 (commit 5c6cb9b), fetched to Videos\yt-pipeline\ozarks\ozarks.mp4 (first draft, to be drawn once more: colour cards, 3 unfaded slides, music rests + whatever the map sheets show: Videos\yt-pipeline\ozarks\check\maps_*.jpg).
- West Virginia run 51954060996 (second, with the sound repair) is drawing since 16:33.

## State 26 December, 17:00 (Turkish time)
- WEST VIRGINIA'S FILM IS READY (second run 51954060996: 0 standing pictures, 0 holes, 0 weak phrases, 24 joins clean; opening, 3D scenes in miles, closing seen): Videos\yt-pipeline\west-virginia-coal\west-virginia-coal.mp4 (17:58.8). The user watches it and says "yukle"; three covers in yeni\. Then upload-plan.md.
- FIRST OZARKS FILM looked at map by map (build/oz_maps_sheet.py): the relief shows no lakes -> 26 CEMETERIES (0:28), 1931 (10:22), Norfork (11:20) stood on an empty green map; the river was missing at 13:03; two document pages stood still 4-5 s; COLORADO twice.
  Repaired in 2977387: geo/make_lakes.py + make_osage.py (NHD outlines), cards of Grandin in the opening, ISS picture instead of the pale aerial, Irish Wilderness on relief, clippings on photographs with CardDrift. build/oz_edit9.py ran ONCE.
- New rule `empty_maps` in tools/episode_check.py (old film: exactly the 3 faults; new one: 0). West Virginia has three such places (3:14, 7:41, 12:19: 3.7-9.7 s with one number on rich relief): only worth mending if its film is drawn again anyway.
- Second Ozarks run 51957359639 started 16:55 (all pieces new because DocumentScene changed). While it runs: local prepare again (`YTP_PREVIEW=1 run.py prepare ozarks`, only new maps), stills of the changed maps: 5, 11, 14, 28, 33, 130, 187, 335, 622-630, 680-692, 706, 783, 812, 886-905, 924.
- GitHub keeps 10 GB: the store of a finished film is deleted after the next run has read it (build/depo.sh), otherwise the new store is thrown out (happened to the first Ozarks run).

## State 26 December, 17:35 (Turkish time)
- Stills of all changed maps seen (build/oz_r1|r2|r3.jpg): good (the lake comes and goes, Osage River stays, cards of Grandin, documents on photographs). Two more repairs: card "Company houses" away from the right edge, Irish Wilderness (2:10) to the right of the chapter's title, third card of the opening longer (flight starts on "1909").
- Second run 51957359639 still prepares (started 16:55, cold store). Let it finish: it fills the store and the pieces. THEN start film.yml ozarks once more (third run: only the two changed maps' pieces are drawn, about 15-20 min) and fetch THAT film.
- The user was told at 17:00: West Virginia is ready to watch (question: upload it with cover A in place of the old film of 4 January? unanswered), Ozarks being drawn a second time.
- Idea for later: maps of a cold prepare in parallel on the runner (811 s of 981 s are maps, one after another).
- 17:45: stills of the opening and 2:10 seen after the repair: good. The theater card (0:07) lay on the scale bar: lifted (947bdac). New rule `card_places` in tools/episode_check.py. pipeline/maps.py was NOT touched (its code is part of the key of the kept maps: a change there makes every map new).
- NEXT: when run 51957359639 has ended -> `gh workflow run film.yml -f slug=ozarks` (third run = the film to fetch) -> fetch, render_check, joins (tools/join_check.py needs the local prepare of the same commit), look at the opening, tell the user the place.

## State 26 December, 18:01 (Turkish time)
- Run 51957359639 (second film, commit 2977387): prepared in 57 min (cold store, slow servers), drawn in 5 min, joining. Run **51964007922** (third film, commit d6c4426 = the one to show) waits behind it; `build/depo.sh` frees the old store once the third run has read it.
- New: `pipeline/mapworkers.py` (f0c891a): four maps at a time on the runner. Proved on the PC: 51 maps and timeline the same as before; a map needs up to 2.2 GB.
- AFTER the upload of the Ozarks (it makes every kept map new): `python build/par/dem_slow_patch.py --write` = a slow server of heights (over 25 s a picture) counts as a down one, for all processes; tried with `build/par/dem_try.py`.
- Instagram files of the week lie ready for the browser in the scratchpad folder `ig-ozarks`.

## State 26 December, 18:22 (Turkish time)
- Second film (run 51957359639) fetched and looked at: all maps good, 0 still places, 0 holes, -14.1 LUFS. Missing: names on the close views from above -> added (e03b7c1; stills build/oz_r6.jpg seen: good). West Eminence's place corrected (USGS: 37.1403, not 37.1503). New rule `nameless_aerials`.
- Third run 51964007922 (d6c4426): only 5 of 10 jobs had something to draw; prepare 9 min, drawing 4 min. **The film to show = fourth run 51967307061 (e03b7c1)**: fetch, render_check, `tools/join_check.py ozarks <film> --sheet build/oz_joins.jpg` (the local prepare is of the same commit), opening, then tell the user the place.
- 31 of the 57 minutes of the second preparing were the enlarging of nine photographs (store thrown out by GitHub): they have a small store of their own now (`upscaled-...`). The user was first told the server of heights was the cause; corrected at 18:12.
- 18:28: every photograph, chart, sign and document of the film seen once (`build/oz_shots_sheet.py`, sheets build/oz_p1|p2|p3.jpg): good. If it is drawn again anyway: crop the black plate edges of the last photograph (Catron, 16:50). Fourth run prepares since 18:23; its film gets: fetch -Delete, render_check, join_check, a look at 0:00-0:40 and the eight named views (3:04, 3:39, 4:28, 6:10, 13:51, 14:01, 14:14), then the place is told to the user, then `frame_audit.py ozarks` + `--approve`, `upscale_4k.py ozarks`, upload.

## State 26 December, 18:50 (Turkish time)
- **The film is ready: `Videos\yt-pipeline\ozarks\ozarks.mp4`** (run 51967307061, commit e03b7c1; 17:10.3, 593,914,988 bytes, -14.1 LUFS, 0 still places, 0 holes, 0 weak phrases; 23 joins checked: clean, two flagged ones are only sharper old photographs; two frames fewer at the very end come from adding the sound). All named views seen in the film. The user is told the place at 18:50.
- Running in the background at low priority: `frame_audit.py ozarks` (build/oz_audit.txt), then `upscale_4k.py ozarks` (build/oz_4k.txt). NEXT: look at the audit's flags, `--approve`, look at three 4K frames, upload `python tools/yt_upload.py ozarks --publish-at 2026-12-27T23:00:00Z`, then upload-plan.md steps 6-12.
- Time: fourth run 20 min in all (13 of 24 pieces from the store, ten maps four at a time 140 s instead of 353 s).
- 19:00: frame audit approved, 4K made (3,229,434,110 bytes, audit/upscale.json), three frames seen. 19:02: `yt_upload.py ozarks --publish-at 2026-12-27T23:00:00Z` started (build/oz_upload.txt; about 1.3 MB/s, 40 % at 19:24).
- **Instagram, done 19:05-19:16 in Business Suite: the six Ozarks pieces without a video link** (story 27 Dec 18:00 with the channel link, story.mp4 28 Dec 18:00, mystery 28 Dec 20:00, carousel 29 Dec 20:00, number 31 Dec 20:00, zoom 2 Jan 20:00). STILL TO DO once the id is known: story_link 28 Dec 18:02 and the stories of 29, 30, 31 Dec, 1 and 2 Jan 18:00 (sticker WATCH THE FULL STORY, link = the video).
- **Michigan's 12 pieces are parked, not deleted: all on 23 January 2027, 23:48-23:59** ("Taslaklara Tasi" fails for Instagram reels with "Guncellenemedi"; rescheduling works, at most 29 days ahead). The user has not yet answered the question about deleting them: with a yes delete them, without one move them again BEFORE 23 January 23:48.
- 19:33 YouTube posts: Michigan's Toledo quiz is on 7 Mar 20:00 TR, its card on 8 Mar 02:30, the 29 % quiz on 10 Mar 20:00 (seen in the planned list). The old New Year poll (option "Michigan's Upper Peninsula") cannot be edited: it goes to 1 Jan 2028 and a new one with "The middle of the Ozarks" takes 1 Jan 2027 20:00. To make: teaser quiz 27 Dec 20:00, number quiz 30 Dec 20:00, poll 1 Jan 20:00, and the card 28 Dec 02:30 (needs the id).
- 19:36 YouTube: the teaser quiz stands on 27 Dec 20:00 TR (seen), the old poll on 1 Jan 2028. Next: number quiz 30 Dec 20:00, new poll 1 Jan 20:00, then with the id the card 28 Dec 02:30.
- 19:38 YouTube: the number quiz stands on 30 Dec 20:00 TR (seen in the planned list with its explanation). Next: the new New Year poll 1 Jan 20:00, then with the id the card 28 Dec 02:30.
- 19:43 YouTube: the new New Year poll stands on 1 Jan 2027 20:00 TR (41 planned posts, list reloaded and read). Only the card of 28 Dec 02:30 is missing (needs the id). Helpers for moving planned pieces and for YouTube posts are in %USERPROFILE%/.yt-pipeline/ig_browser.js.
- The OLD West Virginia film (planned for 4 Jan) says at its end that Michigan is "the one to watch next": Michigan is public only from 8 March, one more reason for the exchange (tell the user). If there is no yes by 3 January: at least its end screen box 1 = the Ozarks.
- dem_slow_patch.py waits until the Ozarks AND West Virginia are settled (it changes dem.py: every kept map would be made again, a repair would take 40 instead of 20 minutes).
- Prepared without a yes, only on this PC: new audit and 4K copy of the new West Virginia film (the old files are in its folder eski/).
- **19:52 UPLOADED: vOGUWz8hLGA**, private, 2026-12-27T23:00:00Z, cover A, English captions, two playlists (read back over the API); the id stands in all files (oz_swap.py --write ran: never again). YouTube was still processing it at 19:55. Next: Studio (cover test, end screen from 17:01:14), Michigan's date after the processing, card 28 Dec 02:30, six stories.
- 19:58: YouTube finished processing the Ozarks (17:11, HD). MICHIGAN MOVED to 2027-03-07T23:00:00Z (all eleven planned films read back over the API). Instagram: link card 28 Dec 18:02 planned; 29 Dec - 2 Jan follow. West Virginia: new film audited, 4K copy ready (waits for the user's yes).
- 20:04: all six stories with the video link are planned (28 Dec 18:02; 29, 30, 31 Dec, 1, 2 Jan 18:00; each "başarıyla planlandı") and ticked off: 48 of 120. Left: Studio (cover test, end screen), YouTube card 28 Dec 02:30.
- **20:15 ALL DONE.** Studio: cover test A/B/C saved ("Değişiklikler kaydedildi"), end screen from Michigan's, box 1 = New Mexico, 17:01:14-17:10:08, reopened and read back, the boxes lie in the neon frames. YouTube card 28 Dec 02:30 TR planned. Lists reloaded: YouTube 42 planned
  posts (this week 27 Dec 20:00, 28 Dec 02:30, 30 Dec 20:00, 1 Jan 20:00, all Ozarks), Instagram 40 planned stories (27 Dec to 2 Jan: Ozarks).
- Reminders in this session: Sun 27 Dec 20:13 (did the first shares go out), Mon 28 Dec 02:41 (public? pinned comment, end screen, card), Mon 08:47 (first hours, New Mexico, izle.py, West Virginia), Mon + Tue about 22:00 (trading report).
- WAITING FOR THE USER: (1) yes for West Virginia's exchange (new film, cover A) before 4 Jan 02:00 TR; (2) yes to delete for good Michigan's 12 parked Instagram pieces (23 Jan, 23:48-23:59) and the old New Year poll (1 Jan 2028).
