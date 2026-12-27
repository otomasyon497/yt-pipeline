# Script rules (from docs/channel-analysis-2026-11.md, approved 2026-11-04)

These add to the standing rules (two-sided questions, retention bridges, one content-tied subscribe line, no generic
end CTA, the closing question as the pinned comment, never bend facts).

## Hook (first 30 s)
See docs/hook-guide.md (2026-11-28, updated 2026-12-19): sentence one is a person, an event or an exact strange detail; contrast -> "But" -> at most two teasers -> question by 0:25 -> branded line with at most ONE open loop, never a roadmap list (rule 22) -> the first reason. The picture changes by 4 s and the first 5 s show the title's promise (rule 25).
1. Sentence one carries tension or a curiosity gap, not a description ("Something strange is happening...",
   "a powerhouse, but with a fatal flaw").
2. A scale anchor the target audience knows (the Caspian laid over the United States; "enough water for X homes").
3. A "but" turn within about 15 s.
4. The video's question or promise said aloud by 0:30. Visual proof (a before/after wipe) belongs in the first 15 s.

## Flow (2026-12-13, the user's picks after the rival study)
- Sentences average 17-20 words (ours were 13-16, the rivals ~20): every full stop is a voice pause, so many short
  sentences sound choppy. Keep short ones for punch only.
- At most 3-4 numbers in the first minute; a number about a place is written on the map, not on a stat card.
- Lines that point at the map: in the hook and at each chapter opening.
- Photo board: every photo gets a short "place, year" caption; when one sentence lists several things, show them as
  one board (`{"type": "board", "board": {"panels": [{"photo", "label"}, {"photo", "label", "at": "word"}], "leave": "word"}}`, two or three prints,
  each on its own word; on `leave` the pictures go out and their frames stay empty) instead of quick cuts. Details: docs/hook-guide.md rules 14-18.

## Body
- Re-hook at every chapter turn: an open question the chapter answers, said in our voice (no stock phrases such as
  "here's where it gets interesting"; the humanizer pass removes them).
