# West Virginia: a new opening (draft of 25 December 2026, not voiced, waits for the user's yes)

Why: the video is drawn anew anyway (captions over the frames of about 30 photographs, chapter titles over the coloured region), so it gets a new upload before 4 January 2027.
The old opening spends its first 26 seconds on slopes and percentages; the measured loss of viewers lies between second 15 and 30 (docs/first-30-seconds-2026-12-25.md).
New title offered: "West Virginia Is Hiding Who Really Owns It": the opening has to ask exactly that.

**Text (80 words, about 28 s; replaces c01p01 and c01p02 up to "signed after the war"; the last sentence of c01p02, "The first reason is the one you can see from space: the shape of the land.", stays as recorded):**

> Who really owns West Virginia? Most people know it for one thing: coal. But in one of its counties, ten owners held three quarters of all the private land at the last count. The deal that let machines take the miners'
> jobs was signed by the miners' own union. And of all fifty states, this is the only one with fewer people today than in 1950. So how does a state that digs more coal than any other but Wyoming end up with so little left?

Facts, all already in the script and checked there: Wyoming County 76 per cent, 2013 (c05p04); Mechanization Agreement 1950 and more than half of the miners' jobs in the 1950s (c04p01, c04p02); only state below its 1950 population (c01p02);
second in coal behind Wyoming, 80.8 million tons in 2025 (c01p02).

**Pictures: on one map, in the video's own look** (user, 25 December, 23:10: the collage openings do not fit our videos; the six slab and cut-out samples drawn that evening are not to be used or shown).
One map block without a cut into chapter 1, devices as in episodes/upper-peninsula-2/opening_one_map.py (outline that draws itself, `cards`, numbers as callouts, the question on the night map):

| words | on the map |
|---|---|
| Who really owns West Virginia? | the state's outline draws itself between its neighbours |
| Most people know it for one thing: coal. | the coal counties light up; miners at the wash house in Gary, 1946, grow out of McDowell County |
| in one of its counties, ten owners held three quarters | the camera goes down to Wyoming County; 76% / HELD BY TEN OWNERS |
| The deal that let machines take the miners' jobs | John L. Lewis, 1938, from Washington; no words across him |
| of all fifty states, this is the only one with fewer people | out to the whole country, one state red; THE ONLY ONE / SMALLER THAN IN 1950 |
| So how does a state that digs more coal than any other but Wyoming end up with so little left? | the same map at night, WHY? |

Voice: about 440 characters = about 200 credits (compare MCP and own API price first).
Next: only after the user has said yes to Michigan's opening on one map: this text (in Turkish) and a silent sample, then the voice, then the render.

**State 26 Dec 2026, 08:05:** the user accepted Michigan's one-map opening (its video was exchanged), so this one goes on. `opening_one_map.py sample` writes the silent sample episode `west-virginia-giris`
(never committed; `test_clip`: timed at 2.9 words/s without a voice); then `run.py prepare west-virginia-giris` (10-15 min), `build/kare_ciz.sh` (stills), `ES=3 bash build/film_kart.sh west-virginia-giris`,
contact sheet beside one of the video's body.
- Photographs: miners in the lamp line at Gary, 16 August 1946 (NARA 540799), John L. Lewis before a Senate committee, 30 November 1938 (LCCN 2016874446). Neither is used elsewhere in the film.
- First sample (07:54): the camera did not go down to Wyoming County (a step's own shapes have to fit into its view: the state must not be listed again there), Lewis's line ran across the state, WHY? stood on
  city lights. Second sample: state only in the first step, Lewis's print on the Atlantic side by Washington, 49 states that grew in blue (geo/make_states.py), WHY? on the dark sea.
- Three covers for the new title, in Michigan's new style: `covers-new/kapak_A.json` (miner of Wyoming County, 1946, NARA 540667: WHO OWNS THE HILLS?), `kapak_B.json` (the state as a block with coal seams: WHOSE COAL?),
  `kapak_C.json` (Wyoming County: 10 OWNERS HELD 76%); pictures in Videos\yt-pipeline\west-virginia-coal\yeni\. Cut-outs: tools/cut_out.py.
Next: Turkish text + silent sample + covers to the user -> yes -> voice c01p01, c01p02 (about 200 credits; c01p03 = the last 16 words of the old c01p02 by tools/voice_recut.py, before the new c01p02 is read)
-> one render -> user watches -> new upload before 4 Jan 02:00 TR, exchanged as Michigan (upload-plan.md there).
- Third sample (08:12): only the 47 states between the oceans are drawn (Alaska pushed the camera out to the world), the bright relief now reaches maps of the whole country (maps.terrain_spans 62/75, MapBlock), no name on
  the night map, Lewis's print lower so that Washington's ring shows. `opening_one_map.py apply` (venv python, ONCE, after the yes) also puts in the new closing line about next Sunday's film (CLOSE; read c09's last paragraph
  anew as well): 696 characters to read in all = about 310 credits.
