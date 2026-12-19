# Retention analysis, all published videos (2026-12-19)

Data:
- YouTube Analytics retention curves (`audienceWatchRatio`, 100 points per video) for every upload with views. Pulled with `tools/yt_analytics.py` helpers, raw data in `build/retention-analysis/data.json`.
- The curves were mapped second by second onto each render's own `timeline.json` (shots, words, chapters) from `%USERPROFILE%\Videos\yt-pipeline\<slug>\`. All 18 timelines match the YouTube length within 1 s.
- 20 videos have a curve (≈1,400 views in total). GERD and Colorado have no local timeline. Videos under ~20 views return no curve.

Caveat: view counts are small. After minute 3 only a handful of viewers remain in most videos, so late single drops are noise. The findings below come from the first 3 minutes (where the audience is) and from patterns that repeat across videos.

## Overview

| Video | Views | Avg % | 0:30 | 1:00 | 2:00 | vs similar |
|---|---|---|---|---|---|---|
| skeleton-coast | 266 | 30.4 | 75 % | 65 % | 46 % | 0.29 |
| northern-maine-empty | 159 | 23.9 | 76 % | 51 % | 42 % | 0.21 |
| mongolia-empty | 114 | 40.2 | 87 % | 72 % | 67 % | 0.64 |
| australia-west-coast | 108 | 29.6 | 56 % | 53 % | 41 % | 0.34 |
| texas-panhandle | 86 | 36.7 | 70 % | 61 % | 55 % | 0.34 |
| uruguay-empty | 72 | 16.0 | 68 % | 54 % | 32 % | 0.23 |
| venice-sinking | 60 | 21.7 | 71 % | 53 % | 35 % | 0.30 |
| chesapeake-bay-bridge-tunnel | 60 | 28.9 | 66 % | 59 % | 39 % | 0.33 |
| kansai-airport | 56 | 24.8 | 62 % | 50 % | 32 % | 0.24 |
| mediterranean-dried | 28 | 41.8 | 90 % | 71 % | 52 % | 0.58 |
| nevada-empty | 23 | 38.3 | 80 % | 80 % | 70 % | 0.38 |
| outer-banks | 26 | 14.2 | 47 % | 42 % | 32 % | 0.12 |
| jakarta-sinking | 25 | 16.9 | 57 % | 57 % | 50 % | 0.16 |
| colorado-river | 44 | 7.5 | 55 % | 20 % | 15 % | 0.11 |

About 40 % of viewers are gone by 1:00. "vs similar" is YouTube's `relativeRetentionPerformance`, where 0.5 is the middle of similar-length videos; most of ours sit at 0.2-0.4.

## Findings

1. **The question followed by a roadmap list is an exit point.**
   - Videos that ask the title question and then list what is coming lost 9-22 points within ~20 s: "The answer runs through A, B, C...", "This is the story of how...: rivers..., wells..., a canal...".
     - Skeleton 92→70
     - Texas 88→70
     - Venice 50→35
     - Kansai 56→44
     - Chesapeake 66→54
     - Uruguay 57→46
     - Australia WC 53→44
   - Two videos asked the question without a list ("There are five reasons, and the first is..."). They stayed flat: Mongolia 72→73 and N. Maine 49→47.
   - Our recent scripts still carry this list as "Today on Ink & Orbit we go looking for A, B, C and D": WV, NC, PA and Mojave P2.
2. **The first seconds:**
   - The best 0:30 values belong to Mediterranean (90 %), Mongolia (87 %) and Nevada (80 %). All three state a scale fact about a known place in sentence one and cut every 2-4 s.
   - The worst three held the first shot for 8-13 s:
     - Outer Banks: a 10-s map with a news-style date opening, 53 % at 0:15.
     - Jakarta: a 13-s map, 57 % at 0:30.
     - Kansai: an 8-s map, 62 % at 0:30.
   - The one-map hook (WV, NC, PA, FWT: one map for 24-30 s, animated layers) has no data yet. Measure it on WV (3 Jan) and NC (10 Jan) against NM (21 Dec, cut hook) before using it again.
3. **Reason one, minutes 1-3:**
   - First chapters that open in the far past bled about twice as fast. They lost ~26 % of the remaining viewers in the first ~70 s:
     - Uruguay, the 1600s: 54→25.
     - Chesapeake, 35 million years ago: 56→41.
     - N. Maine, the 1786 lottery: 47→36.
     - Kansai, the 1968 planning: 44→32.
   - First chapters that open with a present-day physical cause lost ~13 %: Mongolia "too high, too dry, too cold", Skeleton "the sea is cold", Australia WC "the wrong side of the wind".
   - This is small-sample evidence (6 against 3 videos).
4. **Chapter starts:**
   - Across 18 videos, the 20 s after a chapter starts lose more than the rest of the chapter. Measured against the local trend: +10.5 points per minute, against −1.9 after 60 s.
   - The bootstrap intervals over videos do not overlap.
   - The worst openers were "Reason two/five. ..." followed by a date or a dry fact. The best were a picture line ("This is the source... A year before. And after.") or a direct continuation of the previous chapter's last sentence.
5. **What is on screen:**
   - Stat cards and charts hold at least as well as maps.
   - Photo-heavy stretches lose slightly more, but the intervals overlap. No rule from this yet.
   - Rises (re-watching) cluster on own-data reveals and concrete events: the tide-gauge chart, warning-time minutes, the 1966 flood record.
6. **Topic:**
   - Known-place "why empty" geography holds best: Mongolia, Mediterranean, Nevada, Big Bend, Keys and Texas at 37-42 %.
   - News and policy topics hold worst: Colorado 7.5 %, Outer Banks 14 %, Jakarta 17 %, Venice 22 %.
   - This confirms the 2026-11-13 production logic.

## Proposals (approved by the user and applied 2026-12-19: docs/hook-guide.md rules 22-26, docs/script-rules.md, tools/hook_check.py NO LIST, tools/episode_check.py flow_rules, tools/retention_map.py; Mojave P2 list cut and re-read)

- Drop the roadmap list after the question. Ask the question, give at most one open loop, and start the first story.
- Open reason one with a present-day picture or physical cause. History comes second.
- Open every chapter on a picture line or a hook sentence, not "Reason N." followed by a date.
- First cut by ~4 s. The title's promise is shown in the first 5 s.
- Re-run this analysis monthly. NM, WV, NC, PA and FWT will tell whether the one-map hook and the new script rules work.