- Reason one opens on the present day: a picture or physical cause on the map; far past (50+ years back) comes second (hook-guide rule 23, retention analysis 2026-12-19).
- Every chapter opens on a picture line ("This is...", "Look at...") or a sentence that picks up the last chapter's final line, never "Reason N." plus a date or a dry fact (rule 24): the 20 s after a chapter start lose the most viewers.
- Set up, then pay off: name the number or the turn early, show it later.
- Second-best point first, best point second.
- Pacing follows the story, not a clock (course stages 1 and 3; the user dropped the old fixed "a picture every
  5-7 s" rule on 2026-12-05):
  - every new place, number or idea gets its own picture, landing on its word;
  - a picture may stay as long as the narration stays on it, while something on it moves (a map step, a push-in, a
    label, a chart reveal); a long stretch of one motionless still is the failure case;
  - cut faster where viewers would leave (the drop-prone segment types found in our retention data);
  - match the cut rhythm of the main rivals, measured from their videos and noted in competitors.md.
  prepare and episode_check print long stretches as notes to review, not as errors.
- Engagement questions (paragraph `ask`, a two-option question born from the moment): the first by minute 2-4, then
  about one per chapter after the hook (user, 2026-12-07: Texas's first question came at minute 13, too late; its
  narration was already recorded, so the rule starts with the next episode). Write them into the script before the
  narration is recorded. episode_check: a missing or late first question is a FIX, a chapter without one is a note.

## Real pictures only (the user's decision, 2026-11-05)
- No stock footage or images and no AI images in episodes: every shot shows the real place, thing, person or data.
  The schema rejects `stock` and `ai_image` shots unless a script carries `legacy_stock` (episodes made before).
- Sources, in this order: our own satellite views (Sentinel-2, Landsat back to the 1980s, MODIS), maps, charts and
  cards; public-domain photos and film of the subject itself (US federal agencies, NARA, the Library of Congress,
  Commons PD / CC0 / CC BY; tools/find_media.py); documents.
- A sentence that cannot be shown with a real picture gets rewritten around something that can be shown.
- Every picture is understood at a glance (user's review of the Texas final render, 2026-12-10). Rejected there, so
  not chosen again: false-colour satellite images (a MODIS burn scar in green/red: show the place with the event's
  outline drawn on a normal map instead), a small drawing that cannot be read on screen (a ledger drawing shown as a
  small card), technical drawings that viewers do not read as the thing (a HABS architectural sheet: mark the place on
  the map instead), and grim or off-putting portraits (Billy the Kid's tintype: a clipping of a document he left
  instead). Prefer a clear, appealing picture of the same subject; when none is good enough, a map or a card.
- Photo motion is a plain Ken Burns push or pan (`photo_motion` default "kenburns"): the user rejected the 2.5D
  depth move twice (2026-12-10). Do not set "parallax".
- A small original stays small: a crop of a 1,000-px archive picture cannot fill a 1080p frame, even after the 4x
  upscale (Texas render 7 stopped on it). Show such a picture whole; episode_check now measures the crop.
- Gate 1 shows the visual inventory with counts (archive photos and film, satellite views, own graphics) and the word
  budget: 15-20 minutes is 2,300-3,000 words at our pace; say so when the research cannot carry that.

## Shot types to mix in (R2)
- `stat`: one big number on its own screen, for the two or three figures the video turns on.
- `document`: a public-domain page (U.S. federal PDFs) with the key line marked, or a `text` clipping card for a
  short quote from a copyrighted source. Never screenshot a news page.
- `film`: public-domain archival film from Wikimedia Commons (NARA, NASA, Reclamation), checked like photos; more kinds of moving pictures at the end of this file.
- Map places take `icon` (22 Lucide icons); routes glow.
- `chart.reveal`: anchors for the last items of a chart, so each bar / point appears when the narration says its
  number (each reveal counts as a beat). Order the data in narration order when the chart is built this way.
- `compare.until`: the 'at' of a later step in the same map shot; the 'before' image holds through the steps in
  between (labels, icons, no camera moves) and the wipe starts there. Use it to put a label on the before image
  without starting the wipe early.

## Beats, as the Colorado River remake did them (2026-11-05)
- Write a beat where the narration names something: a place appears on its word, a bar on its number, a quote card
  when the quote is spoken, a stat card for a number the chapter turns on.
- Long quotes: start the clipping card a few words before the highlighted phrase (the marker sweeps about 2 s in).
- Questions to the viewer: one or two quick cuts under the question card.
- `holds` notes come from prepare: for each one, check that the narration really stays on that picture and something
  moves on it; otherwise add the picture for the new thing being named.

## Packaging
- Title 35-50 characters: a question or stakes, plus a name or a number; yt-package scores the pairing.
- Lead the title with actors and conflict (a country, a threat, a turn). Our record-number titles got 0-1.8 % CTR;
  the conflict title (GERD) got 3.0 % and 83 % of all views (docs/analytics-2026-11-08.md). Numbers go to the
  thumbnail or the hook.
- Search viewers leave at about 0:25: the first 20 s must show what the title promised.
- Thumbnail: our own imagery first (variant D, the before | after split when the episode has a compare), 1-3 words,
  a consistent template (amber wipe line). AI variants A-C are the fallback.

## Packaging, course version (2026-12-06; replaces the older lines above where they differ)
- **Title:** 5 typed options (shock, question, paradox, emotional, number) from rival patterns; the place name or
  search keyword always in the title; one title pattern for the channel; no hashtags in titles.
- **Cover:** one frozen template (same font, palette 60/30/10, text position); 2-4 huge words with a dark outline
  (TV and older viewers); bottom-right empty; a real picture from the video's world, never the same picture on
  every cover; no "subscribe" text; 3 variants per video for Test & Compare, checked beside 8-10 rival covers.
- **Description:** summary of the script first (the search words in line one), chapters, related videos or the
  playlist, then 3 hashtags at the end (`youtube.hashtags`, `youtube.related`; pipeline/youtube_meta.py builds it).
- **Tags:** ~3-8 core phrases plus common misspellings of the place names (youtube_meta warns above 12).
- **File name:** the upload goes up as "<title>.mp4" (tools/yt_upload.py makes a hard link).
- **Length:** 18 min ±10 % = 16:12-19:48 (user, 2026-12-06, from docs/rivals.md); config LONG_MIN/MAX_SEC.
- **Pace:** one fixed weekday, weekly at first; 2 a week once production is fast (rivals post ~2 a week).
- **Captions (user, 2026-12-11):** long videos have no burned-in captions (schema default); finalize writes
  captions.en.srt and yt_upload sends it to YouTube (exact names). Shorts keep burned-in captions.
- **Every future long video (user, 2026-12-11, from the New Mexico review):**
  - Voice pace from ElevenLabs itself: `speed` 1.08 in docs/voice-pace.json (user, 2026-12-12). Never speed the
    narration up afterwards (script voice_tempo): the stretched New Mexico voice sounded bad to the user.
  - 2-5 moving clips (Commons `File:`, NASA `nasa:` or Internet Archive `archive:<id>` film; public domain, CC0 or
    CC BY, 1080p; CC BY-SA is refused; crop burned-in logos with photo_crop, start with film_start) under the words
    they show, instead of some stills.
  - Where the narration says where people live, a night-lights step (`layer: night`): towns as lights.
  - A 12-s closing shot after the last word so YouTube's end screen never covers the narration (user, 2026-12-12:
    16 s felt long). Auto: a recap map (pipeline/outro.py; user, 2026-12-12: the plain one "looked empty"): the
    episode's most used "@red" region framed to its bounds, up to 9 places of the story labelled on it (icons first);
    `outro_region` / `outro_layer` steer it (New Mexico: the state at night).
  - The last 9 s are the neon end card (pipeline/endcard.py, user approved the test clip 2026-12-12, from the episode
    after New Mexico): the recap map blurs and darkens, turquoise neon frames light up exactly around Studio's end
    screen boxes: "WATCH NEXT" (the related video: set `end_screen_related` to its YouTube id, episode_check demands
    it; its cover is drawn inside), "FOR YOU" (Studio: "İzleyici için en iyisi") and a "SUBSCRIBE" ring around the
    channel picture. After upload, in Studio (Claude via Chrome): "Videodan içe aktar" from West Virginia (iwClMflNnOw,
    whose saved boxes LAYOUT was read from), put the related video in box 1, start all elements at the time
    `yt_upload.py` prints, save, reopen and check the element styles still match LAYOUT.
  - Music: real tracks by chapter mood from music/library/ when present ("auto"), else the procedural beds.
  - Close satellite stops must be sharp: the render stops below detail 0.55 (tools/map_sharpness.py).
  - Where the image is already at its own sharpness limit (Landsat 30 m, Sentinel-2 10 m shown at native scale),
    the beat steps PAN across it at the same width instead of pushing in (user, 2026-12-12; the `PAN` table in
    episodes/new-mexico-empty/build_script.py: centre moves a share of the width per beat, along the subject).

## Pace
- Narration speed per episode (`voice_speed`); similar channels run 165-185 words/min, ours ran about 136 at 1.0.
  Choose by ear from the pace samples (render.yml `pace_samples`).

## After each upload
- Export the Studio retention report; yt-retention finds the dips; "Intro" (share still watching at 30 s) is the
  first number to watch.

## Length, transitions and photos (the user's review of episode 6, 2026-11-08)
- Every long episode runs 15-20 minutes: about 2,000-2,700 words at our pace. The topic is chosen with that
  estimate (`tools/episode_check.py --words N`); a subject that cannot carry it gets a wider scope, never filler.
  prepare stops a render outside 15-20 min (episodes made before carry `legacy_length`).
- `python tools/episode_check.py <slug>` before every storyboard or render: length, wipes cut off by the next
  shot, holds over 6.5 s, photo quality. prepare repeats the length and wipe checks on the real narration.
- `python pipeline/run.py names <slug>` before every render (about 30 seconds, no downloads): every map name must stand still,
  show, and stand outside other areas. "crowded" = too many names or numbers in one spot: show fewer (`@red:quiet` draws an
  area without its name) or move the number. A town on a shore is named through its own area, not by a pin on the line.
- Rivers, canals, roads and rails come from published geometry (USGS NHD, Census TIGERweb: `geo/make_lines.py`), never traced
  by hand: the hand-traced New River ran 9 km away from the town it passes (Salton Sea, 2026-12-22). A river reaches its lake.
- Dated views of one place are chained `compare` wipes; consecutive wipes cut straight from one to the next.
- A wipe needs its `seconds` + 1 s before the next cut.
- No "CHAPTER N" cards: the title shows as a small tag over the chapter's first picture (`card: true` brings a
  full card back for one chapter).
