# Style study: Coordinate X, "Why Almost NOBODY Lives On Texas' Panhandle" (YIM4rJRD0FA), 2026-12-13

The user asked for this (2026-12-13): "the intro is very good: camera moves, markings and text on the maps; the
transitions feel more fluid. Study it and find what we should improve, without copying the channel and without losing
our originality." The video had 459k views at 303x the channel median (24 days). Method: frames grabbed in the
browser into 12-frame grids (0-52 s at 0.5-4 s steps, 54-131 s, then one frame every 2 minutes); transcript from
youtube-transcript/coordinate-x/. Ideas only: no frame, label style, card design or wording is copied.

## What they do

### Hook, 0:00-0:42: one map, one camera, a new layer on every sentence
| Time | Words | Picture (the same satellite map all along, never cut) |
|---|---|---|
| 0:00 | "The Texas Panhandle..." | wide view; 0.6 s: red square fades in, its name wipes in left to right |
| 0:05 | "...America's second largest state" | Texas fills in a see-through yellow-green, big name |
| 0:09 | "bigger than West Virginia" | a West Virginia outline appears beside it for size |
| 0:15 | "Southern Great Plains" | the plains as a see-through cyan region, name along the shape |
| 0:17 | "nearly a tenth of Texas" | "1/10" written inside the square |
| 0:18-0:23 | "middle of the country" | smooth flight out to the whole US (glowing borders), then back in |
| 0:22-0:30 | "only Amarillo" | city dots: Dallas, Houston, Austin, San Antonio, El Paso; Amarillo in another colour |
| 0:30-0:41 | question + "This is the weird geographic story..." | slow orbit + tilt around the square; the name lies big on it |
| 0:42 | | 2-s chapter card, then straight back into the map |

### Grammar seen across the video
- The camera never stops: even on a "still" map it drifts; big moves are smooth flights, never cuts.
- Every change is animated on the word: fills fade in with the ground texture showing through, outlines are bright,
  labels wipe in.
- Numbers and key words sit ON the map ("1/10", "ENDLESS.", "100°F") instead of separate stat cards.
- Processes are drawn on the map: moisture arrows + Rocky Mountains fill + "rain shadow" region (4:30), cold-front
  arrows (1:50), sun / thermometer icons (1:43), rivers drawn in (2:11), distance lines between cities (20:30).
- Photos: framed, on one consistent background, with a small caption "place, date" (12:30, 16:30); a historic photo
  pinned on the map next to its place (6:30); a 2x2 grid of four small clips when the narration lists things (22:30).
- Cuts between map and footage are plain hard cuts (1:06.5): the fluency comes from motion inside the shots and
  from something changing on every sentence, not from transition effects.
- Footage: much stock video (storms, prairie, aerials); chapter cards on an old-map background.
- Pace: ~3,900 words in 23:50 (~165 wpm, like ours).

## What we already have (remotion/src/map)
Eased van Wijk flights between views (camera.ts), push-in drift on holds (16 s), timed overlays (`in`/`out`),
highlight regions (spotlight, hatch, drawn outline, county lines), ring markers + names, routes, arrows, Lucide icon
badges, truesize comparisons (a moving outline), before/after wipes, map-born photos, year stamps.

## The real gap
Our hooks jump between kinds of picture. Upper Peninsula, first 74 words: stat card, map, map, photo, photo, photo,
then map, chart, chart, chart (about 10 shots of 4 kinds in ~55 s). Theirs stays on one map for 42 s and turns every
sentence into a change on that map. Our engine can do most of it; our scripts do not ask for it.

## Proposals (for the user to choose; then one test clip before any default changes)
1. One-map hook: the first ~40 s on one map block; every sentence adds or changes one layer (region, comparison
   outline, number on the map, flight out to the country and back, city dots). Stat cards and charts after the hook.
   Mostly build_script helpers + an episode_check rule.
2. Numbers and key words on the map: a new `callout` element (big number/word inside or beside a region, entrance
   animation), used instead of a stat card when the number is about a place.
3. Entrance animations for every layer: see-through fill fades in, outline lights up, names wipe in, markers pop.
   In our own colours (red subject, turquoise accents as on the neon end card), not their yellow outlines/italics.
