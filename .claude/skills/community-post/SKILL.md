---
name: community-post
description: >-
  Draft Ink & Orbit Community tab posts: the release-day link post, and 3-4 weekly polls, map quizzes and
  image questions tied to our episodes, ready for the user to paste. Use on release day, when planning the
  week, when the user asks for community posts, or when a video needs a push.
---

# community-post

Course rule: steady Community use protects reach. Claude drafts; the **user posts** in Studio (no API for posts).

## Release day (docs/channel-ops.md)
- The bare video link only (`https://youtu.be/<id>`): no text, no image. YouTube shows the title and cover in the
  viewer's own language.

## Every week: 3-4 posts, rotate the types
1. **Poll** "Would you rather": two real places or choices from a recent episode.
   e.g. "Panhandle in 1935: join the Last Man Club, or load the truck?" Options short (max 65 characters each).
2. **Map quiz**: an image of one of our own maps (render still or cover_map output, never someone else's image)
   with a question: "Which state is this empty corner in?" 3-4 options, answer in the comments the next day.
3. **Number guess**: "How many people live in this county?" + our own map/photo; answer with the episode link.
4. **Teaser** 1-2 days before a release: one surprising fact from the script (fact-checked, from factcheck.md)
   and an open question; no link yet.

## Rules
- English, plain, one idea per post, no clickbait, no emoji walls (one at most).
- Every fact must already be in the episode's factcheck.md as verified or attributed.
- Images: our own renders, maps or covers only.
- Track: Analytics -> Content -> Posts; note which type works in docs/channel-ops.md once a month.

## Output for the user (Turkish explanation, English post text)
For each post: type, day, the exact text to paste, options, which image file (full Windows path), and the answer
comment if it is a quiz. Keep posts in `episodes/<slug>/community.md` so nothing is lost.