- Photos: soft or upscaled files are refused (detail ratio < 0.65, or under 1,400 px); hazy astronaut photos get
  a levels stretch; NASA images are taken from the original file, not the 1,920 px rendition.
- Fact-check before the storyboard: `python tools/claim_log.py <slug>` lists every claim into
  episodes/<slug>/factcheck.md; each gets verified / attributed / own, none may stay FIX (skill: fact-check,
  adapted from jamditis/claude-skills-journalism, MIT).

## From the retention curves (read 2026-11-08: episodes/gerd-nile/retention.md, colorado-river/retention.md)
- After the hook, no background lecture: in gerd-nile half of the viewers still there at 0:30 left by 2:34, during
  a geography chapter; colorado-river lost 43 % -> 14 % at the same kind of turn. The first two minutes after the
  hook carry the conflict or a measured surprise; geography comes later, one fact at a time.
- No spec dumps: a paragraph of five dimensions in a row (gerd-nile 7:42) lost a third of the remaining viewers.
  One number per point, always with what it means.
- Viewers who pass the middle stay to the end (gerd-nile flat from 8:30): the fight is the first 3 minutes.
- Episodes with fewer than ~50 views give no usable curve; reach (title and thumbnail) is the bigger problem
  while views stay that low.

## Packaging and look (2026-11-13, from the niche outlier research)
- Topic and title pass `episode-plan` step 1 (known place, one "why", `topic_radar.py --check` PASS, title of 55
  characters at most) before any outline is written.
- The cover is a painted map from `tools/cover_map.py` (`cover-map` skill); the hook's first map shows the same view
  and the same red region.
