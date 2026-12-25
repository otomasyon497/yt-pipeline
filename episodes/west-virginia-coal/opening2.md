# West Virginia: a new opening (draft of 25 December 2026, not voiced, waits for the user's yes)

Why: the video is drawn anew anyway (captions over the frames of about 30 photographs, chapter titles over the coloured region), so it gets a new upload before 4 January 2027.
The old opening spends its first 26 seconds on slopes and percentages; the measured loss of viewers lies between second 15 and 30 (docs/first-30-seconds-2026-12-25.md).
New title offered: "West Virginia Is Hiding Who Really Owns It": the opening has to ask exactly that.

**Text (80 words, about 28 s; replaces c01p01 and c01p02 up to "signed after the war"; the last sentence of c01p02, "The first reason is the one you can see from space: the shape of the land.", stays as recorded):**

> Who really owns West Virginia? Most people know it for one thing: coal. But in one of its counties, ten owners held three quarters of all the private land at the last count. The deal that let machines take the miners'
> jobs was signed by the miners' own union. And of all fifty states, this is the only one with fewer people today than in 1950. So how does a state that digs more coal than any other but Wyoming end up with so little left?

Facts, all already in the script and checked there: Wyoming County 76 per cent, 2013 (c05p04); Mechanization Agreement 1950 and more than half of the miners' jobs in the 1950s (c04p01, c04p02); only state below its 1950 population (c01p02);
second in coal behind Wyoming, 80.8 million tons in 2025 (c01p02).

**Pictures, one for each sentence (own films, tools/slab_film.py and tools/pop_film.py; words leave before the next picture):**
1. the state rises out of the map, question on it; 2. miners at the wash house (public domain), the word COAL pops in; 3. Wyoming County as a slab, three quarters of it in one colour, ten pins; 4. John L. Lewis, 1938, a contract stamp "1950";
5. fifty states, forty-nine turn green, one stays red; 6. Keystone 2015, empty street, the question.

Voice: about 440 characters = about 200 credits (compare MCP and own API price first).

**Samples drawn on 25 December, 22:25** (recipes `episodes/west-virginia-open/films/*.json`, written by build/wv_film.py; stills only, no film yet): rise (WHO OWNS IT?), coal (Gary 1946), owners (10 OWNERS, 76%), deal (Lewis 1938, stamp SIGNED 1950),
only (THE ONLY STATE), left (Keystone 2015, SO LITTLE LEFT?). Sheet for the user: `Videos\yt-pipeline\west-virginia-coal\yeni\yeni-giris-ornek-kareler.jpg`. The film tools now refuse words under an arrow, words on the region and black corners.
Next: show text (in Turkish) + sheet after Michigan is accepted; then voice (~200 credits), pop times on the spoken words, films, stills, render.