- Fourth sample (08:35): everything right (bright map of the whole country, 47 states blue with a bare strip round red West Virginia, night map without a name). SHARED: bright relief up to 100 degrees (maps.terrain_spans, MapBlock),
  backup height tiles eight at a time (dem._terrarium: 15 min -> 3 min). The dark rectangle over Labrador was a hole in 3DEP: `dem.fill_gaps` fills such holes from the AWS tiles (bright look only). Then: whole sample film
  (`ES=3 bash build/film_kart.sh west-virginia-giris`), contact sheet, copy to Videos\yt-pipeline\west-virginia-coal\yeni-giris-tek-harita.mp4, message to the user with text, covers and the closing line.
- 09:05: SAMPLE FINISHED and copied: Videos\yt-pipeline\west-virginia-coal\yeni\yeni-giris-tek-harita.mp4 (64 s, silent; the opening is 0:00-0:36), beside kapak_A/B/C.jpg. The county is now lit alone inside its state
  (SHARED, MapBlock `litInside`, bright look only) and the view is closer (2.0). Shown to the user on 26 December about 09:05 with the text in Turkish; WAITING FOR THEIR YES to voice it (about 310 credits) and render the whole film.
- Storyboard of the whole film with the present look started on GitHub (old opening still inside): check the body before the final render.
- After the yes: `venv python episodes/west-virginia-coal/opening_one_map.py apply` -> compare MCP and own API price -> read c01p01, c01p02 and the last paragraph of the last chapter -> chart_check, episode_check -> one render.