- Chapters open on a painted map step (`highlight`, `arrows`, labels); satellite close views are the evidence that
  follows, never more than two in a row.
- Imagery is brighter since this date (sentinel.TONE_GAMMA, lighter Blue Marble grade and vignette); the frame audit
  flags map stretches darker than 22/255 for 3 s.

## From the retention curves, second read (2026-11-23: docs/retention-2026-11-23.md, API audienceWatchRatio)
- Known-place "why" hooks hold: still watching at ~0:45 Maine 69 %, Mongolia 83 %, against 50-60 % for the
  news-style openings (Kansai, GERD) and 25 % for Colorado. Keep the scale-fact -> "But" -> question hook.
- In the hook, one number per sentence and then the question: Mongolia lost 15 points at 0:36 on a run of
  borders, sea distance and three census figures.
- Side stories with their own dates and names lose a sixth of the room: Maine 5:48 (Acadian settlers of 1785,
  -15 points), Maine 8:46 (potato history, -12), Mongolia 4:15 (the dinosaur-egg expedition, -15). Every
  paragraph must answer the episode's question in its first sentence; a side story gets two sentences at most.
- From about 60 % of the video the curve is flat at ~20 %: the people who reach the middle stay. The fight is
  still the first five minutes.

## Documentary devices (the user's toolkit, 2026-12-07)
Four quiet devices, the SAME set in every video, varied and spread through it: never one device again and again,
never two at once. Rules and numbers live in `pipeline/devices.py`; `tools/episode_check.py` prints a FIX line when
a script breaks them, `prepare` repeats them as "device note" lines. Facts only: a year, a place or a sound must
match the narration and the research.

| Device | Script field (shot unless noted) | Spread rule |
|---|---|---|
| Photo born from the map | `"from_map": [lon, lat]` or `"from_map": "Gazetteer name"` or `"from_map": true` (= the last place marked in the map shot before) on a photo shot that directly follows a map shot | 4-8 per long video, >= 60 s apart; the photo shot lasts >= 3.5 s; only photos whose place is known |
| Photograph lying on the map (2026-12-25) | `"cards": [{"photo": "File:...", "at": [lon, lat], "where": [lon, lat], "width": 0.33, "crop": [l, t, r, b], "caption": "...", "keep": true}]` in a map step. A ring marks the place `at`, the print in our frame grows out of it on a thin line, moves with the map and goes back into its place when the next step begins (`keep`: until a step clears it). `where` = middle of the print, best over water or empty land; `width` = share of the frame (0.3-0.36). At least 2.2 s; one print at a time; nothing else under it (names step aside by themselves). A photo of about 1,000 px is enough. The picture still has to be of that very place. |
| Taking away only some things | `"clear": ["arrow", "route", "place", "callout", "card", "highlight", "measure"]` (any of them) instead of `"clear": true`: the outline stays while the arrow goes. Named kinds count for the whole block, also after a shot with `keep`. An outline repeated in a later step with the same colour runs on without drawing itself again. |
| Then and now | `"now": {"lon": -98.3011, "lat": 30.5883, "span": 0.1, "at": "near Marble Falls,", "then": "1890", "date": "2024-06-01/2024-09-30"}` on a photo shot (`span` 0.04-1.0 deg, default 0.12; `at` default a third into the shot; `then` default the shot's `year`; `date` default the least cloudy recent Sentinel-2 scenes) | 2-4 per long video, >= 120 s apart; photo alone >= 2 s before the wipe (2.4 s), today's view >= 2.5 s after; on a chapter's first picture not before the chapter title has gone (about 4.3 s in); only where the spot is exactly known |
| Year stamp | `"year": 1874` on a shot, or on a paragraph (stamped as its first word lands) | only when the year changes, >= 30 s apart, never while a question card is up (same corner); at least 1 per long video |
| Light sound effects | `"sfx": "wind"` (dust storms, weather), `"paper"`, `"whoosh"`, or `"none"` (no automatic sound on this shot) | with `"devices": true` the pipeline adds them itself: a soft whoosh only on map moves (camera flights, or a cut from one map to another) of flight length >= 1.6 (about a 7x zoom or a long pan), >= 15 s apart; paper on archive prints (framed photos, or with `year` / `now`), at most one photo in three and >= 20 s apart; wind >= 45 s apart. Levels by loudness under the voice: whoosh -28, paper -30, wind -31 dB (sfx.DEVICE_DB) |

- Script level: `"devices": true` turns on the automatic sounds (and drops the old whoosh on every camera flight) and
  makes the check ask for each device's minimum. Episodes without it render exactly as before.
- A photo born from the map and a then-and-now stay >= 15 s apart. A then-and-now photo's year is its THEN tag (no
  second stamp). The corner tags sit top right, under the locator inset when one is up; map labels under them step
  aside while they show.
