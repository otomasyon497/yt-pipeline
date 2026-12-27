# PROGRESS

## Status (2026-11-11 ~15:00Z; start here)
- User (17:30 TR): fix + re-render both, upload long + Shorts scheduled for TODAY as soon as audited ("hazır olur olmaz").
  Renders: outer-banks v2 run 43039219958, langtang v2 43043483123, Shorts outer-banks-short-wait 43043739181,
  langtang-collapse-short-alert 43043744672. Next: fetch_episode.ps1 -Delete -> frame_audit -> review every sheet ->
  --approve -> yt_upload --publish-at (soonest sensible time today) -> verify via API.

## Status (2026-11-11 morning)
- Full renders audited (visual pass on every sheet, subagents + spot checks): langtang-collapse run 42897868958 (16:09)
  and outer-banks run 42902634439 (15:54). Both NOT approved. Audio fine on both; all "flash" flags are cuts.
- Shared root causes: (1) too few distinct photos/map crops for 16 min -> heavy repeats (Langtang: Lirung photo x8,
  Kyanjin snow series x17 standing in for Chamoli/Sikkim/Thame, Rasuwagadhi/Gyirong/north-face crops cycling;
  Outer Banks: 5 Rodanthe photos x8-12 from 7:37, lighthouse set x4-6, Rodanthe photos under Buxton narration);
  (2) count-ups on addresses, "~"/"+"/"up to" values, time offsets, and count cards cut before they finish
  (OB 7:29 ~100 m, 13:31 ~$40M, 15:26 100+ homes; Langtang 9:22 1.5x); (3) holds >8 s on one view.
- Outer Banks specific: purple 2026 Landsat (4:50 Buxton, 7:26 Pea Island); wrong place on map (4:54, 8:59 Rodanthe
  for Buxton; 14:34 Buxton for Avon); 9:15 address counts up; 4:36 keepers' houses over Ocean Drive debris photo.
- Langtang specific: blurry holds 5:24 (mc04p02s01) and 5:58-6:01 (Landsat 8 Oct 2015 zoomed past resolution).
- User chose: engine first, then both episodes. Engine done (b9b863c): count-up rules, chart labels, pre-2016 dated
  views via Landsat, episode_check repeats/holds/stat/compare checks. Purple Landsat = winter dormant marsh (measured),
  not a sensor fault: check now demands growing-season, same-season compares. NEXT: fix both build_script.py files
  until episode_check is clean (OB 147 FIX, Langtang 116 FIX: mostly repeats from POOLS cycling), re-render, audit.
- Covers (6aad8a0): yt_upload now takes cover.jpg before thumbnail_D.jpg. cover.jpg placed: Langtang ISS
  iss074e0603585 "FROM TIBET" (langtang-collapse	humbnails), Outer Banks "PAID TO WAIT".

## Status (2026-11-10, ~19:45 UTC; start here)
- 2026-11-11: Studio check (lifetime to 9 Nov): long videos got only ~2,400 impressions in total, CTR 1.5-3 %.
  New thumbnails set via the API (thumbnails.set) on all 9 long videos: public-domain NASA/ISS images + 2-3 words
  (files + generator in Videos\yt-pipeline	humbnails-2026-11-11). Outer Banks cover: NPS collapse photo, "PAID TO WAIT".
  Re-check CTR/impressions in Studio around 2026-11-18.
- Ogallala long: old 903F5prq9EM went PUBLIC 10 Nov 15:00Z with the old errors (1 view at 19:00Z); Shorts CBB6a3OKlv4,
  YIkaJyUoHAQ public too. v3 (run 42703344451) audited sheet by sheet and approved (audit.json), but the user chose
  "Eskisi kalsın": v3 is NOT uploaded, the old one stays. Do not re-offer unless asked.
- Episode 11 outer-banks (user chose 2026-11-10 from a YouTube scan; coastal erosion): research.md + PLAN.md (gate-1 draft,
  ~2,420 words / ~18.2 min). Own measurement tools/outer_banks_shoreline.py -> episodes/outer-banks/shoreline.json
  (Landsat MNDWI shoreline; Rodanthe ~155 m, Pea Island ~100 m, Buxton ~85 m, Avon ~0, 1985-2026). Gate 1 approved
  2026-11-10. Script built (build_script.py, 2,160 words, ~15.8 min, episode_check OK), factcheck.md complete (0 FIX).
  Next: storyboard render (after the public-repo switch, Actions minutes), frame check, full render, audit, gate 2.
- Still pending from before: public-repo switch (delete old releases, OUT_REPO_TOKEN, render.yml -> yt-pipeline-out,
  make repo public), Langtang storyboard review (run 42700740718 succeeded) and full render, Indus pinned comments.

## Status (2026-11-09, ~22:00 UTC; start here)
- NEW RULE (user, 2026-11-09): every render is audited second by second before upload: tools/frame_audit.py
  (venv python -I) -> look at EVERY sheet -> fix -> re-render -> audit -> `--approve "note"`. yt_upload refuses
  files without an approved audit of that exact render. Releases now carry timeline.json.
- Ogallala replacement, all three videos (user approved re-upload of long + both Shorts and deleting the old ones
  903F5prq9EM, CLGm0e1-SFY, LBTVfQGwVYA, 2026-11-09). Old ones are private, scheduled 2026-11-10T15:00Z.
  Audit of render 42694905414 found: count-ups through ranges ("10% to 58%", "704 to 50") and IDs ("HB 795"),
  patent Fig. 1 out of frame, decline chart shown/cut/restarted, 27.7 % and 18-32 % cards held 7-8 s. All fixed
  (timeline.py count_up; build_script.py). Long v3 render run 42703344451; Shorts v3 runs 42703523429 (orbit),
  42703530084 (farmers): earlier Short v2 audit found hazy Garden City / SW Kansas views -> clear day 2024-08-02.
  DONE Shorts (2026-11-09 ~22:00Z): audited + approved; uploaded private, publishAt 2026-11-10T15:00Z:
  orbit CBB6a3OKlv4, farmers YIkaJyUoHAQ; old CLGm0e1-SFY and LBTVfQGwVYA permanently deleted in Studio.
  Long video still to do (run 42703344451). Next per video: fetch_episode.ps1 -> frame_audit -> review all sheets -> --approve ->
  `python tools/yt_upload.py <slug> --force --publish-at 2026-11-10T15:00:00Z` -> verify publishAt via API ->
  delete the old video in Studio (Chrome) -> report.
- Episode 10 langtang-collapse (Nepal-Tibet flood of 26 Aug 2026): topic from the radar, gate 1 approved by the user
  2026-11-09. Script 2,229 words (~16.4 min), episode_check OK, factcheck.md complete (no FIX). Storyboard run
  42700740718 in progress; next: look at the contact sheets, fix, full render, gate 2 with the user.
- Indus went public 9 Nov 15:00Z; pinned comments and Related video still not done (needs the user's go-ahead).

## Check (2026-11-09, 20:30 UTC)
- API: Indus long nbB4DKNWp7Y and both Shorts went PUBLIC at 15:00Z (long not moved to 14:50Z). Views at 20:20Z:
  long 3, tunnel Short 200, dam Short 20; 0 comments, so pinned comments are not posted; Related video still to do.
- Ogallala three videos: private, publishAt 2026-11-10T15:00Z, processed.
- Sound checked on all six local files (first time; tools: Remotion's ffmpeg has no ebur128/s16le, so WAV -> numpy):
  speech RMS about -18 dBFS, peaks -0.7 to -0.9 dBFS, no clipping, no silent gap over 1.6 s, mono in stereo. Levels
  only; nobody listened for voice errors.
- Ogallala frames 3:06-3:51: "Near Dimmitt" no longer sits over the Colorado map (fixed). Still there: the same
  pivot photo "A center pivot today" holds 3:15-3:22 and comes back at 3:27 after the date card, while the narration
  is about Zybach in 1947-52 (minor; would need a re-render and re-upload before 10 Nov 15:00Z).

## Status (2026-11-09, 04:04 UTC / 07:04 TR; start here)
Checked through the API at that time; nothing below has been published by Claude. Uploads stay private; the user schedules.

**Indus Waters (episode 8): finished, uploaded, waiting to go public today.**
- Long nbB4DKNWp7Y, Shorts PqqVvJZd_18 (tunnel), 9P8EDcca-bY (dam): private, processed, publishAt 2026-11-09T15:00Z (18:00 TR).
- The user planned to move the long one to 17:50 TR (14:50Z) so the Shorts can link to it. Not moved yet: still 15:00Z.
- Half done: when the user says "yayında", add Related video on both Shorts -> nbB4DKNWp7Y (Studio via Chrome, no documented API; needs the long video public or unlisted), then post and pin the three comments (text in each youtube.txt). A session does not wake by itself at that hour.

**Ogallala (episode 9): finished, uploaded, scheduled.**
- Long 903F5prq9EM (15:40), Shorts CLGm0e1-SFY (orbit), LBTVfQGwVYA (farmers): private, processed, publishAt 2026-11-10T15:00Z (18:00 TR). Claude uploaded them unscheduled, so the schedule is the user's own; confirm that with them.
- Half done: the same Related video and pinned comment work after they go public.
- Not verified: sound (on no video so far); the final long render had a blur measurement and a look at its softest frames, while the full picture review (checks A-G) ran on the render before it. That review's leftovers are not rechecked: pivot photo holding about 11 s at 3:16-3:27, "Near Dimmitt" over a Colorado map at 3:09. The two Shorts predate `map.cut` and keep a few flights. Gate 1 was skipped at the user's overnight request.

**Next steps, in order**
1. Indus today, as above; ask whether the user reviewed the Ogallala videos and wants changes before 10 Nov 15:00Z.
2. ~10-11 Nov: read the reach reports, compare CTR with Studio, add download/storage and the weekly report to tools/yt_analytics.py. Aral 48 h check (Chrome if the reports are not ready). Find out why Shorts show 0.0 % watched in `videos`.
3. ~15 Nov: recheck CTR of the repackaged videos.

**Open questions for the user:** remove credits from older videos' descriptions too? (offered, no answer). Old superseded releases remain; the user deletes them.

**Corrections to the section below:** the Related video "Blocker" is gone (verification done 2026-11-09); Ogallala is no longer "not scheduled".

## Status (2026-11-08, late session)
- Render review of ep 8 found map flaws, all fixed in the engine (MapBlock.tsx, so every later episode gets them):
  a close view's Sentinel-2 image sat as a rectangle on wider views and during flights (now each image fades by its
  width against the camera's, and the layer by how much of the frame it fills), and Blue Marble's 500 m pixels showed
  as blocks under dives (now blurred by the data's pixels on screen; judging by file pixels left close tiles sharp).
  Stat cards no longer count dates, year ranges or whole numbers under 10 ("May 0, 2026", "1 wars").
- Shorts re-rendered and checked by frames at a923430: releases ep-indus-waters-short-tunnel-42519635849 and
  ep-indus-waters-short-dam-42519639578, in Videos\yt-pipeline. Older Shorts releases of these slugs are superseded.
- Tunnel Short cover: new `thumbnail.focus` [lon, lat, span] shows one spot in both panels (a plain split missed the
  reservoir); text "RIVER TAKEN?" (the video's own question) replaced the overstated "RIVER GONE?".
- Long episode re-rendered at a923430 (the first render had the patch at 465.5 s, Ratle dive): release
  ep-indus-waters-42520507017, 16:10, 469 MB, in Videos\yt-pipeline\indus-waters; frames checked. Audio not checked.
- Uploaded 2026-11-09, private: long nbB4DKNWp7Y; Shorts PqqVvJZd_18 (tunnel), 9P8EDcca-bY (dam),
  all three scheduled by the user for 15:00 UTC 9 Nov (18:00 TR). Descriptions cleaned in Studio. Still to do once the
  long video is public or unlisted: Related video on both Shorts (Studio only, no documented API) and pinned comments.
  Blocker: Related video opens "one-time verification required" (advanced features); only the user can complete it.
- Topic radar: tools/topic_radar.py (34 search calls a run; first output docs/topic-radar-2026-11-08.md). Leads offered to
  the user with a first source check: Ogallala aquifer (recommended, Landsat pivots), Kansai airport, Medog / Siang
  dams. Word estimates are from one search each, not a research dossier; do that after the user picks.
- Episode 9 ogallala-aquifer made overnight at the user's request (2026-11-09) and uploaded PRIVATE, not scheduled: long 903F5prq9EM (15:40, run 42543077201), Shorts CLGm0e1-SFY (orbit), LBTVfQGwVYA (farmers). The user reviews them; publishing, pinned comments and Related video are still to do. Sound not checked.
  Package: "Kansas Rejected Farmers' Plan to Save Their Water" + UNUSABLE?. Own measurement (tools/ogallala_green.py) overturned the first hook: green land grew near Dalhart (17 to 58 %), it did not shrink; all seven boxes were down in 2026, unexplained, said so in the video. Scripts come from build_script.py and build_shorts.py.
  Engine: `map.cut` (a straight cut, no flight through coarse imagery between close views), a compare that cannot be built now stops the render, ranges like 500-1,300 do not count up. Lessons: check real pictures and measure before writing a hook; automatic filler must follow the sentence and never interrupt a document, wipe or chart.
- Advanced features verified by the user 2026-11-09: docs/youtube-feature-access.md.
- Descriptions now hold intro + chapters + tags only (the user's decision; credits.txt keeps the sources).
- API upload built at the user's request (2026-11-09): tools/yt_upload.py, private only (fixed in the code), reads the
  privacy back after the upload; the user reviews and publishes in Studio. Own write token token_upload.json; the
  analytics token stays read-only. YouTube's revision history, 2 Nov 2026: uploads from unverified API projects are no
  longer locked private; videos.insert has its own bucket (1 unit, 100 calls a day).
- Watermark: tools/watermark.py -> Videos\yt-pipeline\channel\watermark.png (600 x 600, transparent, flat shapes; the
  profile picture turns to mud at watermark size). The user adds it in Studio > Customization > Branding.
- Analytics API set up 2026-11-08 (API instead of Chrome as videos grow): Google Cloud project ink-orbit-analytics,
  OAuth app in production (privacy policy: a secret gist on otomasyon497; unverified-app warning is expected), read-only
  token in %USERPROFILE%\.yt-pipeline, tested on the real channel. `auth` now refuses any channel but Ink & Orbit.
  The account holds several channels: the chooser lists Ink & Orbit as "Echoes of Revenge" (its older name, it seems).
- CTR: the Analytics API answers 400 to videoThumbnail* metrics, so tools/yt_analytics.py shows none. It is in the
  Reporting API; jobs channel_reach_basic_a1 and channel_reach_combined_a1 were created 2026-11-08 21:02 UTC (backfill
  30 days, within about 2 days; reports kept 60 days, 30 for backfill, so store the downloads).
- Next for analytics: from ~10 Nov read the reach reports, compare CTR with Studio, then add the download and the
  one-page weekly report (48 h / 7 d / 28 d checks, outliers only) to tools/yt_analytics.py.

## Status (2026-11-08, earlier)
- Episode 8 indus-waters (Indus Waters Treaty, India's "abeyance", Hague award 31 Aug 2026) produced without gates at
  the user's request. Script 2,114 words, 16.2 min real (storyboard log); factcheck.md complete (no FIX); research
  R1-R20; package "India Froze a 65-Year-Old Water Treaty With Pakistan" + "ACT OF WAR?"; log in
  episodes/indus-waters/PLAN.md. Shorts rendered: releases ep-indus-waters-short-dam-42514172243 and
  ep-indus-waters-short-tunnel-42514175494 (each with cover_short.jpg). Long render run 42514168881 was still running.
- Half done / next step: when run 42514168881 succeeds, `tools/fetch_episode.ps1` the three slugs to
  Videos\yt-pipeline, open thumbnail_D.jpg and both cover_short.jpg, pull frames around transitions, then tell the
  user (they asked for everything downloaded; they upload by hand). If it fails: `gh run view 42514168881 --log-failed`.
- New this session: vertical Shorts covers (thumbnails.make_short_cover, Remotion ThumbnailVertical 1080x1920);
  render.yml `thumbs_only`; Indus river lines in pipeline/lines.json; legacy episodes' photo check is a note only;
  Studio analytics -> docs/analytics-2026-11-08.md (conflict titles win; search viewers leave at 0:25); caspian,
  great-salt-lake and colorado repackaged (old titles in youtube.title_v1), the user updated Studio 2026-11-08.
- Lessons ep 8: undated views under ~2 degrees use multi-day "recent" Sentinel mosaics with seams, so give them a date
  or keep them over 2 degrees; a close dated raster shows as a patch on wider views in the same map block; country
  labels duplicate the basemap's own; check Commons photos for promo text. The scratchpad venv was eaten by Temp
  cleanup: heavy local tools now use %USERPROFILE%\.yt-pipeline\venv (run with -I).
- Waiting: aral-sea uploaded (check CTR at 48 h ~10 Nov; Test & Compare titles in its PLAN.md); recheck repackaged
  videos' CTR ~15 Nov. Great-salt-lake old gate-2 item is moot (uploaded).

## Stock-free phase (approved 2026-11-05: "kesin %0 olsun, araçları kurmaya başla")
- Decision: no stock video or images (and no AI images) in episodes from now on; every shot shows the real place,
  thing or data. Also: 15-20 min per episode, so gate 1 shows the research's word budget (2,300-3,000 words).
- Measured before: stock was 28 % of colorado-river v2's shots, 44 % of great-salt-lake's.
- Steps (each committed and logged here):
  1. Ban `stock` and `ai_image` shots in new scripts (legacy flag for old episodes); script rules updated.
  2. tools/find_media.py: public-domain / CC0 / CC BY candidates for a query from Wikimedia Commons, the NASA Image and
     Video Library, the Internet Archive and the Library of Congress, with a thumbnail contact sheet; the pipeline
     takes NASA images and videos as `photo` / `film` sources with credits.
  3. Landsat before/after (Collection 2 Level-2 via Microsoft Planetary Computer's free STAC; 1982 on): compare
     source "landsat", so wipes can go back to the 1980s.
  4. `profile` shot: an elevation cross-section (Copernicus DEM GLO-30, AWS open data) with level lines and water
     filling to them (lake levels, dead pool lines).
  5. 3D terrain flyover (DEM + satellite texture, three.js in Remotion).
  6. Demo episode exercising all of them, then the user's review (gate).
- Log: step 1 done (commit 50750be): schema rejects stock / ai_image unless `legacy_stock` (set on the 8 older
  episodes that used them); docs/script-rules.md "Real pictures only".
- Log: step 2 done: tools/find_media.py (Commons, NASA, Internet Archive; the Library of Congress API answers 403
  from the PC) and `nasa:<id>` photo / film sources (pipeline/nasa_media.py).
- Log: step 3 done: compare source "landsat" (pipeline/landsat.py); test: Great Salt Lake on 2 Aug 1986 (Landsat 5,
  the flood: Antelope Island ringed by water, Farmington Bay full) against 27 Oct 2026 (Landsat 9, the bay a salt
  flat). Next: step 4 (profile shot).

## Colorado River v2 (2026-11-05)
- Why: the user found v1's transitions heavy and preferred the feature-demo's pace.
- Done: narration 1.08 with shorter pauses, flights 0.7-1.9 s, 1.8-s chapter cards; every stretch over 8 s got a beat
  on the word it shows (places and icons on their names, chart bars on their numbers, stat cards, quote cards started
  just before the quote, quick cuts under the viewer questions). 45 long holds -> 0; 89 -> 162 shots; 17:04 -> 16:08.
- New engine features: `chart.reveal` (bars / points appear with the narration, counted as beats, own storyboard
  stills) and `compare.until` (the before image holds through label steps). Fixed: line charts drew their last point
  at half opacity (every episode so far).
- Lessons: spoken numbers run longer than 0.4 s a word (estimate them generously); stock queries naming a place
  still return other countries (prefer Commons photos, maps or our own cards where a viewer could misread the place).

## Channel research (2026-11-04; the user approved R1 and R2 together, and thumbnail D for colorado-river)
- The user asked for an analysis of similar channels (videos, transitions, materials, methods, thumbnails), skills to
  install, and production changes that keep viewers watching. Evidence and plan: docs/channel-analysis-2026-11.md.
- Measured: our pictures change in 71-83 % of 10-s steps against 89-98 % in the sample, narration about 136 words/min
  against 165-185; their thumbnails are template maps with 1-3 words, ours AI images; their materials add archival
  film, highlighted documents, diagrams, map icons and tilted 3D maps.
- Thumbnail D for colorado-river: our own 2019 | 2026 split from the cold-open wipe (in the episode folder).
- Skills: youtube-scriptwriting and thumbnail-design chosen after reading them; the install was blocked by the
  session's permission check, so the user runs the two `npx skills add` commands in the analysis file.
- Next: phases R1 (packaging, hook and pace rules, 8-s picture-change warning), R2 (document cards, public-domain
  archival film, stat cards, glowing lines, map icons), R3 (tilted maps, profile diagrams, "ink" style, terrain test).
- R1 + R2 built 2026-11-04 (commits 15d8715..f38a9bb): 8-s hold warning, title length warning, `voice_speed` + pace
  samples (render.yml `pace_samples`), shot types `stat`, `document` (pypdfium2 page + marked lines, or a clipping
  card in EB Garamond) and `film` (Commons archival video), map place `icon` (22 Lucide icons, ISC), glowing routes,
  thumbnail D (before | after split from the episode's first compare), docs/script-rules.md. Review episode
  episodes/feature-demo: storyboard + pace samples run 41818951663, full render 41818957292. GitHub had a Git/Actions
  incident that day (pushes failed for a while).
- Demo review: thumbnail D came out automatically like the hand-made one; stat, document (both lines of Reclamation's
  memo found), clipping, icons and glowing routes work. Fixed after the first render: the film started on a government
  building (now 615 s, dam construction), the zoomed page hid the source panel (bottom gradient, less zoom), the
  clipping card touched the question card (lower), film shots lacked their label. Final demo render 41820302063 in
  Videos\yt-pipeline\feature-demo (with pace_samples\: 1.00 / 1.08 / 1.15 = 122 / 128 / 133 words/min incl. pauses).
  Wikimedia rate-limits ffmpeg's default user agent (429): sample remote films with -user_agent.
- 2026-11-04/05: the user chose narration 1.08 (config: TTS_SPEED 1.08, paragraph pause 0.38 s, chapter pause 0.6 s)
  and episode 4 with the new rules; topic: the Great Salt Lake (over Central Valley subsidence, the Outer Banks
  houses and Greenland). Plan: episodes/great-salt-lake/PLAN.md. Colorado-river release waits for the user's upload.

## Episode 3: colorado-river (started 2026-11-04)
- The user asked for a topic that grabs American viewers and picked the Colorado River (my recommendation) over the
  Outer Banks house collapses, sinking US cities and Greenland, with "start now".
- Hook: Interior's Record of Decision (21 Aug 2026) cuts the Lower Basin 1.25 million acre-feet a year in 2027-2028
  and leaves the Upper Basin uncut; Nevada sued, Arizona and CAP joined; both reservoirs hit record lows.
- Data: Reclamation daily CSVs (usbr.gov/uc/water/hydrodata, public domain) and the October 2026 24-Month Study
  (PDF text via pypdf installed in the session scratchpad, not in the repo).
- New: `.github/workflows/tools.yml` ("Data tools", workflow_dispatch with an allowlisted tool) runs one-off data
  preparation on Actions and uploads out/ as an artifact; first tool tools/powell_shoreline.py (USGS 2017 Lake Powell
  bathymetry -> lake extent and dry bed at given elevations). ScienceBase blocks curl from the PC (Cloudflare) but
  works from Actions.
- New engine bits: a "credit" property in an episode's geo/*.geojson and lines.json "_credits" go into the video
  credits; lines.json gained Colorado River, Green River (Natural Earth) and CAP, Colorado River Aqueduct,
  All-American Canal (USGS NHD, chained with a pure-Python script). tools/colorado_numbers.py reproduces the own numbers.
- Gate 1 approved 2026-11-04 ("Onaylıyorum, devam et"); script 2,310 words, title "Lake Mead and Lake Powell Both Hit
  Record Lows in 2026" (yt-package 98/100). Voice profile for yt-package written to ~/.claude/youtube/voice.md.
- Final-render review (2026-11-04), frames pulled from the MP4 on the PC: five flaws, two of them visible on the
  storyboard too and missed there. Engine fixes for all episodes:
  - MapBlock: where a dated MODIS image covers the frame, Sentinel-2 fades out at 2.0-2.6 degrees (it sat on the
    3.1-degree Lake Powell view as a sharp rectangle); blended by MODIS's share of the frame.
  - sentinel.py: window mosaics start from the clearest day whose passes cover the whole box (then the highest sun;
    two satellites minutes apart count as one day), so tiles of two dates no longer meet in a seam (the delta, March
    vs May); one scene per tile and acquisition; pixels the cloud mask removed that nothing else filled keep their
    first observation (Sen2Cor flags bright ground as cloud; a safeguard, not the cause of anything seen here).
  - maps.py: S2 views wider than 1.5 degrees keep lakes (land_mask(lakes=False)). Natural Earth draws reservoirs at
    full pool, so the "land minus lakes" cut showed Blue Marble's 2004 Lake Powell inside the full-pool outline.
  - maps.py: "map warning: ... Sentinel-2 scenes of N days" for every S2 image stitched from several days.
  - Script rules learned: date a compare step with its "after" window (the backdrop shows when the compare fades);
    give a wipe time to finish before the next cut; a one-day window "D/D" picks one clear day with the normal tone.
- Actions: storyboards about 17 min, full render about 56 min, stills runs about 12 min.

## Episode 2: caspian-sea (started 2026-11-03)
- The user picked "the shrinking Caspian" from three proposals: Antelope Reef (China's new island in the Paracels, my
  recommendation), Afghanistan's Qosh Tepa canal on the Amu Darya, and the Caspian (record low in 2026, the lowest
  political risk of the three). Same process as gerd-nile: research -> outline (gate 1) -> script -> storyboard -> render.
- New engine features: Compare.source "modis" (NASA MODIS Terra, day vs day, wide views, since 2000); a MODIS backdrop
  for a single-day date on views wider than 2 degrees (avoid it on whole-sea views: clouds and swath edges); highlight
  "seafloor:<basin>:<m>" (pipeline/bathy.py, NOAA ETOPO 2022); Volga line; line charts on a true time axis; bar charts
  size the label column from the longest label. tools/caspian_numbers.py reproduces the episode's own calculations.
- Actions: storyboards about 30 min each (2 rounds), final render about 50 min.
- 2026-11-04: approved ("güzel olmuş") and uploaded by the user; release ep-caspian-sea-41715843282 and its tag deleted.

## Shorts (2026-11-03, phase S1; dropped by the user the same day)
- Outcome: the user did not like the first Short much and dropped Shorts altogether. Its release is deleted (the local
  copy stays in Videos\yt-pipeline\gerd-nile-short-lake\); the vertical mode stays in the code, unused.
- The user chose native vertical Shorts (maps redrawn for a phone screen) over YouTube's clip tool or a letterboxed crop
  of the long video. First Short: "Göl beliriyor" (episodes/gerd-nile-short-lake), facts from the fact-checked gerd-nile.
- Format switch: script.json `"format": "short"`. run.py reads it before the modules import config, so YTP_FORMAT=short
  gives 1080x1920, UI scale 1.4 (map labels, markers, lines), lead-in 0.15 s, paragraph pause 0.25 s, end pad 1.6 s
  (closing loop wipe), TTS speed 1.06, Shorts safe areas (hook line on top; YouTube's title and buttons at the bottom
  and right). Shorts get no custom thumbnail; prepare() refuses Shorts over 180 s.
- Remotion: geometry.setFrame(width, height, uiScale) from the timeline; vertical layouts for the on-screen text
  (Bebas headline near the top; the first one is the hook, on screen from frame 0), captions (4 words, 64 px, above
  YouTube's UI) and the question card; map labels stay inside a per-block labelBox.
- Limits: a Short takes map shots only for now (charts, photos, stock and cards have no vertical layout yet).
- Render 1 review (frames pulled from the MP4 on the PC) found: frame 0 showed the 2026 lake under the hook "no lake
  here" (overlays faded in from frame 0), the last frames faded back to the lake (loop broken), a map label behind the
  captions, and captions that stranded words. Fixed: overlays present at a block's first frame / lasting to its end no
  longer fade (MapBlock life()), the Short label box ends above the captions (y 1250), and Short captions split each
  clause into even pieces of up to 4 words. Also a shorter opening line and a 2.0 s wipe (lake complete at about 4.6 s).
- Render 2: 41.1 s, -14.5 LUFS, clean first and last frame (2020 valley, so the loop is seamless). Known: while the
  camera dives back to the lake (about 34.6 s) the Sentinel-2 mosaic shows as a soft-edged rectangle for about 0.25 s
  (same as in the long video). A fix (fade S2 in only once a mosaic covers the frame) needs testing on long-form pans.
- Actions: about 6 min per Short render (both runs; the second one reused the cached Sentinel-2 mosaics).
- Dropped plan: 2-3 Shorts per episode (a satellite surprise, an own calculation, a two-sided debate), one every 2-3
  days, each pointing to the long video.

## Channel brand (2026-11-02, adopted by the user 2026-11-03)
- Brief from the user: an original, memorable, evergreen name (not tied to today's format) whose profile picture and banner
  evoke it. Proposed **Ink & Orbit**, tagline "Drawn in ink. Checked from orbit.": the map drawn in ink plus the view from
  orbit, which is the method of every video. Rejected: Map Verdict (tied to the format), The Why of Where (too close to
  Geography by Geoff's tagline), Watershed (name taken by others).
- Correction (2026-11-03): web searches had missed @InkOrbit ("Ink Orbit", empty) and @InkandOrbit (a small art Shorts
  channel); both are unrelated to our topics. The user's channel: id UC1h2p6x09doXZRvG4d4M0Sg, handle typed as
  `@ınkorbııt` (Turkish dotless ı; `/@inkorbiit` redirects to it). Suggested a Latin handle, e.g. @InkOrbitMaps (free).
- tools/channel_art.py renders three files:
  - profile_800.png: an orthographic globe, one half drawn in ink on paper with waterlining, the other half NASA Blue
    Marble, with the amber wipe line, an amber orbit ring and a satellite.
  - banner_2560x1440.jpg: a Mediterranean band. One side is an engraved ink map with a compass rose and hand-lettered sea
    names, the other is Blue Marble. INK sits on the paper, ORBIT on the satellite image, and the amber "&" on the wipe
    line. Text stays inside the 1546 x 423 safe area.
  - preview.png: desktop, phone and TV views, and the avatar at 240/98/48/32 px on dark and light backgrounds.
- Palette and fonts follow remotion/src/theme.ts (navy, cream and amber; Bebas Neue and Inter). EB Garamond Italic is used
  for the map lettering. Data: Natural Earth and NASA GIBS. Fonts are under the OFL. The script runs locally in seconds.
- Files are in C:\Users\MONSTER\Videos\yt-pipeline\channel\, including channel.txt (name, handles, an 887-character
  description and 341 characters of keywords).

## Pilot episode: gerd-nile (2026-11-02, user: "make it original and watchable; you decide the process")
- Process (decided with the user): research dossier with sources and own calculations -> visual inventory (Sentinel-2
  dates, licence-checked Commons, data) -> outline (gate 1, non-blocking) -> script written to the visuals we can show ->
  fact-check against research.md -> pacing check (layout notes: no hold over ~14 s) -> storyboard self-review -> render.
  Files: episodes/gerd-nile/{PLAN.md, research.md, outline.md, script.json}.
- New features: map step `compare` (Sentinel-2 before/after wipe, date windows, month labels from the scenes used);
  Nile / Blue Nile / White Nile lines; charts with source line, threshold line, highlight, data-driven decimals;
  `Shot.where` locator inset (pipeline/locator.py); `Script.look` grade + vignette on footage; chapter cards over a
  blurred image of what comes next; compact credits when the description passes 5,000 characters.
- Fixes found by the storyboard: S2 mosaics wider than ~2 deg mixed dates into a patchwork, and S2 patches stayed visible
  as pale rectangles when the camera pulled back (S2_MAX_SPAN 6 -> 2; S2 layer fades out between 2.6 and 4.5 deg;
  this was also the "pale patch" of suez-v3). Wipe now starts from frame 0 on the before image.
- Runs: storyboard 41366768916 (40.8 min, 9 sheets), render 41370991970 (38.8 min). Result: 15:54, 1080p24, 424 MB,
  91 shots / 75 units, 4 question cards, 1 subscribe line; release ep-gerd-nile-41370991970; downloaded to
  Videos\yt-pipeline\gerd-nile (video, youtube.txt 3.8 kB, credits.txt, 3 thumbnails).
- Known flaw: two lake views at 1.4-1.5 deg still show darker S2 tile blocks ("recent" mosaics pick the least cloudy
  scene per tile over two years). Fix ready to apply with the user's notes: allow date windows in MapStep.date and give
  those views the compare's "after" window.
- Actions minutes for the pilot: about 80 (storyboard + render); a fix re-render with warm caches is about 40.
- Review round 1 (user, screenshot görsel1): arrows, routes and highlighted areas were cut at the frame edges, and maps
  should name the surrounding countries and cities. Engine fixes (all episodes): explicit views zoom out until every
  overlay of the step fits (arrow bulge included); auto-framing keeps the overlays that are on screen; fit margin 1.16 and
  bottom safe 200 px; context labels (ISO-coded countries, the biggest on screen; cities by Natural Earth scale rank and
  zoom; lowest label priority, never next to a story marker); map steps take Sentinel-2 date windows (the 1.4-1.5 deg
  lake views now use the compare's 'after' scenes: no tile blocks). Storyboard 41382000745, render 41383490424
  (release ep-gerd-nile-41383490424, 15:54, 418 MB), downloaded over the first version. The first release
  (ep-gerd-nile-41370991970) and its tag were deleted at the user's request.
- Verdict on v2: approved by the user. Found on delivery: youtube.txt and credits.txt listed the Sentinel-2 credit twice
  ("2020, 2026" and "2020, 2023, 2024, 2026") because each map block added it while the set of years was still growing.
  run.py now adds it once after all blocks; the delivered files and the release copies were corrected.

## Phase 1 (approved)
- [x] Repo, pipeline, Remotion project, workflow; secrets set by user
- [x] End-to-end run on Actions green (run 41201330118): 1920x1080 / 24 fps H.264+AAC, ~70.6 s, artifact `nokia-intro`
      (final.mp4, credits.txt, voice_samples/ with bm_george, am_michael, am_onyx)
- [x] Measured: job 6m07s (billed ~7 min). Prepare 1m39s (tts 55s, captions 13s, media 14s warm cache, samples 14s),
      Remotion render 2m27s for 1694 frames (~11.5 fps on 2 vCPU), setup (apt+pip+npm) ~1m50s.
      First (cold-cache) run: job ~6m, render 2m52s for 2035 frames.
- Music: /music was still empty on 2026-10-31 (user said tracks were added, none found in the working tree); so the test video has narration only (ducking/mix path not yet exercised with a real track).

## Decisions
- Map style: user chose `satellite` (NASA Blue Marble) as the channel default on 2026-11-01 (config.MAP_STYLE default).
  `atlas` and `midnight` stay available per episode (`map_style` in script.json) or per run (render.yml `map_style`).
- Voice: user chose `am_michael` as default for all episodes (config.DEFAULT_VOICE, schema default). Voice samples are now opt-in (`VOICE_SAMPLES=1`).
- AI images: `CF_IMAGE_MODEL=@cf/black-forest-labs/flux-1-schnell` set in workflow (user chose licence caution over
  flux-2-klein-4b, whose hosted terms on Cloudflare are unclear). Klein code path remains (switch by changing env), unverified in practice.
  schnell: 1024x1024 centre-cropped to 16:9, upscaled to 1080p; no `seed` field accepted.
- 24 fps; render concurrency 2, jpeg frames, x264 veryfast crf 20; audio muted in Remotion, mixed + muxed by ffmpeg.
- Secrets are sanitised (pasted curly quotes broke the Pexels header once) via `config.secret()`.
- Remotion licence: free for individuals / companies up to 3 people.
- YouTube "altered content" question (YouTube Help 14328491, checked 2026-11-02): answer "No" for our usual episode. A
  synthetic narrator that imitates no real person, real (tone-mapped) satellite imagery, procedural background music and
  AI thumbnails do not need disclosure. Answer "Yes" if a video shows a realistic AI scene, alters footage of a real
  place or event, or makes AI music the main focus. Disclosure alone does not limit reach or monetisation.
  The description already says "Narration: synthetic voice".
- Cache: actions/cache `assets-<run_id>` + prefix restore; HF models separate.
- Test script facts are illustrative (see `sources`) - fact-check before real use.

## Known issues / notes for later phases
- Final-render checklist (the storyboard has one still per stop and cannot show these): what is under a compare when
  it fades; whether each wipe and route finishes before the next cut; overlay-only steps (no camera stop); the S2
  images named in the "Sentinel-2 scenes of N days" map warnings. Pull frames with Remotion's ffmpeg and check them;
  `tools/seam_scan.py VIDEO --at s1,s2,...` measures straight colour steps (real seams: 13-16 in blue; rivers, shores
  and border lines fire too, so look at every hit).
- Inside a window mosaic, pixels the mask flags as cloud on bright ground can still be filled from another day (only
  when the best day's scene reports 2 % cloud or more). If that shows up: mask only SCL 3/9/10, not 8.
- true_size: the moved country's label can land under a water or region label at the destination (caspian-sea
  1:36-1:46: CASPIAN SEA over GERMANY), and the user could not tell the move was a size comparison. Before the next
  true_size shot: hide labels under the moved shape while it is on screen and add a short "<country>, to scale" tag.
- `keep: true` carries the previous shot's overlays and `clear` only removes overlays from the shot's own steps, so a
  carried ring cannot be cleared (caspian-sea 13:44-13:56, -14 m ring next to -10 m). Turn `keep` off on that shot,
  or let `clear` also drop carried overlays.
- New channels lack YouTube "advanced features" (YouTube Help 9890437, checked 2026-11-03): pinning comments, chapters,
  a Related Video link on Shorts, A/B thumbnail tests and clickable description links all need them. Unlock with ID or
  video verification (review usually 24 h, not offered everywhere) or wait for channel history. Phone verification only
  gives intermediate features (videos over 15 min, custom thumbnails).
- Kokoro runs ~1x real time on CPU: a 15-min video needs ~15 min TTS + ~30 min render + captions ~3 min -> close to the
  workflow `timeout-minutes: 60`; raise it (job limit is 6 h) or split TTS/render jobs for long episodes.
- Narration pace is ~2.05 words/s at speed 0.95; budget ~125 words per 60 s plus ~0.9 s per scene overhead.
- spaCy model is downloaded at runtime by Kokoro/misaki (adds ~seconds each run); could be pinned in requirements.
- Remotion preview of stock `Video` from @remotion/media worked in SSR (no OffthreadVideo fallback needed so far).

## Phase 3D - delivery and review (2026-11-02, approved by the user: "3D'ye geç")
- Full renders publish a private pre-release `ep-<slug>-<run_id>` (video, youtube.txt, credits.txt, thumbnails) with the
  PowerShell download command in the notes; artifacts only for stills/storyboard runs. tools/fetch_episode.ps1 downloads
  the newest release of a slug (optionally deletes it). Tested: run 41355109348 (map-demo, 53 s, 42 MB, job ~5 min),
  downloaded with gh, test release deleted.
- Storyboard mode (render.yml input `storyboard`): one still per shot plus one per map camera stop, labelled contact
  sheets (time, shot, narration). Tested: run 41355101323 (suez-v3): 38 frames on 3 sheets.
- Minutes summary in every job summary (job time; prepare step timings).
- Not done: parallel render chunks (only wall-clock gain; same billed minutes).

## Test episode 3: suez-v3 (2026-11-02, script rewritten with the user's CTA course; Pixabay added)
- Script rules (memory: script-engagement): in-content two-sided questions with on-screen question cards (`ask`),
  retention bridges, one content-tied subscribe line, no generic end CTA, pinned comment in youtube.txt; facts unchanged.
- Pixabay = second stock source (PIXABAY_API_KEY set by the user); clips now ranked by tag/slug relevance after Pixabay
  returned a cruise ship for "container ship" and a marina buoy for "cargo ship sailing" in this render.
- Sentinel-2 views less than 90% filled are skipped (a half-filled mosaic showed as a pale patch on the 1956 map).
- Run 41351345204: 201.8 s, 22 units from 26 shots, 3 question cards, 35 SFX; prepare ~4 min, render 7m16s.
  Delivered to C:\Users\MONSTER\Videos\yt-pipeline\suez-v3\. The reference video was transcribed with
  tools/transcribe.py (transcribe.yml; audio via the private "inputs" release, asset deleted afterwards).

## Test episode 2: suez-v2 (2026-11-01, user: "more realistic, more watchable; Sentinel-2; redo everything")
- New script written for retention (cold open on the real event, open question, human story, callbacks), 326 words.
- Sentinel-2 (pipeline/sentinel.py): ESA Copernicus L2A 10 m from the AWS Open Data copy (Earth Search STAC,
  collection sentinel-2-c1-l2a, public COGs, no account). Per view: per-tile best scenes (full scenes first: orbit-edge
  slivers report ~0 % cloud), windowed + decimated COG reads, reprojected to Web Mercator, composited until the view is
  filled; Sen2Cor cloud mask only on cloudy scenes and never on event dates (it flags bright sand and dust); filmic tone
  curve; land-only on views wider than 1.5 degrees (sea from Blue Marble). Map steps take `date` for real-event imagery:
  the Ever Given is visible on 24 Mar 2021 (S2A, tile 36RVU) and 29 Mar 2021; the queue of ships in Suez Bay too.
  Credit: "Contains modified Copernicus Sentinel data <years>" (free incl. commercial use).
- Archive photos (pipeline/commons.py, shot type `photo`): exact Wikimedia Commons files, licence read from the API,
  only public domain / CC0 / CC BY accepted (BY-SA, NC, ND refused); framed over a blurred copy or full frame; credits
  listed in credits.txt. Skipped a 1956 newsreel clip: labelled public domain but it is Movietone footage (Content ID risk).
- Procedural music (pipeline/music.py, music "procedural" or "auto" with empty /music): one music_lab bed per chapter
  mood, 2 s crossfades, bed 10 dB under the measured narration + sidechain ducking; mix is stereo now.
- Map labels: place kind `label` (text-only callout, e.g. "EVER GIVEN" above the ship).
- Evidence: run 41345404099 (final; first pass 41343940945): 161.8 s video, 20 units from 23 shots, 4 chapters with
  procedural music (bed -20.6 dB applied, 10 dB under the -27.2 LUFS voice), job 10m51s (prepare 2m56s incl. 9
  Sentinel-2 views with 1-30 scenes each, render 5m45s, thumbnails 14 s). Event imagery needed a percentile stretch
  (the 24 March scene is full of dust). Delivered to C:\Users\MONSTER\Videos\yt-pipeline\suez-v2\.
- Known: wide Sentinel-2 mosaics can still show a thin seam/sliver where scenes from different days meet.

## Phase 3B - map engine v2 + "more attention, more flow" (2026-11-01)
User feedback on 3A: "izledim güzel olmuş" + make it more attention-grabbing and fluid.
- Data: Natural Earth 5.1.2 GeoJSON (public domain; pinned tag, cached in .cache/geo) for countries 10m/50m/110m, land,
  coast, borders, lakes, rivers, admin-1, populated places, marine + region names. NASA GIBS WMS (EPSG:3857) imagery:
  Blue Marble shaded relief + bathymetry (day), VIIRS Black Marble 2016 (night lights), ASTER GDEM greyscale relief
  (NASA/METI, no redistribution limits since v3). GIBS acknowledgement goes into credits.txt automatically.
- Sea routes: `searoute` (Apache-2.0 code; Eurostat MARNET network, EUPL-1.2 - commercial use allowed, only rendered lines
  leave the pipeline). Curated lines in pipeline/lines.json (Suez Canal traced from ASTER relief), curated places in
  pipeline/gazetteer.json (Wikipedia coordinates).
- Script: `map.steps[]` (each anchored to a word like shots): focus / view {lon, lat, span} / world, highlight
  (country, state or `file:x.geojson` from episodes/<slug>/geo/ for historical borders), dim, places (gazetteer names
  or lon/lat; kinds city/capital/port/site/event/sea), routes (sea/air/line, avoid passages, curated path), arrows,
  choropleth (inline values or World Bank indicator + year, CC BY 4.0, log/linear), true_size, layer day/night,
  `globe: true` intro. v2 `highlight/points` shorthand still works. Script-level `map_style`.
- Engine: consecutive map shots form one map block with one continuous camera (van Wijk smooth zoom/pan, eased,
  slow push-in while holding); overlays of the previous shot clear (min 1.6 s on screen); camera auto-reframes when new
  content is outside the safe area (captions band kept clear). Python (pipeline/maps.py) pre-computes everything
  (camera keyframes, LOD layers clipped + simplified, imagery per view, label anchors); Remotion (src/map/) only draws.
  Labels: deterministic widths, greedy collision placement per camera "epoch", kept in place between epochs.
- Styles: satellite (Blue Marble, grade baked in), atlas (light vector + relief), midnight (dark vector + relief).
  Relief is masked to Natural Earth land. Default MAP_STYLE=satellite until the user picks.
- Flow: TTS speed 0.95 -> 1.0, paragraph pause 0.55 -> 0.45 s, chapter pause 0.9 -> 0.75 s, cards 2.6 -> 2.4 s,
  dissolves 10 -> 8 frames, chapter cards punch in (scale + fade), stock clips slow push-in, lower-thirds count numbers up
  ("About $9.6 billion" - never bare years), procedural SFX (pipeline/sfx.py, numpy only): whoosh on camera flights,
  long whoosh on globe dives, pops on markers, thump on highlights, swoosh on routes/arrows, hit on cards, ticks on counters.
  Mixed under the voice (SFX_LEVEL_DB -17, not ducked). `SFX=0` disables.
- Tooling: render.yml inputs `map_style`, `stills` (render chosen frames only, e.g. "0,12.5s"; ~1-3 s per frame) and
  `thumbnails`; remotion/stills.mjs. Removed unused world-atlas/topojson deps.
- Evidence: stills runs 41290179584 (satellite) and 41290703460 / 41290708422 / 41290713167 (3 styles): prepare 1m39s
  for the 53.5 s demo (tts 44 s, maps + imagery 51 s cold), map block JSON 0.4-1.2 MB, stills ~1-3 s each.
  Full renders: map-demo x3 styles (41292624753 / 41292630139 / 41292635397; first pass 41291136970: 1284 frames in
  1m58s, ~10.9 fps). suez-canal 41292641100: 173.1 s video (3A: 181.2 s), 26 units from 28 shots, 38 SFX,
  job 8m54s warm (prepare 45 s, render 6m11s for 4154 frames ~11.2 fps, thumbnails 14 s); cold TTS at speed 1.0 = 152 s
  (run 41291150896). Audio now: mix -> measured loudness -> one linear gain (+13.4 dB) + -1 dBFS limiter.
  Found and fixed on the way: SFX were placed at absolute levels while Kokoro's raw narration is -27.4 LUFS, so after
  normalisation they sat ~13 dB too hot (card hit louder than the voice). Now sfx.build_track shifts them by the measured
  narration loudness. Final renders 41293856270 / 41293861365 / 41293866811 (demo x3) and 41293872223 (suez): card hit
  peaks about -25 dB (0.1 s RMS) vs speech about -15.7 dB RMS; true peak -0.9 dBFS. SFX_LEVEL_DB tunes the whole bed.
- Delivered: C:\Users\MONSTER\Videos\yt-pipeline\suez-canal-3b\ (final.mp4, youtube.txt, credits.txt, thumbnails) and
  C:\Users\MONSTER\Videos\yt-pipeline\map-styles\ (satellite.mp4, atlas.mp4, midnight.mp4: same 53 s demo per style).
- Style decided: satellite. Next: user's notes on suez-canal-3b + approval, then 3C (music library + chapter crossfades).
- Known limits: views crossing the antimeridian get vector wrap but only one imagery tile; satellite imagery is 500 m
  (soft below ~3 degree spans); historical borders need your own GeoJSON (OpenHistoricalMap import not automated).

## Phase 3A - long-form engine (done 2026-10-31, waiting for user approval)
- script.json v2 (chapters -> paragraphs -> word-anchored shots), paragraph TTS, chapter cards, global word-by-word captions,
  pronunciation dictionary (pipeline/pronunciations.json + per-episode overrides), youtube.txt (title, description with
  chapters + credits, tags). YouTube API upload removed: the user uploads manually with final.mp4 + youtube.txt + thumbnails.
- Evidence: run 41226922614 (suez-canal): 181.2 s, 27 shots, 4 chapters. Job 11m52s = prepare 3m33s (tts 155 s for 158 s
  of narration, media 51 s) + render 5m52s (4,350 frames, ~12.4 fps) + thumbnails 21 s. final.mp4 87.8 MB (~3.9 Mbps),
  so 15-20 min would be ~350-470 MB: Release delivery (3D) is required.
- Kokoro returns word timestamps: all 19 paragraphs used them and Whisper never ran (kept only as a fallback).
- Pronunciation overrides confirmed in Kokoro's phoneme output ("Port Said", "Lesseps").
- Findings: map labels overlap and zoom stays too wide (3B). Pexels returns wrong specific places (a US dam for the Nile,
  the Elbe canal for "desert canal"), so use stock only for generic concepts, maps or illustrations for specific places,
  and add storyboard review (3D). A chart shot stayed 12.9 s (pacing rule for 2C). TTS is ~1x real time (optimisation candidate).
- Fixed after the run, not yet re-rendered: the quote author appears only after the quote text has revealed.
- Delivered to the PC: C:\Users\MONSTER\Videos\yt-pipeline\suez-canal\ (final.mp4, youtube.txt, credits.txt, thumbnails).

## Phase 3 plan - long form (proposed 2026-10-31, awaiting approval; no code yet)
Flow per episode: topic -> script (Claude Code session: outline, facts.json with >=2 sources per number, chapter-by-chapter
writing, check_script.py, separate verifier, user approval) -> storyboard preview on Actions -> full render -> private Release
-> download to C:\Users\MONSTER\Videos\yt-pipeline\<slug>\ -> user watches -> upload private to YouTube -> delete Release.
- 3A: script.json v2 (chapters -> paragraphs -> shots anchored to words), paragraph-level TTS (pauses ~0.6 s / ~1.5 s),
  word-anchored cuts, pronunciation dictionary (Kokoro inline phonemes, to verify), YouTube chapters in the description.
  Keep Whisper unless Kokoro exposes timestamps (not documented on the model card). Evidence: a 3-4 min sample video.
- 3B: map engine v2: Natural Earth layers (admin-0/1, places, rivers, lakes, marine, relief), globe intro, region focus,
  animated routes, choropleths (OWID / World Bank, CC BY 4.0), markers/labels, true-size compare, historical borders
  (OpenHistoricalMap CC0 or own GeoJSON); static layers pre-rendered; 2-3 style frames for the user to choose.
- 3C: music library v1 (8 tracks x 3 moods, ~4 min, A/B sections) generated once, private Release; chapter crossfades; ~-20 dB under voice.
- 3D: Release delivery + PC download, storyboard step, upload.yml reads from the Release, per-run Actions-minutes summary.
- 3E: first full 15-20 min pilot (script generation + render + review + private upload). Needs phone-verified channel + 2B OAuth.
Budget per video (estimate): Actions 45-80 min; Pexels ~100 requests; schnell ~1,000-1,500 neurons; YouTube API ~51 units.

## Direction change (2026-10-31, discussion with user)
- Target: 15-20 min videos, map-heavy niche as a MIX (economic geography, geopolitics, empires, border oddities), ~20/month
  (suggested ramp: start 8-12/month; Actions estimate ~45-80 min per video vs 2,000 min/month).
- Review flow: render -> private GitHub Release (<2 GiB/file) -> download to the user's PC
  (C:\Users\MONSTER\Videos\yt-pipeline\<slug>\) -> user watches -> upload workflow sends it to YouTube as private.
  Avoid large artifacts (500 MB storage metered hourly; overrun behaviour unclear).
- Long-form needs (not built yet): phone-verified channel (>15 min uploads, custom thumbnails); chapter/paragraph narration
  with word-timed visual cuts instead of per-scene 0.9 s gaps; YouTube chapters; several music beds per video; higher-detail
  Natural Earth layers, globe intro, routes, choropleths. Historical borders: avoid aourednik/historical-basemaps (GPL-3.0);
  OpenHistoricalMap is mostly CC0.

## Music lab (experiment, 2026-10-31)
- `tools/music_lab.py`: procedural music from scratch with numpy (wavetable pads, Karplus-Strong plucks, FM bells, ticks,
  booms, risers, synthetic convolution reverb, mastering EQ). No samples, so no licence terms and no Content ID matches.
- Moods: calm (A minor, 66 BPM), curious (D major, 100 BPM, plucked arpeggio), tension (D harmonic minor, 84 BPM, ostinato,
  ticks, booms, risers). Output 48 kHz stereo, RMS -19 dBFS, peak about -9 dBFS; analysis PNG (spectrogram + loudness) and report.json.
- First pass was too dark (94-97% of energy below 1 kHz); rebalanced to 1-4 kHz 7-9% and 4-12 kHz 2-3% for calm/curious.
- Speed: ~0.3x real time on the PC (~23 s per 75 s track). Rendering per video on Actions would add ~6 min for 20 min of music,
  so a pre-generated, user-curated library may be better.
- Waiting for the user's listening feedback (files in C:\Users\MONSTER\Videos\yt-pipeline\music-lab\). Not integrated into the pipeline.
- Decision (user delegated it on 2026-10-31, "you decide"): own procedural music is the default source.
  Reasons: zero licence and Content ID risk for a monetised channel, no manual downloads, a consistent channel sound,
  and the user did not reject the sound.
  - Moods by chapter: calm = default (explanations), curious = map journeys / "how it works", tension = wars, crises, collapses
    (tame tension low end: <80 Hz is currently 21% of energy).
  - Level: about -20 dB under the voice while speaking (bed about -11 dB, ducked about 9 dB); adjustable.
  - Production: a pre-generated library (about 8 tracks x 3 moods, about 4 min each, A/B sections for variety), generated once
    on Actions and stored as a private Release asset. Each video picks tracks per chapter mood and crossfades at chapter
    boundaries, so there is no per-video generation cost. Refresh/extend the library periodically.
  - YouTube Audio Library tracks the user adds manually remain supported via /music + credits.json.

## Phase 2A (done 2026-10-31, except real-music test)
- [x] render.yml: `timeout-minutes: 150`; caches restored with `actions/cache/restore` and saved in final `if: always()` steps
      (assets always; HF models only on miss). Verified on run 41206608587: assets-41201330118 + hf-models-v1 restored, new assets key saved.
      Not exercised: a deliberately failed run (save-on-failure relies on `always()`; a hard timeout kill may skip it).
- [x] Default voice am_michael verified end-to-end (same run): job 4m49s, prepare 1m02s (tts 37s, captions 11s, media 10s), render 2m02s (1674 frames), video 69.8 s.
- [x] Ducking: `tools/ducking_test.py` + `audio-test.yml` call the real `media.mix_audio()` with synthetic narration/music and measure
      the 200 Hz music band in speech vs silence: 8.6 dB average (~9.8 dB excluding the fade-out window). Run 41206551954.
      Local ffmpeg (Remotion's bundled build) lacks sidechaincompress/volumedetect, so this must run on Actions.
- [ ] Real-music test: /music still has no tracks. When added: commit them, fill credits.json, run render.yml, listen to the result.

## Phase 2B (code done 2026-10-31; upload NOT yet run against YouTube)
- [x] Thumbnails: `pipeline/thumbnails.py` + Remotion `Thumbnail` still (1280x720). 3 variants (A left / B center / C right) with
      schnell backgrounds (`THUMB_STYLE`), 68-101 KB each. Verified on run 41207658895 (+22 s, ~175 neurons). script.json needs a `thumbnail` block.
- [x] `pipeline/youtube_upload.py` + `.github/workflows/upload.yml` (inputs: slug, render_run_id, thumbnail A/B/C, dry_run default TRUE, force).
      Always `privacyStatus=private`, `selfDeclaredMadeForKids=false`, `containsSyntheticMedia` from script (default true), no publishAt.
      Refuses a duplicate title unless force. Thumbnail failure (e.g. unverified channel, 403) only warns. Workflow inputs go through env (no shell injection).
- [x] `tools/youtube_auth.py`: run on the user's PC; sets YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN via gh without printing them.
- [x] script.json `youtube` block (title <=100, description intro, tags, category 27); credits.txt is appended to the description.
- Verified docs: thumbnails.set JPEG/PNG <=50 MB, 50 quota units; videos.insert 1 unit (own bucket, 100/day);
  Testing-mode refresh tokens expire in 7 days. NOT confirmed this session: exact unverified-app limits in production, channel-verification rule for thumbnails.
- [ ] User: Google Cloud project + OAuth client + `python tools/youtube_auth.py client_secret.json` (steps given in chat).
- [ ] Then: dry run, then a real private upload of nokia-intro (needs the user's go-ahead).

## Phase 2 plan (approved decisions)
Decisions: (1) script generation runs in the Claude Code session (research -> facts.json with >=2 sources per number ->
script.json -> deterministic check_script.py -> separate verifier agent -> user review); (2) timeout: single job,
`timeout-minutes: 150`, cache saved with `if: always()`.
- 2A: timeout/cache fix; music + ducking test (needs tracks in /music; measure music level during narration vs silence).
- 2B: thumbnail (Remotion still 1280x720, AI background, 2-3 variants) + `upload.yml` (YouTube Data API, privacyStatus=private,
  OAuth refresh token as secret; consent screen must be "In production" because Testing tokens expire in 7 days).
  To verify before coding: thumbnails.set channel-verification requirement, containsSyntheticMedia field, production-app limits.
- 2C: script generation flow (facts.json, check_script.py, verifier pass, review gate).
- Risk: YouTube monetisation policy on mass-produced / inauthentic content; keep original scripts + disclose synthetic media.
Each sub-phase stops for user approval.

## 2026-11-12 (01:00-02:10 UTC)
- Outer Banks day (published 2026-11-11T23:00Z): long 6zrm-jh4Lo4, Shorts 95VaTlND_nM (paid to wait) and EaHxN9OKqYA (lighthouse). Comments posted via `yt_upload.py comment`; pinning is manual in Studio.
- Langtang day (2026-11-12T23:00Z): long 7j0S1PUwPvU (v3, audit approved), Shorts g37VSZhYDMk (38 minutes) and Wd1R0AzmQYY (three times).
- Next: Jakarta sinking (2026-11-13T23:00Z = 14 Nov 02:00 TR): research.md done; script, own measurements, 2 Shorts.
- Release rule: one topic per day, 1 long + 2 Shorts at 23:00 UTC. Studio audience: TR 39 % of views but 8 % of watch time.

## 2026-11-12 (evening)
- Jakarta day (2026-11-13T23:00Z = 14 Nov 02:00 TR): long ucTWIvj9Xf0 (v3, cover "SINKING CITY"), Shorts c2teJHHPgn8 (trees) and hVoZOMcuRZ4 (capital). Lessons: dry-season Sentinel-2 composites leave seams/no-data wedges in the tropics -> single clear days per area (day_for); but one day per area makes fillers look like one scene -> spread filler points over distinct places.
- Louisiana day (2026-11-14T23:00Z = 15 Nov 02:00 TR): script 2,092 words (fact-checked), own Landsat measurement (IdJC -45 %, Wax Lake + Atchafalaya +115 km2, Barataria -16 % since 1990), clear day LA_DAY 2026-10-13. Shorts island + cure re-rendering; storyboard running.

## 2026-11-13 (early UTC)
- Louisiana long v3 (d991ba0) audited: one real defect, a straight seam at 90.1 W through every Barataria Bay view (tiles 15RYN / 16RBT of the same 13 Oct pass, Sen2Cor corrects each UTM zone's tile on its own). Fix: `sentinel._match_overlap` colour-matches later tiles of a picked-day mosaic in their overlap (cache key v2m); local test step 1.58 -> 0.28 grey levels.
- Re-rendering long (run 43354580656) and cure Short (run 43354585035, has a -90.05 wide view). Island Short audited and approved as is.
- Next: fetch both with -Delete, audit, approve, upload long + 2 Shorts scheduled 2026-11-14T23:00Z.
- Later the same night: the user asked for more watchable videos and better covers. Research (API outlier scan, see
  .claude/skills/cover-map and episode-plan step 1) -> new production logic for NEW videos only: `tools/cover_map.py`,
  `topic_radar.py --check` demand test, painted map steps open chapters, brighter imagery (sentinel v3 cache, lighter
  Blue Marble and vignette), `dark` audit flag (Louisiana v3 had 28 dark stretches).
- Louisiana re-rendering with the brighter look: long 43356342349, cure Short 43356346844, island Short 43356351460
  (the earlier island approval is void). Cover: episodes/louisiana-land-loss/cover.json ("IT HAD / A CURE").
- First topic under the new logic: waiting for the user's pick (Kansai sinking airport passed the demand check).

## 2026-11-13 (morning UTC)
- Louisiana: the brighter render (43356342349) had 0 dark flags (v3: 28), but the Barataria seam was still there. Cause: two
  satellites on the picked day (S2B 16:42 tile 16RBT ends at 90.09 W, S2A 16:55 tile 15RYN covers those views whole);
  `sentinel._by_pass` now puts the scene that covers the view alone first (cache v4). Final render running: 43376713212.
  Shorts are NOT uploaded (the user stopped Shorts from Louisiana on, 2026-11-12); their re-renders were my mistake.
  Then: fetch -Delete, audit all sheets, cover from episodes/louisiana-land-loss/cover.json, upload scheduled 2026-11-14T23:00Z.
- Kansai airport (first episode under the new logic; gate 1 approved by the user): research.md with the operator's own
  December 2025 measurements, Air & Space 2018 and the Mesri & Funk paper, all read in the user's Chrome (the sites refuse our
  fetcher). script 2,315 words, `episode_check` OK, factcheck.md 105 verified / 14 attributed / 6 own, no FIX.
  Own evidence: Landsat 1985-08-24, 1989-09-04 (seawall ring), 1990-08-06 (half filled), 1995-08-04, 2004-08-12, 2026-08-25.
  Storyboard running: 43380484708. Then: storyboard self-review, full render, audit, cover (cover.json: "45 FEET / DOWN",
  13.72 m = 45.0 ft), gate 2 for the user.
- Lesson: a search summary gave a wrong forecast (15.7 / 24.9 m); the paper says 17.6 / 24.4 m. Numbers from summaries
  stay TODO until the page itself is read.
- Louisiana UPLOADED: video CKHRMZp-s0M, private, publishAt 2026-11-14T23:00:00Z (15 Nov 02:00 TR), map cover
  "IT HAD / A CURE" set (cover.jpg from cover.json). Final render 43376713212 audited on all 32 sheets: seam gone, 0 dark
  flags. Pinned comment still to post/pin: "Open the river and change the fishing towns for good, or keep today's coast and
  watch it shrink?" (`yt_upload.py comment`, pin by hand in Studio). No Shorts for this topic.
- Kansai: storyboard run 43382820808 finished OK (first try 43380484708 failed in prepare: the 2004 -> 2026 wipe was cut
  0.4 s short on the real narration; its `seconds` is now 1.2). Narration: 824.7 s at speed 1.08 before pauses.
  NEXT: download the storyboard artifact, look at every sheet (island views repeat? photos sharp? painted steps read?),
  fix, full render, frame audit, cover.jpg via cover_map (cover.json: "45 FEET / DOWN"), gate 2 with the user.
  Planned slot (not yet confirmed by the user): 2026-11-15T23:00Z = 16 Nov 02:00 TR.
- Kansai: storyboard run 43382820808 had in fact failed in prepare (14.1 min, under the 15-minute rule). Script is now
  2,550 words (10 more fact-check rows, 135 in all, no FIX); WORDS_PER_SEC 2.22 -> 2.65. Storyboard run 43417425663 running.
- Kansai storyboard OK (run 43417425663): prepare passed, length 15.5 min (913 s of narration, 295 shots). Sheets downloaded
  to Videos\yt-pipeline\kansai-airport-storyboard, artifact deleted. NEXT (after a context compact): look at every
  storyboard sheet, fix, `gh workflow run render.yml -f slug=kansai-airport`, fetch -Delete, frame audit, cover_map, gate 2.
- Kansai storyboard: 10 of 35 sheets reviewed (episodes/kansai-airport/PLAN.md), fixes applied (photo fillers limited,
  Narita views, 1995 view in the hook, seawall paragraph), check OK. Full render started; the audit must cover the rest.
- 17 Nov 02:00 TR slot: australia-interior (user's pick; Kansai must stay on 16 Nov). Reference-video study done
  (docs/reference-videos-2026-11-13.md): hook template, numbered reasons, 2,750-3,000 words, a third ground photos,
  solid painted regions (`highlight: ["Region@red"]`, new in maps.py / MapBlock.tsx, not yet seen in a render).
  episodes/australia-interior/research.md holds the gate-1 outline and TODO facts. Waiting for the user's OK on the
  outline and on narration speed (168 -> ~180 wpm?). Skills registry searched: nothing worth installing
  (iart-ai map-animation is Google Earth Studio / After Effects guidance).
- Kansai full render 43475114378 was still running at this point; then fetch -Delete, audit (sheets 11-35 of the
  storyboard were never reviewed), cover_map, gate 2.
- Kansai render 43475114378 fetched (release deleted): 934 s, audio OK, 0 dark flags, 7 flash, 29 soft, 1 short document.
  The 32 audit sheets are NOT yet looked at (context was full): look at all of them, then --approve, cover_map, gate 2,
  upload with --publish-at 2026-11-15T23:00:00Z.
- User approved the Australia outline and narration speed 1.15 (from Australia on; set it in that script, Kansai stays 1.08).

## 2026-11-13 (late) — Kansai audited, at gate 2
- All 32 audit sheets of render 43475114378 viewed; `frame_audit.py --approve` recorded. No technical defects.
  Weak points (old production logic): open-water fillers at 0:53-1:00, 9:26-9:35, 14:28-14:34; four terminal photos
  reused 3-4 times each; Kansai close views under the Istanbul / Maldives / Brisbane sentence (15:05-15:16).
- Cover rendered (`cover.jpg`, "45 FEET / DOWN"). Dry run OK: "Why Japan's $20 Billion Airport Is Sinking",
  publish 2026-11-15T23:00Z. Waiting for the user's gate-2 answer (upload as is, or cut the repeats and re-render).
- User feedback 2026-11-13: earlier videos show the same or similar pictures too often. For Australia: no filler
  machinery, a view at most twice and 60 s apart, 160-180 distinct shots of 5-7 s, at most two satellite shots in a row;
  enforce in episode_check.py. Diagram cards if time allows.

## 2026-11-14 — Kansai re-edit rendering, Australia at storyboard
- User chose "cut the repeats and re-render" for Kansai. Done in build_script.py: photos at most twice (6 new Commons
  pictures: bridge 2007 and 2013, NASA MODIS image of Typhoon Jebi, Terminal 2, wing, apron), filler views only on the
  two islands and on coasts, the Istanbul / Maldives / Brisbane airports shown under their sentence. Storyboard
  43496913477 looked at (sheets 3, 28, 34) and deleted. FULL RENDER 43520192764 running: fetch
  (`tools/fetch_episode.ps1 kansai-airport -Delete`), audit all sheets, `--approve`, cover exists, then gate 2 and
  upload with `--publish-at 2026-11-15T23:00:00Z`.
- Australia interior: research read (research.md, V/A/OWN), regions built (geo/), script written by hand (2,782
  words, 220 shots: 145 map, 55 photo, 12 stat, 6 quote, 2 chart; voice_speed 1.15), factcheck.md 115 rows (65
  verified, 24 attributed, 26 own, no FIX), episode_check OK, cover.jpg ("WHY SO / EMPTY?"). STORYBOARD RUN
  43523089329 running: download the artifact, look at every sheet (painted regions and `@tint` colours are new,
  MODIS dates 2018-05-15 / 2019-05-15 / 2025-07-12 / 2025-09-02, far airports and mine views), fix, then full render.
  Photos are 25 % of the shots, not the third the rule asks for: sharp licensed files ran out (each at most twice).
- episode_check.py: PHOTO_MAX_USES 2, VIEW_MAX_USES 2, seconds per word scaled by voice_speed.
- 2026-11-14: Kansai re-edit audited (32 sheets), approved, UPLOADED: video WhvKbsw_z0Q, private, publishAt
  2026-11-15T23:00:00Z, cover set. Pin by hand in Studio. Release deleted. Australia storyboard 43523089329 downloaded
  (26 sheets, narration 920.9 s at 1.15 = 181 wpm; 30 mixed-day map warnings on wide Sentinel views): review is next.
- 2026-11-14: Australia storyboard 1 (26 sheets) all looked at: painted regions, tints, MODIS days and far views are
  good. Fixed: a dark vertical strip at the right of the EAST view for ~2 s after a cut (1:43, 4:59, 14:53; the Blue
  Marble raster itself is clean, cause unknown) -> EAST narrowed to end at 155.5 E; channel route drawn in 1.2 s; the
  cable-car photo caption. STORYBOARD 2 = run 43576512125: look at the EAST shots (sheets ~4, 9, 24); if the strip
  is gone start the full render, then fetch, audit, approve, gate 2, upload with --publish-at 2026-11-16T23:00:00Z.
- 2026-11-14: storyboard 2 still showed the dark strip (it sits between the regional raster and the world image while
  the camera eases in from wide on a 25-30 degree view). EAST is now continent-wide (lon 137, span 54) like AUS, which
  was clean. FULL RENDER started (see `gh run list --workflow render.yml`): fetch with -Delete, audit all sheets
  (check 1:43, 4:59, 14:53 for the strip), approve, gate 2 with the user, upload --publish-at 2026-11-16T23:00:00Z.
  Engine bug left open: dark strip at regional-raster edge during ease-in on mid-wide satellite views.
- 2026-11-14: Australia render 43580725109 fetched (942 s), all 32 audit sheets viewed (dark strip gone), approved,
  UPLOADED: video 1PkX-Z5feoQ, private, publishAt 2026-11-16T23:00:00Z (17 Nov 02:00 TR), cover set. Pin by hand:
  "If money were no object, would you build Bradfield's canal and try to green the middle, or leave the empty heart
  of the continent as it is?". Next slot (18 Nov) has no topic yet.
- 2026-11-14: 18 Nov topic = Nevada (user chose it from a demand check of ten candidates). episodes/nevada-empty/
  research.md has the gate-1 outline (hook + 5 reasons, about 2,850 words) and facts so far. Next: user approves the
  outline, then read primary sources (CRS R42346, NOAA NCICS, LCB 2020 table, NPS Rhyolite, USGS Cold War craters),
  regions (Clark/Washoe/federal land/Great Basin), script built like australia-interior/build_script.py.
- 2026-11-14: Nevada outline approved by the user. research.md has the facts read (NOAA, NPS Rhyolite, USGS craters,
  NNSS 928 tests, SNWA 90 %, Census shares 88.6 %, Lahontan 8,500 sq mi, gold 68 %). geo/ has Sierra, Great Basin,
  Black Rock. Photo search running into scratchpad/nv (24 subjects). NEXT: pick photos (>=1400 px, sharp), MODIS/
  Landsat dates (Sedan crater, Lake Mead), write build_script.py modelled on australia-interior (hand-placed, no
  fillers, voice_speed 1.15), episode_check, claim_log + factcheck, cover.json, storyboard.
- 2026-11-14: Nevada build_script.py draft 1 builds (1,360 words, 94 shots: 49 map, 32 photo). TOO SHORT: needs
  2,750-2,900 words. Expand with SOURCED material only (read sources first, add to research.md): Comstock (Mark Twain
  in Virginia City, statehood 1864 "Battle Born"), Nevada's population fall after 1880 (census 62,266 in 1880 ->
  42,335 in 1900), Lake Lahontan shorelines, Pyramid Lake cui-ui / Paiute reservation, Lake Mead record low 2022,
  Las Vegas growth (1940 8,422 -> today), Yucca Mountain nuclear waste plan, Area 51 (CIA 2013), Hoover Dam 1936,
  BLM wild horses, US 50 "Loneliest Road" (LIFE 1986). Then episode_check, claim_log/factcheck, cover.json, storyboard.
- 2026-11-14: Nevada draft 2 = 1,618 words, 110 shots. STILL ~1,200 words short. Next sourced additions to research
  (read, add to research.md, then paragraphs): Derby Dam / Newlands Project 1905 and Pyramid Lake's fall (Paiute,
  cui-ui fish); Burning Man's temporary city on the Black Rock playa (attendance figure); Great Basin bristlecone pines
  and the Prometheus tree on Wheeler Peak (1964); BLM wild horses (Nevada's share); Las Vegas growth 1940 -> 2020;
  Hoover Dam 1931-36; Area 51 (CIA 2013). Keep every shot hand-placed; then episode_check, claim_log, cover, storyboard.
- 2026-11-14: Nevada draft 3 = 1,974 words, 128 shots. episode_check: 36 FIX (long holds in c05/c06, photos over the
  2-use limit: US 50 x4, Las Vegas air x3, Black Rock x3, ranch road x3). TODO: (1) more alternate photos (other
  Great Basin NP / Rhyolite / Las Vegas files from scratchpad/nv, check sharpness), (2) split long holds with extra
  hand-placed satellite views, (3) ~800 more sourced words (candidates: Hoover Dam 1931-36 and Boulder City, Area 51,
  Lahontan shorelines, Carson City as capital), then claim_log/factcheck, cover.json, storyboard.
- 2026-11-15: Nevada draft 4: 2,683 words, 205 hand-placed shots; added Las Vegas 1905 + Mormon fort, 1931 gambling
  and divorce laws, Hoover Dam (official 96 deaths), Area 51 (CIA 2013), Pony Express, atomic tourism, AB 356 turf law,
  Carlin 100 M oz, Pyramid Lake Paiute reservation. episode_check "OK, ready to render" (est. 16.9 min; Australia ran
  at 0.9x its estimate -> expect about 15.2 min). factcheck.md: 55 verified, 52 attributed, 16 own. Cover rendered.
  Storyboard run 43676024317 started.
- 2026-11-15: Nevada storyboard (run 43676876783, 23 sheets, ~15.5 min) all viewed; artifact deleted. Fixed: county
  highlights (engine has no county data), WRONG PHOTO "Hoover Dam Ohio.JPG" (the Ohio dam) -> "Hoover Dam
  (6917293059).jpg", Pyramid north-end seam, framed Tonopah panorama, washed Rhyolite close-up, empty playa close-up
  (-> Gerlach), repeated Nevada paints at the end, 1859 Humboldt sketch caption. Full render next.
- 2026-11-15: Nevada full render 43679027846 audited (31 sheets); one fix (Burning Man paint push-in filled the frame
  red) -> re-render 43681238201, sheet 29 re-checked, approved. UPLOADED: video MhYL1LwTY5I, private, publishAt
  2026-11-17T23:00:00Z (18 Nov 02:00 TR), map cover set. Releases and artifacts deleted. Pin the comment by hand in
  Studio (pinned_comment in build_script.py). Note: real length ran at 0.92x of episode_check's estimate (15.5 vs 16.9).
- 2026-11-15: 19 Nov topic = Northern Maine (user chose it from four demand-checked candidates; outline approved).
  episodes/northern-maine-empty: research.md, geo/ (Census 2020 UT, Aroostook, Piscataquis, Cumberland+York),
  build_script.py (2,689 words, 223 hand-placed shots, episode_check "OK, ready to render", est. 16.9 min -> about
  15.5 real), factcheck.md (177 claims: 61 verified, 89 attributed, 27 own, 0 FIX), cover.json ("NO TOWNS?").
  Storyboard next.
- 2026-11-15: Northern Maine storyboard (run 43699243263, 24 sheets, ~15.6 min) all viewed; artifact deleted. Fixed:
  too many look-alike green forest close-ups (21 now use October foliage or winter snow dates), Massachusetts and
  Idaho/Maine push-ins losing their subject, 1783 Quebec highlight and two UT paints filling the frame, St. John
  caption orientation, East Millinocket view (was a lake), Atlantic view now shows Europe. Full render next.
- 2026-11-15: Northern Maine render 43701801553 (15:42) audited, all 32 sheets viewed. Fix: painted maps no longer get
  the automatic push-in (Massachusetts, 1783, budworm and closing UT paints filled the frame red); hand-placed camera
  steps instead; "But first" map paints Maine instead of Quebec. Re-render next.
- 2026-11-15: Northern Maine re-render 43704740020 approved (changed sheets 4, 10, 21, 31 re-checked; audio peak
  -0.59 dBFS, no clipping). UPLOADED: video MaiFqokoUdM, private, publishAt 2026-11-18T23:00:00Z (19 Nov 02:00 TR),
  map cover set. Releases and artifacts deleted. Pin the comment by hand in Studio. Next free slot: 20 Nov.
- 2026-11-15: 20 Nov topic = Mongolia (user chose it; outline approved). episodes/mongolia-empty/research.md has the
  gate-1 outline (hook + 5 reasons: high/dry/cold, herds not farms, dzud, empire->Soviet->1990, one city + mining) and
  facts read. Photo search running into scratchpad/mn (28 subjects). NEXT: quality-check photos (q2.py, >=1400 px,
  detail >=0.65), contact sheets, build_script.py modelled on northern-maine-empty (hand-placed, seasonal dates for
  look-alike views, no push-in on paints), episode_check, claim_log + rules script (mefact.py pattern), cover.json
  (Mongolia red, "SO EMPTY?"), storyboard, render, audit, upload publishAt 2026-11-19T23:00:00Z.
- 2026-11-15: Mongolia build_script.py draft 1 (1,578 words, 120 shots) + geo/gobi.geojson. TOO SHORT: needs
  ~2,750. Photos chosen (constants in build_script). Next: add ~1,150 sourced words (candidates: Khövsgöl lake,
  Kazakh eagle hunters of Bayan-Ölgii, Trans-Mongolian rail 1949/1955 detail, Choibalsan/1990 hunger strike,
  Ulaanbaatar inversion/coal ban 2019, Tavan Tolgoi rail 2022, Gobi wildlife, Naadam, sheep/cashmere prices,
  urban share 69 %), fix holds, episode_check, claim_log/rules, cover, storyboard.
- 2026-11-15: Mongolia draft 2 = 2,059 words, 154 shots (added borders/census, Khövsgöl+Altai, eagle hunters,
  record herd/overgrazing, dzud schools, 1990 hunger strike, 2019 coal ban, Tavan Tolgoi rail cost). STILL ~650 words
  short (target 2,750) and ~20 long holds (episode_check). Patch scripts in scratchpad (mnpatch1.py). Next: +650
  sourced words, fix holds, then claim_log/rules, cover, storyboard.
- 2026-11-15: Mongolia draft 3 = 2,303 words, 185 shots (mnpatch2.py: Oviraptor 1993, horses outnumber people,
  230,800 herding households, dzud history + warming >2 C since 1940, empire Korea-Hungary, rail 1949/1955, Darkhan
  1961/Erdenet, Örgöö 1639, poverty third, 2025 growth 6.8 %, solar-panel close). Still ~400 words short (est 14.5
  min -> real ~13.3) and 14 FIX (holds; Sheep herd and Ger district photos used 3x). Next: +400 sourced words, fixes.
- 2026-11-15: Mongolia draft 4 = 2,570 words, ~214 shots, episode_check clean (est 16.2 min -> ~15.1 real).
  Next: claim_log + rules script (pattern scratchpad/mefact.py), cover.json, storyboard.
- 2026-11-15: Mongolia draft 4 final: 2,562 words, 214 shots, episode_check "OK, ready to render" (est 16.1 min);
  factcheck.md 157 claims (25 verified, 116 attributed, 16 own, 0 FIX; rules in scratchpad/mnfact.py); cover.json
  ("SO EMPTY?", Mongolia red, no labels). Storyboard next.
- 2026-11-15: Mongolia storyboard run 43725966843 done (23 sheets in scratchpad/mnsb/*/storyboard), artifact
  deleted. NEXT: view all sheets, fix (patch build_script), full render `gh workflow run render.yml -f
  slug=mongolia-empty`, fetch_episode.ps1 -Delete + delete artifacts, frame_audit (venv), approve, audio check
  (remotion ffmpeg -> wav, venv numpy), upload `python tools/yt_upload.py mongolia-empty --publish-at 2026-11-19T23:00:00Z`.
- 2026-11-15: Mongolia storyboard sheets 1-12 viewed: winter-dated flat-steppe views render blank white -> mnpatch6.py
  switched them to October/summer with honest labels; Oviraptor beige run and cloudy Bayanzag view replaced; camp
  labels made honest. Sheets 13-23 still to view before the full render.
- 2026-11-15: Mongolia storyboard all 23 sheets viewed; fixes: blank-white winter views on flat steppe and small ger
  views -> October/summer, honest labels, Oviraptor run, cloudy Bayanzag. Full render next.
- 2026-11-15: Mongolia full render 43729927782 fetched to Videos/yt-pipeline/mongolia-empty, release + artifacts
  deleted, frame_audit ran (31 sheets in audit/, flags mostly soft/flash at stat-card cuts). NEXT: view all 31 sheets,
  approve (--approve/--accept-flags), audio check, upload --publish-at 2026-11-19T23:00:00Z.
- 2026-11-15: Mongolia audit: sheets 1-28 of 31 viewed, clean. Continue with sheet_29 onward in
  C:\Users\MONSTER\Videos\yt-pipeline\mongolia-empty\audit, then approve, audio check, upload.
- 2026-11-15: Mongolia render 43729927782 audited (31 sheets, all clean; audio peak -0.67 dBFS, 15:12). UPLOADED:
  video rziBDyJaeqk, private, publishAt 2026-11-19T23:00:00Z (20 Nov 02:00 TR), map cover set. Releases and
  artifacts deleted. Pin the comment by hand in Studio. Next free slot: 21 Nov.
- 2026-11-15: 21 Nov topic = "How the Mediterranean Sea Dried Up" (Messinian salinity crisis + Zanclean flood),
  chosen by the user from docs/topic-candidates-2026-11-21.md. NEXT: research (Hsü & Ryan DSDP Leg 13 1970,
  evaporites ~1 M km3, Nile canyon under Cairo (Chumakov), Rhône canyon, Garcia-Castellanos 2009 Nature flood,
  Malta 2024 study, Gibraltar strait), gate-1 outline to user, then build like mongolia-empty.
- 2026-11-15: Mediterranean outline approved by the user ("Uygun, motoru da genişlet"): extend pipeline/bathy.py with
  a "mediterranean" basin (box about (-6,30,36.5,46), seed point in the Ionian Sea, current level 0 m) and allow
  drops up to ~3,000 m (today `0 < drop <= 200`); keep caspian behaviour unchanged; test with a storyboard of the
  hook. Then photos, build_script.py (pattern mongolia-empty), checks, cover, storyboard, render, audit, upload
  publishAt 2026-11-20T23:00:00Z.
- 2026-11-15: pipeline/bathy.py extended: BASINS entries may carry land-fill cut boxes and a max drop;
  "mediterranean" basin added (Atlantic and Black Sea cut out, max 4,000 m). Tested (venv python): -200 m -> about
  568,000 km2 dry, -1,500 m -> about 1.8 M km2; caspian -20 m unchanged (121,192 km2). Use highlight
  "seafloor:mediterranean:1500@red" in maps. NEXT: photo search (Glomar Challenger, Gibraltar, Realmonte salt mine,
  Nile delta ISS, Messinian gypsum Sicily/Spain), build_script like mongolia-empty.
- 2026-11-15: Mediterranean photo search done; passing list in scratchpad/md_ok.txt (re-run q2 if scratchpad lost).
- 2026-11-16: Mediterranean build_script.py written (2,681 words, 231 shots, episode_check OK at about 16.9 min),
  research.md additions, factcheck.md filled (no FIX rows), cover.json (seafloor:mediterranean:1500 red, arrow to
  Gibraltar, "DRIED UP?"). tools/cover_map.py accepts {"seafloor": "basin:m"}. bathy.exposed fixed: parts of a basin
  that stay deeper than the new level stay wet as separate lakes (before, only water connected to the seed counted;
  caspian -20 m unchanged). NEXT: storyboard, review, full render, audit, upload publishAt 2026-11-20T23:00:00Z.
- 2026-11-16: Mediterranean storyboard 1 failed at 14.9 min -> script lengthened to 2,830 words; storyboard 2 OK
  (15.7 min). Fixes after review: pipeline/maps.py no longer auto-frames on seafloor:<basin> highlights when the
  step has its own view (close drawdown views were being zoomed out to the whole basin); Sicily views on spring
  imagery (summer read as flat beige); Cape Bon coordinates. NEXT: full render, audit, upload 2026-11-20T23:00Z.
- 2026-11-16: Mediterranean UPLOADED: TXF3-pYORUs, private, publishAt 2026-11-20T23:00:00Z (21 Nov 02:00 TR),
  15:41, cover set. Frame audit approved (32 sheets), audio peak -0.8 dBFS. Release/artifacts deleted.
  Pin the comment by hand in Studio.
- 2026-11-16: 22 Nov topic = "When the Sahara Was Green" (African Humid Period), chosen by the user from
  docs/topic-candidates-2026-11-22.md. NEXT: research (AHP timing ~11-5 ka, Mega-Chad, Gobero, Wadi Howar, Tassili
  rock art / Cave of Swimmers, orbital precession + monsoon, abrupt vs gradual end, dust to the Amazon), gate-1 outline.
- 2026-11-16: Green Sahara outline approved ("Uygun, senaryoya geç"). geo/make_regions.py: megachad.geojson (ETOPO
  cells <320 m connected to Lake Chad, ~331,000 km2; 325 m spills south) and sahara.geojson (Natural Earth).
  cover.json done ("A SEA IN THE / SAHARA?", Mega-Chad red). Photo search running into scratchpad/gs.
  NEXT: photo QC, build_script like mediterranean-dried, checks, storyboard, render, audit, upload 2026-11-21T23:00Z.
- 2026-11-16: Green Sahara build_script.py written (2,745 words, 252 shots, episode_check OK at 17.3 min), research
  additions, factcheck.md filled (rules in scratchpad gsfact.py). NEXT: storyboard, review, render, audit, upload
  publishAt 2026-11-21T23:00:00Z.
- 2026-11-16: Green Sahara storyboard OK at 15:44 (run 43834667672, artifacts deleted). Review of sheets 1-12: Sentinel
  close views (span < ~2) of hyper-arid desert render blank/washed-out beige with tile seams (Gilf Kebir, Ténéré/Gobero,
  Wadi Howar, Mega-Chad floor, Bodélé 1.2, Ounianga). Fix: widen those to span >= 3.5 (basemap) or replace with
  maps/stats; first Ounianga sat had wrong lon (18.5 -> 20.5). Green/feature areas (Lake Chad, Ennedi, Tibesti, Nile,
  Sahel) render fine. Sheets 13-27 still to review.
- 2026-11-16: Green Sahara: 45 close desert sat views widened to span 1.8 (script rule in build_script; kept Sahel,
  Nile, Ennedi, Emi Koussi, Oweinat, coasts). Full render started; audit all sheets before upload.
- 2026-11-16: Green Sahara full render 1 audit: views at span 1.8 still use Sentinel (S2_MAX_SPAN 2.0 in maps.py) and
  show date-mosaic seams in hyper-arid desert -> all widened desert sats set to span 2.2 (basemap). Re-render needed.

## HANDOFF 2026-11-16 (session end) — read this first

Done this session (all private, scheduled 23:00 UTC = 02:00 TR):
- Mediterranean "How the Mediterranean Sea Dried Up": TXF3-pYORUs, publishAt 2026-11-20T23:00:00Z, 15:41, cover set.
  Engine changes: pipeline/bathy.py separate lakes (deep parts stay wet), pipeline/maps.py seafloor highlights do not
  override a hand-picked view, tools/cover_map.py {"seafloor": "basin:m"} subject.
- Green Sahara (22 Nov slot): topic chosen by the user (docs/topic-candidates-2026-11-22.md), research.md, geo
  (megachad.geojson ETOPO <320 m ~331,000 km2; sahara.geojson), build_script.py (2,745 words, 252 shots, check OK
  17.3 min), factcheck.md filled, cover.json done ("A SEA IN THE / SAHARA?").

Half done:
- Green Sahara full render #2 running: run 43846972915 (fix: 47 widened desert views at span 2.2, because Sentinel
  below S2_MAX_SPAN 2.0 showed date-mosaic seams in render #1 / run 43841211081, which was NOT approved).
  Render #1 files in Videos\yt-pipeline\green-sahara are superseded (fetch -Delete overwrites).

Next steps (in order):
1. When run 43846972915 succeeds: `powershell -File tools/fetch_episode.ps1 green-sahara -Delete`, delete its
   artifacts (gh api .../runs/43846972915/artifacts), run frame_audit, view ALL 32 sheets (check the widened desert
   views: Gilf Kebir 1:15-1:50, Ounianga ~0:36 and ~6:00, Ténéré ~3:05-3:45, Wadi Howar ~4:00, Bodélé ~6:20 and
   ~9:38), audio peak check, --approve, then `python tools/yt_upload.py green-sahara --publish-at 2026-11-21T23:00:00Z`.
2. Lesson for desert episodes: hyper-arid close views (span < 2) render blank or seamed; use span >= 2.2 there.
3. Next slot after 22 Nov: ask the user for a topic (Netherlands below sea level and Doggerland passed demand).

Pin comments by hand in Studio: Louisiana, Kansai, Australia, Nevada, Northern Maine, Mongolia, Mediterranean
(text = youtube.pinned_comment in each build_script.py), and Green Sahara after upload.

Indus Waters (episode 8) status: long nbB4DKNWp7Y + Shorts PqqVvJZd_18 (tunnel), 9P8EDcca-bY (dam) uploaded
2026-11-09, scheduled by the user for 15:00 UTC 9 Nov (public since then). Still open: Related video link on both
Shorts (Studio only; blocked by YouTube "one-time verification", only the user can complete it) and the pinned
comment. Audio of the long render was never checked. No further work planned unless the user asks.

## 2026-11-16 (after handoff) — Green Sahara render 2 rejected, render 3 running
- Render 2 (run 43846972915) fetched + audited (32 sheets, audio peak -0.78 dBFS, 15:46): NOT approved. Hard-edged
  patches at 4:52, 5:32, 6:12, 6:33, 7:52, 8:04, 9:41, 11:30, 13:11. Cause: build_script's automatic push-in took
  2.2-degree views to 1.364 (x0.62), below S2_MAX_SPAN 2.0, so multi-day Sentinel mosaics were fetched (run log
  "map warning: ... Sentinel-2 scenes of N days"). Fix: push_span() keeps views above 2.0 at >= 2.05; Gulf of
  Guinea, Sahel fields, Manaus, Lake Chad views widened to 2.2. Lesson for every episode: check the push-in target
  too, not only the hand-picked span; read the run log's mixed-day warnings before auditing.
- RENDER 3 = run 43853198269. Next: fetch -Delete, delete artifacts, frame_audit, view all sheets (check the times
  above), --approve, upload --publish-at 2026-11-21T23:00:00Z.
- 2026-11-16: Green Sahara render 3 (run 43853198269, 15:46) fetched, release deleted (no artifacts), all 32 sheets
  viewed: render-2 seams gone; audio peak -0.78 dBFS. Approved and UPLOADED: video Mw00DGzLiV8, private, publishAt
  2026-11-21T23:00:00Z (22 Nov 02:00 TR), map cover set. Pin the comment by hand in Studio. Note: yt_upload.py runs
  with the system `python` (the venv has no google libs). Next free slot: 23 Nov (candidates: Netherlands below sea
  level, Doggerland).
- 2026-11-16: 23 Nov topic = Netherlands below sea level (user chose it). Demand PASS (7 at 3x). Title "Why the
  Netherlands Sank Below the Sea". episodes/netherlands-below-sea/research.md has the gate-1 outline (hook + 5 reasons,
  2,800 words, episode_check OK at 17.6 min) and the facts read (PBL 26 %/59 %, Erkens 2016 1.9 m / 19.8 km3, Beemster,
  Cruquius, 1953, Delta/Zuiderzee Works). NEXT: user approves the outline, then the "To read next" list, regions,
  photos, build_script like green-sahara (push_span!), checks, cover, storyboard, upload 2026-11-22T23:00:00Z.
- 2026-11-16: Netherlands outline APPROVED by the user. research.md rounds 2-4 added (Schiphol, Haarlemmermeer, 1836
  storms, 1916/Lely/Afsluitdijk 28 May 1932, Delta barriers, Twee Gebroeders 1953, Ouwerkerk caissons, terps, NAP/Hudde
  1684, palace piles, Walcheren 1944, Wieringermeer 1945, 1995, Groningen, KNMI'23, Sand Motor, Rli). Narration draft
  2,618 words in drafts/narration.md (every sentence from research.md). geo/make_regions.py -> belowsea.geojson
  (ETOPO <0 m, 34-36 %, labelled approx.). Photo search done (scratchpad nl/, quality check running).
  NEXT: pick photos, build_script.py (copy helpers + push_span from green-sahara), episode_check, claim_log/factcheck,
  cover.json, storyboard.

## 2026-11-19 — Netherlands: script ready, storyboard running
- build_script.py: automatic camera beats (any map shot holding one framing > 14 words gets push-in / pull-back
  steps; painted views stay > 2.5, others above 2.05 when > 2.0), plus 27 hand-placed shots and 9 new Commons photos
  (NAP Stopera, 1916 breach, Den Bommel 1953, Slochteren 1963, Spiegelwaal, Sand Motor x2, Thwaites, Hogebeintum).
  episode_check OK: 2,623 words, 196 shots, ~16.5 min. factcheck.md 144 rows, 0 FIX (9 attributed/own).
  Cover: belowsea red, "THEIR OWN / FAULT?" (title already says "Below the Sea"); checked at 320 px.
- Storyboard run 44588904220. NEXT: fetch sheets, review, full render, frame_audit, approve,
  `python tools/yt_upload.py netherlands-below-sea --publish-at 2026-11-22T23:00:00Z` (23 Nov 02:00 TR).
- 2026-11-19: render.yml: earshot sound check after Finalize on full renders (user asked to run it on the render
  machine, not the PC). earshot pinned to 4ac3d2a (0.4.1, MIT), models cached as earshot-0.4.1-v1; writes
  sound_measure.json/.txt (LUFS, true peak), sound_timeline.json/.txt (listening transcript, sync to cuts) and
  sound_sheet.png into the release; continue-on-error, 30 min cap. First real test: the Netherlands full render.
  Local clone for reading only: C:\projeler\earshot.
- 2026-11-19 (evening): user asked for stronger hooks / curiosity (memory script-engagement updated). Netherlands
  narration: cold open on the 1953 barge (paid off in ch. 4), teasers, chapter-end bridges, mid re-hook, ask card
  "Would you live on the old sea floor?"; 2,770 words. Storyboard 44588904220 reviewed (21 sheets): fixed
  Maeslantkering coords (was Maasvlakte), close views >= 0.08 deg (0.035-0.06 blurry), no bare push on painted maps
  (engine fits the region, a move without it jumped in), cloudy Flevoland. FULL RENDER = run 44596070222 (first
  earshot sound check). NEXT: fetch -Delete, frame_audit, all sheets, sound_* files, approve, upload
  --publish-at 2026-11-22T23:00:00Z.
- New pipeline options (user: "4ünü de ekle, sonraki videoda hepsini deneriz"), all OFF by default:
  sfx_bank "earshot" (stereo designed effects), music "library" (music/library/<mood>/, beds from music_gen.yml =
  ACE-Step 1.5 MIT, CPU), photo_upscale (Real-ESRGAN x4plus BSD via spandrel, 600-1400 px photos), photo_motion
  "parallax" (Depth Anything V2 SMALL only = Apache; ParallaxPhoto.tsx CPU canvas), map_relief (ASTER relief
  soft-light over satellite). Tests: music_gen run 44596331171 (calm, 60 s), feature-test render 44596802494 (no
  relief yet; relief committed after). Untested until those finish.
- 2026-11-19 (night): Netherlands FULL RENDER 1 = run 44596070222 (15:57, -14.4 LUFS, peak -0.7 dBFS; earshot files
  in the release folder). Fetched, release deleted, frame_audit done. Sheets 1-20 viewed; NOT approved yet. Fixes
  found so far: (1) 2:11 stat "500 BC" counts up ("459 BC") -> years with BC/AD must not count (timeline count_up);
  (2) 7:46-7:54 and 8:20-8:26 ZZ wide map (Zuiderzee) is dark, blurry Blue Marble for ~9 s, nothing painted ->
  paint the former Zuiderzee (geo) or give the wide views a clear MODIS date; 9:02 and 9:38 SW maps also dark.
  Sheets 21-32 still to view. Then fix, render 2, audit, approve, upload --publish-at 2026-11-22T23:00:00Z.
- Cover for Netherlands = cover.jpg made by tools/cover_photo.py ("THEY SANK THEIR OWN COUNTRY", Zaanse Schans CC0);
  user's choice; future covers = curiosity photo covers (memory thumbnail-style). Kansai/old videos untouched.
- Running: music_gen run 44598481947 (3 moods x 2 x 150 s), feature-test render 44598395837 (relief + parallax +
  upscale + earshot sfx). Report both to the user when done.
- 2026-11-20 (early UTC): render 1 audit complete (all 32 sheets). Only 2 issues -> fixed: BC/AD years never count
  (timeline.count_up), wide unpainted maps get MODIS 2025-06-30 (CLEAR_DAY in build_script). RENDER 2 = run
  44608226546. NEXT: fetch -Delete, frame_audit, check 2:11 (500 BC), 7:46-8:26 (Zuiderzee), 9:02, 9:38, 14:08,
  15:03 maps, then --approve and upload --publish-at 2026-11-22T23:00:00Z (cover.jpg already the user's choice).
- 2026-11-20: feature-test 1 (44598395837): upscale OK, earshot OK, parallax never triggered (only cover photos).
  Fixed: parallax also for framed photos (ParallaxPhoto framed mode). feature-test 2 running (also first map_relief).
- 2026-11-20: music_gen 44598481947 OK: 6 ACE-Step beds (calm/curious/tension x2, 150 s) in
  Videos\yt-pipeline\music-candidates\music-beds\<mood>\ (artifact deleted). User listens, good ones -> music/library/<mood>/.
  Netherlands UPLOADED 2026-11-20: render 2 audited (32 sheets) + approved, https://studio.youtube.com/video/oz6fFSsriRw/edit, publishAt 2026-11-22T23:00Z, cover B set. TODO user: pin comment by hand. Feature test 2 fetched (-Delete): framed parallax renders correctly.

## 2026-11-20 — Venice (venice-sinking): script ready, storyboard running
- Topic chosen by user from radar (Venice PASS, 4 videos at 3x). New skill baoyu-youtube-transcript installed (user: "YouTube agent");
  5 competitor transcripts -> episodes/venice-sinking/competitors.md (edge: maps/satellite, the river diversions, MOSE trade-off).
- research.md (47 OK rows; CPSM flood table, MOSE log row 37 read by eye: 173 cm CNR / 204 Malamocco), visuals.md
  (Landsat 2002 vs S2 2025 at the Lido inlet = MOSE island wipe; no S2 on 22 Nov 2022).
- Narration 2,671 words (~16.8 min), build_script.py 236 shots, photo_upscale ON (1966 archive photos 900-1200 px),
  factcheck 185 rows (181 verified, 4 own), episode_check OK.
- Storyboard run 44755829540. NEXT: fetch sheets, review, full render, frame_audit, cover_photo ("THE SEA IS WINNING"), upload.
- Leftover: empty folder chain C:/c/Users/... from a path slip (files moved; safety check blocked rm), user to delete.
- Storyboard 1 failed (portrait MOSE diagram soft after upscale -> landscape panel; episode_check now flags upscales under
  1600 px wide). Storyboard 44759303949 OK, 15.8 min (949.9 s). Review of 23 sheets: NADR/scirocco unpainted views were
  cloudy on MODIS 2025-07-12 -> CLEAR_DAY 2025-08-10 (scored Jun-Sep 2025 against GIBS, cloud-free over Adriatic + Italy);
  chart units spaced (" million m³", " cm"); two MOSE photo labels made accurate; stat source named.
- Full render run 44770324546. Cover: cover_photo.json (November in Venice, "THE SEA / IS WINNING").
  NEXT: fetch -Delete, frame_audit, approve, upload date from the user (23:00 UTC).
- Render 44770324546 audited (32 sheets): clouds gone; one label error (Zattere photo called St Mark's Square, x2) ->
  fixed, factcheck row 95 updated. Render 2 run 44776122744. User chose upload 2026-11-23T23:00:00Z (24 Nov 02:00 TR).
- Venice UPLOADED 2026-11-20: render 2 (44776122744) audited 32 sheets + approved; https://studio.youtube.com/video/msZ2iXpOyEA/edit,
  private, publishAt 2026-11-23T23:00Z (24 Nov 02:00 TR), photo cover "THE SEA IS WINNING" set. TODO user: pin comment by hand.

## mississippi-old-river: "Why the Mississippi Wants to Leave New Orleans" (started 2026-11-20)
- Demand PASS (5 videos at 3x). competitors.md (5 transcripts), research.md (Corps brochure 2009 + Fisk 1952 read in
  full, NASA EO, USGS SIM 3381, USACE sill releases, NPS), outline.md, visuals.md (35 Commons searches, satellite tests:
  Old River 1985->2025 and Atchafalaya/Wax Lake deltas 1986->2025 wipes are strong; Morganza 2011 Landsat cloudy).
- Own measurement reused from louisiana-land-loss/landloss.json: deltas +115 km² 1985-2026 = 2.8 km²/yr (= LSU/NASA).
- Script 2026-11-21: 2,665 words, 8 chapters, 214 hand-placed shots; episode_check OK (16.9 min est.); 18 soft photos
  replaced (all NARA 1973 DOCUMERICA scans fail detail 0.65 -> exact-text quote cards + Landsat 1973 + maps);
  factcheck 184 claims (177 verified, 7 own, 0 FIX). CLEAR_DAY 2025-10-14 (MODIS, scored Sep-Nov 2025).
- Storyboard run 44878550992. NEXT: review sheets, full render, audit, cover_photo.json, upload date from the user.
- Render 44881792324 (15:47) fetched -Delete, audited 32 sheets + approved (flags = count-ups/crossfades). Description
  wording made accurate ("one of the few parts of the coast still growing"). UPLOADED 2026-11-21:
  https://studio.youtube.com/video/DQ2vDBnWafM/edit, private, publishAt 2026-11-24T23:00Z (25 Nov 02:00 TR), photo cover
  "IT WANTS / OUT" set. TODO user: pin comment by hand.

## florida-big-bend: "Why Almost Nobody Lives on Florida's Big Bend Coast" (started 2026-11-21)
- Demand PASS (214x, 185x, 28.8x). competitors.md (4 transcripts), research.md pass 1+2 (NHC TCRs Idalia/Debby/Helene,
  Cedar Key gauge 1914-2025 annual maxima = own chart, ETOPO shelf measurement = own, Census 2024, USGS OFR 01-303,
  FDEP preserve, UF Florida Museum barge canal, GP Foley mill), outline.md = gate-1 draft (~2,700 words, 6 parts).
- GATE 1 APPROVED by the user 2026-11-21 (title, cover words, 6 parts as in outline.md). Open before script: karst source (USGS/FGS), St Marks NWR (USFWS), photo licences
  (Florida Memory / LOC), night-lights view, S2 before/after Helene. Then visuals.md, narration, build_script, factcheck.
- 2026-11-21: research pass 3 (St Marks NWR = USFWS, Wakulla = NWFWMD, NOAA NOS surge definition; Florida State Parks /
  Florida Memory / FWC 403 -> railroad date, pencil mills, Tampa census only attributed), visuals.md (Commons sheets,
  S2 tests: Cedar Key low tide 2025-01-25, Keaton/Horseshoe pre/post Helene moderate), geo/make_regions.py (ETOPO
  shallower-than-10 m shelf 26,985 km2, coast strip), narration 2,718 words (cold open on the Cedar Key gauge),
  build_script.py 235 shots, episode_check OK (~17.1 min est.), factcheck 175 rows (133 verified, 33 own, 9 attributed, 0 FIX).
  CLEAR_DAY 2025-04-17 (MODIS, by eye). Storyboard run 44908368320. NEXT: review sheets (check MODIS 2024-09-26/27/28
  views, post-Helene S2 dates, Landsat 1985 summer canal), full render, frame_audit, cover_photo.json, upload date from user.
- Storyboard 3 (44910042528) OK after two stops (canal wipe cut at real pace): 15.7 min (941.5 s). Review of 23 sheets ->
  fixed: SPRING window 04-10..05-31 (March scenes purple), Pensacola push into open sea, duplicate lighthouse photo,
  MODIS swath gaps (FL painted; Helene 26/27 Sep views moved; P32 MODIS 27 Sep, not 28 = cloudy), cloudy 1985 canal Landsat
  dropped. FULL RENDER = run 44912685105. NEXT: fetch -Delete, frame_audit, all sheets, approve, cover (cover_photo.json
  = St Marks lighthouse, NO BEACH / NO TOWNS), ask the user for the upload date (23:00 UTC slot).
- Render 1 (44912685105, 15:41, -14.4 LUFS) fetched -Delete, audited 32 sheets, NOT approved: April-May Sentinel made the
  sea purple with seams (fixed: SEA = March 2025 window on 20 sea-heavy views, scratch bbsea.py), ending night view off the
  Big Bend (9 s black), Helene 26 Sep swath corner, 1884 bird's-eye shown twice (grey copy), short document card.
  RENDER 2 = run 44917500417. NEXT: fetch -Delete, frame_audit, check sea views / ending, approve, ask upload date.
- Render 2 (44917500417) fetched -Delete, audited: sea views fixed, ending fixed; one seam left on the canal 0.45/0.7 views.
  User (2026-11-21): fix it (render 3) and schedule upload 2026-11-25T23:00:00Z. Canal views -> single day 2025-01-25
  (seamless, scratch canal/sheet.jpg). RENDER 3 running. NEXT: fetch -Delete, frame_audit, check 9:45-10:00, approve,
  `python tools/yt_upload.py florida-big-bend --publish-at 2026-11-25T23:00:00Z`, verify via API.
- 2026-11-21: Render 3 (44924820062, 15:43) fetched -Delete (release deleted), all 32 sheets audited, canal 9:47-9:59 seamless;
  approved (--accept-flags: cross-fades/fade-ins). UPLOADED: video DcTptiHYqZQ, private, publishAt 2026-11-25T23:00:00Z
  (26 Nov 02:00 TR), photo cover "NO BEACH / NO TOWNS" set. Pin the comment by hand in Studio. Florida Big Bend DONE.
- 2026-11-21: Next topic = Permian Basin / West Texas (user chose West Texas first, Florida Keys after it; docs/topic-candidates-2026-11-26.md). topic_radar hit the daily search quota (429). episodes/permian-basin/research.md: round-1 facts + gate-1 outline (~2,750 words, 7 chapters). NEXT: demand check after quota reset, user approves outline (gate 1), "To read next" list.
- 2026-11-21: Permian gate 1 APPROVED by the user. research.md rounds 2-3 (NPS peak, basin size, 2022 quake, Wink Sink 2, Midland/Odessa, Great Dying, PUF 1876/1883, Loving County, flaring). drafts/narration.md 2,898 words, 7 chapters + hook. NEXT: demand check (quota), photos (Commons/NPS/LoC), geo regions (basins, reef), build_script from florida-big-bend, episode_check, claim_log/factcheck, cover_photo.json, storyboard.
- 2026-11-22: Permian: photos chosen (visuals.md), EIA 2017 shapefiles -> geo/*.geojson, build_script.py (240 shots), episode_check clean (18.3 min est.), factcheck.md 143 rows (139 verified, 4 attributed, 0 FIX), USGS event tx2022wmmd: quake ~24 mi from Mentone (narration fixed), cover_photo.json (pumpjack, 48% OF U.S. OIL FROM HERE). Storyboard render started. NEXT: storyboard review, fixes, full render, audit, upload slot (ask user).
- 2026-11-22: Permian storyboard (run 44953344086; first run failed on a soft upscaled NASA photo -> small archive photos replaced) reviewed, 23 sheets: fixed painted-map steps that filled the screen, chapter starts on stat cards (P3, P20), a 2-day seam (P27 -> single day 2025-10-03), pine-forest flare photo, Wink map without the EIA reef band (Wink lies outside it). factcheck 141 rows, 0 empty, 3 attributed. FULL RENDER started.
- 2026-11-22: Permian render 1 (44955661669, 17:02) fetched -Delete, all 35 sheets audited: map steps still filled the screen (maps.py fits the base view to the highlight, so step spans must be wider than the fitted view: now 7.5-16), near-duplicate Guadalupe photos swapped, Midland map label (shows 1930). Audio clean. Upload slot chosen by user: 2026-11-27T23:00:00Z. RENDER 2 started.
- 2026-11-22: Permian render 2 (44982545488, 17:02) fetched -Delete, changed parts re-audited, approved. UPLOADED: video DY9tPP97kDo, private, publishAt 2026-11-27T23:00:00Z (28 Nov 02:00 TR), photo cover "48% OF U.S. OIL FROM HERE". Pin the comment by hand. Demand check still not run (search quota). NEXT topic: Florida Keys (user: after West Texas).
- 2026-11-22: Keys research started: the 238-288x lead was the Chesapeake Bay Bridge-Tunnel video, not the Keys (transcript). User: wait for the demand check (both topics), then choose. Background job runs topic_radar --check after the quota reset (~08:06 UTC). Seeds: docs/topic-seeds-keys-chesapeake.md.
- 2026-11-22: Permian RESCHEDULED to 2026-11-26T23:00:00Z (27 Nov 02:00 TR) at the user's request: TR 27 Nov was empty. Schedule (UTC 23:00): 22 Netherlands, 23 Venice, 24 Mississippi, 25 Big Bend, 26 Permian. Demand check done: Chesapeake PASS (20 at 3x+, TitanFold 420x), Keys PASS but mostly off-topic hits; user chose CHESAPEAKE BAY BRIDGE-TUNNEL (slug chesapeake-bay-bridge-tunnel). Rival transcripts read -> competitors.md; angle: impact crater + drowned Susquehanna valley + sinking Hampton Roads, then the crossing. Next: research.md round 1 (USGS crater, NOAA Sewells Point, CBBT history, ship strikes), then gate 1.
- 2026-11-22: Chesapeake GATE 1 APPROVED (user). research.md rounds 1-3 (USGS crater, NPS bay formation, NOAA sea-level API own ranking: Sewells Point fastest of 23 long-record Atlantic gauges, CBBT gauge 2.42 in/decade since 1975; CBBT history/news, HRNM Yancey account, CBBT wind rules). drafts/narration.md 2,820 words, 7 chapters + hook/ending; weak facts attributed (Navy objection, 1962 damage, 7 deaths). NEXT: visuals.md (Sentinel views of the 4 islands and portals, crater/bay maps, Commons/NARA/LoC 1960s photos, NOAA chart), geo regions (crater ring, channels), build_script.py from permian helpers, claim_log, episode_check, storyboard.
- 2026-11-22: Chesapeake build_script.py 239 shots (121 map, 70 photo, 47 stat, 1 chart), episode_check clean (17.8 min est.), factcheck 160 rows 0 empty (17 attributed, 16 own), visuals.md, cover_photo.json ("THE ROAD GOES UNDER" on the tunnel-portal photo). Narration softened: "the big ships reach the Atlantic through one deep, dredged path"; anchor "lost long ago" (date unknown). STORYBOARD run 45026618250 started.
- 2026-11-22: Chesapeake storyboard 1 (45026618250, artifact deleted) audited, all 25 sheets: wide views cloudy on 2025-10-31 (date rule removed: default basemap), Cape Charles-area views -> 2025-10-16, crater label from geojson ("CRATER_OUTER" fixed), band photo (CVN 69 file) replaced, chapter-start stat (P17), 5 captions, near-duplicate trestle photo, chart 2 s -> ~5 s. episode_check clean, factcheck 0 empty. FULL RENDER next.
- 2026-11-22: Chesapeake render 1 (45030289629) LOST: mp4 download failed and fetch_episode deleted the release anyway -> fetch_episode.ps1 now checks every asset's size before deleting. Render 2 (45032623924) fetched, all 32 audit sheets looked at: clouds on the Cape Charles views (2025-10-16) -> 2025-10-21 (tested clear, scratch cbsat2.py), "sabotage" map recentred on Norfolk, Gulf step into empty ocean removed. Duration 935 s (15.6 min), -14.4 LUFS. RENDER 3 next.
- 2026-11-22: Chesapeake render 3 (45036174298) fetched (size-checked), changed parts re-audited, approved. UPLOADED: video CN8g4i3Hq14, private, publishAt 2026-11-27T23:00:00Z (28 Nov 02:00 TR), photo cover "THE ROAD GOES UNDER". Pin the comment by hand ("Should the next tunnel be built for today's sea, or the sea of 2100?"). Schedule (UTC 23:00): 22 NL, 23 Venice, 24 Mississippi, 25 Big Bend, 26 Permian, 27 Chesapeake. NEXT: topic research (Florida Keys stays a candidate; not right after Big Bend).
- 2026-11-22: Next topic: radar + demand checks (docs/topic-candidates-2026-11-22.md); user chose RUSSIA'S FAR EAST (slug russia-far-east). Rival transcripts read (Unlikely Latitudes 385x covers most of the story) -> our angle: the climate paradox (Vladivostok vs Nice at 43 N, Siberian High, Okhotsk ice). Research round 1 in research.md. GATE 1 APPROVED by user. NEXT: research round 2 (Rosstat/Demoscope 1989 tables, NOAA normals, NASA EO Okhotsk, Britannica Siberian High/treaties, BAM, hectare, China NE census, USGS pt25210002, permafrost extent), then narration.
- 2026-11-22: Russia's Far East research round 2 done (1989 census table decoded from Demoscope: Magadan -65 %, Chukotka -70 %, Kamchatka -37 %, Sakhalin -34 %; NASA EO Okhotsk "lowest latitude for seasonal sea ice"; USGS us6000qw60 M8.8; NBS NE China 98.5 M; hectare 151,103 by Aug 2025). Not confirmed, kept out: permafrost share of Russia, BAM cost/volunteer counts, hectare ownership rule. drafts/narration.md written: hook + 8 chapters + ending, 2,952 words. NEXT: visuals.md, Sentinel date tests, Commons photos, build_script.py.
- 2026-11-22: Russia's Far East: visuals (Commons search, MODIS/Sentinel date tests: Okhotsk ice 2024-03-08 vs open 2024-09-15, Amur Bay frozen 2024-01-20), geo/make_regions.py (FEFD, China NE, 1858 approx., Primorye), build_script.py 243 shots, episode_check clean (18.7 min est.), factcheck 157 rows 0 empty (133 verified, 20 own, 4 attributed), cover "SAME LATITUDE AS NICE" on Abashiri drift ice. STORYBOARD run 45069171028 started.
- 2026-11-23: Russia's Far East storyboard 1 failed on the runner (Butugychag mill soft after Real-ESRGAN) -> every photo the runner would upscale replaced (Muravyov monument, Susuman/Berelekh, R-504 stele, Magadan sign). Storyboard 2 (45071468775, artifact deleted) audited, all 26 sheets: FEFD/Chukotka sliver east of 180 framed the whole world (clipped in make_regions.py), push-ins zoomed into painted fills (now off for highlight/route/arrow maps, extra map steps instead), empty chart (negative values -> "Population lost"), London caption counted "0.0 million", Kodar tile magenta, PIA12056 black band, Amur mouth at the edge, Amur-Ussuri border line along the rivers. FULL RENDER 45073805528 started.
- 2026-11-23: Russia's Far East render 1 (45073805528, 17.3 min, -14.4 LUFS) fetched -Delete, audited: black vertical strips on ~10 wide maps. Cause: (a) views reaching past 180 E show nothing there (world image ends at x = 1) -> pipeline/maps.py now adds a world copy east/west of the antimeridian; (b) maps.py widens a view whose places/arrows/routes/areas fall outside it, past the imagery fetched for it -> build_script.prefit_views() writes the fitted view (64 views). Painted FEFD (fits to a 226-degree view) kept only at P2 and P41 (was 9x). Compare wipe, chart, latitude line, Trans-Siberian line all render. RENDER 2 45078550200 started.
- 2026-11-23: Russia's Far East render 2 (45078550200) fetched -Delete: strips still there. Real cause found: GIBS Blue Marble (close EPSG:3857 requests) returns pure black past ~170 E. pipeline/gibs.py now turns pure-black no-data pixels transparent with a soft edge (world image shows). A blur test on branch strip-test did nothing (branch deleted). Stills run 45083203160 (artifact deleted): 7 strip frames clean. RENDER 3 45084298800 started.
- 2026-11-23: Russia's Far East render 3 (45084298800; first fetch dropped, size check kept the release, retry OK) audited: day-layer strips gone; night layer had the same no-data strip (gibs.py now also clears it), "Aigun (Aihui)" label doubled where a step re-added a place (steps now add only new places, P0/P6/P20/P40/P43), chapter 5 opened on a stat card (now a map). Render 4 cancelled before finishing. RENDER 5 45087620525 started.
- 2026-11-23: Russia's Far East render 5 (45087620525, 17.3 min, -14.4 LUFS) fetched -Delete, audited and approved. UPLOADED: video BLEVtVpOAW0, private, publishAt 2026-11-28T23:00:00Z (29 Nov 02:00 TR), cover "SAME LATITUDE AS NICE" (Abashiri drift ice). Pin the comment by hand ("Would you take a free hectare in Russia's Far East? Where would you put it?"). Schedule (UTC 23:00): 22 NL, 23 Venice, 24 Mississippi, 25 Big Bend, 26 Permian, 27 Chesapeake, 28 Russia's Far East. Pipeline gains this episode: gibs.py no-data transparency (day/night/modis), maps.py world copy past 180, build_script prefit_views pattern for overlays outside a view.
- 2026-11-23: Next topic: radar blocked (YouTube API quota after uploads); from the 2026-11-22 radar the user chose the OLYMPIC PENINSULA (slug olympic-peninsula; The Geo Lens 64x, demand PASS). Rival transcripts read (Geo Lens covers barrier/erosion/park; RealLifeLore is Astoria/Columbia). Our angle: rain-shadow paradox (Hoh 140-167 in vs Sequim ~17 in), Elwha dam removal, 26 Jan 1700 orphan tsunami. Research round 1 + gate-1 outline in research.md. GATE 1 APPROVED by user. NEXT: research round 2 (NOAA normals Sequim/Hoh/Forks, NPS coast strip length, USGS/PNSN Cascadia odds, Elwha sediment/returns since 2014, Cape Shoalwater erosion source, Copalis ghost forest, tsunami vertical evacuation), then narration.
- 2026-11-23: Olympic Peninsula research round 2-3 (NPS fun facts: 73 mi wilderness coast, 95 % wilderness; PNSN: 19 M8+ in ~10,000 yr, USGS 10-15 % M9 in 50 yr; PNSN 1700 page; WA DNR "tens of minutes", Ocosta 2016 first vertical evacuation structure; North Cove erosion attributed to NBC News). drafts/narration.md written: hook + 7 chapters + ending, 2,565 words (bottom of the 15-20 min range). NEXT: visuals (Sentinel tests Hoh/Sequim/Elwha mouth/Copalis/North Cove/Ocosta, Commons photos), build_script.py with prefit_views, claim_log, storyboard.
- 2026-11-23: Olympic Peninsula visuals: Commons candidates and Sentinel/Landsat tests in visuals.md (2025-07-01/09-15 clear on all views; Landsat 2010-07-25 Elwha mouth, 1994-08-23 North Cove). build_script.py assembled from the russia-far-east template (helpers + push-ins + prefit_views), 137 shots, all anchors match, est. 16.3 min. NEXT: episode_check shows 44 holds over 6.5 s + repeated views (PEN view 3x, Copalis 0.08 3x, Elwha mouth / ELWHA view repeats) -> add shots (scratch op_holds.py prints the words of each hold; photo pool in visuals.md is far from used up), then claim_log + factcheck, storyboard.
- 2026-11-23: Olympic build_script 179 shots (patch scratch op_bs1.py). episode_check left: 11 holds, PEN fitted view (-123.64, 47.48, 4.89) 3x, Hoh Rain Forest 54018538707 repeated after 22 s, and 9 SOFT photos to replace: Quinault Rainforest.jpg, Fallen mossy logs stream, Hoh mossy log tree NPS, EDIZ HOOK log rafts NARA, Water-Front Port Angeles 1910, PORT ANGELES HARBOR NARA 1973, Aldwell Delta stump, Elwha Dam Removal first bite, WASHINGTON-WESTPORT NARA (use the CC BY 2.0 Hoh Rain Forest 5401... set, Rialto set, sats). Then claim_log + factcheck, storyboard.
- 2026-11-23: Olympic: soft photos replaced (op_bs2.py), 179 shots, est. 16.3 min. LEFT for episode_check: PEN fitted view used 3x (lines ~278/282/284 of build_script: give one a PNW or {"lon":-123.9,...} view), PH_HOH_F1 used twice 22 s apart (line ~298 -> another Hoh Rain Forest 5401... file), and 9 holds: P10b "and young trees sprout" (add Hoh photo), P19 "The boom ran from" (add sat/photo), P21 Twilight 0-20, P23b 210 FT stat, P26 last photo, P30b map 0-19, P32 "where the ocean floor" map + "19" stat, P33 ISS photo. Then claim_log --force + factcheck rules (new fill script like fill_rfe.py), commit, storyboard render.
- 2026-11-23: Olympic: episode_check "OK, ready to render" (189 shots, 2,564 words, ~16.2 min; op_bs3.py: holds split, PEN repeats changed, Hoh/Rialto CC BY files added). factcheck.md 123 rows filled (scratch fill_op.py), 0 FIX; softened: Forks "one of the wettest towns", Ocosta "the state says it was built to withstand a magnitude nine earthquake" (M9.2/pilings wording unsourced). Attributed and central: WDFW fish numbers, dam heights, North Cove erosion (NBC), 53 ft refuge (Seattle Times). Storyboard run 45147121770 started. NEXT: fetch + audit storyboard, full render, frame_audit, cover_photo.json, upload slot (suggest 29 Nov 23:00 UTC).
- 2026-11-23: Olympic: first storyboard failed (TTS 15.0 min) -> +P2b/P16b/P32b (2,759 words). Storyboard 2 OK (~16.1 min, artifact downloaded+deleted); 8 Flickr "Hoh Rain Forest" photos were trail/info SIGNS -> replaced with real forest shots (54019687363, 54018560002, 54019458796, 54019791019, 54019898805, 54019899830, NPS pond, NPS mist); 2nd ONP2023 use -> Elwha sat. Cover done (cover_photo.json, Hall of Mosses, RAINFOREST/NEXT TO/A DESERT). Full render run 45154232277. NEXT: fetch -Delete, frame_audit, ask slot (29 Nov 23:00 UTC), upload, pin comment.
- 2026-11-23: Olympic Peninsula UPLOADED: ZlRs2PvO66I, private, publishAt 2026-11-29T23:00:00Z (30 Nov 02:00 TR). 16:08, frame_audit approved (33 sheets). Pinned comment by hand: "Would you build on this coast, or keep it wild?". Next free slot: 30 Nov 23:00 UTC.
- 2026-11-23: Next topic: radar 2026-11-23 (quota back); candidates in docs/topic-candidates-2026-11-23.md (Scotland PASS 7 at 3x, Canadian Shield PASS 3, Kazakhstan FAIL). User chose SCOTTISH HIGHLANDS (slug scottish-highlands). Rival transcript read (Unlikely Latitudes 45.8x covers clans/clearances/fault/peat/deer/Wightman/buyouts) -> our spine: Norway comparison (Vestland ~2x density, same rock and rain), plus Hydro Board, Flow Country forestry, St Kilda. Research round 1 + gate-1 outline in research.md (~2,800 words). NEXT: gate 1 approval, then round 2 primary sources (NRS, SSB, BGS, Met Office, Hansard, NTS).
- 2026-11-23: Scottish Highlands GATE 1 APPROVED by user. Research rounds 2-3 in research.md (VoB Highland series: peak 253,534 in 1861, low 161,631 in 1971, 235,336 in 2021; Met Office Edinburgh 639 mm / Fort Augustus 1,359 mm; Bergen 2,495 mm; Hansard deer forests 1.98 M -> 2.57 M acres 1883-91; HIES 4,919; Assynt 1993; Eigg 1997; Crofters Act 1886; Bryggen; Sutherland monument). drafts/narration.md written: 2,788 words, hook + 8 chapters + ending question ("Should Scotland break up the big Highland estates...?"). CHECK left: Eigg Electric 2008, Scotland 1861/1971 totals (NRS). NEXT: visuals.md (Commons glens/ruined townships/Bergen, Sentinel clear days for Scotland and Vestland), build_script from the olympic template.
- 2026-11-23: Scottish Highlands: visuals.md (Commons picks; Geograph is CC BY-SA -> excluded), geo/vestland.geojson (Hordaland + Sogn og Fjordane), Sentinel tests (spring 2025 clear; St Kilda 2023 window). build_script.py 236 shots, episode_check OK (2,790 words, ~17.7 min). Factcheck 119 rows filled (scratch fill_sh.py); narration fixes: deer forests +30 % ("nearly a third"), Bergen "biggest city", Eigg grid 2008. NEXT: storyboard.
- 2026-11-23: Scottish Highlands storyboard 45187317950 OK (16.5 min real; artifact downloaded+deleted). Fixes: chart units removed (19PEOPLE glued), two dark Culloden maps reframed to the Moray Firth. Cover done (Glencoe, EMPTIER THAN NORWAY). Full render started.
- 2026-11-23: Scottish Highlands UPLOADED: 4gZtm88kG04, private, publishAt 2026-11-30T23:00:00Z (1 Dec 02:00 TR). 16:29, frame_audit approved (33 sheets). Pin by hand: "Should Scotland break up the big Highland estates to bring people back to the glens?". Next free slot: 1 Dec 23:00 UTC. Unused candidate: Canadian Shield (PASS, docs/topic-candidates-2026-11-23.md).
- 2026-11-23: Visibility work approved by the user (all 4): tools/package.py (3 covers + title lint, Test & Compare by hand), docs/playlists.json + `yt_upload.py playlists` (4 public playlists, 29 videos), retention via API (docs/retention-2026-11-23.md, script-rules "second read"), `yt_upload.py repackage`: 20 public videos got photo covers, 14 got new Why/How titles (docs/repackage-log.md). Kansai and Northern Maine covers refused by the API (403): set by hand in Studio. Australia west coast: demand PASS, competitors.md, research.md round 1. NEXT: gate 1 outline -> user.
- 2026-11-23: Australia west coast GATE 1 APPROVED by the user, title "Why Australia's West Coast Has Only One City". research.md rounds 1-2 (R1-R27), drafts/narration.md 2,751 words (hook + 7 reasons + ending; question: second city or leave it). NEXT: visuals.md (find_media per reason: Perth, Carnarvon/Gascoyne, Shark Bay/Hamelin, Batavia/Abrolhos, Swan River, pipeline, Exmouth/Vance, Broome luggers, Port Hedland, Wittenoom, desal plants), geo regions, build_script.py modelled on scottish-highlands, episode_check, claim_log + factcheck, cover_photo.json with 2 variants + title_candidates -> package.py, add slug to playlists.json (already listed), storyboard.
- 2026-11-23: Australia west coast: visuals.md, geo regions (wa_coast, dry_coast, cyclone_coast, perth, ridge, hamersley), build_script.py 229 shots, episode_check OK (2,745 words, ~17.4 min), factcheck 151 rows (scratch fill_awc.py, 0 FIX; attributed: Swan River Colony figures via Wikipedia, FIFO, Brouwer route), covers A/B/C (8 IN 10 LIVE HERE / 13,000 KM ALMOST EMPTY / RUNNING DRY). Storyboard run 45244645695 started. NEXT: fetch + check storyboard, full render, frame_audit, ask upload slot (1 Dec 23:00 UTC), upload, Test & Compare reminder.
- 2026-11-23: Australia west coast storyboard 45244645695 OK (16.1 min real; artifact downloaded+deleted). Fixes: Dirk Hartog view (was mostly sea), chart units in titles, people-free Pilbara photos, Exmouth lighthouse, 1939 Broome cemetery, Gascoyne flood plume. 6 GIBS day-image failures on that runner (pale/pixelated backdrops on SW maps): check them in the full render audit. Full render run 45252852903 started. NEXT: fetch -Delete, frame_audit, ask slot, upload, Test & Compare reminder.
- 2026-11-23: Australia west coast full render 45252852903 (16.2 min) fetched, release+artifacts deleted, frame_audit: all 33 sheets checked; only defect the Goldfields pipeline route cut at 8:23 (route moved to the first step). Re-render run 45260599532. NEXT: fetch -Delete, frame_audit (check 8:15-8:25), --approve, ask slot (suggest 1 Dec 23:00 UTC), upload, Test & Compare reminder.
- 2026-11-24: Australia west coast UPLOADED private, publishAt 2026-12-01T23:00:00Z (user's choice): https://studio.youtube.com/video/WWbhhSVsT7Y/edit (render 45260599532, release+artifacts deleted, audit approved). Thumbnail cover_A set; added to playlist 'Why Almost Nobody Lives Here'. BY HAND: Test & Compare with cover_A/B/C, pin comment.
- 2026-11-24: Next topic: radar blocked (search quota 429); user chose CANADIAN SHIELD (slug canadian-shield, demand PASS 2026-11-23). Rival transcripts read (Beneath The Shield 40 min covers geology/Clay Belt/CPR/mining) -> competitors.md; our spine: Finland on the same kind of shield holds 5.6 M; Hudson Bay freezer, 1916 Matheson fire, Schefferville/Pine Point, Churchill rail 2017-18, James Bay/Churchill Falls. research.md round 1 + outline (~2,750 words, ~17.3 min). GATE 1 APPROVED by user. NEXT: round 2 primary sources + OWN measurement (2021 census population inside the Shield polygon; StatCan pages 403 the fetch tool), narration. Free slot: 2 Dec 23:00 UTC.
- 2026-11-24: Canadian Shield research rounds 2-3 in research.md. OWN: geo/measure_population.py (Kontur 2023 pop in Boreal+Taiga Shield ecozones: 3.37 M = 8.7 %; Mixedwood Plain 51 % on ~2 % of land; Natural Earth shield polygon rejected: contains Montreal), data/era5_normals.py (ERA5 1991-2020: Churchill -6.0 C vs Helsinki 6.0; Oulu 3.3 > Timmins 2.7). drafts/narration.md 2,700 words, hook + 7 reasons + ending (question: move to a Shield town for double pay?). NEXT: visuals.md (Commons/LAC: Matheson 1916, Haileybury 1922, Schefferville, Pine Point, Churchill rail/bears, LG-2, Churchill Falls; Sentinel tests), geo regions (shield.geojson done, clay belt, mixedwood, Hudson Bay), build_script from australia-west-coast, episode_check, claim_log + factcheck, covers.
- 2026-11-24: Canadian Shield: geo regions (AAFC ecozones/ecoregion 96: shield, mixedwood, prairie, claybelt, hudsonbay_low), Sentinel tests (2025 summer smoky at Churchill/Pine Point -> 2024-07/08), visuals.md, build_script.py 236 shots, episode_check OK (2,719 words, ~17.2 min), factcheck 141 rows (102 verified, 25 own, 14 attributed: Pine Point numbers, Schefferville peak, 1984 caribou count, Hudson Bay area), covers A/B/C (FEWER THAN 1 IN 10 / SAME LATITUDE AS HELSINKI / -26 °C IN JANUARY), playlist entry. Storyboard render started. NEXT: fetch + review storyboard, full render, frame_audit, slot 2 Dec 23:00 UTC (ask), upload.
- 2026-11-24: Canadian Shield storyboard 45357174080 OK (16.0 min real; artifact downloaded+deleted; first run failed: 'Hudson Bay' highlight -> geo/hudsonbay.geojson). All 22 sheets reviewed. Fixes: two wrong photos (Lake Superior file was the Rohweder plaque, Tony Webster file was waves), damaged 1892 Labrador prints out, threshing photo captioned twice differently, Churchill one-day date (2024-07-23) and Haileybury (2025-08-06) against seams, cloudy Churchill Falls 2024 -> 2025, mixedwood clipped to land, railway sat caption. FULL RENDER started.
- 2026-11-24 HANDOFF (start here next session): Canadian Shield (slug canadian-shield, title "Why Almost Nobody Lives on Half of Canada").
  DONE: gate 1 (user), research rounds 1-3 (research.md R1-R29), own measurements (geo/measure_population.py: 3.37 M = 8.7 % on Boreal+Taiga Shield ecozones, Mixedwood 51 % on ~2 % of land; data/era5_normals.py: Churchill -6.0 C / 214 frost days vs Helsinki 6.0 / 93; Oulu 3.3 > Timmins 2.7), narration 2,719 words, regions (geo/make_regions.py; ecozone/ecoregion shapefiles are in the old session's scratch: re-download from sis.agr.gc.ca/cansis/nsdb/ecostrat/ zone|region _shp.zip and Kontur CA gpkg from HDX if a rerun is needed), visuals.md, build_script.py 236 shots (episode_check OK), factcheck.md 139 rows 0 empty (attributed and central: Pine Point figures, Schefferville peak, 1984 caribou count, Hudson Bay area), covers A/B/C via package.py (FEWER THAN 1 IN 10 LIVE HERE / SAME LATITUDE AS HELSINKI / -26 °C IN JANUARY), playlist entry, storyboard reviewed + fixed.
  IN PROGRESS: FULL RENDER run 45360782087 (started ~09:05 UTC 24 Nov), not yet finished at handoff.
  NEXT: 1) `gh run view 45360782087` -> if success: `powershell -File tools\fetch_episode.ps1 canadian-shield -Delete`, delete the run's artifacts (gh api -X DELETE .../actions/artifacts/<id>); if failed: `--log-failed`, fix, re-render.
  2) `%USERPROFILE%\.yt-pipeline\venv\Scripts\python.exe -I tools/frame_audit.py canadian-shield`, view EVERY sheet (check especially: Oulu/Timmins chart bars finish, Churchill-Helsinki latitude line and Hudson Bay rail route draw fully, James Bay power route, dark QUE_N/JAMES maps, one-day Churchill/Haileybury views), fix + re-render if needed, then `--approve "..."` (+ `--accept-flags` for cuts/flat cards).
  3) Ask the user the upload slot (suggest 2 Dec 23:00 UTC = 3 Dec 02:00 TR), `python tools/yt_upload.py canadian-shield --publish-at 2026-12-02T23:00:00Z`.
  4) Remind: Test & Compare with cover_A/B/C (Videos\yt-pipeline\canadian-shield), pin "Would you move to a town on the Shield, with its lakes and its winters, if the job paid twice as much?". Older by-hand tasks still open: Australia west coast + Highlands Test & Compare and pins, Kansai/Northern Maine covers.
- 2026-11-24 ~11:40 UTC: render 45360782087 fetched (16:00, -14.4 LUFS, release deleted, no artifacts), frame_audit 33 sheets all viewed: NOT approved. Fixed (commit "audit fixes"): Oulu Sentinel view used 3x -> P24 now Vaasa; Caniapiscau maps (13:45-14:10) label cut at top edge -> own view CANIAP_V; frost-days chart moved onto "Churchill spends more than..." (P11: Helsinki sat 1.2 deg, aurora, -26 card, chart, Helsinki photo). episode_check OK. Accepted as is: count-ups on "about" values (3.4 M, 90 %, 3,500), dark night maps (intended), dark Schefferville/James Bay views.
  User chose upload slot 2026-12-02T23:00:00Z. NEW FULL RENDER run 45385762072 (thumbnails=false; covers already in Videos\yt-pipeline\canadian-shield). NEXT: fetch -Delete, frame_audit, check P11 (3:45-4:10), Vaasa (~8:26), Caniapiscau (~13:45, ~14:05), then --approve and `python tools/yt_upload.py canadian-shield --publish-at 2026-12-02T23:00:00Z`.
- 2026-11-24 ~12:30 UTC: Canadian Shield DONE. Render 45385762072 fetched (release deleted, no artifacts), fixes checked on sheets 08/09/17/28/29, frame_audit approved. UPLOADED iSSzUGINFfI, private, publishAt 2026-12-02T23:00:00Z (3 Dec 02:00 TR), thumbnail cover.jpg (A), added to playlist 'Why Almost Nobody Lives Here'. By hand (user): Test & Compare with cover_A/B/C (Videos\yt-pipeline\canadian-shield), pin "Would you move to a town on the Shield, with its lakes and its winters, if the job paid twice as much?" after it goes public. Older by-hand tasks still open: Australia west coast + Highlands Test & Compare and pins, Kansai/Northern Maine covers. Next free slot: 3 Dec 23:00 UTC; next topic not chosen.
- 2026-11-24: Next topic: radar 2026-11-24 + demand checks (docs/topic-candidates-2026-11-24.md). User chose URUGUAY (slug uruguay-empty, title "Why Uruguay Has More Cows Than People"). Rival transcripts (Tom Garrison 442x, Retirement Unlocked 116x) -> competitors.md: both give ~5 sentences of "why" then retiree content. research.md round 1 (R1-R13) + gate-1 outline (2,750 words, ~17.3 min; hook + 6 reasons + ending; own measurements M1 Kontur where Uruguayans live, M2 Rio Grande do Sul north vs Campanha, M3 cows per person by department). NEXT: gate 1 approval by the user, then round 2 primary sources.
- 2026-11-24: Uruguay GATE 1 APPROVED (user). Own measurement geo/measure_population.py (Kontur 2023): 49.3 % within 30 km of central Montevideo, half on 0.14 % of land, outside six coastal departments 6.9/km2; Rio Grande do Sul Sudoeste (Campanha) 10.9/km2 vs Nordeste (old colonies) 47. research.md rounds 2-3 (R14-R29). drafts/narration.md 2,658 words (hook + 6 reasons + ending; question: trade a city flat for the quiet interior?). NEXT: visuals.md (Commons: estancias, gauchos, Fray Bentos, Cerro, Montevideo port/Rambla, Colonia, Agraciada, Masoller, Paso Severino; Sentinel tests), geo regions (Uruguay, coastal 6 departments, RS Campanha/Nordeste, Banda Oriental), build_script, episode_check, claim_log + factcheck, covers.
- 2026-11-26: Uruguay (uruguay-empty): visuals.md (CdF glass negatives + 1910/1925 book scans; new `File:...#crop=l,t,r,b` in pipeline/commons.fetch cuts their frames/captions), geo/make_regions.py (coast6, interior, mvd30, england, IBGE rs_sudoeste/rs_nordeste), Sentinel tests (2024-12-15/2025-02-28 clear everywhere), build_script.py 265 shots, episode_check OK (2,654 words, ~16.9 min est.), factcheck 198 rows (167 verified, 19 attributed, 12 own, 0 FIX; scratch fill_uy.py); narration P8 "duchy" softened to "thousands of hectares". Covers A/B/C (11.8 M COWS 3.5 M PEOPLE / HALF LIVE RIGHT HERE / 3 COWS PER PERSON). STORYBOARD run 45879842710 started. NEXT: fetch + review sheets, full render, frame_audit, ask upload slot (next free: 3 Dec 23:00 UTC), upload.
- 2026-11-26: Uruguay storyboard 45882204609 OK (16.6 min real; artifact downloaded+deleted; first run 45879842710 failed: siege plan soft after upscale -> Montevideo sat). All 23 sheets reviewed. Fixes: 30 km ring on the SCOAST view (was a dot), Colonia photo, rail lines get time to draw before the wagon photo, dark cattle photo out (Molles, La Tablada), RS regions map held longer, Paso de los Toros map given the Uruguay fill. FULL RENDER started (thumbnails=false; covers already in Videos\yt-pipeline\uruguay-empty). NEXT: fetch -Delete, frame_audit, upload. User chose slot 2026-12-03T23:00:00Z.
- 2026-11-26: Uruguay full render 45887336469 (16:38, release deleted) audited, all 34 sheets viewed: NOT approved. Fixed: Ponsonby map (P9) drifted to Africa through the automatic push-in -> "British trade" arrow London->River Plate keeps the frame; Fray Bentos 1907 panorama and Salto 1919 were mostly sky -> tighter top crops. Accepted: count-ups (0.08 %, 6.0 M, 42 %, 230,139 ... settle on the right values), card-to-photo brightness "flash" flags, soft flags on dark maps/cards. + Ponsonby stat card (map hold). RE-RENDER run 45893693452. NEXT: fetch -Delete, frame_audit (check 4:20-4:35, 2:24, 9:34), --approve, upload --publish-at 2026-12-03T23:00:00Z.
- 2026-11-27: Uruguay DONE. Re-render 45893693452 fetched (release deleted), three fixes checked (sheets 05, 09, 10, 20), frame_audit approved. UPLOADED 3gYIJQgTDrM, private, publishAt 2026-12-03T23:00:00Z (4 Dec 02:00 TR), thumbnail cover.jpg (A: 11.8 M COWS / 3.5 M PEOPLE), added to playlist 'Why Almost Nobody Lives Here' (docs/playlists.json). By hand (user): Test & Compare with cover_A/B/C (Videos\yt-pipeline\uruguay-empty), pin "Would you trade a city flat for a house in Uruguay's quiet interior, with more cows than neighbours?" after it goes public. Next free slot: 4 Dec 23:00 UTC. Pipeline gain: commons.fetch "#crop=l,t,r,b" for glass negatives / book scans.
- 2026-11-27: Next topic: radar 2026-11-27 + demand checks (docs/topic-candidates-2026-11-27.md; Wyoming, Florida Keys, Skeleton Coast, Karoo PASS; Kazakhstan, Atacama FAIL). User chose WYOMING (slug wyoming-empty, "Why Almost Nobody Lives in Wyoming", slot 4 Dec 23:00 UTC). Rival transcripts (RealLifeLore, Pin & Ponder + 3) -> competitors.md; our room: Johnson County War, corner-crossing case (SCOTUS denied 20 Oct 2025), Teapot Dome, Gillette Syndrome, Harvard 2/3 leave, wind + Natrium. research.md round 1 (R1-R20) + gate-1 outline (2,750 words, ~17.3 min). NEXT: gate 1 approval, then round 2 primary sources + M1 (people within 20 km of the UP line).
- 2026-11-27: Channel check (API + Studio): docs/channel-analysis-2026-11-27.md. CTR flat at 1.9 %, 0 % returning viewers, place-name titles get the best CTR.
- 2026-11-27: Skills installed (not committed, like the others): youtube-agent-skill's missing 9 (yt-audit, yt-chapters, yt-comment, yt-edit, yt-plan, yt-script, yt-seo, yt-shorts, yt-viral) and AgriciDaniel/claude-youtube (.claude/skills/youtube); all read-only, nothing publishes. Calibration: yt-script's hookscore does not track views/subs in our niche (Spearman 0.06, 19 rival long videos) -> tools/hook_check.py, a checklist of our own hook rules (also no predictor: hook text does not explain views; packaging does). ~/.claude/youtube/voice.md updated for the skills. Wyoming narration v1 written with the skills' shape (hooks scored, forward hooks, re-hook, explicit payoff): drafts/narration.md, 2,603 words (~16.4 min) + M1 line, 15 [CHECK] marks to source in round 2.
- 2026-11-27: Wyoming round 2: all 15 [CHECK] marks sourced (research.md R21-R37). Fixes from the sources: jury deliberated under 2 h (not 3), ruts "five feet", precipitation "about 13 in, basins under 10", Benton ~3,000 (newspaper dropped), UP diesel -> Hanna mines shut 1954, last Rock Springs mine 1962; Teton County 97 % public, BEA #1 per-capita income; NARM 65 Mt with ~1,125 workers; wind farm 114 / Natrium ~250 permanent jobs; Colorado 6.01 M. M1 measured (geo/measure_rail.py, 2020 census block groups): 35 % of Wyomingites live within 20 km of the 1868 line, on 10 % of the land; "holds the state together" line dropped as an overstatement. Narration 2,677 words (~16.8 min, episode_check OK). NEXT: visuals.md + geo regions, build_script.py.
- 2026-11-27: Wyoming build: visuals.md (74 licence-checked picks, 7 soft ones dropped), geo/make_regions.py (BLM SMA federal land 47.0 %, Teton County 91.9 % -> narration "more than nine-tenths", not the secondary 97 %; UK at true size on Wyoming; 1868 line + 20 km band; illustrative Elk Mountain checkerboard), Sentinel tests (summer 2025 clear; Laramie 2024), build_script.py 263 shots, episode_check OK (2,674 words, ~17.1 min est.), factcheck 172 rows, 0 FIX (scratch wyfill.py). Narration fixes: "emptiest state" -> "fewer people than any other state" (Alaska is emptier), Denver metro "about three million", the 10th Circuit ruling "covers corners in six western states". Covers A/B/C (BIGGER THAN BRITAIN 588K PEOPLE / WHY IS IT SO EMPTY? / 4,000 TO 58). NEXT: storyboard run, review sheets, full render, frame_audit, upload for 4 Dec 23:00 UTC.
- 2026-11-27: Wyoming storyboard 45962223975 OK (16.7 min real; artifact downloaded + deleted; runs 45958053624 / 45959908962 failed on soft upscales: Invaders.gif, TA Ranch plan, Cowboy1902 -> replaced by maps/sat/stat). All 26 sheets reviewed; fixes: arrow labels off (THREE, posse, cavalry), elk photo under the 1886-87 cattle line -> stat card, cloudy Cheyenne sat -> Fort Sanders 1868 photo, hazy Jackson Hole -> 2024 window, Front Range view widened. FULL RENDER next (thumbnails=false; covers in Videos\yt-pipeline\wyoming-empty).
- 2026-11-27: Wyoming full render 45965790426 (16:42, release deleted) audited, all 34 sheets viewed: NOT approved. Fixed: P15 town labels doubled ("Rawlins Rawlins": step places must list only the new place), card run 5:30-5:50 broken up (sat Elk Mountain wide + BLM map), Casper courthouse hold 7 s (+ Casper sat), ending Jeffrey City view tightened so the street grid shows. Accepted: count-ups, card/photo flash flags, soft flags on cards and transitions. RE-RENDER next.
- 2026-11-27: Wyoming DONE. Re-render 45973283618 fetched (release deleted), fixes checked (sheets 08, 12, 29, 32), frame_audit approved (flags accepted: card/photo flashes, soft cross-fades). UPLOADED hXposmDIvsI, private, publishAt 2026-12-04T23:00:00Z (5 Dec 02:00 TR), thumbnail cover.jpg (A: BIGGER THAN BRITAIN 588K PEOPLE), playlist 'Why Almost Nobody Lives Here' (docs/playlists.json video_ids now also has uruguay-empty + wyoming-empty). By hand (user): Test & Compare with cover_A/B/C (Videos\yt-pipeline\wyoming-empty); pin "Would you take that much space, if the nearest city were three hours away?" after it goes public. Next free slot: 5 Dec 23:00 UTC.
- 2026-11-27: Next topic (5 Dec 23:00 UTC): user chose FLORIDA KEYS (slug florida-keys). Demand check rerun PASS (6 at 3x);
  topic_radar --check now prints video ids. Rival transcripts (Leonard Sinclair 8.5x, Forgotten Road 8.1x, Geography Docs
  6.3x + 4) -> competitors.md: railroad/1935/geology/Key West history are crowded; our room: the 1942 Navy water pipe,
  the one-road door (1982 roadblock / Conch Republic, 24-hour evacuation rule behind the permit cap), Irma, the bill to
  keep the road. research.md round 1 (R1-R14) + gate-1 outline (~2,750 words, ~17.3 min). NEXT: gate 1 (title choice),
  then round 2 primary sources + M1-M3.
- 2026-11-27: Florida Keys GATE 1 APPROVED by the user, title "Why the Florida Keys Hang on a Single Road". Round 2
  sources (R2-R18) + own measurements M1 sea level (Key West +11.6 in since 1913-22; 6.4 mm/yr since 1996), M2 land
  height (81 % of land under 3 ft, 1,500 EPQS points), M3 people near US 1 (49 % within 0.25 mi, 93 % within 1 mi).
  drafts/narration.md v1: 2,715 words, hook 6/6 on hook_check (5 options in drafts/hooks.txt), no open CHECK.
  NEXT: visuals.md (find_media per reason), geo regions, build_script.py from the wyoming-empty template.
- 2026-11-27: Florida Keys build: geo/make_regions.py (islands from 2020 census land blocks minus TIGER water),
  build_script.py from the wyoming-empty template (256 shots: 124 map, 90 photo, 38 stat, 4 chart; 17.5 min est.),
  episode_check "OK, ready to render" after swapping 27 soft archive scans; factcheck.md 194 claims, 0 FIX (scratch
  fkfill.py); visuals.md; cover_photo.json A/B/C (package.py); playlists.json: added to "Sinking Cities and Vanishing
  Coasts". NEXT: storyboard render, look at it, full render, frame audit, upload for 5 Dec 23:00 UTC.
- 2026-11-27: Florida Keys storyboard 46017899787 OK (16.3 min real; artifact downloaded + deleted). All 25 sheets reviewed.
  Fixes: region labels (file names showed as "UPPER_MID"/"DADE_SOUTH" -> readable names), Florida City box removed,
  smoky Florida City Sentinel views -> 2024-11-15/2025-01-31 window, Windley Key view moved onto the island, shipping
  arrow through the Straits, 49 % card held longer, Key Haven flood photo out (it was a storm, the line is about
  no-storm floods). factcheck regenerated, 0 FIX. FULL RENDER next.
- 2026-11-27: Florida Keys render 46023882866 (16.3 min) fetched -Delete (release + artifacts deleted); frame_audit: all
  33 sheets reviewed, approved. UPLOADED n2rTnSIlBmg, private, publishAt 2026-12-05T23:00:00Z (6 Dec 02:00 TR), cover A
  ("ONE ROAD IN OR OUT"), added to "Sinking Cities and Vanishing Coasts". By hand (user): Test & Compare with
  cover_A/B/C (Videos\yt-pipeline\florida-keys); pin "Would you keep paying to hold a road above a rising sea, or
  should the Keys one day go back to boats?" after it goes public. Next free slot: 6 Dec 23:00 UTC.
- 2026-11-27: Next topic (6 Dec 23:00 UTC): user chose SKELETON COAST (slug skeleton-coast). Demand PASS (15 at 3x).
  Rivals read (Geography By Geoff 3.9 M covers climate/diamonds/Kolmanskop) -> competitors.md; our room: Walvis Bay
  British until 1994, Swakopmund Mole, Dunedin Star 1942, uranium + desalination, Oranjemund 2017, green hydrogen,
  own measurements. research.md round 1 + gate-1 outline. GATE 1 APPROVED (title "Why Almost Nobody Lives on Namibia's Skeleton Coast"). M1-M2 done (7.3 % of Namibians within 50 km of the sea; 481 km empty stretch). NEXT: rest of round 2 (see research.md), M3 rainfall, narration, then the Florida Keys pipeline steps.
- 2026-11-27: Skeleton Coast narration v1 done: drafts/narration.md, 2,514 words (~15.1 min at Florida's real pace
  2.78 w/s), no open CHECK (header only). research.md R1-R20 + M1/M2 (7.3 % of Namibians within 50 km of the sea;
  481 km and 347 km empty stretches). NEXT: hook_check on P0-P2, geo/make_regions.py (coast red, Sperrgebiet / Tsau
  //Khaeb, Skeleton Coast NP, Walvis Bay enclave, empty stretches), Sentinel tests (southern summer clear window, e.g.
  2024-12-01/2025-03-31), visuals (wpimg/catlist: Kolmanskop, Swakopmund, Luderitz, Cape Cross, Walvis Bay, Dunedin
  Star, Eduard Bohlen, Zeila, Ventura, lions, seals), build_script.py from episodes/florida-keys, episode_check,
  claim_log + fill, covers, storyboard, render, audit, upload 6 Dec 23:00 UTC.
- 2026-11-27: [superseded below] Skeleton Coast build_script.py v1 (181 shots, est. 16.2 min), regions done (geo/make_regions.py, OSM parks
  saved in scratch osm_na), visuals.md pool. episode_check NOT yet OK: ~33 holds > 6.5 s (need ~40 more shots; target
  ~240 shots like Florida), repeats (Walvis Bay photos, Skeleton Coast photo, dunes, Bohlen, Kolmanskop 1, fog, Brandung;
  AFR view 4x; port sat 14.48,-22.95 4x), soft: Cape Cross seals confrontation, Frederiks contract, 1885 map, railway
  route map, Ventura NH 94917 -> replace; run episode_check with PYTHONIOENCODING=utf-8 (Czech file name of the Mole
  photo broke the charmap print). NEXT: fix (more Sentinel views from sksat list + Kolmanskop/Lüderitz photos), recheck,
  claim_log + fill, covers (cover_photo.json), playlists.json ("Why Almost Nobody Lives Here"), storyboard.
- 2026-11-27: Skeleton Coast build fixed: 214 shots (103 map, 69 photo, 39 stat, 3 chart), episode_check "OK, ready
  to render" (run with PYTHONIOENCODING=utf-8). claim_log written (factcheck.md). NEXT: fill factcheck Source/Status
  (scratch fkfill.py pattern -> skfill.py with Skeleton rules from research.md R1-R20, M1-M2), cover_photo.json
  (A: dune coast "EMPTY COAST / 7 % LIVE HERE", B: Eduard Bohlen "WHY SO EMPTY?", C: Kolmanskop), package.py,
  playlists.json add to "Why Almost Nobody Lives Here", storyboard render, review, full render, audit, upload 6 Dec 23:00 UTC.
- 2026-11-27: Skeleton Coast factcheck 133 claims, 0 FIX (scratch skfill.py); covers A "WHY IS IT SO EMPTY?" (Eduard
  Bohlen), B "1,300 KM ALMOST EMPTY", C "LEFT TO THE SAND" (Kolmanskop); added to playlist "Why Almost Nobody Lives
  Here". STORYBOARD render started. NEXT: fetch artifact (gh run download -n skeleton-coast-storyboard, delete it),
  review 20+ sheets, fix, full render, fetch_episode -Delete, frame_audit, upload --publish-at 2026-12-06T23:00:00Z.
- 2026-11-27: Skeleton Coast storyboard run 46043465459 finished (see conclusion); NEXT after /compact: gh run download 46043465459 -n skeleton-coast-storyboard to scratch, delete the artifact, review sheets.
- 2026-11-27 Skeleton Coast storyboard reviewed (21 sheets). Fixed: mislabelled port photo ("Sandwich Harbour" -> own Sentinel view of Sandwich Harbour; second use relabelled "Walvis Bay's port from the air"), dark surf view re-centred, cloudy Oranjemund -> 2025-10/2026-03 window. episode_check OK (~16.2 min), factcheck 0 FIX. Full render run 46053265393 started. NEXT: fetch_episode.ps1 skeleton-coast -Delete, frame_audit, upload --publish-at 2026-12-06T23:00:00Z.
- 2026-11-27 Skeleton Coast DONE: render 46053265393 (15.9 min), release + artifacts deleted, frame audit 32 sheets approved, uploaded private A9ClOEqdqVE, publishAt 2026-12-06T23:00Z, added to "Why Almost Nobody Lives Here". User to do: Test & Compare covers (cover_A/B/C in Videos\yt-pipeline\skeleton-coast), pin comment after it goes public. Next free slot: 7 Dec 23:00 UTC.
- 2026-11-28: Next topic (7 Dec 23:00 UTC): user chose NORTHERN IDAHO (slug northern-idaho). Demand PASS (Idaho 7 at 3x; GeoLex Northern Idaho 403 K, 6.2x). Rivals read -> competitors.md; research.md round 1 (R1-R13) + gate-1 outline (~2,750 words, ~17.3 min). GATE 1 APPROVED 2026-11-28 (title "Why Almost Nobody Lives in Northern Idaho", 6 reasons). NEXT: round 2 [CHECK]s, M1-M3, narration.
- 2026-11-28: Northern Idaho narration v3 done: drafts/narration.md, 2,706 words (~16.2 min real pace), hook 5/6. research.md round 2 (R14-R23, M1 census counts, M3 OSRM drive). NEXT: geo/make_regions.py (10 north counties red, Idaho County, Kootenai, Silver Valley, wildernesses, national forests, 1863/1864 territory maps, Salmon River line), Sentinel tests (northern summer window e.g. 2025-07-01/2025-09-15; avoid smoke), visuals.md (Commons: Wallace, 1910 fire, Pulaski tunnel, Lewiston capitol, Bunker Hill, Sunshine memorial, White Bird grade, Farragut, Lochsa, Hells Canyon, Potlatch mill), build_script.py from skeleton-coast, episode_check, claim_log + fill, covers, playlist, storyboard, render, audit, upload 7 Dec 23:00 UTC.
- 2026-11-28: Northern Idaho build: geo/make_regions.py (USFS wildernesses + forests, census counties, Salmon line), build_script.py 243 shots, episode_check OK (~17.0 min est.), factcheck 192 claims 0 FIX (fill_factcheck.py), covers A/B Lochsa, C Kellogg drone (package.py), playlist 'Why Almost Nobody Lives Here'. STORYBOARD render next; then review, full render, fetch_episode -Delete, frame_audit, upload --publish-at 2026-12-07T23:00:00Z.
- 2026-11-28: Northern Idaho storyboard run 46144143885 started; NEXT: gh run download 46144143885 -n northern-idaho-storyboard to scratch, delete the artifact, review sheets.
- 2026-11-28: Northern Idaho storyboard 46144143885 reviewed (22 sheets, ~16.7 min; artifact deleted). Fixes: 13 dark place-only maps got painted regions (new county layers clearwater_co / nezperce_co / latah), Hells Canyon map -> Sentinel view, border label without count-up number, US 95 route held longer, one caption. episode_check OK, factcheck 0 FIX. FULL RENDER next.
- 2026-11-28: Northern Idaho render 46147577189 (16.7 min) fetched -Delete; frame audit 34 sheets: fixed cut-off Kellogg chart title (-> stat card -39 %), '10 AM' count-up showing '9 AM' (-> TEN A.M.), dark Spokane map at 3:02 (Kootenai painted). Re-render 2 started; NEXT: fetch -Delete, audit, approve, upload --publish-at 2026-12-07T23:00:00Z.
- 2026-11-28 Northern Idaho DONE: re-render 46151023629 (16.7 min), release deleted, audit approved (fixes re-checked), uploaded private Fx0_dqEPbPw, publishAt 2026-12-07T23:00Z (8 Dec 02:00 TR), playlist 'Why Almost Nobody Lives Here'. User to do: Test & Compare cover_A/B/C (Videos\yt-pipeline\northern-idaho), pin 'If you lived in North Idaho, would you rather be governed from Boise, or from Olympia in Washington?' after it goes public. Next free slot: 8 Dec 23:00 UTC; next episode uses docs/hook-guide.md + voice A/B.
- 2026-11-28: Next topic (8 Dec 23:00 UTC): user chose EASTERN OREGON (slug eastern-oregon). Demand PASS (5 at 3x: Walter Collins 'The Other Oregon' 61x, Robert Hicks 'EMPTY OREGON' 33.6x). Uses docs/hook-guide.md (hook: 1984 Rajneeshee salmonella attack in The Dalles; live: Greater Idaho votes) + voice A/B on the first minute. NEXT: rival transcripts -> competitors.md, research round 1, gate-1 outline.
- 2026-11-28: Eastern Oregon: competitors.md (4 rivals read), research.md round 1 (R1-R13) + M1 (69.3 % of land, 13.4 % of people; 8.8 % without Bend), hooks.txt 5 openings scored (winner: 1984 salad-bar attack). GATE 1 APPROVED 2026-11-28 (title "Why Almost Nobody Lives in Eastern Oregon", 6 reasons). NEXT: round 2 [CHECK]s, M2, narration (hook per hook-guide), voice A/B of the first minute.
- 2026-11-28: Eastern Oregon narration v1: drafts/narration.md, 2,645 words (~16.6 min est.), hook_check 6/6 on P0-P2, research.md round 2 (R14-R20). drafts/voice_ab.md = first-minute text for the ElevenLabs listening test (user). NEXT: geo/make_regions.py (east 18 counties red, west alt, Willamette 10, SE 3 counties, Harney, Wasco, 13 Greater Idaho counties, federal land?, Harney Basin, Lower Umatilla GWMA, Oregon Trail line, Barlow Road), Sentinel tests (summer 2025 window), visuals (Commons: The Dalles, Rajneeshpuram, Fort Rock, homestead cabins, Hines mill, Malheur refuge, Alvord, Steens, Wallowa, trail ruts, Bend), build_script.py from northern-idaho, episode_check, claim_log + fill, covers, playlist, storyboard (pace_samples on = Kokoro A sample), render, audit, upload 8 Dec 23:00 UTC.
- 2026-11-28: Eastern Oregon build: geo/make_regions.py, Sentinel tests (scratch eosat.py, window 2025-06-15/2025-09-10), photo pool (scratch eoph/), build_script.py 261 shots, episode_check OK (~16.9 min est.). User skipped the ElevenLabs A/B for now. NEXT: claim_log + fill factcheck, covers (cover_photo.json), playlist, storyboard, render, audit, upload --publish-at 2026-12-08T23:00:00Z.
- 2026-11-28: User wants a SECOND channel (to raise earning chances) modelled on Paper Billions (stick-figure animated business/finance explainers, ~14-15 min, 28.3K subs, 1.2-1.4 M views per hit). Ink & Orbit continues. Under discussion: niche, name, stick-figure renderer (not built yet).
- 2026-11-28: Eastern Oregon factcheck 177 claims 0 unmatched (fill_factcheck.py), hook fix 'three years old', covers A Alvord 'WHY IS IT SO EMPTY?', B Fort Rock homestead '1 IN 8 LIVE HERE', C Steens/Alvord 'THEY VOTED TO LEAVE', playlist added. STORYBOARD run 46188055519 started; NEXT: gh run download 46188055519 -n eastern-oregon-storyboard to scratch, delete the artifact, review sheets, full render, audit, upload --publish-at 2026-12-08T23:00:00Z.
- 2026-11-28: Eastern Oregon storyboard 46188055519 reviewed (23 sheets, ~16.8 min; artifact deleted). Fixes: region labels (EASTERN OREGON, 13 COUNTIES ...), wrong-caption gold-mine photo, soft close Sentinel views (Flagstaff, Auburn), snowy 'Blue Mountains' photo -> Sentinel, Fort Rock pivots under 'Willamette' -> Willamette view, DC label placed at arrow end, Netherlands festival photo under 'homeless people' -> ~4,000 card, postcard under 'laboratory' -> ranch view, 1977 topo map -> Sentinel. episode_check OK, factcheck 178 / 0 unmatched. FULL RENDER next.
- 2026-11-28: Eastern Oregon FULL RENDER run 46190588201 started; NEXT: powershell -File tools/fetch_episode.ps1 eastern-oregon -Delete, frame_audit, upload --publish-at 2026-12-08T23:00:00Z.
- 2026-11-29: Eastern Oregon render 46190588201 fetched (release deleted); frame audit sheets 1-24 reviewed OK (count-ups and crossfades only). NEXT: sheets 25-34, --approve, upload --publish-at 2026-12-08T23:00:00Z. Parallel: second channel project C:\projeler\hundred-days (skill installed, .venv, ffmpeg via winget, model + kokoro installing); first episode gold-rush-1849 script.txt 1,460 words approved; voice = Kokoro, a different voice from Ink & Orbit.
- 2026-11-29 Eastern Oregon DONE: render 46190588201 (16.8 min), audit 34 sheets approved, uploaded private SLezbWJOSdw, publishAt 2026-12-08T23:00Z (9 Dec 02:00 TR), playlist 'Why Almost Nobody Lives Here'. User to do: Test & Compare cover_A/B/C (Videos\yt-pipeline\eastern-oregon), pin 'If you lived in eastern Oregon, would you rather stay in Oregon, or move the border and join Idaho?' after it goes public. Next free slot: 9 Dec 23:00 UTC.
- 2026-11-29: USER PAUSES Ink & Orbit after the scheduled uploads (last one: Eastern Oregon, 8 Dec 23:00 UTC). Do not propose new Ink & Orbit topics until the user resumes; focus is the second channel (C:\projeler\hundred-days, see its NOTES.md).
- 2026-12-03: Channel check (API + Studio in Chrome, read-only; user changes nothing on the channel for now). 28 d: 3.6K views,
  45.5 h, 772 subs (+1), 100 % new viewers. CTR 1.96 % (28 Oct-26 Nov) -> 1.47 % since 27 Nov; each new video gets one push
  (300-1,700 impressions) then old videos get almost none; Canadian Shield 1 view in its first 19 h. Studio confirms 6 videos
  scheduled 4-9 Dec (TR): Uruguay, Wyoming, Florida Keys, Namibia, N Idaho, E Oregon. Snapshot in memory channel-analysis-2026-12-03.
- 2026-12-03: Hooks. Retention read: most loss is 0:30 -> 1:00 (Olympic 70 % -> 30 %), not in the first 30 s. docs/hook-guide.md
  rules 9-14 (sentence one pays the title/cover, no background block after the question, 2nd open loop before 1:00, pictures
  every 2-4 s, USER PICKS the opening from 3-5 options before narration, measure every video). New command
  `python tools/yt_analytics.py early` (15 s / 30 s / 1:00 / 2:00 for uploads with 20+ views). Commit eb91113.
  NEXT (when the user resumes Ink & Orbit): after 9 Dec compare N Idaho (old scale-fact opening) vs E Oregon (guide opening)
  with `early`; packaging (titles with the place name, covers) before new topics. Ink & Orbit still paused.
- 2026-12-06: ElevenLabs Voice Design run (tools/eleven_design.py make): 15 previews on the Texas hook in build/voice-design
  (ses1-5 + extra/ses1b..ses5c, ids in voices.json), 910 credits spent, 130,090 left. Pace 143-176 w/min -> projected
  Texas length 20:07-16:28 (ses3 143 w/min is over 19:48 unless sped up). NEXT: user listens and picks; `eleven_design.py
  save sesN --name ...`; `eleven_voice.py sample texas-panhandle --voice <id>`; user OKs text; full read.
- 2026-12-06: Narrator is MALE only (user). tools/eleven_design.py: 5 male descriptions, --model v2/v3/v4 (default
  v4 = eleven_ttv_v4). v4 run -> build/voice-design/v4 (15 previews, 910 credits; 127,815 left). Paces 152-180 w/min,
  Texas projection 16:09-18:59 (ses4b just under 16:12). Old v2 set (2 female) kept in build/voice-design but not offered.
  NEXT: user picks; save sesN --model v4 --name ...; sample texas-panhandle with eleven_v4 (eleven_voice.py needs a model flag).
- 2026-12-06: Credit check: the "spent 910" print was early; the balance settles later. Each design run really costs
  5 x 455 = 2,275 credits (one text charge per description); both runs = 4,550 used, 126,450 left. Nothing else used the
  account. User leans to v4 ses4.
- 2026-12-06: CHANNEL VOICE chosen by the user: v4 Voice Design ses4 (young, energetic male), saved as "Ink & Orbit
  Narrator" voice_id UT7AugYlxWsVdrgk7TZr. tools/eleven_voice.py: --model (default eleven_v4), voice defaults to the
  channel voice, pace.json records model and full reuses it. Texas hook sample (8 paras, 823 chars) on eleven_v4:
  162 words/min -> projected 17:49, OK (v4 accepts previous_text + with-timestamps). Sample:
  build/eleven/texas-panhandle/sample_UT7AugYlxWsVdrgk7TZr_1.0.wav. NEXT: user listens; user OKs the text; full --yes.
- 2026-12-06: Texas narration DONE on ElevenLabs (eleven_v4, Ink & Orbit Narrator): 93/93 paragraphs ok, 0 missing/stale,
  1,015 s of speech -> video ~17:35; word alignment matches the text in every paragraph; FLAC 28 MB in voice/.
  Credits: 15,339 charged (balance settles late; 119,787 shown right after). Proposed to the user: Skeleton Coast tonight
  (Sunday in US/UK), N Idaho/E Oregon stay, Texas = Sunday 13 Dec 23:00 UTC (channel description says every Sunday).
  NEXT: user confirms date; storyboard render, review, full render, frame audit, cover, upload --publish-at 2026-12-13T23:00:00Z.
- 2026-12-06: Skills (user approved all): new eleven-voice, rival-tracker (+ tools/rival_tracker.py, docs/rivals.json,
  first report docs/rival-report-2026-12-06.md), community-post. All installed skills committed (.agents/skills real
  copies, .claude/skills; absolute symlinks and remotion-best-practices (no upstream licence) ignored, restorable from
  skills-lock.json). Texas listening file build/eleven/texas-panhandle/texas_full_listen.mp3 (17:33).
  Rival note: Coordinate X "Why Almost NOBODY Lives On Texas' Panhandle" 320 k in 17 days (243x its median) -> our
  Texas angle (the capitol trade) must stay distinct in title and cover.
- 2026-12-06: User rules: (1) the channel voice is always Ink & Orbit Narrator; no paid sample/pace test any more:
  tools/eleven_voice.py projects length from docs/voice-pace.json (Texas real read: 165 w/min; projection 17:34 vs
  real 17:35) and reads each chapter in ONE call, cut into paragraph clips in the pauses (--by chapter, default;
  tested on 3 short paragraphs: all cuts in silence). (2) Community posts: Claude publishes them via Chrome (no API
  for posts); skill community-post updated.
- 2026-12-06: User: narration ONE PARAGRAPH PER CALL (chapter-per-call removed), joins must sound like one take.
  tools/eleven_voice.py: request stitching (previous_request_ids from the "request-id" header, <2 h), seams
  (joins vs the voice's own sentence breaks), listen. pipeline/voice_join.py shapes every paragraph at render
  (joins 0.64-0.84 s instead of 0.38-1.30, level matched, end bursts cut). Texas: 5 joins beyond the sentence-break
  95th pct (2:50, 3:19, 6:58, 10:53, 16:17 in build/eleven/texas-panhandle/texas-panhandle_full_listen.mp3, 17:19).
  Channel pace 167 w/min. Render runs with photo_errors collected in one pass.
- 2026-12-06 23:20 TR: Texas storyboard run 47695427403 (retry after the soft Remington photo -> Quivira map).
  Joins approved by the user ("geçişler iyi"). Covers drafted (cover_photo.json A capitol / B XIT / C Spearman).
  NEXT: gh run download 47695427403 -n texas-panhandle-storyboard to scratch, delete the artifact, review sheets,
  fix, full render, fetch_episode.ps1 texas-panhandle -Delete, frame_audit, then TELL THE USER (wants to watch the
  video before upload), upload private, schedule --publish-at 2026-12-13T23:00:00Z.
- 2026-12-06 23:50 TR: storyboard 47695427403 failed at mc07p05s02: Landsat 1986-08-17 compare image (scene exists on Planetary
  Computer, LT05 031035 0 % cloud -> network hiccup). maps._compare_images now retries 3x with a pause and puts the real error in
  the message. Storyboard re-run.
- 2026-12-07 00:00 TR: re-run 47699500086 failed again at the same compare: KeyError 'token' = Planetary Computer's SAS API
  refuses GitHub runners (the PC gets tokens). landsat.py: token retries honour the wait the API asks for; a committed store
  assets/landsat/ (made on the PC with tools/landsat_fetch.py, exact command printed when a runner download fails) is
  looked up first. Texas Dallam 1986-08-17 / 2024-08-17 pair stored (checked: clean, cloud-free). Storyboard re-run.
- 2026-12-07 00:45 TR: user asked for skipped course items; approved all 4 gap fixes before Texas goes live (memory
  texas-prelaunch-adds). Done: Texas covers on template C (place box + NA locator; A text 124 so it clears the inset);
  tools/rival_grid.py (our covers 3rd among real search results; Texas covers all stand apart); signature sound: user
  chose tools/sting_lab.py candidate 1 "orbit chime" -> sfx.sound("sting"), timeline.brand_sting() puts its first bell
  on the first "Ink & Orbit" of the hook (Texas ~1:00). NEXT: logo corner mock (2 options), channel showcase texts,
  4K + mix test, polls.
- 2026-12-07 01:20 TR: storyboard 47700974734: Landsat pair now from assets/landsat (fix works), but 2 photos refused as
  soft after upscale: Llano Estacado 1900 (c02p02) -> our clipping card with Castañeda's verbatim line (Winship 1896,
  Gutenberg 50448 ch. 21, factcheck row 18); Isa-tai portrait (only a 725-px scan exists) -> the Native Adobe Walls drawing
  moved from P16 to P16b (no repeat). Channel keywords 16 -> 3 done in Studio (API-verified); shelf drag failed in
  Chrome (2 tries), viewers already see the NA shelf 3rd (empty shelves hidden). Storyboard re-run.
- 2026-12-07 01:50 TR: storyboard run 47704091079 running (after the 2 photo fixes). Community drafts (NOT posted, user OK
  needed): episodes/{skeleton-coast,northern-idaho,eastern-oregon,texas-panhandle}/community.md (link posts 23:30 UTC on
  release days, E Oregon poll 10 Dec, Texas teaser poll 12 Dec). tools/upscale_4k.py (CPU Lanczos -> hevc_nvenc ~21-40 Mbps,
  1.4x realtime; audit/upscale.json lets yt_upload accept the 4K file of the audited render). NEXT: storyboard review,
  full render, fetch_episode -Delete, frame_audit, logo corner mock (2 options for the user), mix check
  (sound_measure.json), upscale_4k, then TELL THE USER the video path (they watch before upload; nothing uploaded).

## 2026-12-07 ~02:00 TR - channel check + Texas storyboard fixes
- Channel check (user asked, Chrome + API): banner v3 uploaded via API (text centred, every dot whole on desktop and
  phone, Texas dot), description "in under 20 minutes" (API), header "YouTube" sub_confirmation link removed and
  Northern Maine set as channel trailer (Studio via Chrome; swap to Texas on 14 Dec). Watermark = new NA logo, whole
  video, bottom right (relevant for the logo-corner choice). Contact email left empty.
- Storyboard 47704091079 reviewed in full. Fixed: Palo Duro photo camera date stamp (new Shot.photo_crop, credit says
  "cropped"); clouds in the wide Palo Duro sat (2024-06-13); Adobe Walls photo caption said "today" but it is from a
  1908 magazine; Mobeetie highlight was Gray County -> Wheeler (geo/county_wheeler.geojson); same Lange farm photo
  twice in 8 s -> Dust Bowl map; "CLOSE" chapter title -> "Why It Stays Empty"; nozzle photo captioned as a pivot.
- Open: JA Ranch sat clouds (testing 2023/24/25 windows), second nozzle photo (c07p08s02) -> Castro County pivots sat
  if clear. Then rebuild, commit, full render (run 47706398936 was cancelled to batch these fixes).
- Done 02:30 TR: JA Ranch view on 2024-06-13 (clear), c07p08s02 -> Dimmitt pivots sat. Commit ca22381. Full render
  run 47706998630 started; next: fetch -Delete, frame_audit, mix check, upscale_4k, tell the user the path.
- 03:05 TR: render 47706998630 fetched (-Delete done): 17:22, LUFS -14.1, true peak -0.6 dBTP (course: voice peaks ~-3).
  frame_audit ran: 35 sheets in Videos/yt-pipeline/texas-panhandle/audit; flags = stat<->map 'flash' (dark cards),
  soft = stat cards, wide maps, Granite Mountain 1890 photo (c04p06s01), smoke photo (c08p01s02). NEXT: look at all 35
  sheets, then --approve (+ --accept-flags), mix check, upscale_4k, logo-corner mocks. User told the mp4 path at 03:05.

## 2026-12-07 ~05:00 TR - Texas rejected by the user (maps), new map look + re-render
- User watched to 9:29: flat red/cyan squares (0:14, 5:12, 5:32, 7:35, 8:25), overlapping labels/shapes (0:34), same map
  reloading with markings redrawn (1:04-1:16, 3:02), unclear close view (8:40 Deaf Smith fields), "Source:" lines on
  cards (9:15), maps "only zoom". Wants a visibly upgraded new-era look; re-render from scratch. Memory map-look-feedback.
- Engine (all episodes): MapBlock region look = spotlight outside + light hatch + inner glow + drawn outline + inner
  lines (geojson line features, e.g. county borders); tint 'neutral' = comparison (dashed white, label outside on a
  leader line); region labels: inside if they fit, else outside on a leader, two lines "NAME" + (sub); slimmer arrows;
  scale bar (miles) bottom left; ChapterTag = "CHAPTER n" + title bottom left; faint graticule on stat/chart cards;
  no source lines on cards/legends. timeline.group_units merges a map shot into the previous map unit when the views
  are close (even with cut); maps.Plan.add continues identical overlays instead of redrawing them. Limiter -1.5 dBFS.
- Texas: comparisons on PH_RED with WV/DRI/RI @neutral; county lines in panhandle.geojson / xit10.geojson; XIT label
  "XIT Ranch counties (the ranch covered parts of all ten)"; 8:40 -> Deaf Smith County map then zoom to its fields;
  P22 pull-back to all Texas. Local test episode episodes/zz-maptest (chapters 1-3; delete, never commit).
- NEXT: local stills check -> fix -> commit -> full render -> fetch -Delete -> frame_audit (all sheets) -> tell user.
- 2026-12-07 ~05:40 TR: commit 26886fe pushed; full render run 47747941845 started. NEXT: fetch_episode.ps1 texas-panhandle -Delete, frame_audit, look at ALL sheets (new look: labels, spotlight, merges), mix check, tell the user.
- 2026-12-07 ~07:00 TR: render 2 (47747941845) audited by 2 subagents (reports in scratchpad audit2_*.md); fixes commit 9cff77a; render 3 started. NEXT: fetch -Delete, frame_audit, check sheets (spot-check the fixed times: 0:16, 1:10, 2:31, 5:13, 6:27, 7:25, 9:51, 12:19, 16:18, chapter openers), tell the user.
- 2026-12-07: render 3 = run 47754043514 fetched (-Delete), frame_audit run. NEXT: spot-check fixed times + sheets (subagent), tell the user.
- 2026-12-07 render 3 audit (subagent; full report scratchpad audit3.md): 10/12 fixes landed. NOT yet shown to the user.
  TODO before showing: (1) scan edges left side: Granite Mountain 6:22 (crop made it too small -> other file
  PH_GRANITE2 or keep a tighter Ken Burns), Hereford 1909 11:13 (also repeats 8:13 -> swap), Amarillo 1943 slide
  10:33 film border; (2) route labels: rail label always at the line's end (9:30-16:45) and through words
  (11:02 through "TEXAS PANHANDLE", 9:51 through "Tascosa", 2:33 36°30' on its line, 6:30 glued to Austin) ->
  place route labels like arrow labels (mid-line, off the line) and add route lines as label obstacles;
  (3) 17:03 overlays drop ~0.4 s between steps (clear + re-add) -> no clear / continue; (4) repeats: dome
  interior 0:05/6:51, rotunda 0:16/9:01, Spearman 0:46/11:45, Capitol 5:18/16:36; (5) medium: 3:07 stacked
  COMANCHE COUNTRY/LLANO ESTACADO, 10:23 Mobeetie vs WHEELER label, 13:39 tag over the drawing's title.
  Sound OK: -14.1 LUFS, true peak -1.0 dBTP. Then render 4, audit, tell the user.
- 2026-12-07: render 3 fixes committed 8a68ddb (local stills checked: rail labels, Tascosa, Wheeler, 17:03 crossfade); render 4 started. NEXT: fetch -Delete, frame_audit, subagent audit, tell the user.
- 2026-12-07: render 4 = run 47762238619 fetched (-Delete, 0 artifacts left): 17:24, -14.1 LUFS, true peak -1.0 dBTP; frame_audit run (35 sheets). Subagent audit running. NEXT: read its report, fix or tell the user.
- 2026-12-07: user picked 2.5D parallax photos (only option chosen of 4). Commit 1c8202c: bilinear sampling in ParallaxPhoto, Texas photo_motion parallax. Stills test run 47777348043 (60 photo frames at 80 %). Render 4 subagent audit resumed after the rate limit. NEXT: check parallax stills + audit report -> fixes -> render 5.
- 2026-12-07 (after render 4): subagent audit (scratchpad full/) + the user's own list (watched render 4: maps empty,
  bare satellite close-ups, arrow origins unlabelled, arrowhead under Fort Sill, scale bar jumps, labels slide while
  zooming, 8:40/9:52 blurry county imagery, 1:08 and 9:30 harsh changes, 3:02 label vanishes under the chapter band,
  colours per kind wanted; first comment question must come by min 2-4 in future scripts). Parallax stills checked OK.
  DONE (uncommitted): labels.ts strict + stable keys; MapBlock: arrows as label obstacles + arrow labels beside the
  arc, outside-name anchor on the outer edge, stable sides, label crossfade on epoch change, precise chapter band
  (markers too), s2 fade over 10 frames, scale bar holds the stop's value and hides during moves/block ends, arrow
  head stops at the marker. NEXT: state lines + state names (maps.py _layers_for/context), marker colours by kind,
  S2 for 2-4.5 deg views (test running), camera min move time (1:08), Texas script: annotate sat close-ups + locator,
  Red River War column origins, photo crops/swaps, repeats; local stills test; render 5.
- 2026-12-07 later (uncommitted, tsc OK): + state lines/names (maps.py _state_names, STATE_SPAN 22; Lod.states;
  dashed white lines), marker tints (schema Place.tint, MARK/ICON_TINT in MapBlock), S2_MAX_SPAN 2.0 -> 3.5
  (renderer s2 fade 3.6-5.0; test mosaic 3 deg sharp with a faint seam), camera move not before 85 % of the last,
  min 0.8 s; run.py: single-shot map close-ups <= 1 deg get a locator inset automatically (LOCATOR_CLOSE), schema
  allows 'where' on map shots. User rule saved: every fix in shared code for all videos. Texas: five Red River War
  forts + arrows (ARMY_V view, research C-RRW), Palo Duro/Caprock green.
  TODO: Texas photo crops/swaps (Adobe Walls 1908 caption, Mackenzie 4-pose plate, Quanah buggy halftone, XIT
  cowboys caption, Spearman x2, Borger x2, capitol halls HABS border, HABS XIT sheet, granite quarry mount,
  Quanah 1890 edge, HAER helium sheet, Hereford lettering); 3:23 Adobe Walls map: add Panhandle + towns; repeats
  (XIT strip 7:35 vs 5:23, Panhandle-Austin wide x3); local test (zz-maptest: c01p09, c03p03, c03p06, c03p10,
  c04p11, c04p17, c05p03, c08p06) -> stills check -> commit -> render 5 -> audit -> tell the user.
- 2026-12-07 later: Texas script: 3:23 map + Panhandle outline (neutral) + towns; P6 (0:55) = globe dive into the
  Panhandle (no 3rd Panhandle-to-Austin frame); P30 XIT map merges with the 7:32 close-up (cut=False) and pulls
  back at "It ran in one". Photo-crop subagent running (edits only photo lines in build_script). NEXT: its report,
  local map test (zz-maptest), commit, render 5.
- 2026-12-07 later: photo subagent done (report summary): Mackenzie -> NARA 526920 single pose; Quanah buggy ->
  "Chief Quanah and squaw, Comanches.jpg" text "Quanah Parker and his wife, 1888"; crops for XIT cowboys, Spearman
  x2, Borger x2, capitol halls, XIT HQ (house drawing only), granite quarry, helium (plant drawing only), Hereford
  (lettering stays, it is inside the picture), Quanah 1890 unchanged (tick marks; crop fails detail). Adobe Walls
  1908 magazine photo DROPPED (too soft). XIT cowboys/Borger/Hereford pass only via the Actions upscale.
  Local test zz-maptest prepare running in background (log scratchpad/maptest5.log; 9 paras: c01p01 globe,
  c02p01 Adobe Walls map, c02p02 five forts, c02p03 Fort Sill arrow, c03p01 London/Chicago + 7:32 sat, c03p02 XIT
  pull-back, c03p03 Deaf Smith zoom, c04p01 Channing 9:52, c05p01 17:01). NEXT: stills (cd remotion && node
  stills.mjs ../build/zz-maptest/timeline.json <outdir> "<frames>"), check, delete zz-maptest, commit, render 5
  (gh workflow run render.yml -f slug=texas-panhandle), fetch -Delete, frame_audit + subagent audit, tell the user
  (Turkish) with answers already given: chapter text kept (recommend), first question by min 2-4 from next episode.
- 2026-12-07 08:51 UTC: committed + pushed all fixes; RENDER 5 started (run 47784259195). Local test stills OK
  (states, Adobe Walls map, forts + arrows, locator on sat close-ups, Channing S2 sharp). XIT pull-back title
  dropped. zz-maptest deleted. NEXT: wait for run -> delete artifacts -> fetch_episode.ps1 -Delete -> frame_audit
  + read every sheet + subagent second-by-second audit -> tell the user (Turkish). Upload only after their OK.
- 2026-12-07: render 5 cancelled; state borders made visible (halo + bright dash, committed); RENDER 5b run 47786662404 started.
- 2026-12-07: user chose ALL 4 devices (memory visual-devices.md); building generically via subagent, demo first, no Texas change before the user's OK. Render 5b run 47786662404 still running.
- 2026-12-07: user: agree all changes first, ONE final render to watch (memory one-final-render.md). Render 5b = Claude's own check only.
- 2026-12-07: render 5b (run 47786662404) fetched -Delete (release deleted, 0 artifacts); frame_audit ran (35 sheets, log scratchpad/audit5b.log); audit subagent reviewing all sheets; devices subagent building demo (scratchpad/devices/demo.mp4). Render 5b is Claude's check only; user watches only the final render.
- 2026-12-07: audit 5b report saved (scratchpad/audit5b/report.md). Texas-script fixes subagent running (only episodes/texas-panhandle/*). PENDING after the devices agent: shared-code fixes subagent for imagery seams/blur (S2 multi-date mosaics at 2-3.5 deg, globe dive landing over Baja, pull-back blur), locator on multi-view close-ups + collisions with comment box/badges, state names at US/Texas scale, label spacing (TEXAS PANHANDLE next to Santa Fe), stub leaders, scale-bar ghost, crossfade double outlines; episode_check: photo shots < 3 s = FIX.
- 2026-12-07: devices built (uncommitted; pipeline/devices.py, CornerTag, BornFromMap, script fields from_map/now/year/sfx, 'devices': true opt-in, docs/script-rules.md). Demo shown to user: C:\Users\MONSTER\Videos\yt-pipeline\deneme-yeni-araclar.mp4 (2:05). Shared-code fixes subagent started next.
- 2026-12-07 evening: Texas-script audit fixes DONE by subagent (uncommitted; 191 shots, episode_check OK ~17.9 min; repeats <= 2; JA Ranch HQ + HABS photo; gas field ends; London/Chicago arrows -> 'XIT Ranch, Texas'; 1876 Art. XVI Sec. 57 clipping card; Black Sunday arrival-time map (NWS); Hereford/ledger/Sanborn/MODIS crops; MODIS date fixed to 2 March 2024; Mackenzie crack left, ~5 s). Shared-code fixes agent still running. Then: user feedback on demo -> devices into Texas ('devices': true + fields) -> local check -> commit -> ONE final render.
- 2026-12-07 evening: USER liked the demo; only remark: 0:36 blue arrows should end closer to the target -> ARMY arrow ends moved to a 0.3 deg ring around Palo Duro (done). User wants the FULL render now + one video; low on usage. Running: shared-fixes agent told to wrap up; devices-into-Texas agent (build_script only). NEXT: both done -> tsc + episode_check -> commit + push -> render -> fetch -Delete -> frame_audit -> quick audit -> give the user the video. Upload only after their OK.
- 2026-12-07 evening: shared-fixes agent wrapped up (uncommitted; tsc clean; episode_check OK). Only S2 seamless mosaic was visually tested; globe hand-off at 40 deg, pull-back imagery, locator windows + top-right stacking, state names to 70 deg, label gap/hysteresis, leaders >= 44 px, scale bar, crossfades, born-card label fade, THEN-NOW ring NOT verified -> check in the final render around 0:58-1:00, 7:33-7:40, 8:38, 9:32, 11:04, 12:36, 12:57, 13:10, 14:04, 15:47, 16:02 and prepare log FIX lines. S2 cache v5 -> prepare slower. Waiting for devices-into-Texas agent, then commit + render.
- 2026-12-07 night: devices on in Texas (5 map-born, 2 then-now Granite/Borger, 12 year stamps, 2 wind); all committed + pushed; FINAL RENDER run 47889675410 started. NEXT: fetch -Delete, frame_audit, audit the unverified items (0:58-1:00, 7:33-7:40, 8:38, 9:32, 11:04, 12:36, 12:57, 13:10, 14:04, 15:47, 16:02 + device moments), give the user the video.
- 2026-12-07 ~22:45 TR: final render (run 47889675410) fetched -Delete (0 artifacts). frame_audit: 38 flash + 14 soft (0:35, 0:58 checked = normal transitions). Final audit subagent running. NEXT: if clean -> give the user C:\Users\MONSTER\Videos\yt-pipeline\texas-panhandle\texas-panhandle.mp4; after their OK: frame_audit --approve, upscale_4k, yt_upload private --publish-at 2026-12-13T23:00:00Z, covers/T&C, playlist.
- 2026-12-10: final-audit agent's result from 07 Dec was lost (session ended). The user watched the final render and gave 20 notes, saved in episodes/texas-panhandle/feedback-2026-12-10.md. Themes: remove 2.5D photo motion, blurry wide maps (Blue Marble above S2_MAX_SPAN), labels vanish/reappear on zooms, TEXAS label drifts, Granite Mountain ring-label style wanted everywhere, confusing pictures (MODIS burn scar x2, ledger drawing, HABS drawing, Billy the Kid tintype), chapter card over the document card, 1:07 audio+visual glitch, arrow label timing. NEXT: discuss fluidity improvements with the user, THEN edit (user's order). No upload until a new render is approved.
- 2026-12-10 (cont.): user: apply ALL proposals, keep 13 Dec 23:00 UTC, user reviews the render themself (no long sheet audits). Running in background: agent "renderer-fixes" (remotion/src: stable labels on zooms, no sliding state names, ring markers, arrow-destination labels first, chapter card never over cards; notes .omc/handoffs/renderer-2026-12-10.md) and agent "imagery-fixes" (maps.py/sentinel.py/gibs.py: sharp wide views instead of Blue Marble, NAIP close-ups, no imagery swap in zooms; notes .omc/handoffs/imagery-2026-12-10.md). Done by lead (uncommitted): Texas photo_motion kenburns (2.5D off); MODIS scar photos -> fire maps with NIFC perimeter (geo/make_fire.py, smokehouse_fire.geojson; intro S2 after-fire view, P60 Panhandle view, P61 RI over the fire); Adobe Walls drawing cropped full frame + plain label (no Isa-tai photo >= 1400 px); HABS drawing removed (Channing marked on the map); Billy tintype -> clipping card of his 1878 Tascosa bill of sale; music CROSSFADE 2 -> 4 s (chapter-start hole = the 1:07 / 11:11 dropout). episode_check OK. NEXT: agents finish -> review diffs, tsc, episode_check -> commit + push -> render -> give the user the video -> after OK: 4K, upload 13 Dec 23:00 UTC.
- 2026-12-10 ~23:06 TR: both agents done, committed 2037849 + pushed: WorldCover S2 composite (CC BY) for wide views up to 16 deg (colour 0.88 = tan, not orange), NAIP (PD) for US close-ups < 0.3 deg, steady labels/scale bar, no state names on close-ups, ring markers (+ Texas close-ups marked in script), arrows after their end places (+ swoosh moved), chapter title off cards. Known left: blocks wider than 16 deg keep Blue Marble 3.5-16 deg (renderer: fade 'day' worldcover images by width, no stretchBlur). FINAL RENDER run 48635991534 started. NEXT: fetch -Delete, frame_audit quick check only, give the user the video; after OK: frame_audit --approve, upscale_4k, yt_upload private --publish-at 2026-12-13T23:00:00Z, covers/Test & Compare, playlist.
- 2026-12-11 ~00:30 TR: render 7 (run 48635991534) failed in prepare after 33 min: "Battle at Adobe Walls MET page2.jpg" crop (0.12-0.66) = 1296 px after the 4x upscale (the Commons original is only 1000x405) < 1400. Fix: whole ledger page with its handwritten note "Adobe Wall fight 1874 on Canadian River, Panhandle of Texas", crop (0.02, 0.02, 0.985, 0.94) = ~2316 px wide, same scale as the crop that passed in render 6 (Lanczos detail estimate 0.515 vs 0.51). episode_check now applies photo_crop (after the upscale estimate, and to normal photos) so this is caught locally; old crop verified to fail, new crop OK. Render 8 started. NEXT: same as render 7.
- 2026-12-11: render 8 (run 48644155247) OK, fetched -Delete to C:\Users\MONSTER\Videos\yt-pipeline\texas-panhandle\texas-panhandle.mp4 (692 MB). The user reviews it themself (no Claude frame audit, user rule 2026-12-11). NEXT: wait for the user's notes; after OK: frame_audit --approve, upscale_4k, yt_upload private --publish-at 2026-12-13T23:00:00Z, covers/Test & Compare, playlist.
- 2026-12-11: user watched render 8: only problem = AMARILLO twice on close-ups (10:55, 13:38, 15:06): context city labels (Natural Earth 35.23 N) next to the story point (35.20 N), 3 km = >60 px when zoomed. Fixed in maps._context_labels (a story name always wins, _town_key), tested with a stub plan. User also asked for a readable top-right locator: locator.py v3 (home state bright + white outline, state borders, home state name, touching states, 2 biggest cities 100k+, neighbour countries; opaque base so fills blend - the old one let the satellite show through). Sample: scratchpad ornek_pantex.jpg / ornek_amarillo.jpg. Rules for the next episodes: script-rules.md (first ask by 2-4 min, one per chapter; picture lessons of 2026-12-10; no parallax; small originals), episode_check asks() + picture_rules(). NO render yet: user approves the locator sample first, then render 9 -> user checks 10:55, 13:38, 15:06 + the corner map.
- 2026-12-11 ~03:20 TR: render 9 (run 48672799744) OK, fetched -Delete to C:\Users\MONSTER\Videos\yt-pipeline\texas-panhandle\texas-panhandle.mp4 (693 MB), 0 artifacts. User checks 10:55, 13:38, 15:06 + corner map in the morning; after OK: frame_audit --approve, upscale_4k, yt_upload private --publish-at 2026-12-13T23:00:00Z, covers/T&C, playlist. User asked (going to sleep) to start the next topic now: #2 Oklahoma Panhandle (docs/topic-plan-na-2026-12.md; list approval not on record, user may change it). Overnight: rivals/transcripts, research, outline + word budget, 5 titles, 3 openings, draft + fact-check. No voice/render without the user.
- 2026-12-11 night: Oklahoma Panhandle overnight work: research.md (116 facts), competitors.md (8 rivals), visuals.md, outline.md (gate 1 draft, budget 2,950 -> draft 2,779 words ~17.5 min), openings.md (A Tarbox 6/6, B Optima 5/6, C Hay Meadow 6/6), drafts/narration.md v1 (not locked). Fact-check agent running (factcheck-draft.md). WAITING FOR USER: title (5 typed), opening pick, 2-min human touch, text OK before ElevenLabs; then build_script/visuals, storyboard, render.
- 2026-12-11 ~04:05 TR: fact-check of narration v1 done: episodes/oklahoma-panhandle/factcheck-draft.md (120 rows: OK 91, ATTRIBUTE 5, FIX 24). Main: Hay Meadow - Cook v. U.S. upheld jurisdiction (act of 1 Mar 1889), reversed for hearsay (P33-P34 rewrite); population now ~27,263 (Vintage 2025, all counties shrinking) -> date the 28,700 to the 2020 census; Kenton "no one under 18" unreliable -> median age 68; rain 17 in vs 56 in; 1907 count ~35,700 was the peak (not 1910). NEXT (fresh context): apply every FIX row to drafts/narration.md (replacement text in the file), recount words, then wait for the user (title, opening, human touch, text OK). Context ran high: compact before continuing.
- 2026-12-11 morning: USER approved Texas render 9 ("videoyu cevir ve yukle"). frame_audit run + --approve (user watched it; no sheet review), upscale_4k OK (3316 MB, 663 s), yt_upload now sends <slug>_4k.mp4 when upscale.json exists (commit 5cdad29), Texas added to both "Why Almost Nobody Lives Here" playlists. Upload running (private, publishAt 2026-12-13T23:00:00Z). NEXT: Studio via Chrome: Test & Compare with cover_A/B/C; 14 Dec: pinned comment (yt_upload comment --video ID --slug-of texas-panhandle, then pin in Studio) + Texas as channel trailer.
- 2026-12-11: user asked why the next topic was weak. Same-day demand: Oklahoma FAIL (2 at 3x), New Mexico PASS 7, Michigan UP PASS 5, West Virginia PASS 12 (mostly off-topic), Nebraska Sandhills FAIL. USER CHOSE NEW MEXICO (slug new-mexico-empty). Oklahoma files kept for later. Running: agents nm-research (research.md) and nm-rivals (competitors.md). NEXT: visuals, outline + budget, 5 titles, 3 openings, draft + fact-check; no voice/render without the user.
- 2026-12-11: USAGE LIMIT reached. Done: New Mexico research.md (133 facts) + competitors.md committed (9fabd61). Texas upload was still running in the background (log scratchpad/upload_texas.log; check with Studio or the log: video id, thumbnail set, publishAt 2026-12-13T23:00:00Z, playlists). nm-visuals agent stopped before it wrote anything. NEXT after reset: confirm the Texas upload; Studio Test & Compare (cover_A/B/C) via Chrome; rerun the visuals inventory; outline + budget, 5 titles, 3 openings, draft + fact-check for New Mexico.
- 2026-12-11: Texas UPLOADED: zd6c7NH_Ahg (private, publishAt 2026-12-13T23:00:00Z, cover.jpg set, added to both 'Why Almost Nobody Lives Here' playlists). NEXT: Test & Compare cover_A/B/C in Studio via Chrome; 14 Dec pinned comment + channel trailer; New Mexico visuals agent rerun, outline, titles, openings, draft + fact-check.
- 2026-12-11 ~07:10 TR: Texas Test & Compare set in Studio via Chrome (thumbnail-only A/B: C first, then A, B; saved). Studio says "experiment can't run: video not public" -> starts when it goes public 13 Dec 23:00 UTC; check on 14 Dec. New Mexico: outline.md (budget 2,950), openings.md (A Catron / B river / C 1848, hook_check 6/6 each), drafts/narration.md v1 (~2,930 words, ~18.4 min) committed (1d9b838, e1c3d24). Running: nm-visuals2 (visuals.md), nm-factcheck (factcheck-draft.md). NEXT: apply FIX rows, recount, give the user title/opening/human-touch/text-OK choices.
- 2026-12-11 ~08:00 TR: New Mexico visuals.md (~60 good photos, 13 S2 views, 11 data maps; gaps: oil field, dry river 2022, Clovis, 1967 raid -> maps/cards) and factcheck-draft.md (106 rows: OK 78 / ATTRIBUTE 2 / FIX 25 / CHECK 1) committed; all 25 FIX + 2 ATTRIBUTE applied to drafts/narration.md and openings.md (hook_check 6/6 each). Draft now 3,017 words (~19.0 min by episode_check; at a slow real pace it may pass 19:48 -> trim ~100 words in the human-touch pass if needed). Left CHECK: P29 "about five thousand acres" (removed from text). WAITING FOR USER: title (5 in outline.md, pick 1), opening A/B/C, 2-min human touch, text OK before ElevenLabs; then build_script/visuals, storyboard, render.
- 2026-12-11: user picked title 'Why Almost Nobody Lives in New Mexico' + opening A; human touch: 'the fire the government started itself surprised me most' -> narration v2 (2,990 words, ~18.8 min) committed. WAITING: user's text OK before ElevenLabs (then eleven-voice: hook sample + measured pace first).
- 2026-12-11 ~14:47 TR: user OK'd the New Mexico text (narration.md LOCKED). build_script.py stage 1 (narration only, 72 paragraphs, 8 chapters; paragraph order fixed so voice ids cXXpYY stay valid) -> script.json. ElevenLabs: hook c01p01-c01p06 voiced (1,367 chars, Ink & Orbit Narrator, eleven_v4, stitched): 248 words in 86 s played = 173 wpm (Texas 167) -> projected 17:48 (18:26 at channel pace), band OK. Listening file build/eleven/new-mexico-empty/new-mexico-empty_hook_listen.mp3. WAITING: user listens to the hook (Catron pronunciation, tone) -> then full read c02p01-c08p06 (~15,470 chars; stitching to the hook works only within 2 h of it, else the chain restarts at c02p01), pronunciations.json for Spanish names first (Onate, Abiquiu, Genizaros, Ecueracapa, Tijerina, Bernalillo).
- 2026-12-11 ~15:03 TR: user said "evet seslendir" + new rule: no trial/intro-first voicing from now on, voice the whole text at once after the text OK (memory + eleven-voice skill updated). pronunciations.json (10 Spanish names, "eleven" respellings) added; full read c02p01-c08p06 done (66 paragraphs, 15,551 chars, all stitched to the hook). check: ok 72 / missing 0 / stale 0. Narration 2,990 words in 1,099.6 s played = 163 wpm (channel pace updated in docs/voice-pace.json); listening file 18:50 at build/eleven/new-mexico-empty/new-mexico-empty_full_listen.mp3. seams: 12 joins beyond the voice's own breaks (0:51, 1:17, 3:13, 7:52, 8:53, 10:16, 11:41, 14:31, 16:25, 17:25, 17:52, 18:31). Credits left: 111,905. WAITING: user listens (flagged joins + Spanish names); re-read only audible joins (--only). NEXT: build_script stage 2 (shots per visuals.md), episode_check, storyboard, one final render.
- 2026-12-11 ~15:40 TR: user listened to the full New Mexico read: "sorun yok, görsellere geç" (voice accepted, no re-reads). Stage 2 started: geo/make_regions.py (nm + 33 county lines, Catron/Bernalillo/Mora/Rio Arriba/Los Alamos, Lea+Eddy, river9 65.7 %/25.2 %, empty13 40.6 %/5.0 %, 2020 block-group dot map, Hawaii's 8 islands packed beside Catron, WSMR from BLM SMA (3,649 sq mi incl. Holloman) + DE+RI overlay, SMA federal 34.0/state 11.8/tribal 10.7 %, Carson+Santa Fe NF, Hermits Peak fire = union of the two WFIGS features 339,869 acres, Rio Grande route points); inputs in .cache/geo (census V2025, Gazetteer, CenPop BG35, SMA NM, NIFC). build_script.py stage 2: 186 shots (72 map, 62 photo, 35 stat, 8 document, 9 chart), devices: from_map x5, then-and-now x3 (Pie Town 1940, Trinity 1945, Acoma 1886), Landsat 1995 lake + 1995/2025 Elephant Butte wipe (may need tools/landsat_fetch.py on the PC), S2 2021/2022 burn wipe. NEXT: episode_check fixes, commit, cover (cover-map, Catron red), storyboard/final render on Actions.
- 2026-12-11 ~17:40 TR: New Mexico episode_check OK, ready to render (~19.1 min; 183 shots). On-screen text traced to research (factcheck-draft.md, stage-2 table). Full render started on Actions: run 48804100570 (gh run watch in background). If it stops on Landsat (Elephant Butte 1995 / 2025), run the printed tools/landsat_fetch.py line on the PC, commit assets/landsat, re-run. NEXT: fetch -Delete, give the user the video path (no frame audit by Claude), then covers (package.py) + upload when the user approves.
- 2026-12-11 ~18:45 TR: New Mexico renders 1-3 failed in prepare, all on dated imagery: (1) Landsat 1995 window had no single covering day -> 1987-09-10; (2) runner refused the Planetary Computer SAS token -> assets/landsat/a067a21a... made on the PC; (3) no usable S2 2022 scene over the burn (monsoon/smoke) -> wipe 2021-06 vs 2023-06. Lesson: probe every dated window on the PC before rendering (scratchpad s2_probe.py / ls_probe.py call sentinel.mosaic / landsat.mosaic). Render 4 started: run 48816397590.
- 2026-12-11 ~19:35 TR: New Mexico render 4 OK (run 48816397590), fetched with -Delete (release deleted): C:\Users\MONSTER\Videos\yt-pipeline\new-mexico-empty\new-mexico-empty.mp4, 18:54 (745 MB). WAITING: user watches it (Claude does no frame audit). NEXT after the user's notes: fixes (if any), frame_audit --approve, upscale_4k, covers (package.py, template C), upload scheduled 23:00 UTC.
- 2026-12-11 ~22:45 TR: New Mexico review, user note 1: 5:07 (mc03p08s01 "Abiquiú today") is blocky. Finding: NAIP close-ups ARE fetched (render 3 log: 2 NAIP images for this block, cached in render 4) but the frame shows ~50-75 m blocks, so the sharp image is not what is on screen. Texas final render has the same (frame 10:52 Downtown Amarillo): pipeline-wide bug, not NM-only. Root cause not found yet (next: local one-block test). Other measured gaps vs rivals: narration 158 wpm overall vs 181-187; burned-in captions on for the whole video (script-rules says only at dips); music = procedural, one sound all through; no film clips; video ends 2.5 s after the last word (end screen would cover 18:34-18:53). User: talk first, decide, render last; nothing edited.
- 2026-12-11 ~23:40 TR: User: "do ALL 8 proposals, don't ask me, then render; I watch after". DONE so far: (1) blur root cause = MapBlock raster sort comparator (composite over NAIP) fixed + pre-render step tools/map_sharpness.py (commit d4698bd); (2) voice_tempo 1.08 (pipeline/tts.py _stretch, ffmpeg rubberband; schema voice_tempo; episode_check scales); (4) captions False; (5) film clips: Pilar Rio Grande (P8) + Pecos at Villanueva (P29), logo cropped (photo_crop now crops films too); Cochiti is CC BY-SA (refused), drone/V-2/CIRA skipped (no location / low res); (6) night lights step at "and the towns sit" (P9); ABQ dry-river dated view: no clear S2 day 2022-07-20..08-08, skipped; (7) outro: schema outro + outro_sec (timeline.layout appends shot "outro" 0.6 s after the last word), NM = night map 16 s. episode_check OK after re-timing (P64 wipe 2.0 s, Pie Town now.at "biggest new county", Trinity now.at "the first atomic bomb", P56 year stamp dropped). TODO: (3) music library from YouTube Audio Library (Chrome; encrypted in repo, MUSIC_KEY secret, decrypt step in render.yml; script music "library"); SRT caption file in finalize + upload in yt_upload; (8) rival cut-rhythm measurement (storyboards, numeric); future reads: docs/voice-pace.json speed 1.08; then render + report to user (also: Texas has the same blur, re-render offer).
- 2026-12-12 ~00:10 TR: Mid-work the user asked that everything be pipeline defaults for future videos: done (commit a3fb070): captions None->long False/short True, auto outro (first map view, 16 s), music "auto" takes music/library/<mood>/ when every mood has a track, ElevenLabs speed 1.08 in docs/voice-pace.json (measured_speed scaling in eleven_voice.py), SRT (finalize captions.en.srt + yt_upload captions.insert), rules in docs/script-rules.md + episode-plan skill, memory pipeline-defaults-2026-12-11. Rival cut rhythm: YouTube storyboards are 10 s apart for both rivals (YIM4rJRD0FA, J5aOTXVNZiY) -> cut rhythm cannot be measured without downloading the videos (not done); say so. NEXT: music library: Chrome -> Studio Audio Library, 3 tracks each for calm / curious / tension ("attribution not required"), files -> music/library/<mood>/ (git-ignored), encrypted copies music/library-enc/<mood>/*.enc (openssl aes-256-cbc pbkdf2, key %USERPROFILE%\.yt-pipeline\music.key, gh secret MUSIC_KEY), decrypt step in render.yml before Prepare. If Chrome fails: keep procedural, say so. Then: render (gh workflow run render.yml -f slug=new-mexico-empty), fetch with -Delete, report in Turkish (also Texas has the same blur: offer a re-render).
- 2026-12-12 ~00:25 TR: Chrome extension NOT connected -> music library not downloaded (pipeline ready: auto library by mood, decrypt step 4fb13a6; needs tracks + MUSIC_KEY). Render 5 started: run 48868315258 (procedural music, tempo 1.08, no captions, outro, clips, night lights, sharpness step). NEXT: when done -> tools\fetch_episode.ps1 new-mexico-empty -Delete, then Turkish report: all 8 items status, music blocked (Chrome), rival rhythm not measurable (10-s storyboards), ElevenLabs speed 1.08 for future reads (docs: speed field exists, v4 not confirmed -> pace re-measured after the next read), Texas has the same blur (offer re-render before 14 Dec 02:00 TR).
- 2026-12-12 ~01:30 TR: Render 5 (48868315258) STOPPED by the new sharpness step: 02:38.9 mc02p05s03 Jornada sat pushed to 0.31 deg (0.53), 02:43-02:49 mc02p06s01 Landsat 1987 Elephant Butte 0.40->0.25 deg (0.46/0.47). Fix in build_script (uncommitted): NO_PUSH set for both on_screen_texts (no push-in); Landsat view widened (0.4 -> 0.6 so 30 m ~ 1 px) BUT 0.6/0.75 fail: 'no single day covers the view' (1987-09-10 and 1985-1995 range) -> find a center/span inside one scene (orig 0.4 deg = scene LT05 034037 19870910), build locally, put PNG+JSON in assets/landsat, commit, re-run render. User got the 'run failed' mail: told them it is the sharpness check doing its job.
- 2026-12-12 ~01:50 TR: Fixes committed 5b3d9fb (NO_PUSH Jornada + 1987 Landsat; 1987 view near(-107.375, 33.25, 0.6) 1987-09-10 scene 034037, 2880x1620 at 29 m/px stored in assets/landsat/9e3bc518...). episode_check OK (notes: 9.0 s / 8.2 s static holds). Render 6 started: run 48874135665. NEXT: on success tools\fetch_episode.ps1 new-mexico-empty -Delete, PROGRESS line, Turkish report (see the 00:25 entry for the report items).
- 2026-12-12 ~00:50 TR: Render 6 (48874135665) stopped again: only 02:43.7 mc02p06s01 1987 Landsat at 0.60 deg (detail 0.50 at 29 m/px = the TM source's own limit). Jornada passed. Fix: mapcheck marks dated Landsat stops shown at >= native 30 m (top raster _ls.webp, cam date in raster dates, m/px >= 26) as source_limit; map_sharpness notes them instead of stopping. Render 7 next.
- 2026-12-12 ~01:35 TR: Render 7 (48878155168) SUCCESS: 17:46.9, -14.1 LUFS, 1987 Landsat noted as source limit. Downloaded to C:\Users\MONSTER\Videos\yt-pipeline\new-mexico-empty\new-mexico-empty.mp4 (738 MB), release deleted. captions.en.srt was not in the release (render.yml now adds it); made locally from timeline.json into the same folder for yt_upload. Times: Pilar clip 2:03, night lights 2:14, Jornada 2:34, 1987 lake 2:43, Villanueva clip 6:45, outro 17:31-17:47. NEXT: user watches and sends edits; Texas (14 Dec 02:00 TR, zd6c7NH_Ahg) has the same blur: asked the user.
- 2026-12-12 ~03:30 TR: User: re-render Texas with the original ElevenLabs voice (no change); NO voice speed-up in future videos ("anlatım ve ses iyi"). Done: docs/voice-pace.json speed 1.0, rules/skills/memory updated (NM alone stays at voice_tempo 1.08, as rendered). Texas episode_check OK (auto 16-s outro added). Texas render started (YouTube scheduled video zd6c7NH_Ahg untouched; replacing it needs the user's OK after they watch). Before fetching: rename the old Videos\yt-pipeline\texas-panhandle\texas-panhandle.mp4 to texas-panhandle_scheduled.mp4 (the 4K copy that was uploaded stays).
- 2026-12-12 ~03:40 TR: User clarified: voice speed 1.08 stays as the setting (from ElevenLabs itself); the LOCAL speed-up made the NM voice sound bad -> never voice_tempo again. docs/voice-pace.json speed 1.08 restored, rules/skills/memory say 'ElevenLabs speed 1.08, never a local stretch'. NM re-read at 1.08 would cost 16,918 credits: asked the user (re-read vs original voice re-render). Texas render 48904587032 running (original voice, unaffected).
- 2026-12-12 ~09:15 TR: Texas render 48904587032 stopped by the sharpness step: 7 stops 0.50-0.55, all Sentinel-2 at 14-19 m/px (flat Panhandle fields score low although sharp). Check redesigned: mapcheck passes the top image (file/box/cam, native m/px: naip 1, s2 10, ls 30, wc 60); a frame below FAIL whose top image is shown at its own scale is a note if the frame scores >= 0.8 x the image itself (tools/map_sharpness.py source_detail; 1987 Landsat image 0.557 vs frame 0.50), else FIX (render fault). User: NM voice = the original ElevenLabs read (no re-voice, no stretch) -> NM voice_tempo 1.0, episode_check OK. Both renders started next.
- 2026-12-12 ~09:35 TR: NM render 48937114351 SUCCESS (original voice) -> downloading. Texas 48937104357: 4 stops now notes (S2 source limit), 3 FIX 'softer than its own image 0.82-0.98' = the check picked a NAIP close-up that MapBlock hides at that stop (width < 1.25 x camera). mapcheck top now skips such s2-layer images. Texas re-run.
- 2026-12-12 ~09:40 TR: NM (original voice, tempo 1.0) downloaded: C:\Users\MONSTER\Videos\yt-pipeline\new-mexico-empty\new-mexico-empty.mp4 (19:07, 793 MB) + captions.en.srt from the release; release deleted. Texas render 48941937000 running (started 09:30 TR). NEXT: Texas done -> rename old Videos\yt-pipeline\texas-panhandle\texas-panhandle.mp4 to texas-panhandle_scheduled.mp4, fetch -Delete, tell the user; replacing the scheduled YouTube video (zd6c7NH_Ahg, 14 Dec 02:00 TR) only with the user's OK.
- 2026-12-12 ~10:25 TR: Texas 48941937000 stopped: 14:01 mc07p05s02 Dallam 1986/2024 Landsat compare at 0.28 deg (stretched 2.3x; the check compared it with the base image). Fix: mapcheck reads compare elements (maps.py keeps 'source' in the element JSON) and judges the wipe image; Texas DALLAM compare widened to 0.6 deg (both days path 031 cover it), images built on the PC and stored in assets/landsat (05a526f0..., 3a5938cc...); local test: 'ls 30 m at 28 m/px', image 0.49. Texas re-run next. User picked ALL 4 improvements: music library (Chrome), pan instead of push-in at source limits, NPS/NASA/USGS clip sources, cover test for NM.
- 2026-12-12 ~10:20 TR: Texas render 48944320891 running (watch beih6q3lg). Improvements (user picked all 4): (a) music: Chrome NOT connected -> asked the user to download 3 calm/3 curious/3 tension 'no attribution' tracks from Studio Audio Library into a folder (or connect Chrome). (b) clip sources: pipeline/archive_media.py (film 'archive:<id>[/<file>]', licence PD/CC0/CC BY only) hooked in run.py; Trinity: archive:youtube-oujy7AI1rac (DOE, CC BY 3.0, 640x480), fireball flashes at 8:52.0 / 9:40.5 / 10:58.0 (YAVG 45->203) -> NM P54 film at 'exploded there' start 531.5 (replaces the Trinity then-and-now). Other candidates: fire c07p07 archive 'The Wildland Firefighter Exodus...' (CC BY, unchecked), VLA Commons CC BY 2.0 (script has no VLA). (c) pan instead of push-in for NO_PUSH shots. (d) NM covers (package.py) - todo.
- 2026-12-12 ~10:45 TR: NM: Trinity film + pan committed (82352ca; panned 1987 Landsat 2890612d stored); episode_check OK. NM covers: episodes/new-mexico-empty/cover_photo.json (A Jornada '5TH BIGGEST STATE / WHERE IS EVERYONE?', B Hermits Peak fire 'THE GOVERNMENT / STARTED THIS', C Trinity fireball 'THEY LIVED / 12 MILES AWAY'); package.py -> Videos\yt-pipeline\new-mexico-empty\package_sheet.jpg (user to review). Waiting: Texas render, user's music tracks. Then ONE NM re-render (music if tracks arrive).
- 2026-12-12 ~11:05 TR: Texas render 48944320891 SUCCESS (17:36, original voice, blur fix, Dallam wipe 0.6 deg, auto outro) downloaded to Videos\yt-pipeline\texas-panhandle\texas-panhandle.mp4; the old 1080p kept as texas-panhandle_scheduled.mp4 (the uploaded 4K + titled copy untouched); release deleted. Replacing the scheduled YouTube video zd6c7NH_Ahg (14 Dec 02:00 TR) needs the user's OK after they watch.
- 2026-12-12 ~13:30 TR: User watched Texas (17:36) and NM: only the end maps looked empty -> both outros were a plain world map (BUG: timeline gave the outro no step times, build_block found no camera, fell back to the whole world). Fixed (4cb7876): one time per outro step; NEW default recap outro (pipeline/outro.py): most used @red region framed to its bounds + up to 9 story places (icons first, no overlapping labels); NM: outro_region nm.geojson, outro_layer night. Stills checked locally (Texas Panhandle by day, NM at night). User OK'd: upload Texas in 4K with captions and remove the old upload (zd6c7NH_Ahg). Texas render 48962181586 started 13:16 TR.
- 2026-12-12 ~13:25 TR: Chrome connected; user OK'd 9 Audio Library tracks (attribution not required): calm Pulsar/Laniakea/Event Horizon, curious Spaghettification/tributary/Cosmic, tension Twin Lynches/AETHER/Martian Outback (music/library-enc/TRACKS.md). tools/music_library.py made the key (%USERPROFILE%\.yt-pipeline\music.key) and set MUSIC_KEY; music.py reads MP3 (6d5c464). NM render 48963003910 started 13:25 TR (library music, Trinity film, pans, night recap outro). yt_upload.py `retire --video ID` added (private, no schedule, out of playlists, nothing deleted). NEXT: Texas done -> fetch -Delete -> frame_audit + --approve (user watched; only the outro changed) -> upscale_4k -> yt_upload texas-panhandle --publish-at 2026-12-13T23:00:00Z --force -> retire zd6c7NH_Ahg. NM done -> fetch, tell the user.
- 2026-12-12 ~14:50 TR: NM 48963003910 + Texas 48962181586 downloaded (NM: library music in every chapter, Trinity archive film, night recap outro, 19:07). Texas approved (frame_audit --approve, user watched the previous render) + 4K (3541 MB) and upload started, then the USER saw NM freeze after 19:01: camera hold push-in was capped at 9 s (camera.ts + maps.camera_at), the 15.4-s outro stood still for 6 s. Upload stopped, but YouTube had already created bZfpu75d77Y (no thumbnail/captions, scheduled 23:00Z 13 Dec) -> unscheduled, private (publishAt null; retire now sends it). Fix 127ff1d: push-in up to 16 s; recap INSET 0.1/0.15 (NM: Pie Town instead of Raton). Re-renders started 14:47 TR: Texas 48970514995, NM 48970522810. NEXT: fetch both (-Delete); Texas: frame_audit + --approve, upscale_4k, yt_upload texas-panhandle --publish-at 2026-12-13T23:00:00Z --force, then retire zd6c7NH_Ahg; leftovers bZfpu75d77Y + zd6c7NH_Ahg stay private (ask the user before deleting). Old Texas zd6c7NH_Ahg is STILL scheduled 23:00Z 13 Dec until the new upload is done.
- 2026-12-12 ~15:00 TR: USER asked to delete the private Texas copies via Chrome: bZfpu75d77Y and zd6c7NH_Ahg PERMANENTLY DELETED in Studio (API confirms none left with that title). NO Texas video on the channel now; the new one must go up before 2026-12-13T23:00Z. User: when the re-renders finish, download both and WAIT: user checks only the Texas ending, watches NM start to end; upload Texas (4K, captions, cover, 23:00Z 13 Dec) only after their OK. Old video had an A/B thumbnail test: set Test & Compare again in Studio after the new upload.
- 2026-12-12 ~15:42 TR: Re-renders (16-s push-in) SUCCESS and downloaded, releases deleted: Texas 48970514995 -> Videos\yt-pipeline\texas-panhandle\texas-panhandle.mp4 (user checks only the ending, 17:20+); NM 48970522810 -> Videos\yt-pipeline\new-mexico-empty\new-mexico-empty.mp4 (user watches all). WAITING for the user's notes. On Texas OK: frame_audit + --approve, upscale_4k, yt_upload texas-panhandle --publish-at 2026-12-13T23:00:00Z (no --force needed: old copies deleted), then via Chrome: Test & Compare (cover_A/B/C) + end screen; after 23:00Z: comment + pin, channel trailer. User: no frame checks by Claude (tokens).
- 2026-12-12 ~15:50 TR: USER OK'd Texas ("tamam texas'ı 4k yükle") -> background chain: frame_audit + --approve, upscale_4k, yt_upload texas-panhandle --publish-at 2026-12-13T23:00:00Z. NEXT after it: Chrome Test & Compare (cover_A/B/C) + end screen; after 23:00Z 13 Dec: comment + pin, channel trailer. User is watching NM (wait for notes). LATER (user): design a nicer, more professional ending/outro together (discuss before building).
- 2026-12-12 ~17:30 TR: Texas UPLOADED: NRngddoDztk, private, scheduled 2026-12-13T23:00:00Z, 4K (processed hd), cover_A thumbnail, both playlists. Captions failed in the upload (MediaFileUpload not imported in main) -> fixed 37bdb05 + new `yt_upload.py captions --video ID --slug-of SLUG`; English track uploaded and serving. Studio via Chrome: A/B test (thumbnail only) A '3 MILLION ACRES' / B 'ONE RANCH 3M ACRES' / C 'THE SKY WENT BLACK' saved; Studio shows 'Uygun degil: video herkese acik degil' = it starts when public (check after 23:00Z). End screen: 2 videos, 17:20:12-end (closing map cut 17:20.375): The Vanishing Water Underneath America's Farmland (903F5prq9EM) + 'En son yukleme'. NOTE: Texas description 'Watch next' still says the old title 'Why Kansas and Texas Are Running Out of Water' (same link 903F5prq9EM; offered the user a fix). NEXT after 23:00Z 13 Dec: `python tools/yt_upload.py comment --video NRngddoDztk --slug-of texas-panhandle` + pin in Studio, check the A/B test runs, channel trailer (non-subscribers). NM: waiting for the user's notes. LATER: professional outro design (discuss first).
- 2026-12-12 ~19:45 TR: NEON END CARD built + user approved the test clip (Videos\yt-pipeline\texas-panhandle\bitis_deneme.mp4; Claude's check added the background blur). Decisions: outro_sec 12 (0.6 breath + ~2.4 recap + 9 s end card), turquoise tubes around Studio boxes, 'WATCH NEXT' (end_screen_related cover inside) / 'FOR YOU' (Studio 'İzleyici için en iyisi') / 'SUBSCRIBE' ring (remotion/public/brand/profile.png); pipeline/endcard.py LAYOUT video1 (0.1,0.15,0.3228,0.323), video2 (0.5772,...), subscribe (0.5,0.71,d 0.1543); episode_check demands end_screen_related; yt_upload prints the Studio start. NOT for NM/Texas (user: from the next video). PENDING CHECK: place the 3 Studio elements on NM (NM keeps its old 16-s video ending; its Studio boxes use the new layout and become the import source), measure via JS (ytve-endscreen-editor-preview-overlay-item rects vs the overlay), set LAYOUT to the measured values. NM upload running (task btw1ia21z, Sunday 2026-12-20T23:00Z); then A/B (cover_B/C copies in scratchpad/ab-nm), end screen from 18:52:00, report. NEXT TOPIC: user chose Michigan's Upper Peninsula (demand PASS 9; West Virginia PASS = the run after; San Luis Valley / Sandhills / Saskatchewan FAIL): episodes/upper-peninsula/research.md has facts + gate-1 draft (2,850 words ~17.9 min, 6 reasons, 5 titles, cover idea). Next: rival transcripts -> competitors.md, primary-source checks, picture inventory, gate 1 to the user.
- 2026-12-12 ~20:30 TR: NEW MEXICO UPLOADED: ZWFjF4tT0jM, private, publishAt 2026-12-20T23:00Z (Sunday), captions en serving, thumbnail cover_A; playlists were missing (slug not in docs/playlists.json) -> added to both 'Why Almost Nobody Lives Here' lists, yt_upload now prints the playlists before uploading. Studio via Chrome: A/B test (Yalnızca küçük resim) A '5TH BIGGEST STATE WHERE IS EVERYONE?', B 'THE GOVERNMENT STARTED THIS', C 'THEY LIVED 12 MILES AWAY' saved (starts at publish); end screen in the NEW layout (box 1 = Texas NRngddoDztk, box 2 = İzleyici için en iyisi, subscribe bottom centre, all 18:52:00-19:07:05) saved, reopened and checked; pipeline/endcard.py LAYOUT = these measured places (video1 0.0985/0.1476, video2 0.5798/0.1476, 0.3228 x 0.3228; subscribe centre 0.5005/0.7101, d 0.1544). NM = the "Videodan içe aktar" source for every later video. Also today: Texas title -> 'Why the Texas Panhandle Is Emptying Out' (user), channel trailer -> Namibia coast A9ClOEqdqVE (user; most views + best watch time of the top videos). Still open: Texas pinned comment after 14 Dec 02:00 TR; NM's after 21 Dec 02:00 TR; Michigan UP research (gate 1 draft in episodes/upper-peninsula/research.md).
- 2026-12-12 ~22:30 TR: MICHIGAN UP research continued. Census API now needs a key (user requesting one; to be stored by the user as CENSUS_API_KEY with setx). Verified from www2.census.gov flat files, Census Reporter (ACS 2020-24) and county census tables: land 28.9 % of Michigan; peak 1920 332,556 (= MTU), 1910 share 11.6 %, 2020 301,608 = 3.0 %; 1920->2020 UP -9.3 % vs Michigan +174.7 % (the U.P. froze, it did not empty; copper counties did: Houghton -58 %, Keweenaw -71 %); 2021-25 deaths outnumber births by 60 %, newcomers keep it level; Ontonagon median age 60.1 = oldest county in Michigan; 21 % of U.P. homes are seasonal (Keweenaw 41 %). New: Sen. McBroom SB 1248 (Dec 2026) to make the U.P. a state. Picture inventory: ~55 Commons files >=1,400 px (find_media.py now shows size). Gate-1 v2 in research.md (2,900 words ~18.2 min OK, 6 reasons, titles, A/B covers, end_screen_related = northern-maine-empty MaiFqokoUdM) -> WAITING for the user's gate-1 OK. Also: docs/new-pc-setup.md (user asked how to run Claude on another PC); tools/music_library.py no longer makes a new key when encrypted tracks exist (it would overwrite MUSIC_KEY and break every render).
- 2026-12-13 ~01:30 TR: MICHIGAN UP script (user OK'd gate 1 + title 'Why Almost Nobody Lives in Michigan's Upper Peninsula'; asked for a good emotional ending for ElevenLabs and no wasted credits; uploads stay in category 24 Entertainment, all 39 videos switched). drafts/narration.md v2: 3,059 words, 79 paragraphs, 6 reasons + hook + ending, 5 question cards + pinned question (statehood card added), re-hook at ~59 %; ending = one-breath recap paying every teaser, picture lines (Quincy, Keweenaw, Mohawk sign, Fitzgerald bell, Italian Hall arch), Yoopers/pasties, 'What changed was everything the peninsula had to sell', hand-off to Northern Maine. openings.md A/B/C all hook_check 6/6 (A used). build_script.py STAGE 1 (narration only, SB 1248 stat card at word 0 so the schema validates; voice_speed 1.25 only calibrates episode_check to the 1.08 read) -> script.json. factcheck.md 114 claims: 87 verified, 18 own, 9 attributed, 0 FIX. Projection 17:56 (band 16:12-19:48), episode_check ~17.9 min (its 3 FIX = stage-2 devices). pronunciations.json (18 respellings incl. Ontonagon, Keweenaw, Sault Sainte Marie, pasties). Cost 17,412 characters; 111,848 left. research.md: Script-time facts section, statehood corrected to Jan 26, 1837. NEXT: user picks the opening and OKs the text -> eleven_voice full (one paragraph per call), seams, listen; then STAGE 2 shots.
- 2026-12-13 ~02:10 TR: MICHIGAN UP VOICED. User picked opening A, no changes, OK'd the read. eleven_voice full: 79 paragraphs, 17,412 characters, all stitched, missing 0 / stale 0. Real narration 1,125 s at 163 words/min (speed 1.08 gave the same 2.719 words/s as New Mexico at 1.0; docs/voice-pace.json now measured at 1.08). Listening file 19:18 (build/eleven/upper-peninsula/upper-peninsula_full_listen.mp3) + 12-s outro = about 19:30. seams: 16 joins beyond the voice's own breaks (0:53, 1:13, 1:54, 2:51, 6:04, 6:15, 6:28, 6:49, 9:58, 10:40, 11:46, 12:49, 13:30, 13:47, 17:37, 18:55) -> user listens; re-read single paragraphs only if a join is audible. NEXT: user's listening verdict, then STAGE 2 shots.
- 2026-12-13 ~02:50 TR: user listened: 'İyi, görsellere geç' (joins fine, no re-reads). STAGE 2 STARTED for upper-peninsula. Plan: (1) geo/make_regions.py (copy of NM's: cb_2023_us_county_5m + co-est2025 + Gazetteer in .cache/geo) -> up.geojson (15 U.P. counties, county lines inside), county_keweenaw / county_houghton / county_ontonagon, lp.geojson (Lower Peninsula, neutral), toledo_strip.geojson (Ohio counties Williams/Fulton/Lucas north of 41.62 N = between the Fulton and Harris lines, approximate); print areas. (2) build_script.py STAGE 2 on the NM model (helpers near/place/m/step/fresh/v/sat/photo/film/doc/stat/chart/P, prefit_views): every chapter opens on a painted map with its region @red; photos from build/media/up/*/candidates.md (Commons, >= 1,400 px; inventory in research.md); devices: 4-8 from_map photos, 2-4 then-and-now ('now'), a year stamp; a photo or map frame at most twice, 60 s apart; satellite close views for Gay stamp sands, Tilden/Empire pits, Soo Locks, Mackinac Bridge, Seney pools; then episode_check must print OK. (3) Local checks, then ONE final render on Actions for the user. DONE so far: episodes/upper-peninsula/visuals.md = exact Commons picture list + shot plan per paragraph (15 new find_media searches 2026-12-13 in build/media/up/x-*). geo/make_regions.py DONE (up 16,980 sq mi cartographic incl. near-shore water; lp; county_keweenaw/houghton/ontonagon; copper3; ceded1842 approx; toledo_strip 494 sq mi approx). build_script STAGE 2 DONE 2026-12-13: 169 hand-placed shots (69 maps, 61 photos, 32 stat cards, 7 charts); regions + iron4.geojson (Marquette/Dickinson/Iron/Gogebic) and superior.geojson (Natural Earth); devices: from_map x5 (boulder, Quincy, Fayette, Isle Royale, Ontonagon), now x3 (Lake Linden, Marquette harbor c1908, Houghton 1906), year stamps 1910/1835/1836/1842/1913/1968/1844/1867/1896/1975/1995/1957/1995/1975/1910; soft photos swapped (Jackson -> BEP engraving, Hiawatha 2018 + North Country Trail, C&H no 2 dropped, Soo 19th c. dropped, Isle Royale -> Mount Franklin); episode_check: OK, ready to render (18.2 min estimate; 58 review notes: holds, no FIX); factcheck.md +66 on-screen rows (#115-180, 0 FIX, 0 empty). NEXT: ONE final render on Actions, download, delete release/artifacts, user reviews.
- 2026-12-13 ~10:50 TR: UP RENDERS 1-2 FAILED at the map sharpness check (no video made, nothing left on GitHub): render 1 (818ca35) Soo Locks 0.08 deg detail 0.46 + Ontonagon 0.10 deg 0.50; render 2 (dc0d273) the Soo push-in to 0.155 deg 0.44. Cause: both views touch Canada / open Lake Superior, so naip.mosaic refuses them (>1 % without photographs) and Sentinel-2's 10 m pixels get stretched. Fix 076fb6f: Soo opens at 0.4 deg, pushes in to 0.25. Render 3 = run 49081653456 started 07:24 UTC. NEW DEFAULT: tools/episode_check.py close_views() asks NAIP (naip.coverage, small image, cached in .cache/naip/coverage.json) for every satellite step stretched >1.2x beyond Sentinel-2 (Landsat before 2016) and FIXes the ones NAIP cannot cover; tested: flags exactly the 3 + 1 failed views of renders 1-2, 0 on 076fb6f. Then-and-now 'now' views (Sentinel-2 only, 0.08-0.1 deg) are not measured by any check: the user judges them in review. NEXT: render 3 -> fetch_episode -Delete, user reviews.
- 2026-12-13 11:20 TR: UP RENDER 3 OK (run 49081653456, commit 076fb6f): 19:31 (28,111 frames), map sharpness OK (20 close stops, 8 soft notes: Keweenaw 3:20-3:28 0.57-0.58, Gay 7:03-7:12, Soo 8:30-8:37, Ontonagon 9:54 at Sentinel-2's own pixel size). Downloaded to %USERPROFILE%\Videos\yt-pipeline\upper-peninsula\upper-peninsula.mp4 (736 MB); release + tag deleted, 0 artifacts. Then-and-now at 5:02, 13:21, 15:42. NEXT: user reviews (no Claude frame audit); after the user's OK: frame_audit --approve, cover (template C, own imagery, A/B), upload Sunday 2026-12-27 23:00 UTC, category 24.
- 2026-12-13 ~16:00 TR (13:00 UTC): USER REVIEWED UP render 3: "video gayet güzel"; two changes. (1) 9:27 Fayette close view was all water: FAYETTE place/from_map/sat at -86.792 = 10 km out in Big Bay de Noc; now -86.668, 45.717 (Wikipedia Fayette Historic State Park; the Commons photo's camera 45.7199, -86.6699); NAIP covers it (townsite + Snail Shell Harbor in the middle). (2) END CARD NEW DEFAULT: nothing baked inside the neon frames/ring (user: a baked cover or channel picture is not clickable; YouTube's end screen elements are): endcard.cover/RELATED_FILE/PROFILE removed, EndCard.tsx draws empty screens; after upload Claude sets Studio: box 1 end_screen_related, box 2 İzleyici için en iyisi, Abone ol in the ring. Colab T4 discussed: user stays on GitHub Actions. tsc OK, episode_check OK. Render 4 = run 49112923999 (c485b3b) started 13:03 UTC. NEXT: fetch -Delete, user reviews.
- 2026-12-13 ~16:15 TR: TEXAS end screen (NRngddoDztk, user OK 'evet, Texas'a abone ol öğesini ekle'): Abone ol: Ink & Orbit added 17:20:12-17:35:18 (same span as the 2 videos), bottom-left (overlay 480x270: left 51.5, top 154.7, 74 px); video 1 (The Vanishing Water...) moved up to top 35.3 so they do not touch (below the videos only 71 px is allowed, the circle needs 74); video 2 (En son yükleme) unchanged under the question card. Saved, reopened: 3 elements. NM already has 2 videos + Abone ol. Decision (user, 2026-12-13): Texas/NM video files stay as they are (YouTube cannot replace a file; neon frames start with the Upper Peninsula).
- 2026-12-13 16:46 TR: UP RENDER 4 OK (run 49112923999, c485b3b, 36 min): 19:31, map sharpness OK (8 soft notes as before); downloaded over render 3 (737.7 MB), release + tag deleted, 0 artifacts. Claude checked the two changed places: 9:27 shows Fayette townsite + Snail Shell Harbor with the marker on it; the end card shows empty WATCH NEXT / FOR YOU frames + empty SUBSCRIBE ring. Studio end screen from 19:22:13. NEXT: user reviews 9:24-9:30 + the last 9 s; after OK: frame_audit --approve, covers (template C, A/B), upload Sunday 2026-12-27 23:00 UTC cat 24, then Studio end screen: box 1 end_screen_related, box 2 İzleyici için en iyisi, Abone ol in the ring (import from New Mexico, compare with endcard.LAYOUT).
- 2026-12-13 ~18:30 TR: USER OK on render 4 ('evet izledim güzel olmuş') and on the covers ('Kapaklar iyi, yükle'). frame_audit --approve done (flags accepted: heuristic classes, user watched). Covers (package.py, template C): A '29% OF THE LAND / 3% OF THE PEOPLE' Copper Harbor aerial, B 'MICHIGAN DIDN'T WANT IT' Mackinac Bridge, C 'THE 51ST STATE?' ore dock. playlists.json: upper-peninsula in both 'Why Almost Nobody Lives Here' lists. RUNNING: upscale_4k (venv) -> yt_upload upper-peninsula --publish-at 2026-12-27T23:00:00Z (SYSTEM python: the venv has no google libs). NEXT after upload: Chrome Studio: Test & Compare (cover_A/B/C, 'Yalnızca küçük resim'), end screen = 'Videodan içe aktar' New Mexico (ZWFjF4tT0jM), box 1 -> Northern Maine (MaiFqokoUdM), box 2 İzleyici için en iyisi, Abone ol; all from 19:22:13 to the end; save, reopen, compare overlay-item styles with endcard.LAYOUT (video1 0.0985,0.1476 / video2 0.5798,0.1476 / 0.3228; subscribe 0.5005,0.7101,d 0.1544 of the 480x270 preview), screenshot to the user. Texas goes public tonight 23:00 UTC: pinned comment + A/B check after that.
- 2026-12-13 ~19:00 TR: UPPER PENINSULA UPLOADED: fHSIFTVqUKg, private, publishAt 2026-12-27T23:00Z (Sunday), 4K
  (3,634 MB), captions en uploaded, thumbnail cover.jpg (A), both "Why Almost Nobody Lives Here" playlists. YouTube
  still processing at upload end. NEXT in Studio (Chrome) once processed: A/B covers (B, C) and the end screen
  (import New Mexico ZWFjF4tT0jM; box 1 = Northern Maine MaiFqokoUdM; box 2 = best for viewer; subscribe; 19:22:13 to
  the end; re-measure against endcard.LAYOUT + screenshot for the user).
- 2026-12-13 COMMUNITY (user: "bundan sonra bütün videolar için böyle 2 gönderi"; plus posts every 2-3 days between
  videos): Texas poll LIVE; scheduled: Texas card 14 Dec 02:30 TR, Maine quiz 16 Dec 20:00, free-house poll 18 Dec
  20:00, NM quiz 20 Dec 20:00 (replaced the 18 Dec poll at the user's request), NM card 21 Dec 02:30, UP quiz 27 Dec
  20:00, UP card 28 Dec 02:30. To prepare: map quiz 23 Dec, next-topic vote 25 Dec (show the user first).
- 2026-12-13 ~19:45 TR: UP STUDIO STEPS DONE (Chrome; YouTube finished processing: hd, PT19M32S). End screen:
  'Videodan içe aktar' New Mexico, box 1 -> Northern Maine (MaiFqokoUdM), box 2 İzleyici için en iyisi, Abone ol,
  all three 19:22:13-19:31:07 (Studio's end); saved, reopened, measured: video1 0.0985/0.1476/0.3228, video2
  0.5798/0.1476, subscribe centre 0.5005/0.7101 w 0.1544 = endcard.LAYOUT to 4 decimals; the preview shows YouTube's
  boxes and the circle inside the neon frames (the user's question answered). A/B test (thumbnail only): A '29% OF
  THE LAND', B 'MICHIGAN DIDN'T WANT IT', C 'THE 51ST STATE?'; page saved; Studio: 'cannot run, the video is not
  public' -> starts by itself at 2026-12-27 23:00Z. Community: UP quiz 27 Dec 20:00 TR (isCorrect f,f,T) + card
  28 Dec 02:30 TR verified in Planlananlar. NEXT: Texas public 14 Dec 02:00 TR -> pinned comment + A/B check; map
  quiz 23 Dec + next-topic vote 25 Dec drafts to show the user.
- 2026-12-13 ~21:30 TR: Texas description 'Watch next' title fixed (API; title/category/9 tags unchanged). Rival report
  (30 d, docs/rival-report-2026-12-13.md) + demand checks: West Virginia/Appalachia PASS 6, Alaska PASS 5 (mostly
  off-topic), South Texas / Texas Big Bend / North of SF FAIL. USER CHOSE 3 JAN TOPIC = WEST VIRGINIA COAL COUNTRY.
  Style study of Coordinate X + Ground Truth Atlas (docs/style-study-coordinate-x-2026-12-13.md); user picked: one-map
  hook (UP ~40-s test clip first), script rules (3-4 numbers in minute 1, ~17-20-word sentences, map-pointing lines,
  varied teaser phrase), photo board + 2x2 grid. UP title: user wants <=55-char myth-bust options (shown, waiting).
  Census key: user to run setx CENSUS_API_KEY themself, then say 'tamam'. NEXT: WV research + gate 1; script rules
  into docs; renderer work + UP test clip; Texas public 02:00 TR -> pinned comment + A/B check.
- 2026-12-13 ~22:00 TR: CENSUS_API_KEY set by the user, tested OK (WV 2020 = 1,793,716; key never printed). UP TITLE
  changed by the user's choice (myth-bust, GTA lesson): "Why Michigan's Upper Peninsula Is Empty (Not Just Snow)"
  (55 chars; API update kept description, 12 tags, category 24; script.json title updated). Thumbnail A/B unchanged.
- 2026-12-13 ~22:30 TR: SCRIPT RULES DONE (commit): hook-guide rules 6/12 amended + 14-18 (one-map hook, 3-4 numbers in
  minute 1, 17-20-word sentences, map-pointing lines, new teaser phrase); hook_check +FEW NUMS/MAP LINE/FLOW/FRESH
  (our hooks 5-6/10, rivals 7-9/10); episode_check flow_rules (FIX for new scripts, notes for voiced ones; UP still OK).
  STARTED West Virginia coal country (slug west-virginia-coal, 3 Jan 2027): rival transcripts -> competitors.md, then
  research.md (Census API key works), outline + budget, 5 titles, 3 openings (hook_check 10 rules), cover idea -> gate 1.
  Renderer work (one-map hook: callout numbers on the map, layer entrance animations, gentle turn; photo board with
  'place, year' caption + 2x2 grid) + UP ~40-s test clip: after WV gate 1 is with the user.
- 2026-12-13 ~21:45 TR: all data keys tested OK (BLS, FRED, DATA_GOV = NPS + Smithsonian, NOAA, NASS; BEA skipped).
  Aiden Maps studied (docs/style-study-aiden-maps-2026-12-13.md). USER DECISION: the 3 Jan West Virginia video
  integrates CX + GTA + Aiden Maps lessons in our own look (docs/plan-wv-style-integration-2026-12-13.md); 3D terrain
  YES after a test clip the user OKs; one of three A/B covers = relief/3D map cover. Next: WV research -> gate 1;
  devices (callout, measure line, entrance animations, cross-section, relief base, photo board) + UP hook test clip.
- 2026-12-13 ~22:30 TR: WV research verified + committed (only state below 1950; 40 of 55 counties smaller; McDowell
  -82.9 %; deaths over births; LFPR 53.8 % lowest; 1940 peak 130,457 miners; MSHA 2000-2026; land study 2013;
  Pericak 2018). EIA 2025: WY 211.7 M t, WV 80.8 M t (2nd). Gate-1 draft: episodes/west-virginia-coal/outline.md
  (5 titles, covers C1/C2 + relief map, openings A and B 10/10 on hook_check, 8 chapters, 2,950 words = 18.6 min).
  NEW: pipeline/dem.py (USGS 3DEP, tiled + retries; slope, mask, profile) + tools/terrain_stats.py (flat-land share);
  WV + Ohio measurement running (3DEP 504s on one big request -> 1000-px tiles). Opening C waits for it.
- 2026-12-13 ~22:50 TR: flat-land measurement done (WV 19.4 % under 5 deg vs Ohio 80.2 %; mean slope 11.9 vs 2.8 deg).
  GATE 1 PASSED: user picked title "Why West Virginia Keeps Losing People (Not Just Coal)" + opening C (flat ground,
  hook_check 10/10). Next: verify the remaining facts, narration draft -> fact-check -> user's text OK -> voice;
  devices + UP hook test clip in parallel.
- 2026-12-13 ~23:20 TR: events verified (Blair Mountain, Buffalo Creek >=118, 2016 floods 23, New River Gorge 2020 +
  1.8 M visitors 2024). NARRATION DRAFT 1: episodes/west-virginia-coal/drafts/narration.md, 1,830 words (target 2,950,
  min 2,580), 19.7 words/sentence, 20 open [CHECK]/[MEASURE]/[ADD] marks. NEXT: fill with sourced material, no filler:
  ch1 cross-section numbers near Welch (dem.profile) + flat land made by mining; ch2 N&W dates, company towns, McDowell
  migrants; ch3 Hobet Landsat + valley fills; ch4 McDowell's top owners (land study Table 3.4 text) + task force on
  taxes; ch5 Buffalo Creek report details; ch6 median age (ACS), Hillbilly Highway source, overdose rate (CDC, one
  line), Ascend WV; ch7 park economy, Hatfield-McCoy Trails. Then fact-check -> humanizer edit -> Turkish summary for
  the user's text OK -> voice. Tonight 02:00 TR: Texas public -> comment + pin + A/B check (user writes).
- 2026-12-13 ~23:45 TR: user asked "has the test render started?" -> NOT YET (devices not coded). User: test clips
  SILENT, no ElevenLabs. PRIORITY NOW: code the devices (callout numbers on the map, thin leader labels, measure line,
  layer entrance animations, cross-section block, height-coloured relief base) and render a ~40-s SILENT West
  Virginia hook test clip (opening C timing at 167 wpm) on Actions; then 3D terrain test. WV script fill after that.
  Geoff video studied: "(c) MapTiler" = paid for commercial use; we use NAIP + Sentinel-2 + 3DEP + OSM instead.
- 2026-12-13 ~22:40 TR: DEVICES CODED + TEST RENDER STARTED (commit d908f93, Actions run 49154605992, slug
  wv-hook-test, thumbnails off). New: pipeline/terrain.py (3DEP height-coloured shaded relief, script.map_terrain,
  opaque up to 22 deg, fades out by 30; water stays satellite; NE rivers over it), map elements callout (+count_from),
  measure ("{d}" = geodesic length), place kind "pin"; shot type "profile" (ProfileScene, heights exaggeration on
  screen); script.test_clip (silent, any length, no outro/end card/music/sfx). Measured: Keystone valley floor 140 m,
  ridges ~300 m above (3DEP 10 m). Next: download (delete the release), give the user the path; user reviews; then
  the 3D terrain test. User asked about EVREN (SSB AI platform, e-Devlet): answered NO for renders (H200 = AI compute,
  Remotion is CPU/Chrome; credits from labelling; purpose/terms unclear); offered parallel Actions render chunks instead.
- 2026-12-13 ~22:55 TR: TEST CLIP DONE (run 49154605992, ~14 min): 51.3 s silent, downloaded to
  %USERPROFILE%\Videos\yt-pipeline\wv-hook-test\wv-hook-test.mp4, release + tag deleted. Profile 7.0 km, 491-805 m,
  heights x6. 2 terrain views fell back to satellite (3DEP "image file is truncated"): dem._request_merc now retries
  truncated images. WAITING: the user's review of the clip.
- 2026-12-13 ~23:10 TR: user reviewed the 2D test clip: liked it; fix = US-view callouts too close to the right edge
  (DONE db9dfc0: callouts stay inside the safe area). User: prepare everything for 3 Jan and take the full render, but
  FIRST a 3D terrain test clip (picked "Önce 3D deneme klibi"). Plan: .omc/plans/wv-3d-terrain-test.md (local).
- 2026-12-14 ~00:05 TR: 3D TEST CLIP DONE (commit fe9b681, run 49162524057): 19.4 s silent, 2 terrain3d shots (Keystone
  10 km x2, southern coalfields 50 km x2.5), swangle WebGL works on the runner. Downloaded to
  %USERPROFILE%\Videos\yt-pipeline\wv-3d-test\wv-3d-test.mp4; release + tag deleted. WAITING: the user's verdict on 3D;
  then WV full production (plan step 8 in .omc/plans/wv-3d-terrain-test.md).
- 2026-12-14 ~05:30 TR: TEXAS POST-PUBLISH DONE (NRngddoDztk public since 13 Dec 23:00Z): comment posted via API and pinned
  in Studio ("sabitlendi" shown); thumbnail A/B test running ("Test ediliyor...", A/B/C); community card published on time;
  4K, 2 playlists. Channel trailer left on Namibia A9ClOEqdqVE (user's choice 12 Dec, replaces the old "Texas as trailer"
  note; re-check after Texas's first week). STILL WAITING: the user's verdict on the 3D test clip. NEXT: WV narration
  fill (1,830 -> ~2,950 words, 20 marks), does not depend on the 3D verdict.
- 2026-12-14 ~05:45 TR: USER VERDICT ON 3D: "3d olsun ama sürekli değil, yer yer, çok kullanmana gerek yok" -> WV gets 2-3
  short terrain3d shots (hook or ch1 valley, ch3 or ch7), the rest on the normal maps. NOW: WV narration fill.
- 2026-12-14 ~07:00 TR: WV NARRATION DRAFT 2 DONE (episodes/west-virginia-coal/drafts/narration.md): ~3,000 words, 18.3 min at
  the narrator's pace, avg sentence 17 words, 0 open marks; sources per paragraph, new facts in research.md "Verified
  2026-12-14". Opening C kept, two small changes to show the user (Ohio clause cut: it said the opposite aloud; "Today on
  Ink & Orbit" added). WAITING: the user's text OK on the Turkish summary. Then: factcheck.md pass, ElevenLabs full read,
  script.json with the new devices, 2-3 terrain3d shots (ch1 Keystone, ch3 or ch7 gorge).
- 2026-12-14 ~07:30 TR: USER OK'D THE WV TEXT AND THE ELEVENLABS READ ("tamam devam et", after the Turkish summary incl. the two
  opening changes). Text = drafts/narration.md (2,997 words, 16,975 characters; credits left 104,187). ORDER NOW: (1) last
  fact-check pass -> episodes/west-virginia-coal/factcheck.md; (2) build_script.py (copy UP's structure: strips [sources],
  [ASK] -> ask cards) -> script.json text LOCKED; (3) pronunciations.json; (4) eleven_voice.py full --yes, seams, listen
  file for the user; (5) pictures with the new devices, 3D only 2-3 short shots.
- 2026-12-14 ~08:00 TR: WV TEXT LOCKED + committed locally (684f00e, not pushed yet). factcheck.md: 91 claims, 0 FIX. Stage-1
  build_script.py + script.json (61 paragraphs, c01-c09), pronunciations.json. FULL ELEVENLABS READ STARTED in the
  background (16,765 characters, speed 1.08). If it stopped half way: `eleven_voice.py check west-virginia-coal`, then
  `full west-virginia-coal --yes` again (reads only missing paragraphs). THEN: seams -> listen -> give the user
  build/eleven/west-virginia-coal/west-virginia-coal_full_listen.mp3 (full Windows path) -> commit voice/ + push ->
  stage 2 pictures: reuse the hook map of episodes/wv-hook-test (anchor "far fewer" is gone from the text), the
  Keystone profile for P3 and again with water for P38, terrain3d at P3 and P53 (+ P24 at most), chart P21, Hobet Landsat
  1984/2015 P24, NARA 541004 for P57, county change map P50.
- 2026-12-14 ~08:10 TR: USER: check the ElevenLabs credits while going on; the credits must carry 6 videos on average, write
  the texts to that. Balance 104,187 before the WV read, renewal 2027-01-06 18:16 UTC. PLAN: WV (16,765) + 5 more scripts of
  ~16,500 characters (max 17,000), read before 6 Jan; slots 10, 17, 24, 31 Jan, 7 Feb 23:00 UTC; ~4,900 reserve for fixes.
  Rule saved in memory + eleven-voice skill. NEXT besides the WV pictures: topic shortlist with a same-day demand check for
  the 5 slots -> the user picks -> research, opening choice, text, OK, read (about one text every 4 days).
- 2026-12-14 ~08:30 TR: WV VOICE DONE: 61/61 paragraphs, 18:00 in the listening file
  (build/eleven/west-virginia-coal/west-virginia-coal_full_listen.mp3), measured 171 words/min. 13 joins flagged; levels
  checked: every paragraph sits between -18.4 and -20.6 dB, the flags are falling sentence ends (loudest step 11:56).
  Names for the user to listen to: Hobet 8:03, Matewan 5:22, Monongah 5:02, Muncy 7:22, Hickam 14:15, Appalachia 1:14.
  WAITING: the user's listen. Voice files committed locally; push after the user's OK (before the render at the latest).
- 2026-12-14 ~06:15 TR (the two entries above say ~08:10 and ~08:30, their clock was wrong): CREDIT PLAN CORRECTED. The usage
  history shows 0.44 credits per character: the WV read cost 7,375 credits, not 16,763. 96,812 left = about 13 reads, so
  credits limit nothing: 5 more scripts at the normal ~2,950 words, no need to rush them all before 6 Jan. Topic shortlist
  with the same-day demand check: docs/topic-candidates-2026-12-14.md. Unused credits roll over on the same plan (help
  center: up to twice the monthly quota), so 6 Jan is no deadline. WAITING: the user picks the topics + listens to WV.
- 2026-12-14 ~06:25 TR: USER: "önce 3 ocağı halledelim, devamına sonra bakarız" -> topic choice PARKED; only WV until it is
  rendered. NOW: stage 2 pictures of episodes/west-virginia-coal/build_script.py.
- 2026-12-14 ~06:45 TR: WV STAGE 2 STARTED. Photos chosen: episodes/west-virginia-coal/visuals.md. Coding two small features:
  MapSpec.satellite (a map block shown as satellite although map_terrain is on: Hobet 1984/2015 wipe, close views) and
  Profile.rain / water_m (rain runs down the slopes, water rises in the valley: P38). THEN: build_script.py stage 2 (helpers
  from upper-peninsula: near/place/m/step/v/sat/photo/stat/chart/route/P), geo regions (Logan, Mingo, Berkeley, 3 change classes,
  Central Appalachia skipped), episode_check --> 0 FIX, silent/normal full render.
- 2026-12-14 ~07:30 TR: ALL WV SHOTS WRITTEN: episodes/west-virginia-coal/shots.py (not run yet). REMAINING, in order:
  (1) helpers.py next to it = episodes/upper-peninsula/build_script.py lines 46-157 (near ... P, SHOTS, PARA_KW; P must get TEXT)
  (2) geo/creeks.json {"elkhorn","tug","buffalo": [[lon,lat],...]} from USGS NHD (layer 6, gnis_name; the server gave 504 at 06:40,
      retry; else trace from 3DEP lowest ground through the towns); county_fayette.geojson in make_regions.py
  (3) two-series line chart: schema.Chart.second {unit, data, highlight, at} + ChartScene (each line on its own scale) for P21
  (4) build_script.py: import shots, attach SHOTS/PARA_KW as upper-peninsula lines 665-672, beats 678-722, prefit_views 724-777;
      script.sources += NHD, Landsat/Sentinel, "routes approximate"
  (5) check PH_JFK's exact Commons name + licence; (6) python tools/episode_check.py west-virginia-coal -> 0 FIX
  (7) covers (2 template C + 1 relief map); (8) commit + push (voice files too: the runner needs them) -> full render.
  Code already done: MapSpec.satellite, Profile.flood_m, timeline keeps satellite/terrain blocks apart (tsc clean, not committed).
  The user listens to the voice meanwhile; a fixed paragraph does not move the pictures (anchors are words).
- 2026-12-14 ~08:20 TR: WV stage 2 BUILDS (147 shots: 62 maps, 51 photos, 4 films, 19 stats, 4 charts, 2 documents, 3 profiles,
  2 terrain3d). Done: helpers.py, geo/creeks.json (make_creeks.py), county_fayette, two-line chart (schema Chart.second,
  ChartScene TwoLines), build_script.py. Next: episode_check (slow on first run: run in the background, > 10 min), fix FIX
  lines, look at a storyboard/stills of the new scenes (flood profile, two-line chart), covers, push, full render.
- 2026-12-14 ~07:20 TR (real clock): WV episode_check CLEAN (0 FIX, photos checked; close-view NAIP check skipped, server slow).
  New: Shot.photo_restore (9 soft old scans rebuilt on the runner). Pushed to origin. STORYBOARD run 49210993508 started
  (look at the flood profile, two-line chart, satellite blocks, restored scans), then the full render. Covers being made meanwhile.
- 2026-12-14 ~07:40 TR: WV covers written (episodes/west-virginia-coal/cover_photo.json): A bridge "FEWER PEOPLE THAN IN 1950",
  B Elkhorn "83% OF ITS PEOPLE GONE" (McDowell County), C relief map "NO ROOM TO GROW" (new "relief" option of tools/cover_photo.py).
  Files are made at packaging time with tools/package.py; preview sheets in build/wv_covers.jpg and build/wv_cover_c.jpg.
- 2026-12-14 ~10:10 TR: storyboard run 49210993508 was CANCELLED by the 150-min limit: USGS 3DEP was very slow / erroring and dem.py
  waited up to 4 x 300 s per tile. Fixed: 90 s waits and AWS terrain tiles (terrarium) as the second source (median difference 1.4 m),
  job limit 240 min, unbuffered log. The finished half is in the assets cache. Storyboard started again (see the run list).
- 2026-12-14 ~10:45 TR: 2nd storyboard run: prepare finished in 31 min, 3 photos refused (Matewan aerial, courthouse, continuous miner).
  Fixed: detail is measured at the shown width (portraits), photo_restore tries 900/720/560 px. 3rd storyboard run started.
- 2026-12-14 ~11:00 TR: 3rd/4th storyboard runs stopped on 2 photos still soft after the rebuild; replaced (P17 courthouse -> map of
  Welch, P20 -> LOC nclc.01050, Gary 1908). All photos pass locally. New storyboard run started; then the full render.
- 2026-12-14 ~11:10 TR: STORYBOARD OK (run 49237720380, build/wv_sb/). To fix before the full render: (a) film_start 486 and 240 land on
  intertitles (P10, P12); (b) P9 last step and P24 Hobet step "By 2015" have no view, so the camera jumps wide (give a view / drop
  the callout step in the compare shot); (c) P7 caption runs into the question card (shorten).
- 2026-12-14 ~11:30 TR: storyboard findings FIXED (film starts 493/157/252, hold_views() keeps the camera on mark-only steps, Hobet wipe
  without a second step, chart unit, shorter captions); episode_check clean (a held camera now counts once). STILLS run started for the
  flood profile, the Hobet wipe and the fixed moments; if fine -> FULL render (thumbnails=false), then download, delete the release.
- 2026-12-14 ~12:00 TR: stills OK (run 49241294823) except the flood cross-section (water too thin): now 0.8 km around Keystone, rain drawn,
  bright water surface; Hobet view moved off the locator. Second small STILLS run, then the FULL render.
- 2026-12-14 ~12:25 TR: stills run 49242863540 failed: Planetary Computer gives no Landsat token (502) for the moved Hobet view; view moved BACK to (-81.95, 38.08, 0.3), which is in the runner's cache. Do not move it.
- 2026-12-14 ~12:00 TR: stills OK (flood scene clear now). **FULL RENDER of west-virginia-coal STARTED: run 49249290848** (thumbnails=false).
  When done: download the release into Videos\yt-pipeline\west-virginia-coal\, check length/size, delete release + tag at once,
  make covers (tools/package.py west-virginia-coal), give the user the full path. No upload before the user's OK (slot 2027-01-03T23:00Z).
- 2026-12-14 13:15 TR: FULL RENDER DONE (run 49249290848, release ep-west-virginia-coal-49249290848, 662.5 MB); downloading to Videos\yt-pipeline\west-virginia-coal, then delete the release + tag.
- 2026-12-14 ~13:20 TR: WV video ON THE PC: Videos\yt-pipeline\west-virginia-coal\west-virginia-coal.mp4 (18:12, 1080p24, 662.5 MB, size checked);
  release, tag and run artifacts deleted. Covers A/B/C + package_sheet made. WAITING for the user's review (picture + voice) and their
  OK; then rival_grid, upload ~30 Dec scheduled 2027-01-03T23:00Z, Studio steps. Then the parked choice of the next 5 topics.
  Title idea for the user: "The Only State With Fewer People Than in 1950" scores 98 with cover C (current title 80).
- 2026-12-14 ~21:00 TR: USER OK on the WV video ("beğendim videoyu 4k yapıp yükleyip api ile yapman gerekenleri ... chrome ile
  yapabilirsin"). Title stays the user's gate-1 choice (the offered title was not answered). Audit approved, 4K made (3,399 MB),
  true peak -0.1 dBTP = ~20 samples in 4 moments, no clipping, sound left as approved. Covers look fine in rival_grid. UPLOAD
  RUNNING (private, publishAt 2027-01-03T23:00Z). Quiz for 3 Jan 20:00 TR scheduled (episodes/west-virginia-coal/community.md).
  NEXT: Studio: A/B covers B + C, end screen (import New Mexico ZWFjF4tT0jM, box 1 = Upper Peninsula fHSIFTVqUKg, start time as
  yt_upload prints), video card post 4 Jan 02:30 TR; then playlists.json video_ids + upper-peninsula id, commit.
- 2026-12-14 ~22:00 TR: WEST VIRGINIA UPLOADED AND SET UP: iwClMflNnOw, private, publishAt 2027-01-03T23:00Z (4 Jan 02:00 TR), 4K
  processed (SD/HD/4K), category 24, captions en serving, cover A, both "Why Almost Nobody Lives Here" playlists. Studio (Chrome):
  A/B test thumbnail-only A/B/C saved (starts at publish); end screen saved, reopened, measured = endcard.LAYOUT (box 1 Upper
  Peninsula fHSIFTVqUKg, public 27 Dec; box 2 best for viewer; subscribe; 18:03:16-18:12:10). Posts scheduled: quiz 3 Jan 20:00 TR,
  video card 4 Jan 02:30 TR. NEXT for WV, after publish (4 Jan 02:00 TR): `yt_upload.py comment --video iwClMflNnOw --slug-of
  west-virginia-coal`, pin it, check that the A/B test runs. Title: the user may still swap to "The Only State With Fewer People
  Than in 1950" (then cover C first). NOW OPEN: the parked choice of the next 5 topics; drafts for the 23 and 25 Dec posts.
- 2026-12-14 ~22:20 TR: USER APPROVED THE NEXT 5 TOPICS in this order (docs/topic-candidates-2026-12-14.md): 10 Jan Far Northern
  California, 17 Jan Northern Pennsylvania, 24 Jan Far West Texas / Big Bend, 31 Jan Ozarks (question "isolated", not "empty"),
  7 Feb Mojave (needs a sharper question); reserve Eastern Kentucky. STARTED 10 Jan: slug northern-california. Steps: rival
  transcripts -> competitors.md, research.md, outline + budget, 5 titles, 3 openings -> gate 1 with the user (no voice/render before).
- 2026-12-14 ~23:00 TR: northern-california: competitors.md written (6 rivals read; demand PASS, 20x-327x). GAP FOUND: 1964 (March tsunami
  at Crescent City + Christmas flood) is in none of them; Klamath dam removal seen from space is ours. research.md has the region
  question, leads, chapter idea and the ordered TODO. NEXT: TODO 1 (population + flat land + federal land), then 1964.
- 2026-12-14 ~22:25 TR: USER: the Texas end screen (NRngddoDztk, public) looks bad (Desktop "video sonu goruntu.png"): boxes at two heights,
  box 2 over the map, subscribe in a corner. New Mexico (ZWFjF4tT0jM, 20 Dec) has the same old ending and its boxes cover the state.
  Proposal drawn: Videos\yt-pipeline\channel\bitis_ekrani_oneri.jpg. Texas: boxes w 0.235 at x 0.095 / 0.742, y 0.20, subscribe
  centre 0.8595/0.655 d 0.135; NM: boxes w 0.28 at x 0.045 / 0.69, y 0.16, subscribe 0.83/0.67 d 0.1543 (Studio's minimum size
  not checked yet). ASKED the user; nothing changed in Studio yet. If NM's layout changes, import later end screens from
  Upper Peninsula or West Virginia instead (endcard.STUDIO_TEMPLATE). northern-california: population, land, federal share and
  slope measured (research.md); NEXT there: 1964 primary pages, chapters, 5 titles, 3 openings -> gate 1.
- 2026-12-17 ~22:35 TR: END SCREENS CHANGED in Studio (user OK; saved, reopened, measured). NEW MEXICO ZWFjF4tT0jM: boxes at
  0.0234 / 0.6549, y 0.1476, subscribe left 0.7391 top 0.5729: the state is clear. TEXAS NRngddoDztk (user picked it in a question):
  both videos stacked left (x 0.0234, y 0.1308 / 0.5245), subscribe right middle (0.7812 / 0.3519), box 2 from 17:21:00. The drawn
  proposal was impossible: Studio's smallest video box is 0.3228. Before today both had already been moved by hand since 14 Dec
  (Texas box 2 was at 0.6549/0.1308, subscribe 0.7391/0.5729). Upper Peninsula and West Virginia checked: exactly endcard.LAYOUT,
  inside the neon frames. Import source for later videos is now WEST VIRGINIA (endcard.STUDIO_TEMPLATE). NEXT: northern-california
  1964 primary pages, chapters, 5 titles, 3 openings -> gate 1.
- 2026-12-17 ~23:20 TR: northern-california GATE 1 DRAFT READY: episodes/northern-california/outline.md (5 titles, 3 openings, 8 chapters,
  2,980 words ~18.8 min, picture inventory); research.md second pass done (1964, road, trees, water, prisons, fire measurement, power).
  ASKED the user: title + opening. After the pick: verify list at the end of outline.md, tsunami photos (NOAA NCEI), then the script.
  Still open: 23 and 25 Dec community drafts; NM goes public 21 Dec 02:00 TR (comment + pin, A/B check).
- 2026-12-17 ~23:30 TR: GATE 1 PASSED (northern-california): title 'Why Only 1% of Californians Live in the Far North', opening A (1964). NOW: verify list
  at the end of outline.md, then drafts/narration.md (~2,980 words) -> Turkish summary -> the user's text OK -> voice.
- 2026-12-17 ~23:55 TR: northern-california drafts/narration.md DRAFT 1 written: 51 paragraphs, ~2,690 words (~16.9 min), 17 words per sentence,
  hook 10/10, 6 question cards + the pinned one (none yet in the fire chapter). TEN [CHECK] marks open: close them (factcheck.md) before the user's text OK. ASKED the user for
  the one-sentence reaction (human touch). NEXT: checks, room for ~200 more words, tsunami photos, Turkish summary -> text OK -> voice.
- 2026-12-18 ~00:15 TR: northern-california narration DRAFT 2: ten checks closed (factcheck.md; two lines were wrong or unsourced and rewritten), 7 question
  cards + pinned. Turkish summary shown to the user: WAITING for the text OK + their one-sentence reaction. Then build_script.py, pronunciations, voice
  (ask credits first), tsunami photos (Navy AD0455763). Also due: drafts of the 23 and 25 Dec posts; NM public 21 Dec 02:00 TR (comment, pin, A/B check).
- 2026-12-17 ~23:00 TR: USER OK on the northern-california text ("evet onaylıyorum seslendirebilirsin"; no reaction sentence given, so none added).
  Stage-1 build_script.py + helpers.py + pronunciations.json made; two more wrong numbers fixed before the voice (P13: 48,000 acres, P27: dams
  1918-1962). FULL ELEVENLABS READ STARTED (52 paragraphs, ~6,535 credits; balance before it 96,812). If it stopped half way: the same command
  `tools/eleven_voice.py full northern-california --yes` reads only what is missing. Then seams, listen file, commit voice/.
- 2026-12-17 ~23:10 TR: northern-california human touch: the user gave a reaction ("beni en çok dükkanına bakmak için geri dönenler etkiledi"),
  saw the English line for the end of chapter 3 and chose NOT to add it. The narration stays as voiced; do not re-offer.
- 2026-12-17 ~23:25 TR: northern-california FULL READ DONE: 52 paragraphs, 6,192 credits (90,620 left, renews 6 Jan 2027 21:16 TR), 13 joins flagged
  (West Virginia had 13 too and was approved). Read faster than projected (180 vs 171 words/min): narration 15:47, video ~16:00 = ~12 s UNDER the
  user's 16:12 floor, prepare would stop. PROPOSED to the user, waiting: ~65 words on federal land at the end of P4 (c02p03; our measurement: 54.9 %
  of the region, Trinity 75.8 %), re-read of that one paragraph ~300 credits. Listening file: build/eleven/northern-california/. NEXT after the
  user's listen + answer: stage 2 (shots.py, tsunami photos).
- 2026-12-17 ~23:05 TR: USER OK on the federal-land passage: added inside P4 (c02p03, before "So there is very little room here"), re-read and stitched to
  both neighbours; its way out is no longer flagged. Narration 16:08, video ~16:20 (OK). 90,314 credits before that re-read (~300). eleven_voice.py
  project() now counts the 12-s ending (WV: 18:12 = real). USER'S RULE for the pictures: "sesle görüntü arasında anlamsız görüntüler gözükmesin": every
  picture shows what the sentence says. NOW: stage 2 (visuals.md, shots.py).
- 2026-12-17 ~23:20 TR: USER WENT TO BED: "sabaha video hazır olmuş olsun ... önerdiğin stili uygulayabilirsin ... izleyip onaylayıp o şekilde yükleriz".
  So: no questions, use my recommended choices; build the pictures, storyboard, FULL RENDER on Actions, download to Videos\yt-pipeline\northern-california,
  delete release + tag, covers. NO UPLOAD before the user's OK. Video must be on the PC by the morning of 2026-12-18.
- 2026-12-18 ~00:00 TR: northern-california pictures FOUND (visuals.md, two passes: flood film places, Navy tsunami photos in media/, the two bears in HAER CA-269-28).
  geo/make_regions.py done (region7, counties, burn_*, federal, flat, wv_over); geo/make_lines.py: lines.json has hwy1, lcg, us199, i5, sr299, trinity, eel, klamath; us101 + nwp
  still fail (a gap). New photo source "repo:" in pipeline/commons.py. NEXT: us101/nwp lines, shots.py (one picture per idea, each matching its sentence), build_script.py
  stage 2, episode_check, storyboard/stills on Actions, full render, download, covers. Time limit: the user wakes up expecting the video.
- 2026-12-18 ~00:55 TR: northern-california STAGE 2 WRITTEN (shots.py: 165 shots, build_script.py assembles them; Route.cross in schema/maps = a line that runs past the frame). Storyboard run started on Actions; then fix, full render (thumbnails=false), download, delete release, covers. No upload before the user's OK.
- 2026-12-18 ~00:25 TR: episode_check clean except photos (Wikimedia throttled this PC, the runner checks them). STORYBOARD RUN 50160624313 (commit 6456feb) is the current one; earlier ones cancelled. Covers A/B/C made (package_sheet.jpg in Videos). NEXT: look at the sheets, fix, full render (thumbnails=false), tools/fetch_episode.ps1, delete release+tag+artifacts.
- 2026-12-18 ~03:00 TR: storyboard 50160624313 FAILED (Iron Gate wipe: Sentinel-2 collection 1 has no Feb-Nov 2022 scenes) -> sentinel.py falls back to the older
  collection "sentinel-2-l2a" for event days, its files already offset-corrected (offset 0). Storyboard 50172928173 FAILED: 7 soft photos (detail < 0.65;
  photo_restore did not lift the Documerica scans). New tools/photo_probe.py (+ tools.yml option) measures Commons candidates on a runner (this PC gets 429
  from upload.wikimedia.org): 7 photos replaced (sawmill 1972, Scotia burner at night, Nixon+LBJ in Eureka 27 Aug 1969, old sawdust burner, Humboldt Bay
  mud flats, California Aqueduct 2012, Downtown Susanville 2). STORYBOARD 50184144089 (commit 44a1a36) running. NEXT: sheets, full render, download.
- 2026-12-18 ~02:55 TR: storyboard 50184144089 PASSED and reviewed (all 17 sheets): fixed quake film starts (34.5 s shaking, 342 s NOAA model; 336 was
  Alaska wreckage under a NOAA caption) and the night burner (543002 read as a burning truck -> 543020). FULL RENDER 50187556696 (commit 08fcc01) running.
  Artifacts deleted. NEXT: fetch_episode.ps1 northern-california -Delete, delete run artifacts, Turkish morning report. No upload before the user's OK.
- 2026-12-18 ~05:25 TR: FULL RENDER 50190338945 DONE (after 50187556696 stopped at the map sharpness check: both dam wipes widened to 0.22 deg).
  Video 16:20.6, 1080p, in C:\Users\MONSTER\Videos\yt-pipeline\northern-california\northern-california.mp4; release, tag and artifacts deleted.
  ElevenLabs 90,018 credits left. WAITING for the user's review; no upload before the OK.
- 2026-12-18 ~06:30 TR: NORTHERN PENNSYLVANIA STARTED (17 Jan; user: "start the next topic while I watch Northern California").
  Slug northern-pennsylvania. Demand re-checked today: PASS (8 at 3x+, best 84x; no rival made the clean "why empty" explainer).
  competitors.md (5 transcripts), research.md, data/make_population.py + measure_land.py, drafts/openings.txt, outline.md (gate 1
  draft). KEY FACTS (own data): the 12 Pennsylvania Wilds counties have FEWER people than in 1900 (481,664 vs 499,856) while the state
  doubled; 22.9 % of the land, 3.69 % of the people; 34.1 % public land (PAD-US); 39.7 % flat (Cameron/Potter 24 %, Lancaster 83 %);
  Forest County 38 % prisoners (2020); the 3 least populous counties of PA are all here. Openings A/B/C 10/10 hook_check; titles 1-5.
  NEXT: user picks title + opening at gate 1; meanwhile verify the leads (oil shares, forest %, Kinzua dates, I-80/I-84, DEP wells).
- 2026-12-18 ~16:15 TR: USER REVIEW of northern-california (watched): lines ran off the frame at 2:50 (red, Last Chance Grade),
  7:25 (blue, Eel), 9:25 (blue, Trinity), 10:23 (blue, Klamath), 12:59 (white, Hwy 299); caption (top left) and question card
  (right) sat half over FRAMED photos' edges (full-screen photos fine; do NOT make every photo full-screen). FIXED in 49743be:
  remotion/src/components/printLayout.ts (caption under the print, question/tags in a column beside it, chapter under it; born
  cards end at the new rect; photoSize from run.py), shots.py line(on=) cuts inside the view (no cross), episode_check
  route_ends. Local stills checked. FULL RENDER 50302677552 started 13:13Z. Then: download, delete release/artifacts, user
  re-watches; after OK: 4K + scheduled upload 2027-01-10T23:00Z + Studio steps. Pennsylvania: gate 1 PASSED (title 1, opening A).
- 2026-12-18 ~17:00 TR: northern-pennsylvania drafts/narration.md DRAFT 1: 49 paragraphs, 2,089 words (target 2,950+: real pace
  3.0 w/s). Research pass 2 in research.md (forest 32 % in 1907, Austin NWS/ASDSO, Pithole AOGHS, Bradford ~75 % of world oil
  1881 per AOGHS, Williamsport millionaires = a claim). NEXT: ~900 more SOURCED words, candidates: Laquin / Masten ghost towns
  (last logs 1925 / 1930), Susquehanna Boom detail, Sawdust War 1872, Pepper Hill fire 1938 (CCC, 8 dead), Kennedy's 1961 reply
  to the Seneca, Cornplanter's grave moved, Johnny Cash 1964 song, Drake 1859, Pithole pipeline 1865; then close every [CHECK],
  fact-check (claim_log), Turkish chapter summary to the user for the TEXT OK. California render 50302677552 running.
- 2026-12-18 ~17:40 TR: Pennsylvania narration draft 1 now 62 paragraphs, 2,677 words (needs ~280-300 more sourced words to pass
  2,950), five ASK cards (P11, P21, P30, P37, P44) + pinned P48. Added: Drake 1859, Pithole teamsters/pipeline, Bradford refinery,
  the boom (352 cribs), Laquin, Mira Lloyd Dock, Pepper Hill fire 1938, Kinzua Viaduct 1882/2003, Kennedy's 1961 letter,
  Cornplanter's reburial + Johnny Cash song, Forest County without inmates, Act 13 fee. Many [CHECK] marks to close before the
  user's text OK. California render 50302677552 watched by a background loop; when done: fetch_episode.ps1 -Delete, delete artifacts.
- 2026-12-18 evening TR: northern-pennsylvania narration draft 2 (2,953 words, hook 10/10, all checks closed) TEXT OK by the user.
  NEXT: shots.py + build_script.py (copy the NC helpers incl. the in-frame line() rule), photo picks from photo_probe run
  50316940420, episode_check, then ElevenLabs credits check and the full read. California render 50302677552 still running.
- 2026-12-18 ~19:00 TR: PA stage 1 done: script.json (2,982 words, 65 paragraphs, 6 question cards; P5b ASK added after the
  text OK, no fact), factcheck.md filled (71 verified, 15 own, 4 attributed, 0 FIX), pronunciations.json. FULL ElevenLabs read
  running locally (task bz3p333n7, pace 3.0 w/s at speed 1.08, ~7,250 credits; 90,018 before). geo/make_regions.py + lines.json
  built (flat threshold 0.36 so drawn ~ measured). visuals.md = picture plan per paragraph. photo_probe round 1 report in
  scratchpad probe_pa (Austin 1911 LOC, Kinzua viaduct before/after, Cherry Springs, elk, CCC, ANF FS photos, Pithole HABS);
  round 2 run 50320041618 (gaps: Bradford, wells, Rothrock, Dock, SCI Forest, lumber). NEXT: shots.py (stage 2), build_script
  stage 2 from NC. California render 50302677552 still running (watcher bjelofr99).
- 2026-12-18 ~21:10 TR: PA voice DONE (65 paragraphs, 17:35, 82,810 credits left; listen file build/eleven/northern-pennsylvania/
  northern-pennsylvania_full_listen.mp3, 16 joins flagged for the user). Stage-2 build_script + shots.py (115 shots, 0 FIX in
  check2; many >8 s holds are notes). Photo rounds 1+2 placed; 1949 USGS Kinzua quad crop in media/kinzua_1949.jpg (pymupdf
  installed in the venv for it). STORYBOARD run 50322825478 started (watcher bt9e0t1g8). California render 50302677552 still
  rendering (watcher bjelofr99). After the storyboard: fetch, delete artifacts, show the user; full PA render only after the user's
  OK on California.
- 2026-12-18 ~21:20 TR: California re-render 50302677552 SUCCESS, fetched to Videos\yt-pipeline\northern-california
  (northern-california.mp4, 16:20, 643 MB); release deleted, 0 artifacts left. Waiting for the user's watch + OK, then 4K,
  scheduled upload 2027-01-10T23:00Z, Studio end screen + A/B covers.
- 2026-12-18 ~21:40 TR: PA storyboard 50322825478 SUCCESS: video 17:48 (1067.5 s, 106 units), 13 sheets in
  Videos\yt-pipeline\northern-pennsylvania\storyboard\storyboard; artifact deleted. Waiting for the user's look at the sheets and
  the California OK; then the full PA render.
- 2026-12-18 ~22:00 TR: USER OK on California ("videoyu izledim 4k yap yükle") + "pennsylvania için devam". RUNNING: frame_audit
  record for NC (local task b0hasp5ad); PA FULL RENDER 50374038899 (watcher bo356upkt). NC NEXT, in order: frame_audit --approve
  "the user watched the whole render and approved it, 2026-12-18" (+ --accept-flags if any); upscale_4k.py northern-california;
  yt_upload.py northern-california --publish-at 2027-01-10T23:00:00Z; Studio via Chrome: A/B covers (cover_A/B/C.jpg in Videos\
  yt-pipeline\northern-california), end screen import from WV iwClMflNnOw with box 1 = Eastern Oregon SLezbWJOSdw; community quiz
  + video card drafts to the USER first; pinned comment after publish (11 Jan 02:00 TR). PA: when the render lands, fetch with
  -Delete, tell the user (path, length), covers via package.py.
- 2026-12-18 ~23:40 TR: NORTHERN CALIFORNIA UPLOADED: MJtPXWn3bDU, private, publishAt 2027-01-10T23:00Z, 4K file (3,259 MB),
  captions en, cover set, both "Why Almost Nobody Lives Here" playlists. (venv python lacks google.auth: run yt_upload.py with the
  SYSTEM python.) User approved ALL community drafts ("evet, hepsini zamanla kur"): 23 Dec map quiz, 25 Dec vote, 30 Dec number
  guess, 1 Jan cabin poll, 6 Jan NC map quiz, 8 Jan poll, 10 Jan NC quiz + 11 Jan 02:30 NC card -> scheduling in Chrome now.
  NEXT: Studio for NC: A/B covers A/B/C, end screen import WV iwClMflNnOw, box 1 Eastern Oregon SLezbWJOSdw.
- 2026-12-19 ~00:30 TR: COMMUNITY SCHEDULED (Chrome, checked in Planlananlar): 25 Dec vote, 30 Dec UP number quiz, 1 Jan cabin
  poll, 8 Jan poll, 10 Jan NC quiz, 11 Jan 02:30 NC video card. Map quizzes 23 Dec + 6 Jan NOT posted: YouTube's quiz composer has
  no post picture (only per-answer images) -> asked the user. PA FULL RENDER fetched: Videos\yt-pipeline\northern-pennsylvania\
  northern-pennsylvania.mp4 (17:47, 573 MB), release + artifacts deleted -> user to watch. NC Studio (A/B covers, end screen) next.
- 2026-12-19 ~01:00 TR: map quizzes SCHEDULED as image posts (user chose this; YouTube quiz posts take no picture): 23 Dec 20:00
  (UP) and 6 Jan 20:00 (NC); pictures redrawn to fit the square preview (build/community, Videos\yt-pipeline\community).
  ANSWER COMMENTS DUE: 24 Dec (B Michigan) and 7 Jan (B California). All 13 scheduled posts checked in Planlananlar.
  NEXT: NC Studio (A/B covers A/B/C, end screen import WV iwClMflNnOw + box 1 SLezbWJOSdw); NM public 21 Dec 02:00 TR ->
  pinned comment + A/B check; user to watch PA (17:47).
- 2026-12-19 ~01:20 TR: NC STUDIO DONE (Chrome): A/B test thumbnail-only A 'ONLY 1% LIVE HERE' / B 'THE TOWN IS GONE' /
  C 'BIGGER THAN WEST VIRGINIA', report says 'Test henüz başlamadı' (starts when public). End screen: imported from WV,
  box 1 = Eastern Oregon SLezbWJOSdw ('Why 13 Counties Want to Leave Oregon'), box 2 İzleyici için en iyisi, Abone ol,
  all 16:11:20-16:20:14; saved. NC is COMPLETE until publish (11 Jan 02:00 TR): then pinned comment
  (`yt_upload.py comment --video MJtPXWn3bDU --slug-of northern-california`, system python) + A/B check.
  OPEN: user watches PA (17:47); 21 Dec NM pinned comment + A/B check; 24 Dec + 7 Jan map-quiz answer comments.
- 2026-12-19 ~01:40 TR: USER (going to sleep): "pennsylvania videosunu izledim 4k yap yükle ... yeni konu için araştırma yap
  videoyu hazırla sabah izler düzenleriz veya direk paylaşırız"; "bana birşey soracaksan önerilen olan cevapları
  verebilirsin" = for this night the user pre-approved the recommended option of every question, INCLUDING the text
  lock + ElevenLabs full read + full render of the next topic (Far West Texas, 24 Jan slot). Night plan:
  (1) PA: frame_audit approved, 4K running, covers A 'THE TOWNS EMPTIED' (Pine Creek Gorge) / B 'THE DAM BROKE'
  (Austin 1911) / C relief 'BIGGER THAN MARYLAND' (land 10,245 > MD 9,711) made; upload with publishAt
  2027-01-17T23:00Z, then Studio A/B + end screen (import from NC MJtPXWn3bDU, box 1 = a related video).
  PA community quiz/card drafts: write, keep for the user's morning OK (do not post).
  (2) Far West Texas: demand re-check, research, outline, script, factcheck, voice (credits check), render on Actions,
  download, report in the morning.
- 2026-12-19 ~03:00 TR: FAR WEST TEXAS (slug far-west-texas, 24 Jan 2027 23:00 UTC): competitors.md, data/population.tsv
  (make_population.py), research.md (all stories web-checked, sources inline), drafts/narration.md draft 1 = 2,901 words
  (PA 2,982 -> 17:47; NC 2,836 -> 16:21), hook_check 9/10 (only miss = checker reads "thirty-two million" as two numbers).
  Title (Claude's pick, user pre-approved recommended): "Why Almost Nobody Lives in Far West Texas". Region = 8 counties
  Brewster, Culberson, Hudspeth, Jeff Davis, Pecos, Presidio, Reeves, Terrell (FIPS 48043 109 229 243 371 377 389 443);
  Loving 48301 "just across the river". NEXT: geo/make_regions.py (region8, El Paso, Loving, counties, Big Bend NP),
  helpers.py/shots.py/build_script.py copied from northern-pennsylvania and rewritten, find_media per chapter,
  claim_log fact-check, episode_check, cover_photo.json, then ElevenLabs full read (credits check) + storyboard/full render.
  PA 4K: frame_audit approved; upscale running (bp50zqhd3); then upload publishAt 2027-01-17T23:00Z + Studio steps.
- 2026-12-19 ~03:40 TR: PENNSYLVANIA UPLOADED: MIuwAvRDUgc, private, publishAt 2027-01-17T23:00Z (18 Jan 02:00 TR), 4K,
  captions en, cover A set, both "Why Almost Nobody Lives Here" playlists. NEXT: Studio A/B (cover_A/B/C) + end screen
  (import WV iwClMflNnOw; box 1 = iwClMflNnOw specific); PA quiz 17 Jan 20:00 TR + card 18 Jan 02:30 TR = drafts for the user.
- 2026-12-19 ~05:00 TR: FAR WEST TEXAS built: geo (make_regions.py, make_lines.py: rail/riogrande/pecos), helpers/shots/
  build_script (141 shots: 64 map, 53 photo, 17 stat, 6 chart, 1 terrain3d), narration 2,905 words after fact softening,
  factcheck.md 125 rows, 0 empty, 0 FIX (data/fill_factcheck.py), pronunciations.json. episode_check: ~17.1 min, notes only.
  ElevenLabs: 82,810 credits before the read; cost ~7,012; FULL READ RUNNING (bn11377a4). NEXT: seams, commit voice/,
  episode_check OK, full render on Actions (no storyboard: user asked for a video by morning), download, delete release.
  PA Studio steps pending: video was still processing at ~03:50 (A/B + end screen disabled until then).
- 2026-12-19 ~05:30 TR: PA STUDIO DONE (Chrome): A/B thumbnail-only A 'THE TOWNS EMPTIED' / B 'THE DAM BROKE' / C 'BIGGER THAN
  MARYLAND'; end screen imported from WV, box 1 = West Virginia iwClMflNnOw, box 2 İzleyici için en iyisi, Abone ol,
  17:38:19-17:47:12; saved. After publish (18 Jan 02:00 TR): `yt_upload.py comment --video MIuwAvRDUgc --slug-of
  northern-pennsylvania` (system python) + A/B check. PA community quiz/card: drafts for the user's OK.
- 2026-12-19 ~06:15 TR: FWT voice done (53 paragraphs, credits ~82.8k before, ~7.0k used); seams flags 6 joins
  (6:17, 8:25, 8:46, 9:04, 11:06, 14:29) for the user's listen. episode_check fixes: repeats removed, soft NARA Terlingua
  + Warnock replaced (HABS Terlingua sheet, Highsmith Terlingua art, Fort Davis view), from_map x4 (Dell City, Sierra
  Blanca train, Mentone, Prada), then-and-now x2 (Ojinaga 1914, Kerr's 1982) -> OK, ready to render (~17.1 min).
  FULL RENDER run 50398782357 started 22:09 UTC. Covers A 'ALMOST EMPTY' (Big Bend) / B 'NOBODY INSIDE' (Prada Marfa
  twilight; first pick had a posing couple -> swapped) / C relief 'BIGGER THAN S. CAROLINA' in build/studio/far-west-texas.
  NOTE for the user: in-video P44 photo PH_PRADA shows a posing couple (CC photo) - offer a swap to the twilight shot.
  NEXT: when the run ends, tools/fetch_episode.ps1 far-west-texas -Delete, delete artifacts, report in Turkish.
- 2026-12-19 ~06:45 TR: FWT FULL RENDER 50398782357 CANCELLED at the 240-min job limit: only 967/25231 frames. Frames 0-100
  fast, 100-500 ~7 s/frame, 500-966 ~19 s/frame = the hook map mc01p01s01 (P0 one-map hook TXV 14.5 deg + P0b night layer
  merged by cut=False; 8 camera moves, 73 overlays, 18 images, lods 10m/50m/110m - the only shot with the 50m LOD; PA hook
  had 60 overlays/10 images and rendered fine). Diagnosis run: stills 50..1000 = run 50430457863 (watcher bhnt8t8fo).
  Likely fix: split P0/P0b (drop cut=False) and/or narrow the Texas view; then re-render.
- 2026-12-19 ~07:20 TR: ROOT CAUSE: build_script prefit widened TXV (and RAINV) to 40.3 deg because "Texas@neutral" (12.5 deg
  tall in Mercator) must fit the safe area; at >=40 deg the map hands off to the globe = ~7-19 s/frame on the runner.
  Fix: no Texas highlight on those maps (state lines show it), TXV 21.5 deg; max span now 24.94. RULE: keep every view
  <25 deg (no 50m LOD, no globe) unless a globe shot is wanted. New full render 50430775155 (queued behind) + timing
  stills 50430786870 (frames 300/600/900/1200, watcher by6z6uknm). If stills are slow, cancel the full render.
- 2026-12-19 ~06:40 TR (03:30 UTC): timing stills (new script): frame 12.5 s 2 s, 25 s 86 s, 37.5 s 77 s, 50 s 0.6 s ->
  the slow part was the NIGHT layer: timeline.group_units joins the next map shot when its view is close, so the
  hook night (P0b) ran on through P1's El Paso map (one 47-s block), and DSKY night (P45/P45b) ran into P46's region map
  (877 frames). maps.py fetches ~6,800-px night rasters per night camera. Fix: P1 starts with a stat card, P46 with a
  photo (blocks break). render.yml timeout 240 -> 355 min (safety). Full render 50432950842 started 03:30 UTC.
  RULE: a night-layer map must be followed by a non-map shot (or a far view) so the night block stays short.
- 2026-12-19 ~06:55 TR: NEXT TOPIC SWAP (user chose "Mojave'yi öne al"): Ozarks demand re-check FAIL today (only Hidden on
  Earth -mvx9OS-cvg 172K 13.2x on topic + a 1902 crime story); search quota then ran out (resets 11:00 TR). MOJAVE moves to
  31 Jan 2027 (slug mojave-desert), Ozarks later/replaced. Re-check Mojave + Ozarks demand after 11:00 TR and report.
  Overlap to avoid: nevada-empty already told Las Vegas 1905/1931, Hoover Dam, Area 51, test site, SNWA water.
- 2026-12-19 ~07:15 TR: MOJAVE (slug mojave-desert, 31 Jan 2027) started while FWT render 50432950842 runs. competitors.md
  (Unlikely Latitudes XShuhPsSc78 = San Bernardino wall/aqueduct/federal/Route 66/California City; Barely Inhabited same
  script; Chris Orr California City 142K; California Uncut dying towns 78K). Measured: EPA L3 ecoregion 14 = 49,301 sq mi,
  3,657,878 people (2020 block groups), Clark Co 2.27M; 90 % of them on 2.4 % of the land (geo/measure_population.py,
  geo/mojave.geojson). data/places.py = 2000/2010/2020 place counts (California City 14,973; Lake Havasu City 57,144;
  Trona CDP 11; Baker 442). Outline idea: hook -> rain wall -> dead lakes & salt towns (borax/Trona) -> built to cross
  (alphabet towns, I-40) -> water passes through (LA Aqueduct 1913, CRA 1939, groundwater) -> Washington's desert
  (China Lake, Fort Irwin mock towns, tortoise) -> what the emptiness is for (plane storage, Goldstone, solar) -> where
  people did go (London Bridge/Lake Havasu vs California City; St. George; Victor/Antelope valleys) -> ending.
- 2026-12-19 ~07:30 TR: MOJAVE research.md (sourced, web-checked; CHECK/skip notes kept), drafts/narration.md DRAFT 1 = ~2,920
  words, hook_check 10/10 (numbers held back: 3.7 M + 90 % in the hook, "2.4 %" goes on screen). Chapters: Wall That Takes the
  Rain / Lakes That Turned to Salt / Built for the Trip Across / Water Goes Straight Through / Desert Washington Kept / What the
  Emptiness Is For / Two Cities on Empty Ground / ending. Title idea: "Why Almost Nobody Lives in the Mojave Desert". NOT
  locked: user must OK the text before any voice. Running: geo/fetch_sma.py (federal share, tiles; P22 has a [FED] gap),
  find_media for 33 subjects -> build/media/mojave-desert/. FWT render 50432950842 still running.
- 2026-12-19 ~07:45 TR: MOJAVE prep: geo/make_lines.py -> lines.json (rail Barstow-Needles, I-15, I-40, Colorado, LA Aqueduct OK;
  rt66, Mojave River, CRA, East Branch end points need retuning). geo/fetch_sma.py: DOD/NPS/USFS/USBR/BIA fetched; BLM, USFWS and
  state layers return "Failed to execute query" from gis.blm.gov (even 0.25-deg tiles) -> federal share still open (P22 CHECK).
  find_media done for 33 subjects -> build/media/mojave-desert/<subject>/candidates.md + sheet.jpg (not yet reviewed).
  NEXT: user reads the draft (text OK + title), then shots/helpers/build_script from far-west-texas, photos, covers.
- 2026-12-19 ~07:40 TR: FWT FULL RENDER 50432950842 SUCCESS (04:35 UTC, ~1 h 55 min): length 17.5 min (1051.3 s, 25,231 frames).
  Downloaded to C:\Users\MONSTER\Videos\yt-pipeline\far-west-texas\far-west-texas.mp4 (589 MB); release deleted; no artifacts.
  Waiting for the user's review. NOT approved for upload.
- 2026-12-19 ~17:30 TR: USER: "mojave planı tamam, devam et. Far West Texas videosunda 11:57 de grafiğin altındaki 2020 ile 2025
  birbirine girmiş. 13:30 da da aynısı var. grafikleri bu şekilde kontrol et. bunları düzenledikten sonra 4k videoyu oluşturup
  yükleyebilirsin. mojave için sürece devam edebilirsin" = FWT UPLOAD APPROVED after the chart fix (publishAt 2027-01-24T23:00Z).
  DONE: ChartScene label layout (years spread + ticks, values placed clear of labels/line/dots, 2 decimals for shares <1) +
  tools/chart_check.py (ChartStill composition; sheet in build/chart_check/<slug>) -> commit f636b51; FWT charts checked clean;
  episode_check OK; FWT FULL RE-RENDER run 50498852926 started 14:27 UTC (watcher bli6hk82c). NEXT for FWT: fetch -Delete,
  frame_audit record + --approve "the user watched the whole render and approved it after the chart fix, 2026-12-19",
  upscale_4k.py far-west-texas, yt_upload.py far-west-texas --publish-at 2027-01-24T23:00:00Z (SYSTEM python), Studio A/B
  (build/studio/far-west-texas cover A/B/C) + end screen (import from WV iwClMflNnOw; box 1 = Texas Panhandle NRngddoDztk),
  FWT community quiz/card drafts for the user. Prada couple photo left as is (user watched, no objection).
  MOJAVE (plan + title OK'd): demand PASS 19 (Johnny Roads cabins/Ivanpah/Death Valley); Ozarks PASS 24 now. Federal share
  measured from BLM SMA cached tiles: 83.4 % federal, 13.6 % private (geo/measure_federal_tiles.py); P22 rewritten; new P25b
  Small Tract Act cabins (Wonder Valley); narration 3,032 words. Lines: all 9 OK (rt66, mojaveriver, cra, eastbranch fixed).
  Photos: picks in build/media/mojave-desert/picks.tsv (Commons category scans scan/, scan2/; scan3 running). NEXT: geo
  regions (PA overlay, parks, bases, Clark, 90 % cells), helpers/shots/build_script from FWT, factcheck, episode_check,
  chart_check, then ask the user for the TEXT LOCK before the ElevenLabs read.
- 2026-12-19 ~18:10 TR: MOJAVE BUILT (commit e80b1ba): geo/make_regions.py (region, pa_over 45,303 sq mi, cells90 1,195 sq mi,
  parks deva/jotr/moja/lake, bases irwin/chinalake/edwards/twentynine, cities), helpers.py, shots.py (hand-placed, photos from
  build/media/mojave-desert/picks.tsv), build_script.py -> script.json: 3,032 words, 52 paragraphs, 146 shots (67 map, 65 photo,
  12 stat, 1 chart, 1 terrain3d), 1 question card. P0 now says "this red line" (no green highlight exists). P6b = Sentinel-2
  wipe late 2023 -> Feb 2024 (Lake Manly) with date RANGES (check they resolve). RUNNING: episode_check mojave-desert ->
  build/mojave_check.txt (task beem7n5xh). NEXT: fix its findings; chart_check; fact-check (claim_log -> factcheck.md);
  cover_photo.json (A empty road PH_ROAD / B London Bridge 'WHY IS THIS HERE?' / C relief 'BIGGER THAN PENNSYLVANIA');
  then the TEXT LOCK question to the user (Turkish chapter summary) before ElevenLabs. FWT render 50498852926 still running
  (15:07 UTC), expected ~16:20 UTC.
- 2026-12-19 ~18:40 TR: Mojave episode_check down to 3 FIX (commit 1ec1ed3): (1) sentences average 15.5 words -> TEXT pass
  (join short sentences to 17-20) before asking the user for the text lock; (2) P29 STS1 now.at "Columbia, touched down on"
  gives 2.5 s, needs a hair more -> use "the first space shuttle,"; (3) from_map on PH_I15 (P14) is 53 s after KELSO ->
  move it to PH_CALPAN in P32 (from_map=[-117.93, 35.15]). Mojave chart_check clean (1 bar chart). Then factcheck
  (claim_log), cover_photo.json, Turkish chapter summary + AskUserQuestion for the TEXT LOCK. FWT render still running.
- 2026-12-19 ~20:10 TR: FWT re-render (chart fix) fetched, release deleted, 0 artifacts; chart frames 11:57/13:30 clean;
  audit approved (--accept-flags), 4K made (2,994 MB), UPLOADED NNiyQ-spd5Q, publishAt 2027-01-24T23:00:00Z, thumbnail set.
  NEXT: Studio A/B (build/studio/far-west-texas A/B/C) + end screen (import from WV iwClMflNnOw, box 1 = NRngddoDztk).
  Waiting for the user: Mojave TEXT LOCK (summary shown), FWT + PA community drafts OK. Mojave factcheck filled (1fd29f9).
- 2026-12-19 ~20:40 TR: FWT Studio done: A/B test (thumbnail only, A/B/C) saved; end screen imported from WV, box 1 =
  Texas Panhandle; added to playlists "Why Almost Nobody Lives Here" + "...: North America" (playlists.json, 430a2ab).
  Note for Mojave: add the slug to docs/playlists.json BEFORE yt_upload. Waiting for the user: Mojave TEXT LOCK; FWT + PA
  community drafts OK.
- 2026-12-19 ~21:00 TR: user OK'd the Mojave text + the community drafts. Mojave voiced (eleven_v4, speed 1.08, 52 paragraphs,
  17:34 of narration, 173 wpm; credits left 68,552), 15 joins flagged (listen file build/eleven/mojave-desert/
  mojave-desert_full_listen.mp3). Commit 9b667b3. RENDER run 50520392460 started 17:57 UTC (watcher bfeqr5vho).
  Community posts SCHEDULED (seen in Planlananlar): PA quiz 17 Jan 20:00 TR, PA card 18 Jan 02:30, FWT quiz 24 Jan 20:00,
  FWT card 25 Jan 02:30. NEXT: fetch Mojave render -> user watches; add mojave-desert to docs/playlists.json before upload;
  slot 7 Feb 23:00 UTC; cover_photo.json still to write (A road / B London Bridge / C relief).

## 2026-12-19 night: retention analysis applied; Mojave render 4
- Retention analysis of all 20 videos with curves (docs/retention-analysis-2026-12-19.md): the roadmap list after the hook question loses 9-22 points; a long first shot, a far-past reason one and chapter starts lose viewers.
- The user approved all five proposals.
  - They are now hook-guide rules 22-26 and script-rules.
  - Checks: hook_check NO LIST, and episode_check flow_rules for the roadmap list, reason one, bare "Reason N." openings and the first change by word 12.
  - Monthly tool: `tools/retention_map.py`. Next run 2027-01-19.
- Mojave render run 1 was cancelled by me in Prepare, which was slow but not stuck (USGS slow).
- Mojave render run 2 stopped at the map sharpness check. Boron view moved inside NAIP coverage; Rogers Dry Lake widened (no NAIP over Edwards AFB).
- Mojave render run 3 was cancelled to cut the P2 roadmap list. P2 now reads "Today on Ink & Orbit, we will also find out how London Bridge ended up out here, but the first reason...", re-read with ElevenLabs.
- Run 4 is 50536328062.
- Decided by the user (2026-12-20, ~00:40 TR):
  - If the user asks for any fix after watching render 4, ONE correction round includes those fixes plus the three retention-rule fixes below, each a re-read.
  - If the user asks for NO fixes, Mojave ships as rendered and the three fixes only apply to the next video (the rules already do).
  - The three fixes:
  - P1's three teasers after the question: at most two, moved before the question (rule 22).
  - Chapter 5 opens "In 1913, ...": rule 24.
  - Chapter 8 opens "In 1958, ...": rule 24.
- Mojave render 4 (50536328062): success.
  - Length 18:02.5.
  - Fetched to Videos\yt-pipeline\mojave-desert. Release deleted, 0 artifacts.
- Voice check (Whisper small on Actions, transcribe.yml save_cache=no):
  - 97 % word match. No skipped or misread sentence; the hard names were read as respelled.
  - "it" in "draw it" (c01p01) may be dropped.
  - Temporary inputs release deleted.
- Waiting for the user to watch. No upload before their OK.
- 2026-12-20 ~14:45 TR: USER watched Mojave render 4 and listed fixes, then: "bunları düzelt. sonrasında 4k yapıp
  yükleyebilirsin" + apply yesterday's retention fixes = MOJAVE UPLOAD APPROVED after this correction round (slot
  2027-02-07T23:00Z). Fixes (commit eac5e80): comparison regions dim their surroundings + dark halo under the white dashes
  (light relief hid the Mojave outline: 1:20 2:48 5:44 7:20 8:06 11:40 16:50 17:05); a new map number on the spot of one
  still up replaces it (0:30); no auto push-in on map shots with callouts + far-pushed callouts fade (1:36 14.3 IN);
  P3 storms arrow reframed above the chapter tag (1:24, STORMV); Death Valley number off the Badwater name; "@tint:quiet"
  areas without names (9:43 eight names hopping during the zoom -> unnamed, then the 3 parks named at "Some of it is";
  P26/P37 unnamed); an area named like a pin in the same step loses its name (California City / Lake Havasu City twice);
  P25 Twentynine Palms pin dropped. Zzyzx caption is right (the Commons file name misspells it "Zyzzyx"). Text: P1 removed
  (rule 22; moving teasers before the question failed hook_check 8/11, P1 removal keeps 11/11), P2 voice c01p04 -> c01p03;
  P16 + P32 open on map lines (rule 24), re-read once (credits 68,402 before). factcheck regenerated (0 empty, 0 FIX),
  episode_check OK, chart_check clean, tsc clean, maps smoke test OK. 2,987 words, ~17.6 min.
  RENDER 5 run 50620753400 started 11:44 UTC (watcher bxdgdlkim). Upload prep: cover_photo.json (A road "90% LIVE ON
  2.4% OF IT" / B London Bridge "WHY IS THIS HERE?" / C relief "BIGGER THAN PENNSYLVANIA"), package.py covers made,
  playlists.json +mojave-desert (2 lists), community.md quiz (California City 400,000 -> 14,973). NEXT: fetch -Delete,
  frame_audit record + --approve "the user watched render 4 and approved upload after the listed fixes, 2026-12-20",
  upscale_4k.py, yt_upload.py mojave-desert --publish-at 2027-02-07T23:00:00Z (SYSTEM python), Studio A/B + end screen,
  community quiz + card scheduled in Chrome.
- 2026-12-20 ~15:45 TR: Mojave RENDER 5 (run 50620753400) SUCCESS in 50 min (asset cache hit): 1068.3 s = 17:48, -14.0 LUFS.
  Fetched (641 MB), release deleted, 0 artifacts. 13 frames at every fixed spot checked: all fixes in place. frame_audit
  approved (--accept-flags, user approved upload). upscale_4k running (b2x9jwj4v). NEXT: yt_upload.py mojave-desert
  --publish-at 2027-02-07T23:00:00Z (SYSTEM python), Studio A/B (package.py covers A/B/C) + end screen, community quiz +
  card (community.md) in Chrome.
- 2026-12-20 ~16:10 TR: MOJAVE UPLOADED: 0hw0LnFYlWY, private, publishAt 2027-02-07T23:00:00Z (8 Feb 02:00 TR), 4K
  (3,272 MB), captions en, cover A set, both "Why Almost Nobody Lives Here" playlists; video_ids + card link committed
  (8285582). Covers for Test & Compare copied to build/studio/mojave-desert/cover_A/B/C.jpg. Chrome extension NOT
  CONNECTED (2 tries): waiting for the user to open Chrome. NEXT in Chrome: Studio A/B (thumbnail only, A/B/C), end screen
  (import from WV iwClMflNnOw, box 1 = NRngddoDztk, 17:39 -> end), community quiz 7 Feb 20:00 TR + card 8 Feb 02:30 TR
  (episodes/mojave-desert/community.md).
- 2026-12-20 ~16:20 TR: USER: "31 ocağa planlanmış videoyu neden atladın" -> my error: Mojave was moved to 31 Jan on
  2026-12-19 (user chose "Mojave'yi öne al"), but I scheduled it 7 Feb from the stale memory description. RESCHEDULED
  0hw0LnFYlWY to publishAt 2027-01-31T23:00:00Z (1 Feb 02:00 TR). community.md: quiz 31 Jan 20:00 TR, card 1 Feb 02:30 TR.
  Memory next-five-topics fixed. 7 Feb slot now open (next episode: Ozarks demand re-check or E. Kentucky).
  Chrome steps still pending (extension not connected).
- 2026-12-20 ~18:10 TR: MOJAVE CHROME STEPS DONE (0hw0LnFYlWY): A/B test 'Yalnızca küçük resim' A (90% LIVE ON 2.4% OF IT)
  / B (WHY IS THIS HERE?) / C (BIGGER THAN PENNSYLVANIA) saved ('Uygun değil' until public). End screen imported from WV,
  box 1 -> Texas 'Why the Texas Panhandle Is Emptying Out' (NRngddoDztk), box 2 'İzleyici için en iyisi', Abone ol; all
  17:39:13-17:48:07; saved, reopened, boxes sit on the neon frames. Community: quiz 31 Jan 2027 20:00 TR + card 1 Feb
  02:30 TR scheduled, both listed in Planlananlar. NEXT: pinned comment + A/B check after 31 Jan 23:00Z.
- 2026-12-20 ~19:00 TR: 7 FEB TOPIC. Same-day demand check (13 candidates): Ozarks FAIL 2, E. Kentucky FAIL 1, Everglades,
  N. Dakota, Labrador, Yukon, Scablands, Big Sur, Molokai FAIL; PASS Salton Sea 9 (all on topic), Baja California 4,
  E. Washington 4 (mixed), Adirondacks 3 (weak). USER CHOSE SALTON SEA (slug salton-sea). Rival transcripts read
  (5) -> competitors.md; research.md started (BoR chronology 2016, census, USGS gauge: lake ~15 ft lower than 2003,
  NOAA normals). NEXT: gate 1 plan to the user.
- 2026-12-20 ~21:00 TR: SALTON SEA gate 1 OK (user: "Uygun, devam et") for the 7-part plan: hook -> the shore that will not
  stay put (Bombay Beach 1976 flood vs -15 ft since 2003) -> accident 1905 + drain by law (Coolidge 1924, AB 461 1968) ->
  heat, salt, smell (die-offs, 2012 odour) -> the Riviera (state park 1955, Salton City 1958, North Shore 1960, storms
  1976-77) -> water to San Diego (QSA 2003, mitigation end 2017, dust, asthma 24 %) -> ending lithium (LBNL 3,400 kt) as an
  open question. ~2,950 words. Openings in drafts/openings.md; USER PICKED B (Bombay Beach drowned in 1976, now the shore
  walks away; hook_check 11/11). Branded line + one loop = the atomic-bomb dummies (Tibbets, BoR). NEXT: write
  drafts/narration.md (hook-guide 22-26), claim_log, then the text OK.
- 2026-12-20 ~22:30 TR: SALTON narration draft 2 = 2,845 words, 50 paragraphs (draft 1 was 2,054: research round 2 added
  sourced material, no filler: other shore towns, drowned Salton station + Torres Martinez land, IID 1911, New River from
  Mexicali, Pacific Flyway refuge, Slab City/Camp Dunlap, where the people went (census 2000-2020), UCI 2025 lungs, gauge
  rates + 2025 inflow, Niland mud spring (Caltrans $11.7 M), Bombay Beach bookend). Open [CHECK]s inside the brackets
  (salt works drowned, 'best fishing' wording, speedboats, San Andreas wording, playa acres). NEXT: user's text OK
  (Turkish summary), then shots.py/build_script.py, claim_log + factcheck, episode_check, voice.
- 2026-12-20 ~23:30 TR: USER OK'd the Salton narration content ("Uygun, devam et", Turkish chapter summary shown). CHECKs
  closed: salt works + Salton station drowned (9th Cir. 1909 case), fishing wording (BoR), speedboats dropped, San Andreas
  terminus (USGS), playa "more than 20,000 acres". P6 "more than a mile" removed until measured (optional: measure the
  shoreline retreat from Landsat 2003 vs 2025 and put the number back). NEXT: shots.py + build_script.py modeled on
  episodes/mojave-desert (maps: lake region, shore towns, Imperial/Coachella valleys, Mexicali; NAIP Salton City grid;
  Landsat chain 1984->2025 for the shrink; VIIRS night lights; Commons photos), then claim_log --force + factcheck,
  chart_check, episode_check, hook_check, then credits + voice with the user's OK.
- 2026-12-21 ~00:00 TR: Salton geo/make_regions.py written + run: region.geojson (lake 324.5 sq mi; source printed in its
  credit), place_* for 6 shore CDPs + 7 valley cities, county_imperial/riverside. NEXT: copy helpers.py/build_script.py from
  mojave-desert (rename TITLE, pinned comment, description, tags, outro_region), write shots.py (visuals per paragraph),
  find photos (tools/find_media.py per chapter, Commons >1,400 px), then claim_log --force, chart_check, episode_check.
- 2026-12-21 ~00:20 TR: Salton photo search done (tools/find_media.py, 14 topics) -> episodes/salton-sea/media/qN/
  (candidates.md + sheet.jpg; index.txt lists the topics). helpers.py + build_script.py copied from mojave-desert (slug
  replaced; TITLE, PINNED, description, tags, outro_region still Mojave's -> edit). NEXT: pick photos from the sheets,
  write shots.py.
- 2026-12-21 TR: SALTON visuals + checks DONE: shots.py (99 shots: 53 maps, 27 photos all PD/CC0/CC BY, 14 cards,
  4 charts, 1 terrain3d, 2 then-and-now, 4 question cards), chart sheet clean, factcheck 108 claims filled (no FIX),
  episode_check "OK, ready to render" (17.3 min est.). Narration now 2,938 words: 4 sourced sentences added after the
  user's OK (Navy base size/location, tests to 1961 + BLM closed area, UCI study details, New River 2002/2021) - told
  the user. Turkish translation for the user: Desktop "Salton Sea - Anlatım Metni (Türkçe).docx" (generator in scratchpad).
  Credits 68,097; full read ~6,787. OPEN: 0 film clips (default asks 2-5); voice needs the user's go.
  NEXT: user OK -> pronunciations.json (Cahuilla, Torres Martinez, Mexicali, Niland, Calexico, Tibbets) -> eleven full read.
- 2026-12-21 TR: SALTON VOICE DONE (user: "Okudum, seslendirmeye geç"): 50/50 paragraphs, 175 wpm, narration 17:07,
  credits 61,379 left. pronunciations.json committed. seams: 9 joins flagged (0:26, 0:43, 1:17, 4:44, 7:02, 9:21, 11:20,
  13:12, 14:10) -> listening file build/eleven/salton-sea/salton-sea_full_listen.mp3 given to the user. NEXT: user's
  listen OK (re-read only audible joins, --only cXXpYY), then the render (chart_check + episode_check already OK).
- 2026-12-21 TR: user: "Ses uygun, render'ı başlat" (9 flagged joins accepted by ear). SALTON RENDER started: run
  50669190225 (gh workflow run render.yml -f slug=salton-sea), watcher in background. NEXT when done: fetch_episode.ps1
  salton-sea -Delete (repo public), report length/LUFS to the user, user reviews the video; covers (package.py) + upload
  only after the user's OK; slot 7 Feb 2027 23:00 UTC (Sunday); community quiz + card after upload.
- 2026-12-21 TR: Salton covers built (package.py): A "THE SHORE / WALKED AWAY" (Bombay Beach, Nature conquers CC BY 2.0),
  B "WHO STAYS / OUT HERE?" (Salvation Mountain, Highsmith PD), C "BIGGER THAN / LAKE TAHOE" (relief, lake red); locator
  boxes off (lake too small on a continent map). Sheet: %USERPROFILE%\Videos\yt-pipeline\salton-sea\package_sheet.jpg.
  User asked about an Instagram account to push the channel: discussed only (Reels from map clips, carousels, story
  link sticker; user opens the account; 4-6 week trial measured in YT Analytics External->Instagram). No action yet.
- 2026-12-21 TR: Salton render 1 (50669190225) FAILED in Prepare after 2 min: searoute 1.7.0 (new release) imports igraph
  at import time (ModuleNotFoundError). Fix: pipeline/requirements.txt searoute>=1.4,<1.7 (1.6.2 rendered Mojave).
  Render 2 started: run 50669688011, watcher in background.
- 2026-12-21 TR: Salton render 2 (50669688011) FAILED: compare wipe had no Sentinel-2 image for spring 2016 -> wipes now
  2017->2025 (P6) and 2018->2025 (P30). Render 3: run 50671072087 (watcher b71ifolaa).
- 2026-12-21 TR: USER ASKED: turn the Instagram account open in Chrome into Ink & Orbit's (username, name, bio, link,
  photo), delete the old videos, make a Reel from an earlier video and start posting. Account: an older fan page
  of the user's (17 posts, ~2k followers; its old name stays out of this public repo). Website field is
  mobile-only on the web -> user changes it in the app to https://www.youtube.com/@inkandorbitmaps. Avatar:
  Videos/yt-pipeline/channel-art/profile_800.png (copy in scratchpad/insta). Reel: an earlier Short re-encoded < 10 MB.
- 2026-12-21 TR: Salton render 3 (50671072087) FAILED: no usable Sentinel-2 for spring 2017 either. Windows tested
  locally first (scratchpad try_s2.py): 2018-06 OK, 2019-05 OK, 2025-05 OK, 2025-06 OK -> spring wipe 2019->2025.
  Render 4: run 50671986919 (watcher beqwsqs0b).
- 2026-12-21 TR: Instagram done: @inkandorbitmaps, "Ink & Orbit | Maps", Dijital İçerik Üreticisi, logo, bio, link
  (user changed it in the app) and old highlight (user removed it in the app); 17 old posts deleted; first Reel posted
  (Louisiana island Short, reel DhLtha-xAy8). User feedback: IG content must be more curiosity-driven, more striking
  and in a style different from YouTube -> style options asked next.
- 2026-12-21 TR: Instagram first Reel DELETED (user: old Short style). USER CHOSE ALL 4 new IG styles to test:
  (1) mystery + answer 15-25 s, (2) one big number + before/after swipe 8-12 s, (3) carousel 6-8 slides 1080x1350,
  (4) zoom from space 10-15 s. All: no narration (no ElevenLabs), big centred text, music+sfx later (tests silent).
  Topic for the tests: Aral Sea (video hrVgUCtEEKo). Plan: tools/ig_reel.py (PIL frames + Remotion's ffmpeg,
  1080x1920), imagery from pipeline gibs.backdrop (MODIS 2000 vs 2025 summer, Blue Marble for the zoom),
  sentinel.mosaic for close views, Commons photos already licence-checked in episodes/aral-sea/script.json; facts only
  from episodes/aral-sea/factcheck.md. Show the user the 4 test files; post only after the user's OK.
- 2026-12-21 TR: tools/ig_reel.py built (PIL frames -> system ffmpeg rawvideo; Remotion's ffmpeg has no rawvideo, so
  it falls back to JPEG image2pipe). Aral Sea tests in %USERPROFILE%\Videos\yt-pipeline\instagram\aral-sea\:
  reel_mystery.mp4 18.8 s, reel_number.mp4 9.2 s, reel_zoom.mp4 11.4 s, carousel_01..07.jpg (+ *_sheet.jpg,
  credits.txt). Silent. Fixed before showing: 1964 image labelled "1960", "once a fishing port", "once the 4th largest",
  ship-graveyard crop. NEXT: user picks what to post + music; post via Chrome (Gönderi flow) with caption + credits.

- 2026-12-20 20:45 UTC: Instagram Aral Sea set: reels now narrated by the channel voice (tools/ig_reel.py `say` lines per scene,
  cached per line, music ducks under the voice; ~100 credits a reel). Mystery reel live, number/carousel/zoom
  scheduled 21-23 Dec 20:00 TR (episodes/aral-sea/instagram.md).

- 2026-12-20 23:10 UTC: Salton render 5 (run 50687059697) OK after widening three close views (render 4 stopped at the
  map sharpness check); fetched + release deleted: %USERPROFILE%\Videos\yt-pipeline\salton-sea\salton-sea.mp4,
  17:19.92, -14.1 LUFS. Waiting for the user's watch + upload OK (slot 2027-02-07T23:00Z).
  NM (ZWFjF4tT0jM) public: pinned comment posted via the API and pinned in Studio. IG: first story live via Meta
  Business Suite (user did the Instagram consent click); unfollow loop pauses while its tab is hidden (fixed).
  User 2026-12-21: Claude manages Instagram + YouTube day to day from now on.

- 2026-12-21 03:45 UTC: IG reels narrated again, for good (user: the silent ones were scrolled past; silent mystery
  had 125 views and 0 interactions in 6 h). Narrated mystery live (reel DhMiLbqxEFz), narrated number 21 Dec and
  zoom 23 Dec 20:00 TR in the planner, carousel 22 Dec unchanged; tools/ig_reel.py narrates by default (--silent).
  Unfollow loop running (15 done today).
- 2026-12-21 09:20 UTC: IG story with a YouTube link (user: link every story to our video, louder colours). New
  `tools/ig_reel.py <topic> story` format: a narrated colourful video (neon frame, sticker words, gradient counter;
  cached lines, 0 credits) + a link card photo (live YouTube cover, arrow down to the sticker). Business Suite link
  stickers work on photos only. Aral story live: link sticker "WATCH ON YOUTUBE" -> youtu.be/hrVgUCtEEKo.
  Unfollow loop running (17 done today).
- 2026-12-21 11:45 UTC: daily checks. NM (ZWFjF4tT0jM) Test & Compare runs since publish (Studio: "Test ediliyor");
  NM community quiz + video card went out on time (URLs in community.md); NM 5 views in the first 12.7 h. IG narrated
  mystery reel ~8 h: 163 views, 0 interactions (silent one ~6 h: 125 views, 0): voice made no reach difference yet.
  Unfollow loop: 21 done since the start, ~1,460 left; it only advances while its Instagram tab is in front
  (it waited 09:21-11:37 UTC in the background).
- 2026-12-21 ~12:10 UTC: user asked if Business Suite or an API could unfollow faster: no (neither Business Suite nor
  Meta's API can unfollow; Instagram's ~150/day limit sets the pace, ~10 days for ~1,460). Unfollow loop v2 (local file,
  outside the repo): goes on by itself for days, 1 every 2 min, max 150 per 24 h, counts in localStorage; the daily
  cron (25ea7085) only checks it. Chrome was closed meanwhile (loop stopped at 21): restart v2 when Chrome is back.
  IG New Mexico series drafted (episodes/new-mexico-empty/instagram.md): mystery 24 Dec, number 25, carousel 26,
  zoom 27 Dec 20:00 TR; ~300 credits; waiting for the user's text OK.
- 2026-12-21 21:10 UTC: IG New Mexico series BUILT after the user's text OK (15 lines voiced, ~300 credits): mystery,
  number, zoom, carousel, story (tools/ig_reel.py new-mexico-empty; files + captions in
  episodes/new-mexico-empty/instagram.md). To schedule in Business Suite when Chrome is back: 24/25/26/27 Dec 20:00 TR.
  USER DECISIONS: 14 Feb 2027 long video = EASTERN MONTANA (docs/topic-candidates-2026-12-21.md: nothing passed
  cleanly; Montana had the strongest signal, 508k at 154x). The 25 Dec community vote: swap the options to San Luis
  Valley / Utah's West Desert / 'tell us another one in the comments' (the winner = the video after 14 Feb).
  NEXT: Chrome (closed since ~12:00 UTC): restart the unfollow loop v2 (seed ig_unf_total 21), schedule the NM posts,
  edit the 25 Dec vote, daily story; Montana: episode-plan step 1 (rivals' transcripts, sources, word estimate).
- 2026-12-21 22:00 UTC: Chrome back. USER 2026-12-22: (1) YouTube + Instagram together, every post/story/reel leads to
  the week's video and wins followers -> docs/social-plan.md (weekly table + calendar to Montana); (2) unfollow
  faster, finish soon (the people WE follow) -> loop v2 now 1 a minute, at most 200 per 24 h, running in the IG tab
  (following 764 -> 731 before it started: someone is unfollowing by hand too); (3) Salton: the user will watch it.
  Done: new 25 Dec poll (San Luis Valley / Utah's West Desert / comments) scheduled; the old one still there (delete
  needs the user's yes). IG scheduled 22-27 Dec 20:00 TR (NM mystery, carousel, number, zoom; Aral carousel, zoom:
  the old Aral 22/23 Dec slots had vanished). NM story live with the link sticker. Next: UP Instagram series
  (MAP MYSTERY #3) lines for the user's OK, then voice + build + schedule 28 Dec-2 Jan.
- 2026-12-22 03:05 UTC: old 25 Dec poll DELETED (user's yes). USER: no Shorts, profile links untouched, UP Instagram
  lines OK'd. UP series (MAP MYSTERY #3) voiced + built (~370 credits; 60,382 before) and scheduled on IG 20:00 TR:
  mystery 28 Dec, carousel 29 Dec, number 31 Dec (verified in Planlananlar). Unfollow loop v3 now also runs in a hidden
  tab (v2 paused whenever Chrome was covered); total 755 at 02:36 UTC.
  NEXT (user restarts Claude Code for a model switch): schedule UP zoom 2 Jan 20:00 + UP story 28 Dec 18:00 TR
  (episodes/upper-peninsula/instagram.md log); read window.__unf in the IG tab (hiddenOk > 0 = hidden mode works);
  re-create the daily unfollow check (the cron was session-only); Montana gate-1 prep; Salton waits for the user's watch.
- 2026-12-22 ~07:30 TR: USER WATCHED SALTON render 5 and gave 5 notes (fix them, then re-render): (1) 0:02 opening picture
  unreadable, (2) 1:34-2:00 the picture freezes, (3) 2:22 chart stays too long / feels frozen, (4) 15:00-15:01 the sound
  drops, (5) 15:43 map unclear. CAUSES FOUND: (1)+(5) relief map on 0.24-0.35 deg close-ups (flat green blur: close views of
  a map_terrain block get no satellite/NAIP image); (2) camera hold drift stops after 16 s (camera.ts HOLD_DRIFT_SEC +
  maps.py camera_at) and P3b+P4 merged into one 42-s block; freezedetect: 1:40-2:00, 2:11-2:26, plus stat/chart cards that
  stand still 4-8 s (3:50 5:44 6:52 7:11 7:31 9:05 12:26 13:06 13:15 14:05 15:48); (3) line chart drawn in 5 s, then 15 s
  still; (4) music library tracks open with 9-30 s of near silence (7 of 9), so the bed vanishes at every chapter start
  (also 0:00-0:17, 3:12, 8:29) + the narrator's "and it might" 8 dB low (c07p01 1.9-3.0 s). FIX PLAN: shared code first
  (music.build_library skips quiet intros and levels beds; map hold keeps moving; stat/chart cards drift; episode_check
  refuses relief close-ups under 0.5 deg and long still holds), then shots.py P0, P4, P5, P33b; voice fixed by local gain
  (no credits). Tracks are local in music/library, so the mix can be tested on the PC.
  DECISIONS (2026-12-22): opening 0:00-0:04.5 = photo BombayBeach2008.jpg full screen (wrecked trailer in the salt, caption
  "Bombay Beach, 2008"), then the lake map from "on the shore of" (no 0.24-deg relief view any more). 2:00 photo changes to
  "File:Salton Sea Yacht Club Ruins - panoramio.jpg" (CC BY 3.0, unused so far; "Marinas, motels and beach clubs").
  P4 (1:38-2:00) = storm map: NHC HURDAT2 best tracks (public domain): KATHLEEN 1976 lon/lat -112.3,21.0 -113.3,23.0
  -114.0,25.0 -114.8,27.5 -115.5,30.0 -115.9,31.3 -116.0,32.5 (goes over the lake), DOREEN 1977 -110.8,23.6 -112.0,25.0
  -113.2,26.4 -114.5,27.7 -115.8,28.8 -116.6,29.9 -117.0,30.7 -117.8,31.4 -118.3,32.2; then back to the two flooded towns.
  P5 = gauge map with "-226.6 FT, APRIL 1995" first, chart only from "Then the water turned around", points revealed on the
  words. P33b 15:36 = NAIP satellite view of the mud spring (Niland Geyser W9: 33.28499 N, 115.57692 W; Wikipedia) with the
  railroad and SR 111 named. Test sheets in the session scratchpad f/ (naip.jpg, ph.jpg).
- 2026-12-22 ~08:00 TR: USER unfollowed everyone on Instagram by hand: the unfollow loop + its daily check are OVER (never
  restart; before following anyone set localStorage ig_unf_times to 200 fresh timestamps so an old loop tab stays idle).
  NEW REQUEST: find and follow only relevant OFFICIAL pages (verified: NASA, NASA Earth, USGS, NOAA, NPS, Interior, Library
  of Congress, National Archives, Smithsonian, Census, ESA, Copernicus, NatGeo, state tourism of our videos, parks...),
  ~20-25, human pace. DO IT while the Salton render runs.
  SALTON shared code DONE (tsc clean): music.py (_body, level, equal-power), camera.ts holdDrift + maps.py hold_drift,
  components/CardDrift.tsx in StatScene + ChartScene. LEFT: episode_check rules (relief close-ups, still charts), shots.py
  P0/P4/P5/P33b (+ P29 reveals), c07p01 voice gain, build, checks, local stills, commit + push, render.
- 2026-12-22 ~09:30 TR SALTON FIXES WRITTEN (not rendered yet). Shared: music beds levelled (_body/_ride, first bed quick start),
  voice_join.ride lifts swallowed words (measured: "and it might" -8.0 -> -4.8 dB), camera never stops (holdDrift), CardDrift on
  stat/chart cards, worldcover.even_water (NAIP water was a patchwork of strips at 1:00 + 11:07), now_view uses NAIP on close US
  views, maps.py: no doubled names (plan.pins) and a repainted area replaces the old one, schema span > 0.012, episode_check:
  relief_close_ups + CHART_LONG_SEC. Episode (shots.py): P0 photo opening, P4 storm map + towns + drains + 2009 club photo, P5
  gauge map then chart from its turn with reveals, P12/P27/P31/P34 long number cards split, P29 reveals, P33b aerial mud spring.
  NEXT: build_script (venv python), episode_check, factcheck rows for new on-screen facts, local stills of changed spots
  (mini episode), commit + push, full render, then the Instagram official pages.
- 2026-12-22 ~07:12 TR INSTAGRAM (user's request in chat: follow only relevant official pages): following was 0. Opened and verified
  (blue badge, or official website link for the last two) 28 pages: nasa nasaearth usgs noaa noaasatellites nationalparkservice
  usinterior mypubliclands u.s.forestservice usfws librarycongress usnatarchives smithsonian uscensusbureau europeanspaceagency
  natgeo visitcalifornia puremichigan visitmontana visitpa wvtourism deathvalleynps mojavenps joshuatreenps bigbendnps
  isleroyalenps copernicus_eu newmexicotrue. NOT official, skipped: googleearth (a person), traveltexas (2.6k, unsure).
  Following them one by one, ~30 s apart, through Chrome (check "Takiptesin" on the profile = done).
- SALTON local test: episodes/salton-fix (temporary, delete before commit), prepare log = scratchpad prep.log.
  IG follow state ~07:24 TR: 24 of 28 followed; left: mojavenps joshuatreenps bigbendnps isleroyalenps. dem.py: 3DEP circuit
  breaker added (down for one view = AWS tiles for 15 min). Local test prepare running (task bc8n5aqfs, log scratchpad prep.log).
- 2026-12-22 ~07:27 TR INSTAGRAM DONE: 28 official pages followed (profile shows "28 takip", 2.063 followers). Tab closed.
- 2026-12-22 ~07:31 TR SALTON fixes (user's 5 notes) committed: readable opening (Bombay Beach photo, then the lake), camera never stops,
  charts only while spoken, music without quiet starts + swallowed words lifted, closer labelled maps instead of blur, even lake water.
  Checks: episode_check OK (with photos), chart sheet looked at, bed re-measured (median 0.1 dB). Next: stills of the changed spots on
  Actions + full render, fetch -Delete, sound at 15:00 + freezedetect, then the user watches. NOT approved for upload yet.
- 2026-12-22 07:33 local: pushed 6e45bc1; full render run 50972882344 and stills run 50972929403 (56 frames of the changed spots) started
  in parallel. If a still shows a defect: cancel 50972882344 (`gh run cancel`), fix, push, render again. Delete the stills artifact after download.
- 2026-12-22 07:50 local: full render 50972882344 CANCELLED on purpose (script changes); stills run 50972929403 still going. New finds:
  USGS NAIP service down -> naip.py archive() (Microsoft Planetary Computer, same photos, by year) + assets/naip store; mud spring shot
  (P33b) rebuilt as aerial 2016 vs 2024: the pool crossed under the railroad (2016 centre -115.57693,33.28494; 2024 centre
  -115.57801,33.28435; ~393 ft apart). TIGER railroad line is 40 m off there: trace lines from the photo. P31b: 22-s photo split
  (photo, "nearly 500" card, aerial of Desert Shores 33.4042,-116.0378, span 0.045).
- 2026-12-22 08:05 local: done locally, NOT committed yet: naip.py archive/year windows/store + tools/naip_store.py, compare source "naip",
  worldcover.even_water leaves calm water alone (edge p99 < 3), MapBlock.tsx label look-ahead (names plan for lines that come later in
  the same view), NATIVE_M naip 0.6 m, shots P31b (3 pictures) and P33b (2016 vs 2024), factcheck rows to 120. Test episode
  salton-fix = c06p07 + c07p02 (delete before commit). Next: look at its stills, naip_store.py, episode_check, commit, push,
  cancel stills run 50972929403 (old code, stuck on the dead USGS service), start new stills run + full render.
- 2026-12-22 08:07 local: pushed 9d9053d. Running: stills 50977957730 (48 frames of the changed spots) and FULL render 50977973415. Look at the
  stills first (gh run download 50977957730, then delete the artifact); a defect = `gh run cancel 50977973415`, fix, push, render again.
  After the render: tools/fetch_episode.ps1 salton-sea -Delete; scratchpad final.py <mp4> 901 (old render: 17 still stretches, -49 dB at
  15:02); report to the user, ask them to watch. NO upload without their OK.
- 2026-12-22 08:09 TR: Eastern Montana research grew while the render runs (empty century, homestead boom and bust, farm size = 30
  homesteads, remoteness, Fort Peck, bison permit; episodes/eastern-montana/research.md, not committed since 9d9053d). Next there:
  Census/county boundary check, Post story origin, chapter sketch for gate 1.
- 2026-12-22 08:27 TR: stills 50977957730 looked at (artifact deleted). Good: opening photo, charts, photos, satellite views move. Flaws to fix:
  (a) frame 2878 (1:59.9) "BOMBAY BEACH" cut by the top edge; (b) 1949-2383 (1:21-1:39) pins DESERT SHORES / SALTON SEA BEACH / SALTON CITY
  over the lake outline and over each other's stems; (c) 3374 (2:20.6) callout "-226.6 FT" on the lake outline; (d) 2573 Kathleen's name
  touches the border line. Render 50977973415 keeps running ONLY to measure sound and still stretches (download to the scratchpad, not to
  the user's folder; delete it from GitHub); then fixes -> push -> a second full render is the one for the user.
- 2026-12-22 08:44 TR: pushed cd7e22e (town names on leader lines, gauge number moved, wider river view, pins cut by the edge fade out).
  Running: old render 50977973415 (measure only: download to the scratchpad, final.py <mp4> 901, delete its release), stills 50983424092
  (26 frames of the changed spots), NEW full render 50983447361 = the one for the user. If the measurement or the stills show a flaw:
  cancel 50983447361, fix, push, render again. episodes/salton-fix is a temporary test episode: delete it, never commit it.
- 2026-12-22 08:52 TR: measured the old render 50977973415 (release deleted): still stretches >= 4 s 17 -> 0; holes under -45 dB 39 -> 7;
  -14.1 LUFS, peak -1.0. "and it might" (15:00) was still the quietest phrase -> voice_join.ride 2.0/0.9/8 (893c4b8). Render 50983447361
  cancelled; THE render for the user is 50984722247; stills 50983424092 still show the label fixes. Tools for the next measurement in the
  scratchpad: final.py <mp4> 901, tools/holes.py, tools/phrases.py <mp4> <timeline.json>.
- 2026-12-22 08:59 TR: pushed 2c98165. THE render for the user is now 50985876996 (50984722247 cancelled); check frames 50985861168
  (1:45-2:00, 11:02, 13:58, 14:08: "BOMBAY BEACH" must have its name at 1:51, "Kathleen" readable). All 43 maps of the measured render
  looked at: no lost or crossing names besides those fixed. salton-fix test episode deleted. After the render: fetch_episode.ps1
  salton-sea -Delete, final.py, tools/holes.py + tools/phrases.py (scratchpad), then the report in Turkish; upload only after the user's OK.
- 2026-12-22 09:14 TR: check frames 50985861168 good (Bombay Beach named, Kathleen readable) but "SALTON SEA" hopped from inside the lake to
  outside at 1:52: render 50985876996 cancelled. MapBlock.tsx: a name goes inside a region only with 26 px to spare and stays there while the
  view stands (INSIDE_PAD, held). NEW remotion/labels.mjs <timeline.json>: lists names that hop, vanish or never show on every map
  (labelReport input prop). Being tested on a local prepare with flat relief (scratchpad tools/flatprep.py salton-sea, log flat.log).
  Not committed yet. Then: commit, push, one full render + a few stills, fetch, report.
- 2026-12-22 09:26 TR: pushed 88d152c; THE render for the user is 50990043116 (names check runs inside it; its result is in the release as
  labels.txt). Local flat prepare of salton-sea still running (flat.log); then `cd remotion && node labels.mjs ../build/salton-sea/
  timeline.json`. A hop/vanish there = cancel 50990043116, fix, push, render again.
- 2026-12-22 09:36 TR: render 50990043116 cancelled. labels.mjs found 10 hopping/vanishing names in 25 maps (0:21 in the opening, 1:42, 1:50 ...).
  Fixed in MapBlock.tsx + labels.ts: every name is planned for all that arrives while a view stands (`here`, `nextMove`), a held name keeps
  its spot, numbers/pins count when a side is chosen. Not committed yet. Now: town pins next to lines -> engine-placed names
  (`town()` in shots.py; 5:03, 5:26, 8:45, 9:10, 9:33, 9:45, 11:29, 12:27), then test with mini.py + scratchpad tools/flatprep.py, commit,
  push, full render, fetch, render_check, report.
- 2026-12-22 09:41 TR: shots.py: town() for pins beside lines, areas instead of pins (11:29, 12:05), "~10,000" moved to (-116.5, 33.0),
  STORMV (29.85, 20.9 deg), SHORE4 in the wide view. Test episode salton-fix (12 changed paragraphs, flat relief) preparing: flat2.log; then
  `cd remotion && node labels.mjs ../build/salton-fix/timeline.json` + stills of its maps; delete episodes/salton-fix; episode_check;
  commit MapBlock.tsx, labels.ts, labels.mjs, shots.py, script.json; push; one full render; fetch; report.
- 2026-12-22 10:02 TR: `python pipeline/run.py names <slug>` (new, ~30 s, no downloads): prepares every map without its pictures in
  build/<slug>/names and runs remotion/labels.mjs (hops, vanishes, never shown, stands inside another area, crowded). Placement now: each
  view is planned for everything that comes in it, a held name keeps its spot, 8 spots per area name scored (leader included), north to
  south, the largest area last, the same area in a new colour = one name. Salton: 43 of 43 maps steady. Rivers and canals from USGS NHD
  (geo/make_lines.py -> lines.json; the hand-traced New River was 9 km off at Brawley), rivers reach the lake, the 1905 flood starts at the
  Colorado. Fewer names at 0:20, 11:38, 12:00. Imageless stills show ghost bands (browser glitch without rasters): only for reading names.
- 2026-12-22 10:15 TR: THE full render for the user = 50995840041 (commit 4ad0855, started 10:01, expected ~10:45). Stills run 50995904566 done
  (25 frames of the changed maps + labels.txt): download, look, delete its artifact. A flaw there = cancel 50995840041, fix, push, render again.
  Then: powershell -File tools/fetch_episode.ps1 salton-sea -Delete (runs render_check --maps), compare with the numbers of the video the user
  watched (17 still stretches, 22 sound holes, 6 swallowed phrases), report in Turkish, ask the user to watch. No upload without their OK.
  Delete scratchpad dl_measure at the end. After that: show the Eastern Montana plan (episodes/eastern-montana/outline.md) in Turkish.
- 2026-12-22 10:17 TR: 25 real frames of the changed maps looked at (run 50995904566, artifact deleted): all good, GitHub's names check says
  43 of 43 steady. Full render 50995840041 goes on. Only blemish: a quiet "CALIFORNIA" between two town names at 17:08; fixed in labels.ts
  for the next render (QUIET_GAP_Y), not worth a restart.
- 10:18 TR: Turkish plan for gate 1 in episodes/eastern-montana/plan-tr.md; show it after the Salton hand-over.
- 2026-12-22 10:25 TR, status check asked by the user (API + Chrome): 771 subscribers, 39 public videos, 1,581 views; New Mexico after 32 h: 49 views
  (29 above the channel's usual), 351 impressions, 4.0 % CTR, 82 % from Browse, A/B test running. Six videos scheduled to 31 Jan. Community posts
  scheduled 23, 25, 27, 28, 30 Dec, 1 and 3 Jan, then only release-day quiz + card from 11 Jan to 1 Feb (no midweek posts). One unanswered
  comment: @commander989 "Port Angeles?" on the rainiest-coast video. Instagram: 2,064 followers, 2 posts, 28 followed; posts planned daily
  22-27 Dec, 28, 29, 31 Dec; MISSING: UP zoom reel 2 Jan 20:00 and UP story 28 Dec 18:00 (files ready). Asked the user what to start.
- 2026-12-22 10:28 TR: the USER OK'd (question dialog) all four: (1) schedule UP story 28 Dec 18:00 + UP zoom reel 2 Jan 20:00 TR on Instagram;
  (2) reply to @commander989 "Port Angeles?" with exactly: "Good one! Port Angeles is the biggest town on the peninsula, but it sits on the
  Strait of Juan de Fuca, not on the open Pacific."; (3) show the Eastern Montana plan in Turkish; (4) draft January midweek community posts
  (11 Jan-1 Feb), show in Turkish first, schedule only after a yes.
- 2026-12-22 10:31 TR: reply to "Port Angeles?" POSTED (Studio said "Yanıt eklendi"). Next: Business Suite, UP zoom reel 2 Jan 20:00 (caption in episodes/upper-peninsula/instagram.md), then the story 28 Dec 18:00; then Montana plan + January posts in Turkish.
- 2026-12-22 10:36 TR: UP zoom reel SCHEDULED on Instagram, 2 Jan 2027 20:00 TR (verified in Planlananlar). UP story in the composer.
- 2026-12-22 10:37 TR: UP story SCHEDULED 28 Dec 18:00 TR (verified in the planner): the whole UP Instagram series is in. Next: Montana plan + January midweek posts, both to the user in Turkish.
- 2026-12-22 (question dialog, answered by ~13:18 TR): the USER OK'd (1) the Eastern Montana plan (plan-tr.md) = GATE 1 PASSED: finish the missing research,
  write the script, show it in Turkish before the voice (no credits before that); (2) the six January midweek community posts (docs/community-posts.md,
  13, 15, 20, 22, 27, 29 Jan 20:00 TR): draw the two map pictures, schedule all six on Ink & Orbit.
- 2026-12-22: full Salton render 50995840041 finished; being fetched and measured.
- 2026-12-22 13:25 TR: SALTON RENDER 7 (run 50995840041, commit 4ad0855) downloaded to Videos\yt-pipeline\salton-sea\salton-sea.mp4, release deleted.
  17:19.9, -14.1 LUFS, true peak -0.7 dBFS; pictures still 4 s or more: 0 (was 17); holes under -50 dB: 2, each 0.05 s, 8:10.9 and 8:19.7 (was 22);
  phrases under -8 dB: 0 (was 6). Map sheets and 16 frames at the user's five places looked at: clear opening photo, moving maps at 1:34-2:00, chart
  only while spoken, 15:00 sentence audible, 15:43 map labelled. WAITS FOR THE USER'S WATCH; upload (slot 2027-02-07T23:00Z) only after their OK.
- Quiz maps drawn: Videos\yt-pipeline\community\2027-01-15_map_quiz.jpg and 2027-01-29_map_quiz.jpg.
- 2026-12-22 ~13:45 TR: the USER asked "instegrama hikaye paylaşmayacak mısın?" -> daily Instagram stories with the link card for 23-27 Dec are missing (NM story live until 23 Dec 00:47); build and schedule them (plan: docs/social-plan.md, daily link card).
- 2026-12-22 ~14:00 TR: all SIX January midweek community posts SCHEDULED (13, 15, 20, 22, 27, 29 Jan 20:00 TR; Studio lists 24 scheduled posts).
  TODO answer comments: 24 Dec (B Michigan), 7 Jan (B California), 16 Jan (B Pennsylvania), 30 Jan (B Las Vegas).
  NOW: daily Instagram stories for 23-27 Dec (user asked), then the Montana research + script.
- 2026-12-22 ~14:10 TR: tools/ig_reel.py has a new format "daily" (one photo story a day with the link sticker; `python tools/ig_reel.py <topic> daily`).
  Built: instagram/new-mexico-empty/daily_2026-12-23, -24, -25.jpg, aral-sea/daily_2026-12-26.jpg, upper-peninsula/daily_2026-12-27.jpg. To schedule
  in Business Suite at 18:00 TR each: sticker WATCH THE FULL STORY -> ZWFjF4tT0jM (23-25), hrVgUCtEEKo (26); 27: "INK & ORBIT ON YOUTUBE" -> channel.
- 2026-12-22 ~13:45 TR: daily stories SCHEDULED 18:00 TR: 23 Dec (62 years; seen in the calendar), 24 Dec (Catron/Hawaii; success toast). Next: 25, 26, 27.
  Composer notes: typing digits into the hour/minute fields works; the first "Düzenle" in the page is the menu editor (use the one with x > 200).
- 2026-12-22 ~13:55 TR: FIVE daily stories SCHEDULED 18:00 TR: 23, 24, 25 Dec (New Mexico), 26 Dec (Aral), 27 Dec ("new video tonight" -> channel link,
  sticker "OUR YOUTUBE CHANNEL"; the tool refuses sticker words over 20 characters). NEXT: the same for the Upper Peninsula week, 29 Dec - 2 Jan.
- 2026-12-22 14:55 TR: Instagram stories SCHEDULED for every day 23 Dec - 2 Jan, 18:00 TR (calendar checked). Logs in the episodes' instagram.md,
  rule in docs/social-plan.md. Next series: West Virginia (#4, 3-9 Jan), lines to the user in Turkish before any voice.
  NOW: Eastern Montana research gaps -> script (gate 1 passed 2026-12-22).
- 2026-12-22 ~14:10 TR: Eastern Montana: research gaps closed (research.md M8-M16), script plan + narration draft 1 written (episodes/eastern-montana/drafts/).
  ~14:15 TR: narration draft 1 complete (3,010 words, ~17 min), checked line by line against research.md (M1-M19), openings.md (A 11/11, B 11/11,
  C 10/11), competitors.md, ozet-tr.md (Turkish summary). The USER PICKED opening A (the middle of nowhere), no reaction sentence. NEXT: build_script/helpers from salton-sea, claim_log fact-check, text OK for the voice, pictures
  (Evelyn Cameron, Fort Peck FSA/Corps, NAIP), storyboard, voice (~7,600 credits). The bison case (P35) is LIVE: re-check before voice and publishing.
- 2026-12-22 14:40 TR: the user asked for a story today and then for a professional one that leads to the YouTube channel (no 15-second limit):
  tools/ig_channel.py = the channel trailer (38 s: desert -> atomic bomb -> Aral Sea -> wall of our free-licence covers -> logo) + channel_link.jpg;
  22 Dec riddle card added to ig_reel.py (daily_2026-12-22.jpg, sticker SEE THE ANSWER). The user said yes at 14:45.
- 2026-12-22 14:54 TR: today's THREE stories SCHEDULED (18:00 riddle, 18:02 channel trailer, 18:04 channel link; calendar checked after a reload).
  NEW REQUEST from the user (14:44 TR): study what the 28 Instagram pages we follow post, check whether we can put quality pictures, videos and
  graphics like theirs into our long videos, and bring proposals ("oneriler sun bana ona gore gelistirelim"). IN PROGRESS: docs/ig-pages-study.md.
- 2026-12-22 ~15:12 TR: PAGES STUDY DONE: all 28 followed pages opened, findings + six tested picture kinds in docs/ig-pages-study.md; sample reel for the
  user (50 s, silent, Turkish labels): %USERPROFILE%\Videos\yt-pipeline\ornekler\yeni-gorsel-fikirleri.mp4 (old film, 1914 map -> today, 40 years of
  Landsat, storm loop, living map, real nature film). WAITING for the user's choice; then build the chosen kinds into the shared pipeline and use them
  first in Eastern Montana's stage-2 shots. Test scripts: build/ig_study/ (git-ignored).
- 2026-12-22 15:20 TR: the USER PICKED ALL SIX new picture kinds. Build plan at the end of docs/ig-pages-study.md (A-F). IN PROGRESS: pipeline work.
  - B DONE in Python (pipeline/topo.py, Compare side "topo:<scan>", maps._compare_images; schema refusals tested; not rendered yet). Fort Peck view:
    lon -106.405, lat 48.0325, width 0.17 deg, before "topo:MT_Nashua_472866_1914_62500", after "2021-01-01/2021-12-31", source naip.
  - A NEXT: run.py film branch (~line 483): sources nps: (new pipeline/nps_media.py: public page nps.gov/media/video/view.htm?id=..., refuse a credit that
    is not NPS) and made:; a source narrower than 1.55:1 (4:3 film) is shown whole: media.normalize_clip writes 1440x1080, one blurred frame goes to
    <id>_bg.jpg, photo_fit[id]="contain", extra[id]["photoSize"]=[1440,1080]; Remotion: StockScene contain mode like PhotoScene (bg + border),
    printLayoutOf and Episode.framedPhoto accept visual 'film'; the film's year = Shot.year stamp in the column beside the print.
  - C, D, E NEXT: pipeline/moving.py makes the clip for film="made:years|storm|living" from a new schema block `made` (view [lon, lat, width],
    fonts tools/assets/BebasNeue-Regular.ttf, theme colours #0b0f1a #f4f1ea #f5a623), clip exactly as long as the shot, always a slow zoom, finished
    storm clips committed in assets/made/. Working prototypes: build/ig_study/demo.py (seg_mine, seg_storm, seg_map), timelapse.py, goes_day.py.
  - Then: silent test render of all six through the real pipeline (episodes/feature-test style), code-review pass, docs/script-rules.md, episode_check.
- 2026-12-22 15:45 TR: ALL SIX KINDS CODED in the shared pipeline (type check clean, stills looked at on the PC, one round of fixes): framed 4:3 film with
  FILM year (media.film_size/film_rim, StockScene, printLayout), topo wipes with big years, pipeline/moving.py (years, storm; pictures in assets/made/),
  living map (schema.Living, maps._living, remotion/src/map/Living.tsx), pipeline/nps_media.py, tools/county_series.py, tools/local_stills.py (stills of a
  test clip on the PC without a voice), episode_check.moving_kinds, claim_log rows, docs/script-rules.md last section.
  Test episode: episodes/picture-kinds-test (silent). NEXT: look at the second stills, render the test on Actions, show it to the user, code review.
- 2026-12-22 15:50 TR: code review (low) of dc8e22b found one real bug (letterboxed film inside a 4:3 scan would be squeezed): fixed in run.py. Second stills OK.
  Silent test render of the six kinds: Actions run 51061266815 (picture-kinds-test); when done: tools/fetch_episode.ps1 picture-kinds-test -Delete, look at
  it, copy to Videos/yt-pipeline/ornekler, tell the user.
  EASTERN MONTANA: factcheck.md filled, 105 of 105 with source and status, no FIX (three sentences made safer: the dam slide's men, the rations, the returned
  land). NEXT: the user's OK for text + voice (about 7,250 credits), then voice, then stage-2 shots with the six kinds (film P5-P15, topo wipe P16 or P34,
  Colstrip years P38b, storm in the winter paragraph P32, living map P38 with 'year' 1960, bison film in chapter 7).
- 2026-12-22 16:12 TR: EASTERN MONTANA text approved by the user (dialog: "Evet, seslendir") and VOICED: 50 paragraphs, 17:39 as played (build/eleven/
  eastern-montana/eastern-montana_full_listen.mp3), committed. claim_log.py now lists every sentence and keeps finished rows (170 of 170 done).
  Picture finder: `find_media.py "<Commons category>" --category --deep`; picks with their sentences in episodes/eastern-montana/drafts/pictures.md.
  NEXT: stage-2 shots by hand (shots.py), then names + chart_check + episode_check, stills, one render. The bison case is LIVE: check again before publishing.
  The user asked twice whether pictures and narration fit: answer given (text -> voice -> pictures on their words -> one render); show it in the result.
  GitHub failure mail of 15:51 = first silent test (Kokoro + new torch), fixed (a25b7a6); second run 51062286462 is rendering.
- 2026-12-22 17:15 TR: the silent test of the six picture kinds is on the PC (Videos/yt-pipeline/picture-kinds-test/picture-kinds-test.mp4, 1:23, no still
  stretch, all six move well); release and artifacts deleted; the user has the path. Eastern Montana: six paragraphs corrected against NOAA's rain record and
  the road to Regina (research.md M21), user OK in a dialog, re-read (52,711 credits before it, about 970 used). Shot plan: drafts/shot-plan.md.
  NEXT: data and geometry a-k of the shot plan, then shots.py stage 2.
- 2026-12-22 17:33 TR: Eastern Montana stage 2 under way: new shared devices "rain" map layer and "columns" chart (docs/script-rules.md), all map shapes made
  (geo/make_extra.py), shots.py written for every paragraph on the narrator's words, pictures being picked (media/picks.txt, drafts/pictures.md "Working list by
  key"). NEXT: finish the picks, build_script.py, names, chart_check, episode_check, local stills, ONE render, report to the user.
- 2026-12-22 17:55 TR: Eastern Montana: every picture key filled (88), captions written, build_script.py gives 189 shots. NEXT: negatives, photo probe on a
  runner (the PC is rate-limited by Wikimedia), names, chart_check, episode_check, local stills, ONE render.
- 2026-12-22 18:12 TR: Eastern Montana: all cuts checked on the recorded voice's seconds (episode_check now reads voice/), new shared devices: `board` (2-3 prints
  on their words, `leave` empties the frames), `photo_negative`, chart `stress`; photos without a title may last 2.4 s. Photo probe run 51089031197: 74 OK,
  12 soft -> `restore` in picks.txt. Search run 51091334078 (dam workers, bomber crew, Chrisman sisters) fills the last keys: dam_workers, bomber_crew, chrisman.
  NEXT: those three, modern photos cropped to 16:9 (79 of 89 are framed), episode_check, stills on GitHub (render.yml `stills`), ONE render.
- 2026-12-22 18:15 TR: Eastern Montana: 89 picks measured and seen; modern landscapes fill the screen (`photo_wide`, picks.txt "wide=0.4"), old prints stay
  framed, soft ones `restore`; cover_photo.json written (82,000 CAME / 70,000 LEFT; THE MIDDLE OF NOWHERE; relief BIGGER THAN ENGLAND). Keys still
  open: dam_workers, bomber_crew, chrisman (search run 51091334078). THEN: build_script, episode_check, `gh workflow run render.yml -f slug=eastern-montana
  -f stills=<seconds>`, look, ONE render.
- 2026-12-22 18:42 TR: Eastern Montana: all 92 picks filled (last three: Chrisman sisters 1886, a B-52 crew 1966, Fort Peck spillway piers); episode_check 0 FIX.
  Local test clip of the new scenes caught and fixed: rain legend covered a state name (legend box now blocks names), its unit ran into "45", the dimmed
  outside did not match the legend, dimmed chart numbers unreadable, board starts with empty frames. FACT FIX: the NARA aerials say 2-16-35 = Feb 1935, not
  1936 (titles, then-and-now). photo_probe / find_media now say NOT SEARCHED when Commons' search is overloaded. Stories 18:00-18:04 are live (Meta calendar).
  NEXT: stills run of eastern-montana on GitHub (97 seconds), look, then ONE render.
- 2026-12-22 20:35 TR: Eastern Montana: the stills run 51098431814 stopped after 97 min: seven photos refused (the probe had measured shrunken copies). FIXED for
  every episode: photos are checked before the maps, probe = render, small parts of big scans are cut out before the rebuild, tools/trim_cache.py keeps the
  runner's cache at 3.8 GB (GitHub's limit is 10 GB for all). Sharper pictures picked (French poster scan, N769EA plane, Miles City's Washington School,
  bison in profile). New stills run 51123383944 (103 frames) -> build/stills2. Covers final (package_sheet.jpg). Instagram: carousel 20:00 + mystery reel
  20:01 are live. Rival report written; San Luis Valley (Colorado) passes the demand check for the 21 Feb slot, South Texas and Oklahoma Panhandle do not.
  NEXT: look at the stills, fix, ONE render; then ask the user for the 21 Feb topic (San Luis Valley recommended).
- 2026-12-22 21:13 TR: Eastern Montana: all 103 test frames seen (run 51123383944). Found and FIXED for every episode: "Montana" and "Maryland" were taken from
  Bulgaria and Liberia (a state's name now means the one nearest to the view; `run.py names` reports cameras that open too wide), names stood on the scale
  bar, Natural Earth's town ring on close photographs. In the episode: St. Marie's empty houses (the view was 4 km off), the lost railway town by town,
  sheep print cut with the shepherd's head, film piece with the men at the tunnel, reservation names beside their areas. names: 0, episode_check: OK.
  Second test set: run 51132834141 (33 frames) -> build/stills3. NEXT: look at them, then ONE render (`gh workflow run render.yml -f slug=eastern-montana`),
  fetch with tools/fetch_episode.ps1 eastern-montana -Delete, report to the user; then ask for the 21 Feb topic (docs/topic-candidates-2026-12-22.md).
- 2026-12-22 21:26 TR: while run 51132834141 (33 test frames) is drawn: bison court case checked again (no change, research.md M9), rival grid made for the Montana covers
  (cover A looked at beside "why nobody lives in eastern montana": it stands apart; B and C still to be looked at before the upload). The user is asked for the 21 Feb topic.
- 2026-12-22 21:39 TR: 21 Feb topic CHOSEN by the user: San Luis Valley, Colorado. Research started: episodes/san-luis-valley/research.md (S1-S7, open points marked OPEN), county
  populations in geo/. NEXT there: Colorado Sun articles (429 today), number of lots, then outline + plan in Turkish for the user (episode-plan skill). Montana: run 51132834141
  is at its last steps; look at build/stills3, then the ONE render.
- 2026-12-22 22:23 TR: second test set (33 frames) looked at. Two things were still poor and are fixed (commit b893193): the 1937 film of the dam was too blurred -> a sharp Army photograph of
  the workers (pick `barge`); St. Marie's houses came out pale because the runner took the 2021 flight -> the 2025 flight, stored in assets/naip (naip.py now asks the archive first, both ways
  tested). Nine frames drawn on the PC: all good. THE ONE FULL RENDER IS RUNNING: 51147953696 (Salton's took 59 min). NEXT: `tools/fetch_episode.ps1 eastern-montana -Delete`, tell the user the path,
  wait for their OK before any upload (slot 14 Feb 2027 23:00Z). Meanwhile: San Luis Valley research -> outline.
- 2026-12-22 22:54 TR: San Luis Valley PLAN APPROVED by the user (episodes/san-luis-valley/plan-tr.md: "everyone wants the valley, almost nobody lives there", 6 chapters + open + close, about 2,950 words).
  NEXT there: close the OPEN points in research.md, then three openings + the full text (docs/hook-guide.md, docs/script-rules.md, humanizer), user picks the opening, then voice only with their OK.
- 2026-12-23 05:30 TR: Eastern Montana, first full render (51147953696, 17:55) downloaded, release deleted. render_check: two quote cards stood still for 5 s
  (4:17, 13:11) -> QuoteScene now drifts like the number cards; render started again: run 51228670103. render_check hears swallowed phrases by their loudest
  word now (Salton Sea: OK). San Luis Valley: opening A picked by the user (streets without houses), text 2,987 words with a source for all 163 sentences,
  script.json without pictures; NEXT: the user's OK for the text -> voice (about 6,970 credits of 51,746) -> pictures by hand on the recorded words.
- 2026-12-23 06:15 TR: San Luis Valley: the user approved the text and the voice ("Evet, seslendir"). VOICE DONE (48 paragraphs, 957 s of speech, about 16.5-17 min; about 6,970 credits), text LOCKED.
  New moving picture kind "streets" (pipeline/moving.py: every road of a county draws itself with a counter of miles; docs/script-rules.md no. 7). STAGE 2 written: 162 shots on their words
  (episodes/san-luis-valley/shots.py, media/picks.json, geo/make_extra.py), check clean but for the photo pass (running). Test clip episodes/slv-test (all maps and aerial views, no photos) is being prepared on the
  PC: then `tools/naip_store.py slv-test` + commit assets/naip (GitHub cannot fetch the aerial photographs), look at the frames, delete episodes/slv-test, ONE full render.
  Montana render 51228670103 still running (started 05:30 TR).
- 2026-12-23 06:20 TR: San Luis covers: A "40,000 LOTS / NO CITY" (own street plan, media/street_plan.jpg), B "5 ACRES / NO WATER" (white empty house, CC BY 2.0); C planned: aerial of the empty loop streets
  "WHERE ARE / THE HOUSES?" (same picture as the first frame; from the NAIP view -105.503,37.253). Running in the background: photo check (build/slv_pics/check.txt), test clip prepare (build/slv_pics/test_list.txt).
  Still to do: rival grid + competitors.md, naip_store + commit, frames of the test clip, then the ONE render.
- 2026-12-23 06:35 TR: San Luis Valley, pictures finished on the PC side: `episode_check` OK; all 73 photographs passed the render's own check on GitHub (photo_probe run 51236136577).
  NEW in the shared pipeline: map step `streets` (net of light over an aerial photograph: schema.Streets, maps._street_net, MapBlock.StreetNet, tools/streets_geo.py --seen; the opening of San Luis uses it),
  `tools/naip_store.py <slug> --collect` (all aerial views of the real episode in minutes, no other picture is made), satellite readers wait out a network break (sentinel.READ_WAITS), schema refuses unknown highlight
  colours. Covers A/B/C + rival grids drawn (B now "SOLD / STILL EMPTY": the nearest rival's cover also says "NO WATER"); competitors.md written (a rival has almost our title since 30 Oct: choose the title before the upload).
  NEXT: collector done -> commit assets/naip -> storyboard on GitHub (`gh workflow run render.yml -f slug=san-luis-valley -f storyboard=true`) -> look at the frames -> ONE full render. Then delete
  episodes/slv-test and episodes/slv-open-test (test clips, never committed).
- 2026-12-23 06:45 TR: Eastern Montana, second full render (run 51228670103) finished OK, being downloaded to Videos\yt-pipeline\eastern-montana (same path as the old one). Live facts checked today: bison case = preliminary
  injunction of 4 Sept 2026 still the last word; San Luis water trial = no ruling yet. Both again just before the upload (14 and 21 Feb).
  San Luis Valley: 50 of 50 aerial views stored (assets/naip), `run.py names` clean (81 maps), storyboard run 51239468142 started 06:38.
- 2026-12-23 07:20 TR: Eastern Montana render 2 downloaded and checked (OK, 0 still spots, 17:54.8): the user has the path, waits for their "yükle". San Luis storyboard (run 51239468142) is in build/slv_pics/sb (reduced pairs c01-c10.jpg);
  one device warning: c03p04s02 (Alamosa courthouse) is not born from the map because Alamosa lies outside the frame of the map before it (P12) -> frame it. Looking at the frames now, then the ONE render.
- 2026-12-23 07:35 TR: San Luis frames looked at, table in episodes/san-luis-valley/drafts/frame-notes.md. Applied in shots.py: nets (grid, hills, dense, loop), five-acre square, P29 on relief, P8/P10/P12/P17 fixes.
  Still to do: 8 photographs instead of pale aerial views (search in build/slv_pics/qa.txt -> qa.out, find.py), look at the test stills (episodes/slv-open-test, build/slv-open-test/stills), `naip_store.py san-luis-valley --collect`, names, ONE render.
- 2026-12-23 08:00 TR: San Luis Valley: all frame notes worked in (drafts/frame-notes.md): 4 street nets, five-acre square, People's Ditch line (USGS NHD), night map for the 800 people, 9 new photographs (1972 land-for-sale sign with phone and
  address blurred, 1972 rainbow valley, sunflowers, aspens ...). Checks: validate 0, episode_check OK, 77 photos OK, names 74/74, 37/37 aerial views. FULL RENDER run 51251590222 started 07:57 (watcher in the background).
  In parallel a silent test of the 7 changed maps on the PC (episodes/slv-open-test, list2.txt, want.txt, local_stills --keep): look at its frames; a real fault = cancel the run, fix, start again.
  New shared: naip_store --collect retries and marks PALE views; locator leaves out a suburb as second city. Next topic check for 28 Feb: docs/topic-candidates-2026-12-23.md (New Jersey Pine Barrens PASS, Baja PASS): the user chooses.
- 2026-12-23 08:30 TR: run 51251590222 cancelled by me after the PC frames showed real faults: locator named Fort Collins instead of Denver (my change of the same morning), "DELAWARE" over the shape's edge, "COLORADO" inside Costilla
  County's outline, "NO. 1" away from San Luis. Fixed in shared code (maps._state_names keeps out of painted areas; locator CITY_GAP) and in shots.py. Names 74/74 clean again. New full render started (next run id below);
  second silent PC test (list3.txt, make_test2.py) checks the same maps meanwhile.
- 2026-12-23 08:55 TR: the user chose NEW JERSEY (Pine Barrens) for 28 Feb 2027. Salton + Eastern Montana paths given again, waiting for the user's watch. Next: New Jersey plan (gate 1: episodes/new-jersey-pines/plan-tr.md, Turkish), no text before their OK.
- 2026-12-23 09:07 TR: run 51256278555 cancelled by me: in P40 the callout "NO. 1" lay over the name SAN LUIS after the view widened. Fixed (same view in both steps), plus two shared changes: a state's name moves only when it would stand in a painted
  area (maps._state_names), and a mask fault of the PC's browser (pale copies of small marked areas, seen only in PC frames; Montana's and Salton's finished videos checked on 70 maps: clean) is closed (MapBlock FAR_SPECK).
  Running: full render 51262529277 and storyboard 51262543835 (look at the sheets when it ends; delete its artifact afterwards). PC test of the maps with the name COSTILLA COUNTY: build/slv_pics/draw5.py -> maps5_*.jpg.
- 2026-12-23 09:33 TR: run 51262529277 cancelled by me. The storyboard (51262543835, all sheets looked at) showed: (1) the last chapter's tag reads "CHAPTER 7 CLOSE" (my working title; ALSO in Eastern Montana's finished video at 17:03, "CHAPTER 8
  CLOSE", and in its youtube.txt chapter list: must be rendered again before the upload, together with the user's notes); (2) P36 "HIGHEST" on the state's border line, "COLORADO" inside the county there; (3) P47 bare pale desert until the net is drawn.
  Fixing all of them + a shared check that finds callouts lying on names, markers, edges and state lines (labels.mjs), then ONE new full render. New Jersey: plan-tr.md + openings.md ready, summary given to the user; approval by dialog after this.
- 2026-12-23 09:50 TR: San Luis Valley: numbers moved clear of borders (P1, P4, P14, P36), last chapter "A Valley in Pieces", 74 maps clean; commit 6a627e5; full render 51268097318 + storyboard 51268103802 (artifact -> build/slv_pics/sb3) running since 09:40.
  New shared check (labels.mjs / MapBlock labelReport): numbers lying on names, markers, each other = error; on an outline, or a state line running through the small words = note. run.py refuses chapters called Close/Ending/Intro.
  Eastern Montana: last chapter "The Crowd Was the Accident" + 12 numbers moved (ENGLAND, 160/320 ACRES, 238, DELAWARE/RHODE ISLAND, OVER 600/800 MILES, 185 PUPILS, 42 SCHOOLS, YELLOWSTONE, 22.2 %); 72 maps clean; to be rendered again NOW (the user has not
  given notes yet). Salton Sea: only a small flaw, 11:59 "MEXICALI, 2020" lies on the border line: fix (callout 1,049,792 in P-shots line 396) only if another render is needed anyway.
- 2026-12-23 10:03 TR: San Luis storyboard 51268103802 looked at (all 284 frames small, 12 large): good. One data fault found on three maps: a hole of -32768 m in the AWS height tiles on Culebra Peak, drawn as a dark green spot under "THE MOUNTAIN".
  Fixed in pipeline/dem.py (_without_holes: filled from the coarser tile; cache names 3dep_m2_/3dep2_). New Jersey's outline now gold (it had the river's blue). Full render 51268097318 cancelled, new one started after this commit.
  episode_check: a picture on a photo board is judged by the board's size (B-52 crew was a false alarm). naip_store --collect asks a lost source again at once.
  Eastern Montana: 28 aerial views, only 14 collected so far (both sources stumble), second collection running (build/checks/naip_em2.txt); its render starts when all are in assets/naip.
  New Jersey: all rivals read; TruGeo (14 Dec, 22.6K) tells most of our first plan -> plan-tr.md second version (whodunit, our own parts first); research F1-F11 added; dialog for plan + opening is next.
- 2026-12-23 10:37 TR: USER APPROVED the New Jersey plan (second version, whodunit) and chose opening 1 "Karanlik delik" (the dark hole), no own sentence added. Next: narration draft (about 2,950 words), Turkish summary to the user, then voice only after their OK.
  Running: San Luis full render 51271846297 (since 10:03), Eastern Montana full render (chain em_chain.sh, all 28 aerial views stored).
- 2026-12-23 10:40 TR: USER APPROVED EASTERN MONTANA after watching the old file ("montana videosu tamam"), only wish: another name than CLOSE for chapter 8, then "4k ya donusturup yukleyebilirsin". The corrected render 51272198206 ("The Crowd Was the Accident" + 12 numbers off the lines) is running.
  Next for Montana: fetch, look at the changed places, check the bison case again, 4K, upload for 2027-02-14T23:00:00Z, Studio covers A/B + end screen. The user watches Salton Sea next and will tell.
- 2026-12-23 10:53 TR: New Jersey narration draft 2 written (3,220 words, 52 paragraphs, about 18 min; hook check 10/11; no wording shared with rivals; sources V1-V13 in research.md; Turkish summary drafts/ozet-tr.md). NOT approved yet: the user reads the summary, then voice (about 7,900 credits).
  Found on the way: "00:00 Hook" stands as first chapter in 23 of our 45 videos on YouTube (17 public, 6 scheduled). New videos fixed in the pipeline; the old descriptions are NOT touched without the user's OK (ask).
- 2026-12-23 11:27 TR: USER APPROVED (dialog) 1) New Jersey text + voice ("Evet, seslendir"): text LOCKED at draft 2, whole read at once, then pictures. 2) the 23 YouTube descriptions that begin with "00:00 Hook": give each a real name ("Evet, 23'unu de duzelt"); only that one line changes.
  San Luis full render 51271846297 finished: fetching. Montana 51272198206 still running.
- 2026-12-23 11:28 TR: USER APPROVED SALTON SEA for upload ("salton-sea videosunu daha onceden izlemistim zaten onuda 4k olarak yukleyebilirsin"; they knew of the small flaw at 11:59). Now: audit record, 4K, upload for 2027-02-07T23:00:00Z, Studio covers + end screen, quiz + video card.
  February slots told to the user: 7 Salton Sea, 14 Eastern Montana, 21 San Luis Valley (not 24, a Wednesday), 28 New Jersey; all 23:00Z = 02:00 TR the next day.
- 2026-12-23 11:33 TR: SAN LUIS VALLEY full video is on the PC (C:/Users/MONSTER/Videos/yt-pipeline/san-luis-valley/san-luis-valley.mp4, 16:32, render_check OK, green spot gone at 7:53, 14:32, 16:02). The user has NOT watched it yet: give them the path. Its youtube.txt still says
  "00:00 Hook": change that line to "Streets Without Houses" before the upload. Tiny flaw: at 0:32 the name RIO GRANDE shows twice for half a second while New Jersey appears (route label moves between two steps): fix only with another render; add to the names check.
- 23 YouTube descriptions: first chapter renamed (build/checks/hook_names.py, names inside), verified: 0 of 45 with Hook, titles, tags, dates unchanged.
- Salton Sea: audit record made (57 automatic flags: cuts seen as flashes, soft maps), 4K file being written (task b39wii95s). Next: approve, change "00:00 Hook" to "A Lake Bigger Than Tahoe" in its youtube.txt, playlists, upload.
- New Jersey: full read running (task bqzdm1w2b, 52 paragraphs, about 7,514 credits, 44,810 left before it). factcheck.md: 186 lines still to be filled from the sources in narration.md. Stage-1 script only (shots.py = one plain map per paragraph): never render it.
- 2026-12-23 11:41 TR: SALTON SEA upload started (4K, 2,490 MB, private, 2027-02-07T23:00:00Z). When it ends: write the video id here, Studio A/B covers + end screen (box 1 = Mojave 0hw0LnFYlWY).
- NEW JERSEY VOICE DONE and committed (498837e): 52 paragraphs, 17:33, 188 words/min, 37,337 ElevenLabs credits left. Four joins to look at: 1:40, 8:27, 12:17, 14:17. Transcript check on Actions running (temporary release "inputs", deleted by the script).
- New Jersey map shapes made: episodes/new-jersey-pines/geo/make_regions.py (raw files in .cache/geo/njp, never committed: the Pinelands Commission's own files may not be passed on; our two lines are a simplified drawing of 400 m tolerance).
  Next: pictures (Commons, LoC, NASA, Air Force), then shots on the recorded words, checks, one render.
- The user got the path of San Luis Valley's video (asked three times: answers written between tool calls do not reach them: answer in the last message of the turn).
- 2026-12-23 11:47 TR: NEW JERSEY pictures, state of the search:
  - Voice checked by a transcript: 97 % the same words, no sentence skipped or misread. build/njp/words.py P0 P1 ... prints when each sentence is spoken.
  - OPENING PICTURE FOUND: NASA iss024e016051 (27 Aug 2010, night, New York, Philadelphia, Atlantic City and the dark hole between them, closed by the lights of the shore). It is upside down (south on top): plan = warp it
    onto the map (ground control points) and use it as the map's picture, so that names and the outline of the three townships sit exactly on it. Full size (4288 px) at eol.jsc.nasa.gov, 1600 px in NASA's library.
    Second: iss072e402101 (22 Dec 2024, 3:30 am, New York + Philadelphia + shore, north up).
  - LIVING MAP planned (P31 1930 -> 1980, P49 1980 -> 2025): people per square mile of all 564 towns, dark -> amber like lights going on; needs a second look ("density") in Living.tsx / maps.py _living / schema Living.
    Numbers: build/njp/pop3090.json (state table 1930-1990, web.archive.org poptrd6.htm), build/njp/cousubs.json (2020, 2025).
  - Commons answers 429 when asked twice at once: build/njp/catlist.py runs one request at a time (list c running: build/njp/pics/c.txt + c.json).
- 2026-12-23 11:51 TR: the night photograph iss024e016051 FITS THE MAP (build/njp/fit_night.py + fit_night2.py, check build/njp/pics/nasa/fit.jpg: Manhattan, Philadelphia, shore and Atlantic City lie exactly on the borders, the three
  townships in complete darkness; fit kept in .cache/geo/njp/night). Next: write it as episodes/new-jersey-pines/geo/night_photo.webp + .json (edges outside the photograph filled with NASA's night map in the same colours,
  because Delaware is not dark) and let the pipeline's layer="night" use an episode's own night_photo when it has one (maps.py, add() in the raster loop). View about near(-74.6, 40.0, 3.2).
- 2026-12-23 11:52 TR: NIGHT PHOTO DONE: episodes/new-jersey-pines/geo/night_photo.webp + .json (make_night_photo.py); pipeline/maps.py _night_photo(): layer="night" uses it in every view it covers. Views: near(-74.5, 40.05, 3.7)
  for the opening, then into the hole near(-74.5, 39.85, 2.6). STILL TO DO: a local still of the opening map to see names and outlines on it.
  Commons lists: build/njp/pics/c.json; good: "Warren Grove Gunnery Range" 212 usable (military photos), "Wildfires in New Jersey" 20 usable, "Batsto Village, New Jersey" 71 usable, "Pinus rigida" 32,
  "James Fairman Fielder" 9 and "Henry H. Goddard" 12 (b.json from the first run), Kallikak tree PSM V82 D419, NASA fire images 154217 (4). Missing: Hindenburg (24 usable in b), airships, BOMARC, blueberries, Whitesbog, cranberries,
  Byrne, McPhee, State House, Atlantic City casinos, Concorde/SST, suburbs (DOCUMERICA), Lewis Hine's pickers at Whites Bog 1910 (LoC).
- 2026-12-23 11:55 TR: SALTON SEA UPLOADED: https://youtu.be/dd_VZPd2UvM (4K, private, public 2027-02-07T23:00:00Z). Still by hand in Studio: A/B covers (A, B, C) + end screen; teaser quiz 7 Feb 20:00 TR + video card 8 Feb 02:30 TR
  (ask the user before scheduling posts).
- New Jersey living map data: build/njp/pop3090.json now has all 568 towns 1930-1990 (sums match the 21 counties within 11 people); names cut off at 22 characters. make_living.py: join by the first 22 characters.
- 2026-12-23 11:59 TR: SALTON SEA COMPLETE in Studio: A/B test with covers A, B, C saved; end screen saved and looked at again (Mojave, best for viewer, subscribe; 17:11 to the end, boxes inside the neon frames);
  private, public 2027-02-07T23:00:00Z, 17:20, 4K. Left: teaser quiz + video card (ask the user first), pinned comment after publish.
- 2026-12-23 12:15 TR: Eastern Montana's render 51272198206 fetched and checked (17:54.8, chapter card "The Crowd Was the Accident" right), but at 0:47-0:52 the chapter's name stood on the rain map's key: fixed in MapBlock (a map's key
  waits until the chapter card is gone) and rendered again (the run after this line). The first chapter is now "The Middle of Nowhere" in script.json too. AFTER IT: fetch -Delete, look at 0:48-0:54, frame_audit --approve, upscale_4k,
  yt_upload dry run, upload with --publish-at 2027-02-14T23:00:00Z, Studio (covers A/B/C, end screen box 1 = New Mexico ZWFjF4tT0jM).
- Living map look "lights" (schema/maps/Living.tsx) written for New Jersey; local test: episodes/njp-open-test (build/njp/open_test.py; never commit), stills in build/njp-open-test/stills.
- 2026-12-23 12:36 TR: New Jersey: the living map of lights WORKS (stills looked at: 1930-1980 and 1980-2025, the three townships stay dark; panel left/right free). New: MapSpec `names: False` (no background names), night photograph on a bigger
  canvas (make_night_photo.py), geo/hole_ring (white ring), geo/nyc_over (New York's LAND, 298.6 sq mi, laid over the townships at the same scale), second test episodes/njp-open-test (build/njp/open_test.py). The state is flat: maps with
  `satellite: True` / script map_terrain False (the forest itself is the dark green), not the height relief.
- PICTURES FOUND (Commons, free; lists build/njp/pics/c.json, d.json, e.json = searches): Jones Road Fire from space as VIDEO "Jones Road Fire Burns Over Multiple Days (CIRA 2025-04-24 - nolabels).webm"; "New Jersey Senate chamber.jpg"
  (CC BY 2024); State House 2026 (55142365455, Portico 55141082862, Annex 55141976606 = the Supreme Court's seat until 1982: check); Hughes Justice Complex (55141085347); "Cranberry harvest in New Jersey" and K4418-6 (USDA);
  CIM-10 Bomarc missile battery / on launch pad; Warthogs train at Warren Grove Range 120919-F-AL508-073/077/103; F-16 releases a flare over Grand Bay 2016; "Time-lapse- Using drip torch for prescribed burn (37896304436).webm" (PD video);
  PSM V85 D349 pitch pine near Lakehurst 1914; Flooded forest in the Pine Barrens, February 2021 (CC0); LandingCreekNorth... (CC0 2021); Lewis Hine Whites Bog 1910 (NARA 523266 general view); 1938 cranberry bog FSA 8a10151;
  Hindenburg disaster (24 usable + "Hindenburg Explodes.webm"); USS Los Angeles / Akron at Lakehurst; Fielder LCCN2014701799; Joseph Wharton portrait 1906; Batsto 71; Boeing 2707 NARA 17468533 / Proposed United States SST;
  Atlantic City 1978 and 1985 (Margolies, LoC); Brendan Byrne 2011 (CC BY) and 1949; no free photo of John McPhee.
- 2026-12-23 12:43 TR: New Jersey: 55 pictures chosen and looked at: episodes/new-jersey-pines/media/picks.json + drafts/pictures.md. Test 2 of the opening looked at: the night photograph is superb, but (1) the white ring gets a grey disc and the lights
  dim too much under a highlight: in MapBlock no fill for a comparison shape and hardly any dimming at night (`night` level, line ~985); (2) New York over the townships is a mess of dashes: put its shape BESIDE them at the same scale (over the sea,
  blue, simplified, numbers 3,700 and 8.6 MILLION under the two shapes); (3) maps that follow each other keep the night layer: say layer="day". Test 3: daytime satellite views (townships' names, Wharton, both lines, airport).
  STILL TO FIND: pictures for P8 Philadelphia 1870s, P10-11 (Schuylkill, sewers), P13 suburbs, P16 Goddard/Kallikak page, P18 Elizabeth White, P28 SST, P31 Atlantic City 1978/1985, P33 Princeton/book, P45 form, P48 golf course (NAIP).
- 2026-12-23 13:10 TR: New Jersey: **shots.py is now STAGE 2 for all of P0-P51** (184 shots, script.json builds). Each sentence has its picture; keys that are not in media/picks.json yet are printed as "pictures still missing" by build_script.py.
  New in the shared pipeline: shot types `signs` (row of suspects with stamps; groups of figures) and `clock` (hands run to the time said), pine forest green instead of black on wide satellite maps (worldcover.py FOOT), at night a ring stays a line.
  Still to do: (1) the missing pictures (search lists build/njp/pics/g.json, h.json; sheets with build/njp/thumbs.py); (2) geo/lines.json with "parkway" (Garden State Parkway piece that starts and ends inside near(-74.27,39.83,0.62)) and "tennis"
  (courts in Princeton), geo/suburb_streets.geojson (Census TIGER roads of Holiday City, near(-74.2716,39.9646,0.031)); (3) look at the aerial views not seen yet: (-74.27,39.745,0.045), (-74.20,39.975,0.045/0.014), (-74.6726,39.832,0.05/0.0135 = a lone
  house must be there), (-74.45,39.765,0.03), Princeton courts; (4) `pipeline/run.py names new-jersey-pines`, `tools/episode_check.py`, `tools/naip_store.py --collect`; (5) covers/package; (6) a storyboard on GitHub (stills) or the single render.
- 2026-12-23 13:50 TR: New Jersey, pictures: only `vote1915` (men voting / polling place about 1912-15), `f16_day` (F-16 of the 177th by day), `houses70s` (houses being built), `pygmy` (dwarf pitch pines; candidate "Coastal Pinus rigida scrub.jpg"),
  `smoke_pines` (candidates "Where there's smoke... (11054709823).jpg", "Smoke Plume away from Powerline (7090643281).jpg") are still missing (search list build/njp/pics/l.*). Shared pipeline since then: `backdrop` (photograph behind number, quotation and
  clipping cards), outlines use the captions' room (maps._margins), signs/clock in episode_check and docs. Names check clean (57 maps). Cover A done (cover_photo.json: night photograph with the ringed dark hole, "WHO LEFT IT DARK?"); covers B and C to add as variants.
  Next: fill the five pictures, `tools/episode_check.py`, `naip_store --collect`, storyboard on GitHub (stills), then the single render.
- 2026-12-23 14:25 TR: THE USER WANTS ALL VIDEOS UP TO 28 FEBRUARY UPLOADED TODAY BY 18:00 ("tamam hepsi yuklenince haber ver"); then a different, non-YouTube topic. Their OK covers Eastern Montana, San Luis Valley and New Jersey (private,
  scheduled). San Luis: 4K file approved and uploading since 14:08 (publish 2027-02-21T23:00:00Z). Eastern Montana: corrected render approved, 4K running, build/checks/up_emt.sh uploads it right after San Luis (2027-02-14T23:00:00Z).
  New Jersey: final render = run 51321113998 (commit ce57a23, started 14:29; earlier runs of the day cancelled), build/checks/wait_fetch.sh downloads it; then frame_audit, approve (the user has not watched it; told so), upscale_4k, yt_upload 2027-02-28T23:00:00Z.
  A preview (storyboard run 51316888111, older commit 527816d) lands in build/njp/board: look at it for mistakes. Studio after each upload: covers B and C as A/B test (thumbnails), end screen import from West Virginia, box 1 = New Mexico
  (Montana, San Luis) or Northern Pennsylvania (New Jersey). At the end tell the user: all uploaded; San Luis' title is close to a rival's, two alternatives ("Colorado's Empty City: 40,000 Lots, Almost No Houses", "Who Emptied the San Luis Valley?").
- 2026-12-23: new shared feature: `made.streets` takes several counties ("34029+34005") and `public: true` (no sand tracks, no private roads). The user praised this scene (San Luis 8:12-8:22): one such "data grows into the picture" scene per video.
- 2026-12-23 14:33 TR: SAN LUIS VALLEY UPLOADED: https://youtu.be/BrVYtTEzFZI (4K, private, public 2027-02-21T23:00:00Z = 22 Feb 02:00 TR; playlists + English captions set). Studio: A/B cover test saved (starts when public).
  Still open: end screen (Studio opens it after processing). Eastern Montana's upload started 14:32 (build/checks/up_emt.sh). A 4K upload takes about 25 minutes (2.7 MB/s).
- 2026-12-23: shared: an unknown field name in a script stops the build (schema.py, extra="forbid"): New Jersey's caption had been dropped silently. `tools/local_stills.py` needs no photo shots on this PC (torch is only on the runner).
- 2026-12-23 14:57 TR: EASTERN MONTANA UPLOADED: https://youtu.be/mkJ3FwHjoCY (4K, private, public 2027-02-14T23:00:00Z = 15 Feb 02:00 TR). Studio done for San Luis Valley and Eastern Montana: A/B test of three covers, end screen
  (New Mexico + best for the viewer + subscribe), both read back after a reload.
- 2026-12-23 14:55 TR: the preview run of New Jersey failed (GitHub mailed the user): six photos refused after 40 minutes. Causes: `photo_wide` was not judged by the local check; pictures with `restore` are only judged on the runner; line drawings
  fail the edge measure by geometry (0.50). Corrected in the shared pipeline (commons.picture is now the judge in tools/episode_check.py, `photo_drawing`, light sharpening just under the line). Final render = run 51326030380
  (commit 3714d78, started 14:55). RULE: a FIX line of episode_check is never "accepted"; pictures marked "TEST IT FIRST" go through tools.yml photo_probe (e:<slug>) before the render.
- 2026-12-23 15:31 TR: New Jersey: second hidden error found by preparing all maps on this PC (`run.prepare` on a test clip without photo shots): the 1966 -> 2024 view was wider than one Landsat day (a compare fetches 1.5 x the view). Corrected;
  FINAL RENDER = run 51330985836 (commit 4adbab0, started 15:21); all maps, cards, films of chapters 1-10 prepared locally without an error. A background job downloads it, then `bash build/checks/finish_njp.sh` (frame_audit + 4K),
  approve, `tools/yt_upload.py new-jersey-pines --publish-at 2027-02-28T23:00:00Z`, Studio (covers B, C from the scratchpad folder njp; end screen box 1 = Northern Pennsylvania). The user said on 23 Dec: upload it as soon as it is
  there, they watch it later and report problems. RULE for every episode: prepare the maps locally on a test clip BEFORE the render.
- 2026-12-23 16:02 TR: New Jersey: run 51330985836 stopped at the map sharpness check (the 2007 fire view, Landsat stretched 1.5x). Corrected: view 0.60 deg, May 2002 -> May 2007 (same season), measured and looked at on this PC;
  shared: tools/episode_check.py now also judges then-and-now views. FINAL RENDER = run 51338224602 (commit b6e23ec, started 15:59). `build/checks/local_sharp.sh <test slug>` = the render's own sharpness check on this PC:
  RULE: before every render, prepare all maps AND measure them locally (one test clip at a time: they share remotion/public/media). TODO after the upload: turn it into a tool in tools/.
- 2026-12-23 18:16 TR: New Jersey: the first complete render (51338224602) had five faults found on its sheets (7:29 the airship film showed its title card, 14:28 caption over the question card, 16:43 the same cranberry photograph twice under two names,
  3:55 State House card cut, a thin black strip at the edge of 23 moving photographs). Corrected in the shared pipeline (episode_check knows the same picture under another name and a film that opens on its title card; photo_framed; question card below a
  long caption; photo pans stay inside the picture). SECOND FINAL RENDER = run 51353328404 (commit d14a82e), 17:45.7, -14.1 LUFS, sheets of the changed scenes looked at, approved; 4K file done 18:15, UPLOAD RUNNING since 18:15 (slot
  2027-02-28T23:00:00Z = 1 Mar 02:00 TR; the user has not watched it: their order). Then Studio: covers B, C (scratchpad njp), end screen from West Virginia, box 1 = Northern Pennsylvania.
  The thin black strip is also in the uploaded San Luis Valley (38 photographs), Eastern Montana (27) and Salton Sea (1): hard to notice, the user was told and may ask for a new render. New tools: tools/look_shots.py, tools/local_sharp.py.
- 2026-12-23 19:05 TR: New Jersey UPLOADED: kdAh1bp8szA (private, public 2027-02-28T23:00Z = 1 Mar 02:00 TR), 2 playlists, captions, A/B covers B "56 NUKES" + C "3,700 / 8.6 MILLION", end screen (box 1 = Northern
  Pennsylvania MIuwAvRDUgc, box 2 = best for viewer, subscribe) saved and read back after a reload. The user has not watched it (their own choice); PC copy Videos\yt-pipeline\new-jersey-pines\new-jersey-pines.mp4.
  ALL FOUR FEBRUARY VIDEOS ARE UP: Salton dd_VZPd2UvM (8 Feb 02:00 TR), Eastern Montana mkJ3FwHjoCY (15 Feb), San Luis Valley BrVYtTEzFZI (22 Feb), New Jersey kdAh1bp8szA (1 Mar). No new YouTube/Instagram work until the
  user returns to it. Open then: live facts of San Luis, Montana and New Jersey just before each release; release-day quiz + video card (ask first); pinned comments after publishing; next topic candidate Baja California.
- 2026-12-24 20:20 TR: USER: "duzeltilmisi yukle yanlis fotoluyu sil" (Mojave). Corrected render put in place (`tools/swap_use.py`, old files kept as mojave-desert_old*.mp4), shots.py + script.json corrected
  (only c04p06s01 differs), youtube.txt has the live first chapter name. STEPS: (1) `tools/upscale_4k.py mojave-desert` (running 20:28); (2) `python tools/yt_upload.py mojave-desert --publish-at 2027-01-31T23:00:00Z --force`
  (the old title exists: --force); (3) Studio for the new id: A/B test (thumbnails only) covers A, B, C (copies in the scratchpad folder mojave), end screen import from WV iwClMflNnOw, box 1 = Texas NRngddoDztk, 17:39:13 to
  the end; (4) Salton Sea dd_VZPd2UvM: end screen box 1 = the new Mojave id; (5) community: video card 1 Feb 02:30 TR and quiz 3 Feb 20:00 TR carry the old link: change both; (6) `retire --video 0hw0LnFYlWY` (no schedule, out
  of the playlists); (7) new id in ig_series.py, instagram-2027.json, playlists.json (the tool does it), social-plan.md, community files, salton-sea build_script/script.json, memory; (8) DELETE the old upload only after the user's
  yes to the question "kalici silinsin mi, geri alinamaz" (0 views, 0 comments, never public).
- 2026-12-24 21:09 TR: CORRECTED MOJAVE UPLOADED: https://youtu.be/yxJe_19hgQ8 (4K 3,327 MB, private, public 2027-01-31T23:00:00Z, captions, cover A, 2 playlists). Old 0hw0LnFYlWY retired (no schedule, out of the playlists);
  the new id stands in all lists. The photograph is at 6:51.4-6:57.8 (I had written 7:51). STILL OPEN: Studio for yxJe_19hgQ8 (A/B covers, end screen), Salton Sea end screen box 1, community card 1 Feb + quiz 3 Feb, then the
  deletion of the old upload after the user's yes.
- 2026-12-24 21:18 TR: Studio done for the corrected Mojave yxJe_19hgQ8: A/B test (thumbnails only) A, B, C saved; end screen imported from the old upload (Texas, best for viewer, subscribe; 17:39:13-17:48:07), reopened and seen.
  Salton Sea dd_VZPd2UvM: end screen box 1 = the new Mojave. Community: new video card 1 Feb 02:30 TR and new quiz 3 Feb 20:00 TR scheduled (a planned card's attached video cannot be exchanged, a quiz cannot be edited).
  WAITING FOR THE USER'S YES: delete for good the old upload 0hw0LnFYlWY and the two old planned posts that carry its link (1 Feb 02:30 and 3 Feb 20:00).
- 2026-12-25 05:45 TR: USER (dialog): "Evet, kalici sil". Old Mojave upload 0hw0LnFYlWY DELETED from YouTube (0 views, private; local copies mojave-desert_old.mp4 and _old_4k.mp4 kept) and the two old planned posts deleted;
  39 planned community posts left (25 Dec to 1 Mar), 1 Feb 02:30 and 3 Feb 20:00 carry yxJe_19hgQ8. MOJAVE CORRECTION COMPLETE.
- 2026-12-26 07:20 TR: MICHIGAN EXCHANGED (user 06:15: "videoyu ve guncellemen gereken herseyi guncelle"). New upload https://youtu.be/99a8bZviW_8 "Michigan's Upper Peninsula Is Hiding a Lost Fortune",
  public Mon 28 Dec 02:00 TR; old fHSIFTVqUKg private without a date. Studio: covers test A/B/C, end screen (Northern Maine, best for viewer, subscribe), read back. West Virginia's end screen box 1 = the new
  video. TITLES: West Virginia "West Virginia Is Hiding Who Really Owns It", Northern California "Far Northern California Is Hiding a State That Never Was" (`yt_upload.py repackage --title-only`: new option, the
  cover and its Studio test stay). Community card 28 Dec 02:30 TR and the seven Instagram stories (27 Dec to 2 Jan) planned anew with the new link; the old ones moved away, NOT deleted: card to 30 Jun 2027,
  stories to Sat 23 Jan 2027 18:00 -> they must be deleted before that day, after the user's yes (list in episodes/upper-peninsula/instagram.md). Steps: episodes/upper-peninsula-2/upload-plan.md.
  OPEN: Mon 28 Dec morning (cron 08:47): public?, pinned comment, end screen on the watch page. Then West Virginia: new one-map opening before 4 Jan (text -> the user's yes -> voice -> render -> new upload).
- 2026-12-26 20:15 TR: THE OZARKS TAKE MONDAY'S SLOT (user 13:09-13:36). Text, voice, film and shares in one day. https://youtu.be/vOGUWz8hLGA "The Ozarks Are Hiding a Town That Was Taken Away", 17:11, 4K, public Mon 28 Dec 02:00 TR; covers test A/B/C, end screen
  (New Mexico, best for viewer, subscribe), English captions, two playlists. Michigan 99a8bZviW_8 -> Mon 8 March 2027 02:00 TR; all other dates unchanged (eleven planned films read back). This week's four YouTube posts and twelve Instagram pieces are the Ozarks' now;
  Michigan's YouTube posts stand on 7, 8 and 10 March, its twelve Instagram pieces are PARKED on 23 Jan 2027, 23:48-23:59 TR (delete after the user's yes, else move again before that evening; plan them anew from ~7 Feb for 8-14 March).
  NEW TOOL: films are drawn in pieces on GitHub (film.yml): a repair takes ~20 minutes instead of a whole render. Steps and state: episodes/ozarks/rush.md.
  OPEN: West Virginia's new film (17:59, audited, 4K copy ready) waits for the user's yes; the planned old one hands over to Michigan, which is closed until 8 March.
- 2026-12-27 03:50 TR: THE OZARKS EXCHANGED ONCE MORE (user, ~00:05: remarks minute by minute on the first film). New upload https://youtu.be/2Is-ASQZspY (17:11, 4K, same title, voice and covers), public Mon 28 Dec 02:00 TR; the first one vOGUWz8hLGA is
  private without a date and out of the playlists, NOT deleted. Studio read back: covers test A/B/C, end screen (New Mexico, best for viewer, subscribe, from 17:01:14). Community card 28 Dec 02:30 TR anew, the old card stands on 30 Jun 2027. Six Instagram link stories
  (28 Dec-2 Jan) anew; the old six are PARKED on 24 Jan 2027, 23:41-23:46 TR (delete after the user's yes, else move again before that evening, like Michigan's twelve on 23 Jan).
  WHAT CHANGED IN THE PIPELINE: clear satellite ground with towns, roads and names in the first minutes (`map_details`, pipeline/detail.py), golden lights (one light = 100 people), night ending, photographs from a map stand still, marks stay when the camera slides
  (`drawn_again` in tools/episode_check.py). Rules: docs/script-rules.md, "Maps that say something".
  OPEN: West Virginia gets the same look (episodes/west-virginia-coal/twelfth_look.py, applied); its upload waits for the user's yes and must be done before Mon 4 Jan 02:00 TR.
- 2026-12-27 06:40 TR: WEST VIRGINIA DRAWN ANEW in the clear look (run 52045755664, commit d20f5cd, 17:58.8; the voice is unchanged): clear satellite ground with towns and roads in the
  first three minutes and on four close maps later (3:31, 5:22, 11:30, 12:33), golden lights in the opening, the ending falls into the night, still photographs on maps, no map under 3.5 s,
  the coalfields' name at 16:17. Shared code mended on the way: pins' names never on each other (MapBlock.tsx pinUps), gaps between joined counties closed (tools/geo_clean.py), no empty rings,
  a name fades before its line stretches in a dive, the still tools delete their bundle (240 of them had filled 40 GB). Independent check of the finished file: ready. Audit approved, 4K copy being made.
  NOT uploaded: the exchange with iwClMflNnOw (public 4 January 02:00 TR) waits for the user's yes; steps in episodes/west-virginia-coal/upload-plan.md (seven stories, two new pictures are ready).
- 2026-12-27 ~15:00 TR: WEST VIRGINIA EXCHANGED: the new film is 6QkXymXultM (private, public 4 January 02:00 TR, 4K, 17:59), covers A/B/C as YouTube's own test, end screen with the Ozarks 2Is-ASQZspY, card 4 January 02:30 TR,
  seven Instagram stories 3-9 January with the new link. The old uploads iwClMflNnOw and vOGUWz8hLGA, their cards, the poll of 2028, Michigan's 12 parked Instagram pieces and the old stories are deleted for good (user's yes). Every next film is built like the Ozarks.
