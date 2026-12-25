# Michigan's opening on one map (user's yes, 25 Dec 2026, 23:28: "tek harita üzerinde örneği hazırla")

Why: the collage opening (huge yellow words, cut-outs, black grounds) did not fit the video. Voice and text stay. One map block from 0:00
into chapter 1 (c02p01 without `cut`), our own look only: red outline that draws itself, small white names, numbers as callouts,
photographs in our frame lying ON the map (`cards`, new map-step field: schema.MapCard, maps._card_picture, map/PrintOnMap.tsx).

| second | words | on the map |
|---|---|---|
| 0.0 | In 1843, a Detroit merchant hauled | whole Michigan, the U.P. outline draws itself, Detroit, arrow to the Ontonagon, year chip 1843 |
| 3.2 | a single lump of pure copper | flight to the Ontonagon; the boulder's photograph grows out of its place |
| 5.0 | out of the woods near the Ontonagon River | the river draws itself in blue |
| 8.4 | about thirty-seven hundred pounds | 3,700 LB / ONE PIECE OF PURE COPPER |
| 10.7 | From 1845 to 1887, no region ... more copper | copper counties in gold; copper bars at Houghton, around 1906; NO. 1 |
| 17.6 | Yet only three percent ... live there | whole state: 3% LIVE UP HERE, 97% LIVE DOWN HERE |
| 20.9 | Most people blame the snow. But in 1910 the winters were just as long | winter on Lake Superior (Pictured Rocks) |
| 25.8 | and about a ninth of Michigan lived up here | Calumet, July 4, 1909; 1 IN 9 LIVED UP HERE IN 1910 |
| 28.4 | So why does almost nobody live ...? | the same map at night, WHY? ALMOST NOBODY LIVES HERE |
| 31.9 | The first reason is that Michigan never wanted this land | day again; the Lower Peninsula lights up; on into chapter 1 |

Rules that came out of it (all in the shared code): numbers under the map stay clear of the outlines (`run.py names` says so), a text box anywhere in a block makes
all its maps smaller (so the question is a callout), an outline repeated in the same colour runs on without drawing itself again, `clear` can name kinds,
rivers are routes with `mode: "river"` (no dot), state names stand on land and never on the Great Lakes, the darkening round an area is a canvas (as an SVG mask it
painted the peninsula a second time over Wisconsin).

Sample: `python opening_one_map.py sample` writes `episodes/upper-peninsula-giris` (local only, never commit); `build/adlar.sh` checks the names;
`run.py prepare upper-peninsula-giris`, then `build/film_kart.sh upper-peninsula-giris` draws it with the graphics card (~5 min, with sound: build/upper-peninsula-giris/ornek.mp4).
After the user's yes: `python opening_one_map.py apply`, episode_check, one final render.

## The whole film with this opening (26 December, 01:36)
Run 51852570877, 18:22.1, -14.1 LUFS, peak -1.1 dBFS, no picture still for 4 s, no hole in the sound, no swallowed phrase. Every map looked at once, the first minute every 2.5 s, the rest every 3 s: clean (the shared map changes of the
night show nowhere else as a fault). In the user's folder: `upper-peninsula-2.mp4`; the film with the old opening lies in `eski-girisli/` until the user has decided.
Waiting for: the user's word on the opening. Then upload-plan.md, eleven steps, all by the evening of 27 December.