- Sounds are synthesized in `pipeline/sfx.py` (numpy noise shaping: no samples, no licence terms, no Content ID).

## Moving picture kinds (the user, 2026-12-22: all six; study and sources in docs/ig-pages-study.md)

Real moving pictures instead of static charts and stills, each only where the story asks for it and never piled up: at most two of each
special kind per video, 25 s apart; at most 14 film shots, four in a row (tools/episode_check.py refuses more). They replace static
full-screen charts first, then photos that only fill time.

1. **Old film** `{"type": "film", "film": "archive:<id>", "film_start": 324, "film_year": 1936}`: a 4:3 film is shown whole in a frame (its scan's
   black rim is cut off by itself), with a FILM 1936 tag as long as it runs. `film_year` is a must for archive films: a 1936 Dust Bowl
   film never passes for Montana in 1919, and the narration must not say it does. Library of ready films: docs/ig-pages-study.md.
2. **Old map to today**: a map step with `compare`, one side `"topo:<USGS scan>"`, the other a date with source `naip` (2-3 m) or
   `landsat`. `python pipeline/topo.py <lon> <lat>` lists the scans over a place; join two sheets with `+`. The years are drawn large.
   Mark the river, the dam or the town with `places` on both sides, and say what changed.
3. **40 years from space** `{"type": "film", "made": {"kind": "years", "view": {...}, "years": [...], "marks": [...]}}`: one summer picture a
   year from 1984 on (view up to 1.5 degrees), hazy and cloudy years drop out by themselves, 0.3-1 s a year. For a mine, a town, a lake
   or fields that grew or shrank: the change must be visible at a glance on the sheet, or leave it.
4. **The weather from space** `"made": {"kind": "storm", "view": {...}, "start": "2026-11-17T15:00", "hours": 7, "outline": "file:region.geojson"}`: one real
   day of clouds (UTC; daylight reads best), 5-8 s. The archive forgets after ~90 days, so collect it early.
   For 3 and 4: run `python pipeline/moving.py <slug>` on the PC, look at the sheet, commit `assets/made/`.
5. **Living map**: a map step with `living` (file with one area per feature, `key`, `years`, `values`, `title`): areas turn red (fewer than in the
   first year) or teal (more) while the year runs, with the total and its curve in a panel. `python tools/county_series.py MT "Garfield,..."
   --out ...` writes the numbers. A later step `{"at": "By 1960", "year": 1960}` makes the year arrive on its word. Leave the panel's 39 % of
   the frame free, give it 7 s or more, and start after the last border change. Say "green" for teal.
   `"look": "lights"` (New Jersey, 2026-12-23): the values are people per square mile and the areas light up like towns at night, from dark (20) to bright
   (10,000), with the number of people as `total`. For a place that stays empty while everything around it fills up: put its outline on top (`highlight`,
   only a line is drawn there). Example with a century of 564 towns: episodes/new-jersey-pines/geo/make_living.py.
7. **Every road of a county** `{"type": "film", "made": {"kind": "streets", "county": "08023", "view": {...}}}` (2026-12-23): the roads of the
   Census (TIGER/Line, each road once) grow out of the main roads as glowing lines while a counter of miles runs up to the measured
   total. For empty subdivisions, ghost suburbs, oil field grids. 8-12 s; once per video; the net fills the height of the frame.
