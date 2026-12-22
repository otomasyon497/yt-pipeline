# What the 28 official pages we follow post, and what we can take (2026-12-22)

User's request (2026-12-22 14:44 TR): "instegramdan takip ettiğin sayfaların paylaştığı şeyleri incele. bizde videolarımızın içerisine kaliteli
görseller videolar grafikler ekleyip ekleyemeyeceğimizi incele. öneriler sun bana ona göre geliştirelim içeriklerimizi."
All 28 pages were opened in Chrome (Reels tab, last 15-24 reels each, view counts as shown there on 22 Dec 2026).

## What gets watched there
| Kind of picture | Examples (views) |
|---|---|
| Real nature in motion | Zion river camera, flash-flood time-lapse 2.6 M (NPS + USGS); Lake Superior storm waves 1.5 M (Interior); bears and alligators 1.2 M, bison in snow 790 K (NPS); albatross dance 15.3 M (USFWS); flash flood 333 K, blowing dunes 277 K (Death Valley NPS) |
| The same place through the years, from space | 40 years of Landsat, dunes marching inland, big year counter: 448 K (NASA Earth) |
| A turning Earth with a running date or the day/night line | solstice 378 K (ESA), 223 K (NOAA), 1 M (NatGeo); Arctic sea ice 441 K (NASA Earth) |
| Old film | Frankenstein, 1910: 262 K (Library of Congress) |
| Storm loops from weather satellites | 142 K, 58 K, 42 K (NOAA Satellites) |
| Old topographic maps of one place, 1895-2021 | 34 K (USGS; average for that page, but exactly our subject) |
| Map + year + small chart moving together | burnt areas across the EU 77 K, Jakarta's growth 1975-2025 24 K (Copernicus) |
| Static charts and people talking to the camera | 200-2,300 (Census Bureau), 2.5-12 K (National Archives) |

Accounts differ in size, so the fair measure is a post against the median of its own account's last 15-20 reels: Lake Superior waves x8.7
(Interior), storm loop x7.1 and turning Earth x11.1 (NOAA Satellites), 1910 film x4.8 (Library of Congress), burnt-areas map x4.6 (Copernicus),
Zion river camera x4.0 (NPS), 40 years of Landsat x2.3 (NASA Earth), Jakarta map x1.4, old topographic maps x0.7 (USGS: below its own middle).
Instagram views are a hint, not proof, for 17-minute videos: check Eastern Montana's retention curve at these shots.

## Our side
Film shots in the latest episodes: Upper Peninsula 0, Mojave 0, Salton Sea 0, Far West Texas 0, N. Pennsylvania 0, New Mexico 3, West Virginia 5,
N. California 11. Maps 43-75 and still photos 31-69 an episode. So: almost nothing on our screen really moves by itself.

## Six kinds tested on Eastern Montana (free sources, all worked)
1. **Old film**: `film` shots exist (archive.org, NASA, Commons). "The Plow That Broke the Plains" (US Resettlement Administration, 1936; CC0 at the FDR
   Library, item gov.fdr.352.2a.1; PD at archive.org plow_that_broke_the_plains) tells our story: grass, herds, plow, war headlines, land posters,
   buried farms, families leaving. Muted (the score may be protected). Times (s): herd 324, plow 468, poster 912, skulls 1031, buried farm 1273,
   cars leaving 1379. "Uncle Sam The Greatest Builder" (WPA, 1937, PD mark) = Fort Peck Dam; "American Frontier" (1953, PD) = Williston oil;
   "Rain for the Earth" (WPA, 1937, PD). RULE: never let a 1936 Dust Bowl picture pass as Montana 1919: say or stamp the film's year.
2. **Old map to today**: USGS Historical Topographic Maps (public domain) through tnmaccess.nationalmap.gov, GeoTIFF on prd-tnm S3 (URL pattern
   .../HistoricalTopo/GeoTIFF/MT/MT_Nashua_472866_1914_62500_geo.tif), warped to our view with rasterio, NAIP under it: exact fit. Fort Peck Dam
   1914 -> 2021 is the showpiece. Coverage differs by place (Jordan and Terry only from the 1950s-70s).
3. **40 years from space**: one summer Landsat day a year with pipeline/landsat.py (5 processes, ~4 minutes for 22 years), cloudy years dropped,
   colours matched (mean/std), year counter. Colstrip coal mine 1984-2026.
4. **Weather satellite loop**: NASA GIBS WMS (epsg3857) GOES-East_ABI_GeoColor, every 10 minutes, only the last ~90 days; daylight hours read best.
5. **Living map**: counties change colour while the year runs and a small curve grows beside them (Census 1930-2025; totals match research.md).
6. **Real nature footage**: NPS API multimedia/videos (DATA_GOV key), 720p/1080p mp4, credit NPS: check the credit of every clip (only NPS staff
   work is public domain). Yellowstone alone has 303 videos. USFWS and USGS video pages are the next sources.
Not possible or not worth it: National Geographic and the state tourism pages are copyrighted (ideas only); ESA pictures are CC BY-SA (refused by our
licence rule); USGS river cameras: only one in Montana (East Poplar River), but 65 in California, 48 in Pennsylvania, 45 in Michigan.

Prototype scripts and pictures: scratchpad proto/ (copy in build/ig_study/, git-ignored).

## Decision and build plan (user, 2026-12-22 15:20 TR: "Altısını da ekle")
All six kinds go into the shared pipeline; first used in Eastern Montana. Each only where the story asks for it, never piled up.
- A `film` shots: new source `nps:` (National Park Service video page id; refuse a credit that is not NPS); 4:3 old film shown whole in a frame with dark
  blurred sides, never cropped, with the film's year stamped.
- B map wipe (`compare`): new side source "topo" = USGS historical map, warped with rasterio to the view (recipe: build/ig_study/topo_now.py).
- C `film: "made:years"` = Landsat year by year (build/ig_study/timelapse.py, demo.py seg_mine), running year counter drawn by Remotion, not baked in.
- D `film: "made:storm"` = GOES GeoColor daylight frames from GIBS (goes_day.py), region outline; frames expire after ~90 days, so the finished clip is
  committed in assets/made/.
- E living map: counties change colour by `series` values while the year runs, small curve beside them, all in MapBlock/Remotion.
- F nature film = A with `nps:` (also NASA, Commons).
Then: schema fields + checks (episode_check), a short silent test render of all six through the real pipeline, code-review pass, docs/script-rules.md.