4. A camera that never fully stops: keep flights + push-in; add a gentle turn (10-15 degrees) during long holds and
   at the hook's last line. 2D rotation only (the user disliked 2.5D photo motion, 2026-12-10); a 3D tilt only after a test.
5. Photo board: photos framed on one consistent background of our own design with a small "place, year" caption; a
   2x2 grid when a sentence lists several things.
6. Process drawings on the map: arrows + icons + regions for "why" mechanisms (weather, water, trade, migration).

Keep ours: chapter title as a small tag (no full-screen cards), neon end card, ring markers, no stock footage
(public-domain film via archive_media.py where it exists), our map palette.

Licence note: their base credits "Sentinel-2 cloudless by EOX (CC BY 4.0) ... 2016"; EOX's later years are
non-commercial. We keep our own Sentinel-2 / Blue Marble / NAIP pipeline.

## Two more (user, 2026-12-13): Ground Truth Atlas (382 subscribers, both marked "altered or synthetic content" = AI)
- "Why Northern California Is So Empty (It's Not the Cold)" TQpNgoiEtvo: 132,305 views in 6 days, 14:50.
- "Why Almost Nobody Lives in the Texas Panhandle" K35XGBiuvIo: 4,663 views in 2 days, 18:35.
Look: dark-toned satellite maps, gold outlines, small label pills, a lower-third caption naming what is on screen
("WHERE MOST CALIFORNIANS LIVE"), rolling number counters on dark cards ("39.5 M", "2,400 /sq mi"), infographic
cards (state silhouette + two figures + a red tag "SIZE OF OHIO"), a 3D globe zoom, route lines with a distance box,
numbered process cards (1 Coast Ranges -> 2 Klamath Knot -> 3 Cascade Arc), and a reasons list that fills in as the
video goes (recap at 14:10). B-roll is cinematic and may be AI-made (the AI label); not for us.

## Scripts compared (tools: scratchpad compare.py; ours from script.json at 167 wpm)
| | CX Texas | GTA Texas | GTA N. California | IO Texas | IO New Mexico | IO Upper Peninsula |
|---|---|---|---|---|---|---|
| words / min / wpm | 3,707 / 23.8 / 156 | 2,997 / 18.5 / 162 | 2,337 / 14.8 / 158 | 2,786 / 16.7 / 167 | 2,993 / 17.9 / 167 | 3,058 / 18.3 / 167 |
| words per sentence | 20.3 | 20.0 | 20.3 | 16.4 | 14.1 | 13.0 |
| number words in minute 1 | 2 | 8 | 13 | 13 | 22 | 18 |
| words before the question | 105 | 151 | 75 | 73 | 66 | 74 |
| "look at / the map" per 1,000 words | 0 | 2.7 | 4.7 | 0.7 | 0.7 | 0.0 |
| questions in the video | 3 | 5 | 6 | 4 | 9 | 10 |

Openings: CX = the known state + its shape and size, no teasers. GTA Texas = big famous state (31 M) -> "look at the
giant rectangle at the top of the map" -> paradox "here is the strange part": productive (cattle, wind, the nuclear
plant, the aquifer) yet empty -> question -> the wrong assumption ("travellers blame the heat"). GTA N. California =
39.5 M -> "drive north past Redding and it empties" -> size of Ohio -> question at 20 s -> "Draw a straight line across
the map ... along the 40th parallel". Ours: a story or news line (1882 capitol, the 2026 statehood bill, Catron County),
the myth ("most people blame the snow/desert"), the question, then many numbers and a teaser list ("Along the way,
we will find ..." in both NM and UP). Endings: CX generic like/subscribe; GTA one-sentence answer + a bridge to a named
next video or "which place next?"; ours: a bridge (UP -> Maine) or a question.

What is different in ours: (1) about twice the numbers in the first minute; (2) ~30 % more full stops (shorter
sentences = more voice pauses = choppier flow); (3) the narration never points at the map; (4) the fastest read
(167 vs 156-162 wpm); (5) we ask the question earliest (good); (6) real, licensed pictures (theirs: stock or AI).
GTA puts the myth into the title ("It's Not the Cold"); our UP script has the same device ("Most people blame the snow.
But in 1910 ...") only inside the video.