6. **Real nature film** `"film": "nps:<video id>"` (`python pipeline/nps_media.py yell bison` lists a park's films), NASA or Commons: short, 3-6 s, only
   where the words are about that animal, that weather or that land. The film's place is not claimed to be ours unless it is.

Two data pictures (2026-12-22, first used in Eastern Montana):

- **Rain map** `{"at": ..., "view": {...}, "layer": "rain"}`: a normal year's rain and snow over the relief (NOAA 1991-2020, the 48 states), warm = dry, blue = wet,
  with its own legend at the lower left. Best 12-25 degrees wide, so that a wet and a dry side are both in the picture. Numbers for the
  narration: `rain.at(lon, lat)` in pipeline/rain.py.
- **Record of years** `{"type": "columns", "data": [["1909", 14.1], ...], "ref": [13.6, "normal 13.6"], "sides": ["wetter than normal", "drier"]}`: standing
  columns against the normal, blue above it and warm below it. Up to 12 years with their numbers (`reveal` works as in bars), or up to 140 years
  with `focus` = the run the story is about.
  `"stress": {"labels": ["1912", "1915"], "at": "in the best of"}`: the columns the voice names keep their colour from that word on, the others
  step back, so the chart moves with the sentence.

Two story pictures (2026-12-23, first used in New Jersey):

- **Row of signs** `{"type": "signs", "at": ..., "signs": {"title": "Who left the lights off?", "open": 3, "signs": [{"icon": "sand", "label": "The sand", "stamp": "In part",
  "stamp_at": "is guilty but only"}, ...]}}`: suspects, reasons or steps that fill up through the film, one more at the end of each chapter. `at` = the word
  that names a sign (left out: there from the start), `stamp_at` = the word that judges it, `open` = places still waiting with a question mark, so the row
  itself asks who is next. At most 7 places; labels of 22, stamps of 16 characters. `count` turns a sign into a group of figures (fifteen people of a
  commission: 7 + 7 + 1). The row is always the same length and in the same order, and it comes back only when something in it changes.
- **Clock** `{"type": "clock", "at": ..., "clock": {"start": "20:40", "end": "3:12", "at": "twelve minutes past three", "label": "JUNE 21, 1979"}}`: the hands run from
  one time to the other and stop on the word; only then the time stands in letters. For a real clock time in the story, once per video.

- **A photograph behind every text card** (`"backdrop": "File:..."` on `stat`, `quote` and `document` shots, 2026-12-23; `over(card, key)` in shots.py): a number, a
  quotation or a clipping never stands on an empty dark screen. The picture is of what the card talks about; a portrait (the speaker) stands sharp at the
  right with the text beside it, any other picture fills the screen, dark and soft. It makes no claim of its own, so it needs no caption, but same licences.

- **One scene per video that looks hard to make** (user, 2026-12-23, praising San Luis Valley 8:12-8:22): real data that grows into a shape before the viewer's eyes with one running number, on
  the sentence that says it. So far: every road of a county (`made.streets`; several counties "34029+34005"; `public: true` leaves out sand tracks and private roads so that empty land stays dark), 40 years
  from space, the storm loop, the living map. 7-10 seconds, nothing else on the screen; at most two per video.

Before a render, every photo must have passed (New Jersey, 2026-12-23: six refused after 40 minutes, the user got GitHub's error mail):
- `tools/episode_check.py` judges photos with the render's own function. A FIX line stops the episode: change the crop or the picture, never "accept" it.
- Lines with "TEST IT FIRST" (photo_restore) are judged on the runner only: put `e:<slug>` into tools/photo_probe.txt, run tools.yml with photo_probe, read the report, then render.
- A family tree, plan or printed chart: `"drawing": true` in picks.json (`photo_drawing`). A 3-picture board shows portraits: give the panel a portrait crop (`"panel"`).
- An unknown field name in a script is an error (schema.py); a caption field is `on_screen_text`.

How a photo sits on the screen (2026-12-22):

- Order of work (user, 2026-12-22): text, locked -> voice, recorded -> every picture chosen for its sentence and cut on its word -> one render. Once
  `voice/` exists, `tools/episode_check.py` measures every shot on the recording itself: a photo with a title needs 3.0 s, a plain one 2.4 s.
- `photo_framed: true`: an old card or print with words of its own near the edge stays whole, in a frame (New Jersey's State House, 1889).
- `photo_wide` (0-1): today's landscapes, streets and animals fill the screen, keeping the band around that height. Old prints, portraits,
  posters, maps and paintings stay framed: that difference tells the viewer what is archive material.
- `photo_restore` for a soft scan, `photo_unfade` for a pink 1970s slide, `photo_negative` for a photographer's glass plates.
- Before the render: `e:<slug>` in tools/photo_probe.txt and the "Data tools / photo_probe" workflow shows every photo as the render will
  (about 15 min for a new episode) and says REFUSED for those it would not take; `e:<slug> c02p06s04,c08p08s02b3` checks only these. The
  render itself now checks all photos before it draws the first map (2026-12-22: seven refused ones were only reported after 97 minutes).
  A soft picture: another scan of the same thing first (poster: 0.61 at NARA, 0.92 at the French National Library), then `restore`.
- **Is it the place?** (2026-12-24) `python tools/photo_words.py <slug>` before every storyboard and render: it holds the words on the screen against each Commons photograph's own
  title, description and coordinates (flags FAR, NO-WORD, NAME-ONLY, GONE); look at every flagged picture. The Mojave video showed "Needles, on the Colorado River" over a rock near
  the Golden Gate, because the file is called "Needles sf.jpg". A year on the screen only when the photograph is of that year.
- One wrong photograph in a finished render: `tools/swap_photo.py` draws only that shot on this PC and puts it into the approved video (no new render, no new voice).

Maps without the quiet background names (2026-12-23): `"map": {"names": false, ...}` for a night photograph or a map of lights; the shot's own `places` stay.
An episode's own night photograph (`geo/night_photo.webp` + `.json`: a picture from the Space Station laid on the ground) takes the place of NASA's night map
wherever it covers the view (how it was fitted: episodes/new-jersey-pines/geo/make_night_photo.py).

Try new shots on the PC first: a script with `"test_clip": true` and `python tools/local_stills.py <slug> 0:2,1:3`.
Before every render, also on the PC (2026-12-23: three New Jersey renders stopped at faults these two would have shown):
- `python tools/local_sharp.py <test slug>`: prepares every map of the test clip and measures the close satellite views exactly as the render does.
- `python tools/look_shots.py <slug> <shot id>...`: draws chosen photo and film shots (captions, frames, question cards) on one sheet.

Before the render, look at the test frames for these (Eastern Montana, 2026-12-22, all found on 103 frames in ten minutes):
- Is every place the right one? `run.py names` now says "opens to N degrees" when a map runs after a name in another part of the world, and a state's
  name means the one nearest to the view. A satellite close-up must show the thing the sentence names: look at it with `naip` before writing the view
  (the "empty houses" of St. Marie were 4 km west of the point in the gazetteer).
- An old print is cut with the people's heads in it, and stays framed. A film piece is picked by looking at its frames, not at its description.
- A name does not lie across its area's outline: a small area gets its name beside it.
- Close-ups from the air come from the newest flight (naip.py asks the archive first, then the USGS service, which can be four years older and paler).
  GitHub cannot fetch them: `python tools/naip_store.py <slug> --collect` (after the voice; a few minutes) works out the episode's real camera stops,
  fetches every aerial view and stores it in assets/naip. Commit that before the storyboard and the render.
  Its list marks PALE views: bare ground that nobody reads at a glance (San Luis Valley had ten of them, 2026-12-23). Such a view stays only with
  something on it: a net of streets (`streets`; going out again it shows what was never built), a line (a ditch or canal: USGS NHD,
  hydro.nationalmap.gov, public domain, as `routes`), a lot at true scale (a square as `highlight`, its name beside it). Otherwise a photograph,
  or the night map where the words are about living without power.
- Thin roads, ditches or lot lines on a pale plain do not read at a glance, least of all in the first picture: draw them as a net of light with a step's
  `streets` ({"file": "file:x.geojson", "seconds": 2.6}); `tools/streets_geo.py <county> lon,lat,span x.geojson --seen 2023-01-01/2023-12-31` cuts them out
  of the Census file and keeps only the ones that the photograph shows. A later step with `clear=True` puts the net out: the bare land is the answer
  (San Luis Valley's opening: "you would think somebody is building a city ... but the houses are missing").
- An old film at 640x480 is only for things that must move. Where a sharp photograph of the same work exists (Army engineers on Commons: "USACE-p15141coll5"),
  the photograph is better (Fort Peck, 2026-12-22).
- Numbers written on a map (callouts) stand beside the marked shape or fully inside it, never across its outline, never with their small line on a border, and in
  the colour of the thing they belong to (New Jersey's outline had the river's blue: gold for one, blue for the other). The view opens by itself when a big shape
  arrives, so a number that was beside the shape can end up on it. `python pipeline/run.py names <slug>` lists all of these (2026-12-23): OVERLAP must be fixed,
  "number on a line" is looked at and nearly always moved.
- Every chapter has a real name, the last one too: it stands on the picture and in YouTube's chapter list ("CHAPTER 8 CLOSE" reached a finished video, 2026-12-23).
  Name the idea of the closing: "A Valley in Pieces", "The Crowd Was the Accident". run.py refuses Close, Ending, Outro, Intro.
  The opening needs one as well: it is never on the picture, but YouTube's chapter list begins with it ("00:00 Hook" in 23 of our 45 videos, seen 2026-12-23).
  Name what the first picture shows: "Streets Without Houses", "The Dark Hole". run.py and yt_upload.py both refuse Hook.

## Map steps: what the camera does by itself (learned on 2026-12-26)
- New films say `"map_light": "bright"` in script.json: the bright relief is then the picture of every view up to the whole world, water painted, holes of 3DEP filled from the AWS tiles.
- **The relief shows hills and nothing else** (first Ozarks film, 26 Dec 2026: "the lake fills up" over bare green hills at 0:28, 10:22 and 11:20): every lake, river, forest or park that the words name has to be DRAWN:
  `highlight: ["file:lake_x.geojson@blue"]`, a river as a blue route; outlines from USGS (copy `episodes/ozarks/geo/make_lakes.py`, `make_osage.py`). A lake made by a dam can come on its word and go again, so that the old river stays.
  `tools/episode_check.py` stops a close relief view (< 3 degrees) that stands longer than 3 s without an outline, a line, a photograph or three names.
- Wide views (0.5 degrees and more) are bright relief, satellite pictures only for close ones (town, mine, lake, forest): `satm()` in `episodes/ozarks/helpers.py` decides by itself; use it in the next episode.
  **Not in low, green country** (second Ozarks look, 27 Dec 2026, see the next section): without high mountains the relief is one green field.
- A year never stands as a stamp on an aerial photograph of another year (5:33: "1909" on a picture of 2022): write the event as a number on the map or show an old photograph.
- Everything a step lists (highlight, places, routes, arrows, callouts, measures) has to fit into its view, or the camera opens by itself. For a close view do NOT list the state again: it stays from the
  earlier step as long as nothing clears it.
- Photographs on the map (`cards`) are not part of that check: work out by hand that they lie inside the frame and off the marked shape.
- A small region that comes later inside a larger one (a county in its state) is lit alone; the larger one keeps its outline.
- `clear` takes a list of kinds (["highlight", "callout"]). The same overlay added again within 1.5 s after clearing goes on without being drawn anew.
- A number about a whole state goes onto the sea beside it (West Virginia: view -78.6, 38.6, 15 degrees; number at -73.4, 36.7): inside the state its caption crosses the outline.
- When the number's caption names the county, the highlight gets `:quiet`, or the name stands there twice.
- Highlight colours: `@accent`, `@alt`, `@red`, `@blue`, `@green` (since the Ozarks: a forest, a park; "everything in dark green"), `@neutral`. One meaning per colour in a film.
- `pipeline/run.py names <slug>` before every sample and every render, not only before the render (26 December 2026: "THE ONLY ONE" touched the coast in a sample). It follows the whole camera move, so a number that stands alone
  at the end may still be marked: look at one still of the end position. Words over a wide map stand clear of the coast by their own height.

## Maps that say something (the user on the Ozarks film, 27 December 2026)
A map has to show where we are: a clear ground with towns, roads and names, not a green field.
- **A close green map (under 2.5 degrees) without a marked area** shows a green field and a pin: nobody can tell the place (West Virginia 3:31, 5:22, 11:30, 12:33). `"satellite": true` and `map_details` with towns; `episode_check` lists such maps.
- **The first three minutes have no plain green relief.** `satm(..., sat=True, names=True)`: the clear satellite ground. It is ESA's composite (forest dark, fields brown, cities grey, lakes blue) only when
  NO view of the map block, the first one too, is wider than **16 degrees** (`maps.WC_MAX_SPAN`); at 16.2 the whole map fell back to Blue Marble's flat green. Open with 15.9.
- **Roads, towns and names** on a map: script.json `map_details` (`pipeline/detail.py`), by the id of the block's first shot: `"c01p01s01": {"towns": 13, "also": ["Branson, MO"], "without": [...]}`.
  Data once per episode: `tools/map_details.py` (Natural Earth, TIGER, Census: public domain) -> `geo/detail.json.gz`. The biggest towns of every camera stop are named, never on a mark of the story.
- **Golden lights, once in every film** (the user missed them): `"nights": [{"lights": {"region": 0}, "start": 0, "end": 2}]`: night falls on the map and every light is 100 people. Data: `tools/census_blocks.py MO AR ...`,
  then `tools/census_lights.py <slug> <name> --states ... [--counties ...] [--move ...]`. Best as the opening's question ("who emptied the middle?": the middle stays dark) and for comparing two areas.
  At most two in a film; the ending may have one as well (`"outro"`: the outline is drawn by day, then night, and the lights stay clear behind the neon frames).
- The green relief may come now and then, later in the film, where the hills are the point. It is not the ground of everything.
- **Photographs that open from a map stand still**: they fade in at their size and place, no growing, no zoom inside (`PrintOnMap.tsx`; `from_map` is switched off: `devices.BORN`). Full-screen photographs may keep their slow movement.
- **What is drawn stays.** A second map of about the same place is not a new map: `cut=False`, the outlines that are already there are listed again (they go on), the camera slides and only the new place is drawn.
  `episode_check` (`drawn_again`) compares the outlines by their shape and stops a second drawing within six seconds, also under another file name. Two grounds, one picture (satellite, then night): `map_details` `"drawn": true`
  on the second block, whose first step shows the last view of the first one with the same outlines.
- **The line first, then the photograph** (7:15): a river or road is drawn to its end before the next picture comes. Count: word of the line + `draw` seconds + about 0.5 s.
- **A map needs four seconds** to be read (10:42 had 1.8; `episode_check` refuses less than 3.5 s before the next picture begins, 3.0 s for a close view from above). When its sentence is short it runs on into the next one: the following paragraph begins with the same view, `cut=False`.
- **A living map's years run evenly**: few `year` steps, on words that keep one pace (`episode_check` stops anything beyond 1.5 times).
- **Look at the middle of every camera flight**, not only at its ends: at 0:08.5 the Ozarks were a green blur for a second (an old low-resolution cut lay over the clear ground; `detail.py` takes such cuts off now).
- **An animal or a thing is seen whole**: a wide picture on a board gets `"aspect"` in picks.json (width : height); then every panel has its own width and stands still.
- Never touch `commons.py`, `geo.py`, `gibs.py`, `worldcover.py` and the other modules that `maps.py` imports for something small: they are part of the key of every kept map (all of them are made anew, about 20 minutes).
- Never two `prepare` runs at once: they empty each other's folder (27 Dec 2026).
