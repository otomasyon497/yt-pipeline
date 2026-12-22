# YouTube + Instagram together (user, 2026-12-22)

The user: "youtube videolarla insta paylaşımları beraber olsun ... gönderi, hikaye, reels ... her şeyi izleyiciyi
videoya bağlayan, takipçi kazandıran şekilde". So every week has ONE subject: the YouTube video of that week. Every
Instagram post, story and reel is about it and points to it; YouTube's own posts already do the same.

## The week (times in Turkey; the video goes public Sunday 23:00 UTC = Monday 02:00)
| Day | YouTube | Instagram feed, 20:00 (= noon New York) | Instagram story |
|---|---|---|---|
| Sun | release-day quiz 20:00 (community-post skill) | last piece of the previous video | "new video tonight" teaser |
| Mon | video card 02:30 | MAP MYSTERY #N reel (the new video's place) | the video's link card |
| Tue | | carousel (swipe: the video's best facts) | link card |
| Wed | community post 20:00 (poll / map quiz) | | link card |
| Thu | | number reel (by day / at night) | link card |
| Fri | community post 20:00 | | link card |
| Sat | | zoom reel (from space to the story's place) | link card |

- Stories: link sticker (photos only) to `https://youtu.be/<id>` of the week's video; a story with a link to a video that
  is not public yet shows nothing, so the new video's link starts Monday.
- Daily stories (the user, 2026-12-22: "instegrama hikaye paylaşmayacak mısın?"): one card a day at 18:00 TR, scheduled ahead for the whole
  week together with the feed series. `python tools/ig_reel.py <topic> daily`: one verified fact on its own picture (own maps, NASA, public
  domain or CC0 only: a story has no caption for a credit), sticker text at most 20 characters. The evening before a release the card says
  "NEW VIDEO TONIGHT" and links to the channel. Business Suite schedules at most 29 days ahead. DONE up to 2 Jan 2027.
- Every caption: the curiosity line first, then "Full story on YouTube: Ink & Orbit (link in bio)" and "Follow us for a
  new map story every week." (follow line added 2026-12-22). No answer in a mystery caption.
- Every fact comes from the episode's factcheck.md (verified/attributed/own rows). Reels are narrated (Ink & Orbit
  Narrator, ~370 credits a series); the lines go to the user in Turkish first.
- Comments: answer within a day on both platforms.

## Calendar
| Instagram week | YouTube video (public) | Instagram series |
|---|---|---|
| 22-25 Dec | New Mexico (20 Dec) | mystery 22, carousel 23, number 24, zoom 25 (SCHEDULED 2026-12-22) |
| 26-27 Dec | Aral Sea (older video) | carousel 26, zoom 27 (re-scheduled: the 22/23 Dec slots had vanished from the planner) |
| 28 Dec-3 Jan | Upper Peninsula (fHSIFTVqUKg, 28 Dec 02:00) | MAP MYSTERY #3: story 28 (18:00), mystery 28, carousel 29, number 31 Dec, zoom 2 Jan (ALL SCHEDULED 2026-12-22) |
| 4-10 Jan | West Virginia (iwClMflNnOw) | #4 |
| 11-17 Jan | Northern California (MJtPXWn3bDU) | #5 |
| 18-24 Jan | Northern Pennsylvania (MIuwAvRDUgc) | #6 |
| 25-31 Jan | Far West Texas (NNiyQ-spd5Q) | #7 |
| 1-7 Feb | Mojave (0hw0LnFYlWY) | #8 |
| 8-14 Feb | Salton Sea (after the user's OK and upload) | #9 |
| 15 Feb- | Eastern Montana | #10 |

## Decided by the user, 2026-12-22
- NO YouTube Shorts: YouTube stays long videos + community posts ("Hayır, sadece uzun video").
- Profile links stay as they are: the Instagram bio link and the YouTube channel links are not changed ("Hayır, dokunma").
- The Upper Peninsula series lines are OK'd (voice + build + schedule 28 Dec-2 Jan).

**Channel trailer story (user, 2026-12-22: "professional", a related video, a link to the YouTube channel, no 15-second limit):** a three-part set a few
minutes apart: riddle card with a link sticker, `python tools/ig_channel.py <public long videos>` (38 s, narrated from cached lines), channel_link.jpg with
the sticker VISIT OUR CHANNEL (a longer text touches the frame). First run 22 Dec 2026, 18:00-18:04 TR. Repeat about once a month with a new number.
