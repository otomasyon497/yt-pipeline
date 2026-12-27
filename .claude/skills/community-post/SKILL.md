---
name: community-post
description: >-
  Draft Ink & Orbit Community tab posts: the release-day link post, and 3-4 weekly polls, map quizzes and
  image questions tied to our episodes, published by Claude through Chrome. Use on release day, when planning the
  week, when the user asks for community posts, or when a video needs a push.
---

# community-post

Course rule: steady Community use protects reach. **Claude writes AND publishes the posts** (user, 2026-12-06).
The YouTube Data API has no endpoint for Community posts, so Claude posts through the user's signed-in Chrome
(claude-in-chrome skill first): youtube.com/@inkandorbitmaps -> Posts -> Create post (text, poll, quiz or image),
or the scheduling option in the post composer for posts that should go out at a set time.

## Every video: two posts (user, 2026-12-13: "bundan sonra bütün videolar için böyle 2 gönderi")
Claude schedules both in Chrome right after the upload (the video may still be private); no extra OK per video,
but show the quiz text in the upload report. `tools/yt_upload.py` prints both times after every upload.
1. Teaser QUIZ (Test) on release day, ~6 h before the video: type 4 below.
2. The video card 30 min after the video goes public: Release day below.

## Posting via Chrome
1. Load the Chrome tools in one ToolSearch call, open a NEW tab, go to the channel's Posts tab.
2. Check the signed-in channel is Ink & Orbit (@inkandorbitmaps) before typing anything; stop if it is not.
3. Paste the drafted text / options exactly as in `episodes/<slug>/community.md`; images via file upload.
4. Publish (or schedule), then open the post and confirm it is live; write its URL and time into community.md.
5. Never delete or edit other posts, never touch comments or settings in the same session.

## Release day (docs/channel-ops.md)
- The bare video link only (`https://youtu.be/<id>`): no text, no image. YouTube shows the title and cover in the
  viewer's own language.
- Schedule it in advance for 30 min after the video goes public (composer -> arrow next to Gönder -> Yayın planla;
  the zone is the user's local GMT+3). A link typed into a post for a still-private video gets no card, so add it
  with the composer's Video button: paste the URL in its search, it finds our private/scheduled video -> Ekle.
  The composer refuses an empty text, so the link stays as the text above the card (learned 2026-12-13).

## Between videos: Wednesday + Friday 17:00 UTC (user, 2026-12-13: "videolar dışında da gönderi... 2-3 güne bir")
The user approved all four types below (1 poll, 2 map quiz, 3 number guess as a QUIZ, plus a next-topic vote:
3-4 candidates that pass `topic_radar.py --check`, and we really make the winner). Rotate them; each post links one
of our public videos with the URL in the post text (clickable; the release-day card rule is separate). Quizzes show
the answer at once, so no 'answer tomorrow' posts. Log every one in docs/community-posts.md.

### Types
1. **Poll** "Would you rather": two real places or choices from a recent episode.
   e.g. "Panhandle in 1935: join the Last Man Club, or load the truck?" Options short (max 65 characters each).
2. **Map quiz**: an image of one of our own maps (render still or cover_map output, never someone else's image)
   with a question: "Which state is this empty corner in?" 3-4 options, answer in the comments the next day.
3. **Number guess**: "How many people live in this county?" + our own map/photo; answer with the episode link.
4. **Teaser** on release day, ~6 h before the video (17:00 UTC = noon New York): one surprising fact from the script
   (fact-checked) as a **quiz (Test)** with the right answer marked and a one-line explanation that points to the
   video. The user, 2026-12-13: a poll days ahead leaves voters with no answer and no reason to vote; a quiz answers
   them at once. Opinion polls (no right answer) can stay polls.

## Rules
- English, plain, one idea per post, no clickbait, no emoji walls (one at most).
- Every fact must already be in the episode's factcheck.md as verified or attributed.
- Images: our own renders, maps or covers only.
- Track: Analytics -> Content -> Posts; note which type works in docs/channel-ops.md once a month.

## Record and report
Never ask the same thing twice: write the teaser quiz of an episode into the list too, then run `python tools/post_check.py`.
Keep every post (type, day, exact text, options, image path, quiz answer, URL once live) in
`episodes/<slug>/community.md`. Tell the user in Turkish what was posted and when.
