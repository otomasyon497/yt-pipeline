# Hook guide (2026-11-28)

Built from the first 35 s of 13 rival videos that beat their channel (topic_radar ratios), transcripts in
youtube-transcript/ (not committed), and our own retention reads (docs/script-rules.md). Use it for every new script,
together with tools/hook_check.py. Never bend a fact to make a hook.

## What the winners open with
| Video (ratio) | First sentence does | Then |
|---|---|---|
| Florida Big Bend (219x) | contrast: Florida grows fastest, most newcomers go to the coast | "But" one curve got skipped + 3 concrete oddities (no beaches, rivers vanish underground, biggest town ~1,000) + 2 story teasers (a baron's vow, 4 hurricanes in 3 years) -> question at ~0:22 |
| Northern Ontario "hiding" (8.8x) | a crime: richest man found beaten, burned, covered in feathers, 1943 | stack of wonders (a hole so deep its water has not seen sky in a billion years) -> a stake that is live today (a court case right now) |
| Why nobody lives in N. Ontario (Forgotten Canada) | one micro-story: a town selling lots at 90 % off, $500 | the mill that was its only reason to exist closed on a named date |
| Geoff, Africa's coast (3.5x) | two famous cities, then "2,000 miles of absolutely nothing" between them | question by 0:20 |
| Greenland (Glore) | myth-bust: "and no, it's not the cold" | proof against the myth (Alaska, Iceland are as cold), then the question |
| 13 towns N. Ontario (24x) | an extreme specific: a town where the census counted exactly five people | scale against something known (larger than France + Germany) |
| Akpatok (14.8x) | "Have a look at this" on the picture + a quote: "Nobody lands on Akpatok" | a 100-year-old mystery |

## Rules for our scripts (from episode 2026-12 on)
1. **Sentence one is a person, an event or a strange exact detail, not a general scale fact.** The scale fact
   ("a quarter of the state, bigger than ...") moves to sentence two or three. Pick the strongest true moment of the
   whole video (a disaster, a crime, a reversal) and say it in one sentence with a date or number.
2. **Contrast before the "But":** what everyone expects or what happens everywhere else, then the place that breaks it.
3. **Three teasers with concrete nouns**, each a small story with stakes, and at least one that is **still live
   today** (a court case, a vote, a project, a boom).
4. **Myth-bust when there is an obvious wrong answer** ("it is not the cold / not the desert"): name it, knock it down
   with one comparison.
5. **The question aloud by 0:25** (hook_check QUESTION), then one line of promise, then straight into the first story.
6. **The first picture shows the first sentence** (the event or the person). Since 2026-12-13 this is usually the
   hook map with that place or event marked on it (rule 14); a held empty wide map is still wrong.
7. **0:30-2:30 has no lecture:** the first reason opens on a story (a person, a date) and the hook's open loop stays
   open until at least 2:30.
8. Write five openings in this guide's patterns, score them with hookscore.py / hook_check.py, keep the best; record the
   choice and the 0:30 / 0:45 retention in the episode's retention.md once the video has 50+ views.

## The bridge, 0:25-1:30 (added 2026-12-03 from our own retention)
Our hooks mostly hold at 0:30 (62-90 % still watching); the loss comes between 0:30 and 1:00, when the hook hands
over to the body. API reads on 3 Dec: Olympic 70 % -> 30 %, "40 Million" 55 % -> 20 %, Japan 62 % -> 50 %, while
Mongolia (87 % -> 72 %) and the Mediterranean (90 % -> 71 %) kept a mystery open and went straight into a story.

9. **Sentence one pays the title and cover.** The viewer clicked a promise ("the airport is sinking"); the first line
   and the first picture show that very thing. A scene description without a person or stakes (moss, inches of
   rain) is not a hook. (Ocean Reclaiming lost half its viewers by 0:15.)
10. **After the question, no background block.** The line after the promise is the first story: a person, a date, a
    consequence. History, geology and definitions come inside stories, never as a run of facts before 1:30.
11. **A second open loop before 1:00** ("and that decision is why, in 2016, ... - but first"), and the hook's own
    loop stays open until at least 2:30.
12. **Something changes on screen every 2-4 s in the first 60 s** and it shows its sentence. On the one-map hook (rule 14) a change is a new layer, a number on the map or a camera flight; the map never stands still.
13. **The user picks the opening.** Before the narration is written, show the user 3-5 openings (first ~25 s each,
    with the first picture named) and the hook_check scores; write the script from the one the user picks.
13b. **The user rewrites part of it (approved 2026-12-04, course stage 2).** After the draft is approved, the user
    rewrites the cold open (first ~25 s) and 2 key paragraphs in their own words; Turkish is fine. Claude
    translates it keeping the user's phrasing, ideas and order (fix only grammar and facts, say what was changed),
    and puts it into script.json before the voice-over. About 15 min per video. Why: fully AI scripts get flagged
    and the top channels hand-rewrite their drafts; this is the channel's human value. Applies to Ink & Orbit
    (when resumed) and Day 100.
14. **Measure every video.** `python tools/yt_analytics.py early` lists 15 s / 30 s / 1:00 / 2:00 retention for
    every upload with 20+ views. Record the numbers in the episode's retention.md and compare with these rules.
    First comparison due: Northern Idaho (8 Dec, scale-fact opening, written before this guide) against Eastern
    Oregon (9 Dec, salad-bar attack opening, written with it).

## Course rules added 2026-12-06 (training finished; docs/io-overhaul-plan.md)
15. **Tease, then pay late.** Sentence one shows the *start* of the title's moment (rule 9), but the full answer comes
    later: cut away before the payoff, re-tease it once or twice ("we'll come back to that crater"), and pay it
    between ~40 % and the last chapter. A title answered in the first minute releases the viewer.
16. **Branded second at the end of the hook** (~0:25-0:30): one line that names the channel inside a sentence
    ("...and on Ink & Orbit today, we find out why."), always in the same spot, with the signature sound.
17. **The first picture carries the cover's palette and object**, so the click feels continuous (stage 1-4 notes).
18. **Two-option questions** for engagement, born from the moment ("Would you take the ranch or the town?"), one or
    two per video; never "like and subscribe" at the end, never conditional threats.
19. **"But that's not all" bridges** right after each payoff line, where viewers would otherwise leave.
20. **Rule 13b is now the 2-minute human touch** (user, 2026-12-05): the user picks 1 of 3 openings and adds a
    one-sentence reaction; Claude then does the human-style edit (humanizer skill) and keeps the user's words.
21. **Mood is fixed**: curious, calm, authoritative "why" voice in every video; same narrator (Voice Design, chosen
    with the user) and the same speed setting, never changed between episodes.

## Example (Northern Idaho, written after the render; for comparison)
Ours: "Northern Idaho is a quarter of the state, a block of mountains and forest bigger than Vermont and New Hampshire
put together."
Guide version: "In 1974, the children of one Idaho mining town had some of the highest blood lead levels ever measured
in America. The town sits in the emptiest part of the state. Northern Idaho is a quarter of Idaho, bigger than
Vermont and New Hampshire together, yet only one Idahoan in five lives there."

## Added 2026-12-13 (the user's picks after the rival study, docs/style-study-coordinate-x-2026-12-13.md)
14. **One-map hook.** The first ~40 s stay on one map block; every sentence adds or changes one layer on it (the
    region, a comparison outline, a number written on the map, a flight out to the country and back, city dots).
    Teaser pictures rise out of their own spot on that map (map-born photos) and go back into it. Stat cards, charts
    and full-frame photos start after the hook.
15. **3-4 numbers in the first minute** (ours had 13-22, the rivals 2-13). Numbers about a place go ON the map.
16. **Flowing sentences:** 17-20 words on average over the script, 15+ in the first minute; join related facts with
    commas, "and", "which"; short sentences only for punch. Every full stop is a pause in the voice.
17. **Point at the map:** at least one line in the first minute and one per chapter opening tells the viewer where to
    look ("Look at the top of the map", "Follow the river north").
18. **A new teaser phrase every video.** "Along the way, we will find ..." is retired (New Mexico and Upper Peninsula).
Checked by tools/hook_check.py (FEW NUMS, MAP LINE, FLOW, FRESH) and tools/episode_check.py (flow_rules).

## Added 2026-12-19 (our own retention analysis, docs/retention-analysis-2026-12-19.md; the user approved all five)
These rules replace rule 3 (three teasers) and the list form of rules 5 and 16 wherever they disagree.

22. **No roadmap list after the question.**
    - The evidence: "The answer runs through A, B, C...", "This is the story of how...: X, Y, Z" and "Today on Ink & Orbit we follow A, B, C and D" lost 9-22 points in ~20 s in all 7 videos that used them. The two that asked the question with no list stayed flat (Mongolia, N. Maine).
    - Concrete teasers (two at most) go BEFORE the question.
    - After the question comes the branded line (rule 16) with at most ONE open loop. Best is the loop the A/B covers promise, e.g. Mojave: "Today on Ink & Orbit, we will also find out how London Bridge ended up out here". Then the first reason's story.
23. **Reason one opens on the present day.**
    - Open it with a picture or physical cause the viewer can see on the map: a wall of mountains, a cold sea, a river.
    - Far past (a year 50+ years back, "centuries", "million years ago") comes second, inside the chapter.
    - First chapters that opened in the far past lost ~26 % of the remaining viewers in ~70 s, against ~13 % for present-day openings: Uruguay 1600s 54→25, Chesapeake 35 million years ago 56→41.
24. **Every chapter opens on a picture line or a hook sentence**, never on "Reason N." followed by a date or a dry fact.
    - A picture line: "This is the source...", "Look at...".
    - A hook sentence picks up the previous chapter's last line.
    - The 20 s after a chapter start lose clearly more viewers than the rest of the chapter (all 18 videos measured).
25. **The picture changes by 4 s, and the first 5 s show the title's promise.**
    - A change is a cut, a new map layer or a camera step, so on the one-map hook the first new layer lands by ~4 s.
    - The worst openings held their first shot 8-13 s: Outer Banks 53 % at 0:15, Jakarta, Kansai.
26. **Measure every month.**
    - Run `python tools/retention_map.py` (system python, read-only token). Next run 2027-01-19.
    - First question to answer: does the one-map hook (WV, NC, PA, FWT) hold 0:15 / 0:30 as well as New Mexico's cut hook? If not, go back to cuts every 2-4 s.

27. **The first picture is understood in one second, and nothing stands still** (user, 2026-12-22, Salton Sea render).
    - Second 0 is a clear photo of the subject, or a map whose subject is recognised at once. Never a bare relief close-up: under 0.5 degrees it is only a blur (episode_check refuses it).
    - Maps, stat cards and charts keep moving slowly. A chart starts on its own words and shows its points while they are spoken.
    - Look at the still of second 2 before every render (render.yml, `stills` input).

28. **The opening stays on ONE map, in the film's own look** (user, 2026-12-25/26: a collage of huge yellow words and cut-outs was rejected, the one-map opening of Michigan accepted).
    - Cover language (slab words, cut-outs, arrows, black grounds) stays on covers. The opening uses what the film uses: the bright relief map, the outline drawing itself,
      small white labels, numbers in our lettering on the map, photographs in our frame that come from their place on the map.
    - The camera never stands still and never leaves the map: state -> one county -> state -> whole country -> night map for the question -> day map for the first reason.
    - One thing per sentence: a photograph, or a number, or a change of the map. First change by 3 s. About 36 s for some 95 words (examples: `episodes/upper-peninsula-2/opening_one_map.py`,
      `episodes/west-virginia-coal/opening_one_map.py`; both write a silent sample first).
    - The question stands on the dark sea of the night map ("WHY? / SO MUCH COAL, SO LITTLE LEFT"), never on city lights.
    - Before it is shown to the user: its contact sheet beside one of the film's body; both must look like one film.

Checked by tools/hook_check.py (NO LIST) and tools/episode_check.py (flow_rules: roadmap list, reason one, chapter openings, first change).
