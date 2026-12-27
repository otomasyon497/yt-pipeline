# YouTube + Instagram together (user, 2026-12-22)

The user: "youtube videolarla insta paylaşımları beraber olsun ... gönderi, hikaye, reels ... her şeyi izleyiciyi
videoya bağlayan, takipçi kazandıran şekilde". So every week has ONE subject: the YouTube video of that week. Every
Instagram post, story and reel is about it and points to it; YouTube's own posts already do the same.

## The week (times in Turkey; the video goes public Sunday 23:00 UTC = Monday 02:00)
| Day | YouTube | Instagram feed, 20:00 (= noon New York) | Instagram story |
|---|---|---|---|
| Sun | release-day quiz 20:00 (community-post skill) | last piece of the previous video | "new video tonight" teaser |
| Mon | video card 02:30 | MAP MYSTERY #N reel (the new video's place) | the video's link card |
| Tue | | carousel (swipe: the video's best facts) | link card |
| Wed | community post 20:00 (poll / map quiz) | | link card |
| Thu | | number reel (by day / at night) | link card |
| Fri | community post 20:00 | | link card |
| Sat | | zoom reel (from space to the story's place) | link card |

- Stories: link sticker (photos only) to `https://youtu.be/<id>` of the week's video; a story with a link to a video that
  is not public yet shows nothing, so the new video's link starts Monday.
- Daily stories (the user, 2026-12-22: "instegrama hikaye paylaşmayacak mısın?"): one card a day at 18:00 TR, scheduled ahead for the whole
  week together with the feed series. `python tools/ig_reel.py <topic> daily`: one verified fact on its own picture (own maps, NASA, public
  domain or CC0 only: a story has no caption for a credit), sticker text at most 20 characters. The evening before a release the card says
  "NEW VIDEO TONIGHT" and links to the channel. Business Suite schedules at most 29 days ahead. DONE up to 2 Jan 2027.
- Every caption: the curiosity line first, then "Full story on YouTube: Ink & Orbit (link in bio)" and "Follow us for a
  new map story every week." (follow line added 2026-12-22). No answer in a mystery caption.
- Every fact comes from the episode's factcheck.md (verified/attributed/own rows). Reels are narrated (Ink & Orbit
  Narrator, ~370 credits a series); the lines go to the user in Turkish first.
- Comments: answer within a day on both platforms.

## Calendar
| Instagram week | YouTube video (public) | Instagram series |
|---|---|---|
| 22-25 Dec | New Mexico (20 Dec) | mystery 22, carousel 23, number 24, zoom 25 (SCHEDULED 2026-12-22) |
| 26-27 Dec | Aral Sea (older video) | carousel 26, zoom 27 (re-scheduled: the 22/23 Dec slots had vanished from the planner) |
| 28 Dec-3 Jan | The Ozarks (2Is-ASQZspY, 28 Dec 02:00) | MAP MYSTERY #3: story 28 (18:00), mystery 28, carousel 29, number 31 Dec, zoom 2 Jan (the Ozarks took Michigan's place, 26-27 Dec 2026) |
| 8-14 Mar | Upper Peninsula (99a8bZviW_8, 8 Mar 02:00) | its 12 finished pieces of December, planned again from 7 Feb (Meta: 29 days ahead) |
| 4-10 Jan | West Virginia (6QkXymXultM) | #4 |
| 11-17 Jan | Northern California (MJtPXWn3bDU) | #5 |
| 18-24 Jan | Northern Pennsylvania (MIuwAvRDUgc) | #6 |
| 25-31 Jan | Far West Texas (NNiyQ-spd5Q) | #7 |
| 1-7 Feb | Mojave (yxJe_19hgQ8) | #8 |
| 8-14 Feb | Salton Sea (after the user's OK and upload) | #9 |
| 15 Feb- | Eastern Montana | #10 |
| 8-14 Mar | Michigan (99a8bZviW_8, 8 Mar 02:00) | MAP MYSTERY #13: stories 7-13 (18:00), mystery 8, carousel 9, number 11, zoom 13 Mar; folder `upper-peninsula`; Meta takes them from 6 Feb on; before that check the 51st-state bill (story 13 Mar) |

## Decided by the user, 2026-12-22
- NO YouTube Shorts: YouTube stays long videos + community posts ("Hayır, sadece uzun video").
- Profile links stay as they are: the Instagram bio link and the YouTube channel links are not changed ("Hayır, dokunma").
- The Upper Peninsula series lines are OK'd (voice + build + schedule 28 Dec-2 Jan).

**Channel trailer story (user, 2026-12-22: "professional", a related video, a link to the YouTube channel, no 15-second limit):** a three-part set a few
minutes apart: riddle card with a link sticker, `python tools/ig_channel.py <public long videos>` (38 s, narrated from cached lines), channel_link.jpg with
the sticker VISIT OUR CHANNEL (a longer text touches the frame). First run 22 Dec 2026, 18:00-18:04 TR. Repeat about once a month with a new number.

## Check of both accounts, 2026-12-24 (the user: "eksik var mı ... sen oradaki işlemleri tamamla")
Seen in Studio, Business Suite and the API, nothing guessed:
- YouTube videos: 10 scheduled, 28 Dec to 1 Mar 02:00 TR, all with cover, chapters, tags, 2-3 playlists; no restriction, no held comment. 771 subscribers, New Mexico 185 views (131 in 48 h).
- YouTube posts: complete to 1 Feb (30 rows in Studio: Wed/Fri posts, release-day quiz and card of every January video). MISSING: quiz + card of 8, 15, 22 Feb and 1 Mar; Wed/Fri posts of February.
- YouTube: the picture quiz of 23 Dec promises "we'll post the answer tomorrow": answer comment due 24 Dec (then 7, 16, 30 Jan). One viewer comment (5 Nov, Nile dam) without an answer: political, left alone.
- Instagram: stories daily 18:00 and feed to 2 Jan. MISSING from 3 Jan on: West Virginia week (#4), then Northern California (#5), Northern Pennsylvania (#6). Business Suite takes at most 29 days ahead.

## ORDER of the user, 2026-12-24 ~16:00 TR: everything up to 1 March
"hepsini 1 marta kadar ayarla. reels hikaye gönderi topluluk gönderileri herşeyi ayarla 1 marta kadar" (before it: "sen oradaki işlemleri tamamla.
yeni gruba girdim işlemler tamamlandıktan sonra uygulamaya döneriz": the trading program waits until this is done).
- [x] Answer comment under the picture quiz of 23 Dec (Michigan), posted 24 Dec.
- [x] (24 Dec, all 16 seen in Studio) YouTube posts of February: quiz (20:00 TR the evening before) + video card (02:30 TR) for Salton Sea dd_VZPd2UvM (7/8 Feb), Eastern Montana mkJ3FwHjoCY
  (14/15), San Luis Valley BrVYtTEzFZI (21/22), New Jersey kdAh1bp8szA (28 Feb/1 Mar); Wed + Fri 20:00 TR: 3, 5, 10, 12, 17, 19, 24, 26 Feb.
- [x] (24 Dec) All nine weeks made and voiced; everything up to **22 January** is in Business Suite and was seen in the planner's month view: 23 stories (3-22 Jan)
  + 11 feed posts (4-21 Jan), series #4, #5 and #6 (without 23 Jan).
- [ ] Still to schedule: Meta takes dates only 29 days ahead. `python tools/ig_plan.py` = what is open and when its window opens, `... due` = the texts, `... done <id>` after
  it was SEEN in the planner. 23 Jan (story + zoom) from 25 Dec 20:00; #7 Far West Texas 24-30 Jan from 1 Jan; two sittings are enough: **about 21 January** (all up to
  19 Feb) and **about 31 January** (all up to 1 March). Upload copies under 10 MB: `python tools/ig_small.py <slug>`.
- HOW in Business Suite (one tab; the helpers and every step with its coordinates: %USERPROFILE%/.yt-pipeline/ig_browser.js, not in this public repo): story composer, photo -> Düzenle -> link sticker (URL, text) -> drag to 455 px -> Uygula -> Planla -> time -> date;
  reels composer: Video ekle, caption, cover (thumb 12 % mystery, 68 % number, 72 % zoom), İleri twice, Planla; post composer: 7 pictures at once, "Tarih ve saat ayarla".
  After a carousel Meta offers paid "Öne Çıkar": always "Belki daha sonra". A price like $4.37 or 7.6 may count as a link: write it out if the warning comes.
- Picture rules learned today: every picture shows what its words say (a year only if the photo is from that year; a place only if the photo was taken there);
  `python tools/photo_words.py <slug>` compares the words with the photograph's own description and place, before every storyboard.
- The user, 2026-12-24 ~16:20: "bana birşey sorma. 1 marta kadar olan planlanması gereken herşeyi yap." = no question about lines, voice (about 370 credits
  a series) or scheduling for this order; report at the end what was made, scheduled and spent.
- VOICE via MCP (the user, 2026-12-24: "bundan sonra seslendirmeyi MCP üzerinden yapar mısın orada %50 indirim varmış ... kontrol ederek ilerleyelim"): ElevenLabs says
  generations through the ElevenCreative MCP are 50 % off until 31 December 2026 (x.com/ElevenCreative/status/2133196308819132433). Address
  https://api.elevenlabs.io/v1/mcp (elevenlabs.io/mcp), sign-in by OAuth in the browser: the user's step. First one short line, compare the credits taken, then the rest.
  STATE 24 Dec ~16:55: the user has already connected it in claude.ai ("claude.ai Elevenlabs MCP", connected); this long session does not see its tools, a fresh process does:
  `claude -p "<task>" --model sonnet --allowedTools "mcp__claude_ai_Elevenlabs_MCP__creative_generate_speech" ...` (tested 24 Dec for reading the tool list).
  Tool creative_generate_speech: prompt, model_id "eleven_v4", voice_id (voices_list_mine; ours UT7AugYlxWsVdrgk7TZr), generations_count MUST be 1 (default 2 = double
  price), estimate_only true = price without making anything, model_parameters (see creative_get_model_schema: speed?), flow_id to keep all lines in one flow; then
  creative_get_flow_run_status (flow_id, session_ids) until all_completed -> generation_links (files). Never call generate again as a retry: charged twice.
  account_get_usage = credits used. No word timestamps from this tool.
- Limit: Business Suite took at most 29 days ahead (seen 2026-12-22); try a later date first, else build all now and schedule the rest when the window opens.

### How the eight series are made (24 Dec, going on)
- tools/ig_series.py (run with the venv python %USERPROFILE%/.yt-pipeline/venv/Scripts/python.exe): one function per video; `<slug> --silent` = version without voice; tools/ig_try.py =
  only checks that every picture is found; tools/ig_sheet.py <slug> = one sheet to look at (Videos/yt-pipeline/instagram/<slug>/all.jpg).
- Order: write the functions (done: #4 #5 #6; next #7 far-west-texas, #8 mojave-desert, #9 salton-sea, #10 eastern-montana, #11 san-luis-valley, New Jersey mystery only) -> silent
  version -> look at the sheet -> voice through the MCP (one take per reel, cut at the pauses, into the cache of ig_reel.say_clip) -> final version -> schedule -> calendar check.
- Business Suite's calendar really ends at 22 January 2027 today (29 days): #4, #5 and #6 up to 22 Jan now; the rest when the window opens (about 21 Jan: up to 19 Feb; 31 Jan: up to 1 Mar).

### Series #4, West Virginia (facts: episodes/west-virginia-coal/factcheck.md rows 4, 1, 9-10, 21, 25, 3, 28, 48, 40-41, 73)
- mystery: only state with fewer people than in 1950 / clue: only Wyoming digs more coal / clue: a town so tight it began stacking its cars in 1941 / clue: more people over 65 than under 18
- number: McDowell County, almost 100,000 people in 1950, about 17,000 today (day/night) / zoom: the Hobet mine, a small pale patch in 1984, over 10,000 acres in 2015
- carousel: 1/5 anywhere near flat; Welch's stacked cars; 8 in 10 miners in company houses 1922; Matewan 19 May 1920, ten dead; 1974 two dozen outside companies own a third of the private land
