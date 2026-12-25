# Why YouTube shows us so little (2026-12-25)

The user: "190 izlenmeye 8.2 saat izlenmiş ama gösterimde başarılı değiliz". Measured the same day, nothing guessed.

## Our side (reach reports 4-23 Dec, Analytics API 28 days)
- 7,980 impressions, 217 clicks = 2.7 %. By place: suggested 5,024 at 1.85 %; home + subscriptions feed 2,178 at 4.55 %; search 532 at 3.38 %. TV 2,671 at 1.87 %, computer 2,859 at 2.45 %, phone 2,189 at 4.11 %.
- Suggested is spread over 4,282 different videos, about one showing each, next to the right ones (Namibia, Kalahari, Geography By Geoff): YouTube knows what we are about, there is no penalty.
- New Mexico: 113 of 120 views from the US, 41 % watched there: the right people come and stay.
- **Views are not viewers:** New Mexico 120 views, but only 39 "engaged views" (past the first seconds): home + feed 23 of 102, suggested 14 of 16. The averages YouTube shows (7:07, 37 %) are of the 39; 298 minutes / 120 views = 2.5 min.
  28 days: 938 views, 359 engaged. Most of the lost ones are probably silent previews on the home page. Of the 39: 67 % still there at 3 % of the length, 51 % at 10 %, 31 % at half.
- Subscribers: 7 of the last 28 days' 938 views. The 771 came with Shorts. Every video starts from zero.

## Small channels with the same kind of title (search by date, 20 Oct-15 Dec, under 5,000 subscribers, at least 10 days old: 148 videos, 113 channels)
| Group | Videos | Median views | 10,000+ | under 1,000 |
|---|---|---|---|---|
| "... Is Hiding Something" | 65 | 952 | **37 %** | 51 % |
| "Why (Almost) Nobody Lives" | 83 | 183 | **10 %** | 78 % |
| of these with a plain cover without red (ours) | 27 | 144 | 7 % | 81 % |
| 15-20 minutes | 33 | 1,665 | 39 % | 45 % |
| under 10 minutes | 23 | 65 | 0 % | 100 % |

- Hiding against nobody: Fisher p = 0.00009; by channel 40 % against 8 %. The strongest difference found. Our 100-200 views are the normal result of the title we use.
- Cover: 24 % with a red area, 12 % without, p = 0.16: not proven. 11 of the 12 biggest are maps with the region in red, an arrow and 2-3 words of curiosity ("Nobody notices this", "Don't come here"),
  but 8 of 20 random failures look the same (one cover + title pair exists twice: 777,027 and 739 views). None of ours is a map. Sheet: `~/Videos/yt-pipeline/kapak-karsilastirma-2026-12-25.jpg`.
- Length, channel age, number of videos, US or elsewhere: no difference between hits and failures (except under 10 minutes).
- Limits: found through YouTube's search, so successful videos may be over-represented; both title groups were sampled the same way.

## What follows (proposed to the user)
1. New titles for the ten scheduled videos before they go public, starting with Michigan (28 Dec): a concrete hidden thing that the video really shows, never an empty promise.
2. A map cover (region in red, arrow, 2-3 words) as one of the three in YouTube's own test. The user had rejected map covers on 2026-11-19: show a sample first.
3. New videos in the middle of the week instead of waiting for March: two tries a week.
4. The first 30 seconds must answer to the title. The first 5 seconds must be understood without sound (red region on a map, one short question on the screen): new videos first; in the ten finished ones it would need a new render.
Scripts of the measurement: scratchpad neden_a-f.py (search quota 8 calls, 100 a day).

## New titles offered to the user (2026-12-25, nothing changed yet; each one is told in its video, checked in the scripts)
| Public (Turkey) | Video | Offered title |
|---|---|---|
| 28 Dec | Upper Peninsula | Michigan's Upper Peninsula Is Hiding a Lost Fortune (or: Michigan Didn't Want the Upper Peninsula. It Hid a Fortune) |
| 4 Jan | West Virginia | West Virginia Is Hiding Who Really Owns It |
| 11 Jan | Northern California | Far Northern California Is Hiding a State That Never Was |
| 18 Jan | Northern Pennsylvania | Northern Pennsylvania Is Hiding a City Sold for $4.37 |
| 25 Jan | Far West Texas | Far West Texas Is Hiding Land You Can Never Buy |
| 1 Feb | Mojave | The Mojave Is Hiding What Washington Keeps There |
| 8 Feb | Salton Sea | The Salton Sea Is Hiding Something Under Its Floor |
| 15 Feb | Eastern Montana | Eastern Montana Is Hiding the Lie That Filled It |
| 22 Feb | San Luis Valley | Colorado Is Hiding a City Nobody Ever Built |
| 1 Mar | New Jersey | New Jersey Is Hiding a Dark Hole in the Middle |

Order offered: the first three now, compare them with Texas and New Mexico by mid-January, then decide on the other seven. Studio has experiments for the title too (button "Denemeler" in the title box; the present test of
the Upper Peninsula is "thumbnail only" and starts when the video is public). Map cover: `"map": {..., "base": "satellite"}` in cover_photo.json (tools/cover_map.py draws NASA's Blue Marble, blue lakes, the region in red);
samples `episodes/upper-peninsula/covers-new/`, pictures in `~/Videos/yt-pipeline/upper-peninsula/yeni/`.
