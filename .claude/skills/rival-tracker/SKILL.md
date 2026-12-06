---
name: rival-tracker
description: >-
  Weekly rival check for Ink & Orbit: run tools/rival_tracker.py over docs/rivals.md, read the breakouts and
  flops, and turn them into topic, title and cover lessons for our next episodes (Turkish summary for the user).
  Use weekly, before choosing a topic, before packaging a video, when the user asks what rivals are doing, or
  when a rival's video in our topic takes off.
---

# rival-tracker

Free stand-in for a paid rival tracker (course rule: follow rivals weekly; study the least-viewed too).

## Run
1. New rival in docs/rivals.md? `python tools/rival_tracker.py resolve` (100 quota units per new name). Check every
   line marked `CHECK: title differs`, and channels whose subscriber count looks wrong (a different channel with
   the same name): fix the id in docs/rivals.json by hand.
2. `python tools/rival_tracker.py report` (weekly, 7 days) or `--days 30` (monthly). Writes
   `docs/rival-report-<date>.md`; snapshots in `.cache/rivals/` give the week-over-week changes.

## Read (Claude fills "For us" in the report)
- **Breakouts** (>= 3x the channel's median): what is the place, the "why", the title pattern, the cover? Is it a
  place our audience knows? Watch its first 30 s (baoyu-youtube-transcript) when it is in our cluster.
- **Flops** (<= 0.3x): what is different from that channel's hits? Usually title/cover or an unknown place.
- A rival hit in our topic: course rule is to publish a related video next (same frame, adjacent place), never a copy.
- Note title words that repeat across hits (they go to the title/tag word list in docs/rivals.md).

## Report to the user (Turkish, short)
3-5 lessons, each with the evidence (video, views, x-median) and what we do with it: a topic candidate, a title
pattern, a cover idea (our own imagery only), or something to avoid. Topic candidates still go through
episode-plan (demand check, research depth, real pictures) and the user's choice.

## Never
Copy a rival's script, pictures, cover or exact title; use paid tools without the user's OK.

## Cover grid (before every upload)
`python tools/rival_grid.py <slug> "<main search>" ["<second search>"]` (system python; 200 quota units per search)
puts each of our covers (A/B/C from package.py) 3rd among the real top results, desktop + phone size, in
`%USERPROFILE%\Videos\yt-pipeline\<slug>\rival_grid_q*_*.jpg`. A cover that blends in (same photo type, colours or
words as the rivals) is changed before upload. Texas (2026-12-07): rivals = road-trip faces, empty streets, yellow/red
Texas maps; our capitol / B&W cowboys / dust storm all stand apart.