## Storyboard of 26 December 10:15 (run 51906545291, build/wv_sb/, artifact deleted): body looked at, all 17 sheets
Good: bright maps, captions under the photo frames, no text over a frame's edge. TO MEND in script.json before the render:
1. Captions of numbers cross the state's outline (inside it): c05p02 "0 OF 10", c06p06 "+22,451", c07p05 "43.0", c07p06 "53.8%", c07p08 "~1,500", c08p02 "1.77M" -> out on the sea like WHY? (about [-73.9, 36.6]).
2. c07p07 map: McDowell named twice (highlight's name + callout "MCDOWELL"). 3. c03p09: the march's arrow head lies on the label BLAIR MOUNTAIN.
4. Photo crops: c04p02s04 (Housing for Black miners: black strip at the top), c03p10s02 (Mohegan: black strip at the left).
5. c03p05 (arcs from Europe): the wide view leaves the bright relief (100 degrees) and turns into the dark satellite map: let the relief reach the whole world.
6. Look at in full size: c03p06 "18,747" and c04p05 "66,667" (caption too close under the number?), c07p06 15:12 (are the counties really coloured in the bright look?), c06p01 11:57 (THE DAMS on the outline).

## After seventh_look.py (helper episode west-virginia-fix, stills 10:42): numbers on the sea and McDowell are right. STILL TO DO (eighth_look.py):
a. Greenland is a chessboard on the view from Europe (AWS tiles, ice / rock): mend in dem.py or keep it out of the view. b. c03p09: labels LOGAN and BLAIR MOUNTAIN lie on each other -> drop the pin Logan.
c. Crops again: both scans have a black strip with a number at the BOTTOM. d. In the bright look a relief that could not be fetched must stop the run (c04p05 fell back to the dark satellite map without a word: only the
network here, GitHub had it right). e. c06p01 "HIGH": caption hard to read on the light hills. f. c07p07 "Now look at the map, colored by the change since 1950": three classes are only outlines -> living map of all 55 counties
1950-2025 (tools/county_series.py WV), panel left, "4.6x" at about [-78.9, 40.35].

26 December, 10:55: `eighth_look.py` has run (a-f done: pictures wider than 60 degrees come whole from the AWS tiles, `dem.WORLD_SPAN`; a missing bright relief stops the run; living map of the 55 counties, panel left).
The helper episode west-virginia-fix is being prepared again (build/wv_fix_hazir.txt); then stills of: arcs from Europe, march, both crops, HIGH, living map (panel off the state, 4.6x, Washington).

**State of 26 December, 11:07.** Body: seventh, eighth and ninth_look.py have run (script.json pushed). `run.py names west-virginia-coal` marks nothing in chapters 2-8 any more (only the old opening and the old last map, both replaced by `apply`).
Seen and right: numbers on the sea, living map of the 55 counties (red / green, panel left, 4.6x), arcs from Europe on the bright world map (Greenland mended in dem.py), march arrow, both crops.
Being prepared for a last look: helper west-virginia-fix (19 % / 80 %, 2,300 sq mi, coal + timber, ten owners in three counties, deaths / births, -83 / -61 / -55, McDowell 1900-1950); then stills.
WAITING FOR THE USER'S YES (asked 09:05): voice the opening + closing line (696 characters, about 310 credits), render the whole film. The closing line now says "It lasted less than two weeks" (exact: 27 Nov - 7 Dec 1941); the user
was told "yalnızca birkaç gün": tell them about the change. Then `upload-plan.md`.

26 December, 11:30: stills of the third round seen, all right (19 % / 80 %, 2,300 sq mi, coal + timber, 76 / 63 / 61 %, deaths, McDowell 1900-1950, -83 / -61 / -55 %: the last one stands 1.7 s with the real voice).
In the opening "THE ONLY ONE" touched the coast of Carolina: moved to [-65.0, 31.2] in opening_one_map.py (the sample film shown to the user still has the old place).
Nothing is left to do before the user's yes.

26 December, 12:00: `episode_check` had marked one map view used six times -> `tenth_look.py` (ran once): Central Appalachia for the surface mines, "+4,705 more in than out" with arrows from Virginia and Maryland (IRS 2023-24), the whole country for 53.8 %,
1,500 against 47,920 as two bars over Lewisburg (charts can now stand on a photograph: `backdrop` on a chart shot), a closer view for 1.77M. Stills seen, right. `episode_check`: OK, ready to render. `names`: only the old opening and closing maps.
A storyboard of the whole film (old opening) was started on GitHub at 12:00 as a last check of the body with today's pipeline code; delete its artifact after the download.

## 26 December, afternoon: the user's yes ("evet, seslendir ve batı virginia filmini baştan çizdir", 12:31)
- `opening_one_map.py apply` ran; c01p01, c01p02 and c09p05 read by our own key (the MCP connection was not there; it had been the dearer way), c01p03 cut from the old recording. 700 characters.
- GitHub's storyboard of the whole film (run 51924836095) was looked at: `eleventh_look.py` put photographs of their own subject behind the fifteen cards and charts that stood on an empty ground and moved
  the number of 1950 off the coast. Charts with two bars use the full width (`ChartScene.tsx`).
- `names` and `episode_check`: nothing left but the notes about the wide maps and the two marks in the opening that were agreed in the sample.
