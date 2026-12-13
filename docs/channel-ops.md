# Channel operations (course rules, 2026-12-06)

The routine around every upload. Sources: docs/course-notes/ (stages 1-5, mastery lives). YouTube-side steps are
done by the user in Studio or by an approved tool run; Claude drafts.

## Before upload
1. Package: title from 5 typed options (user picks), 3 covers (package.py), description = summary -> chapters ->
   related -> 3 hashtags, 3-8 tags + misspellings (docs/script-rules.md, "Packaging, course version").
2. Frame audit approved (tools/frame_audit.py); length inside the channel band (docs/rivals.md).
3. Chapters: upload stays PRIVATE first; chapters from our word timings (already exact). The course's "unlisted +
   AI transcript" trick is not needed because our timings come from the narration itself.

## Upload and publish
- tools/yt_upload.py always uploads PRIVATE under the title as its file name.
- Wait for YouTube's checks (a few hours: processing, copyright, ad suitability), then publish or schedule.
- Queue at most 1-3 videos ahead; no month of scheduled videos with an absent channel.
- Never watch our own videos from the channel's account (it skews the watch history).

## Release day
- Community: 2 posts per video (user, 2026-12-13), both scheduled by Claude in Chrome right after the upload
  (skill community-post): a teaser QUIZ ~6 h before the video, and the video card (link + the video
  attached) 30 min after it goes public. yt_upload.py prints both times.
- Pin the debate question (youtube.pinned_comment); end screens: latest video + one related video.
- Reply to comments with substance for the first 48 h (yt-comment skill drafts; no emojis-only, no hearts-only).

## Every week
- 3-4 community polls / quizzes / image questions, rotated ("Would you live in X or Y?", map quiz); drafted by
  Claude, posted by Claude in Chrome (user, 2026-12-06). Analytics -> Content -> Posts shows which type works.
- Rival check (docs/rivals.md): new uploads, breakouts, least-viewed videos (why did they fail?).

## When a video takes off
- Below ~10 k views there is no usable data; at 10 k+: CTR below channel average -> swap cover/title (Test &
  Compare); read the retention dips and apply them to the next script.
- Skip one upload slot, then publish a video RELATED to the hit (same frame, adjacent topic), never an unrelated one.
- The same when a rival's video in our topic takes off: our next topic sits next to it. Plan, don't stockpile.

## Never
- Delete videos; hide videos to "clean" the channel without the user's decision (see io-overhaul-plan.md, section 1).
- YouTube auto-dubbing (bad voices); if we localise, upload our own tracks and translate titles, descriptions and
  playlist titles/descriptions.
- Planted mistakes, fake comments, bought traffic, conditional threats ("subscribe or ...").
- The "altered content" label is not needed for our AI narration over real maps and photos; it is needed only if a
  video imitates a real person or shows invented events as real.

## Narration (ElevenLabs, from the Texas Panhandle episode on)
- `tools/eleven_voice.py` is the only place that calls ElevenLabs, on the user's PC, with the key the user sets in
  `ELEVENLABS_API_KEY` (never stored). Order: `cost` -> `sample` (8 hook paragraphs, real pace, projected length
  against 16:12-19:48) -> the user OKs text and sample -> `full --yes` (refuses outside the band) -> `check`.
- Audio is stored in `episodes/<slug>/voice/` (FLAC + word timings); script.json gets `"voice": "eleven:<voice_id>"`.
  The render only copies those files and stops if a paragraph is missing or its text changed, so a render never
  spends credits. A changed paragraph is re-read alone: `full <slug> --voice ID --yes --only cXXpYY`.
