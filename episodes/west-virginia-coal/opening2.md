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

**State 26 Dec 2026, 07:30:** the user accepted Michigan's one-map opening (its video was exchanged), so this one goes on. `opening_one_map.py sample` writes the silent sample episode `west-virginia-giris`
(never committed; `test_clip`: timed at 2.9 words/s without a voice); then `run.py prepare west-virginia-giris`, `bash build/film_kart.sh west-virginia-giris`, contact sheet beside one of the video's body.
Stopped at the card of John L. Lewis: File:John L. Lewis at United Mine Workers Convention is too soft for a card (0.57 < 0.65) and `restore` needs torch, which this PC does not have. Take a sharper one from
Commons "Category:John L. Lewis" (Harris & Ewing, public domain, 8000-10000 px; e.g. "Congratulations. Washington D.C., March 8 ..." 1937, or "Baby Senator quizzes labor leader ... June 7 ... Rush D. Holt, West
Virginia"), look at it, write its real date into the caption. Then: Turkish text + silent sample to the user -> yes -> voice (about 200 credits) -> one render -> user watches -> new upload before 4 Jan 02:00 TR.

