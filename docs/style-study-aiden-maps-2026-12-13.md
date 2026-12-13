# Aiden Maps study (2026-12-13; the user: "2 videos and 1,900+ subscribers - what can we use?")

## Channel (YouTube API, 13 Dec 2026)
- Aiden Maps, created 2026-05-30, 2 videos, 1,910 subscribers.
- yngJ9STQfz8 "Why few New Yorkers live on the East End of Long Island" (20 Nov, 11:26): 736,967 views, 244 comments.
- 1ccg1RN97Rg "Why 7.2 million people live on California's giant bathtub - The Central Valley" (3 Dec, 24:22):
  517,767 views in 10 days, 2,649 likes, 163 comments. Music credited (LEMMiNO "Aloft"). 23 chapters in the
  description, each city its own chapter.

## Script (our tools: hook_check, scratchpad one.py)
| Video | Words | Min | wpm | Words/sentence | Questions | hook_check |
|---|---|---|---|---|---|---|
| Central Valley | 4,107 | 24.4 | 169 | 16.8 | 1 | 4/10: no scale/turn/question, 6 numbers in minute 1, no map line |
| Long Island | 1,934 | 11.4 | 170 | 15.7 | 1 | 5/10 |
- Calm, descriptive ("So, let me show you how this enormous lowland became home to millions"), no question, no turn.
  Our hook rules did not make these videos: the topic, the cover and the pictures did. We keep our hook rules (our
  own retention data backs them) but they cannot carry a video alone.
- Long Island uses interview clips from other sources (never ours).

## Pictures (frame grids 0:00-0:50, 1:02-11:40, 12:40-23:25)
- Main canvas: 3D terrain (satellite draped over elevation, vertical exaggeration), slow orbit, dark sea.
- Hook = one 3D map for 22 s: outline + name (0:06); a 450-mile line Redding -> Bakersfield with a small footnote
  (0:12); a 50-mile width marker (0:18); "20,000 square miles" (0:22); then a closer 3D view (0:27), an elevation
  profile along the valley with the five cities at the bottom (0:33), drone footage (0:40). Same idea as our new
  one-map hook rule, numbers on the map.
- Labels: thin white text on a thin vertical leader line; ocean names in spaced serif; small footnotes for caveats.
- Cross-sections carry the "why": the Farallon plate under North America, mountain building, a Pacific -> Sierra
  profile for the rain shadow, aquifer layers with the water level (groundwater).
- Processes on the terrain: the valley filling with water (the ancient sea and lakes) and draining, rivers drawn
  in, Central Valley Project canals in blue.
- Satellite evidence: tule fog filling the valley, the field grid from above. Archive film (gold rush), drone
  footage, Google Earth close-ups (Half Dome, Google logo visible). Infographic: "$64.7 BILLION" with almond and
  grape values beside the state outline. Chapter cards: serif title over a photo.

## Covers: both are maps, no big words
- Central Valley: 3D satellite terrain, orange 3D population spikes on the cities, three city names in black boxes,
  big "7,210,837 / Central Valley population / 2020 Census" bottom left.
- Long Island: shaded relief coloured by height (brown highs, cream lows), dark sea with a faint grid, one big green
  circle on the empty East End, a green dot "NEW YORK CITY".
- We dropped map covers on 2026-11-19 (flat painted maps, CTR ~1.9 %). These are a different kind: real relief or
  3D terrain plus one idea (a circle, or data spikes with one exact number).

## Have vs new
- Have: ASTER shaded relief over satellite (script.map_relief), 2D van Wijk flights, ring markers, choropleths,
  MODIS / Sentinel-2 / Landsat, stat cards.
- New for us: (1) cross-section profiles from elevation data (USGS 3DEP, public domain); (2) relief coloured by
  height as a map base and for covers; (3) a 3D terrain camera; (4) processes on the terrain (water rising, mine
  scars spreading, population spikes shrinking); (5) a relief/3D map cover as an A/B variant; (6) granular chapters.

## For West Virginia
- A cross-section through a southern county: a sawtooth of ridges and V-shaped hollows, the town, railroad and road
  squeezed at the bottom, flood water rising (2016), coal seams inside the ridge and the mountaintop-removal cut.
- Our own measurement from 3DEP: how much of West Virginia is flat, against Ohio or Kansas.
- Population spikes 1950 vs 2020 on the relief map (McDowell County, to verify).

## Never ours
Google Earth Studio footage (Google's terms), other people's interview clips, stock drone footage, their chapter
cards, their exact layouts or colours.

## Geography by Geoff "Why America's Massive Dead Zone Is Expanding" (J5aOTXVNZiY, 1 Dec 2026, 19:06, 1.32 M views,
## 1.14 M subscribers) - the user asked about the "MapTiler" text bottom left
- The map shots carry "(c) MapTiler (c) OpenStreetMap contributors": MapTiler's map/satellite service, usually through
  a map-animation tool (e.g. the GEOlayers plugin for After Effects). Globe-like satellite views of the US, night
  lights, highlighted regions; striped chapter cards; stock drone footage (Envato/Storyblocks); presenter on camera;
  3D layer diagrams ("2,176 YEARS").
- MapTiler licence (2026-12-13 search): the free Cloud plan is non-commercial only; video export is a commercial
  feature; free satellite data is non-commercial too. A monetised channel needs a paid plan: against our free-tier +
  commercial-licence rule unless the user decides to pay.
- What we can do ourselves, free and commercially safe, at equal or better detail in the US: NAIP aerial photos
  (USDA, public domain, 0.6-1 m), Sentinel-2 (10 m, free incl. commercial with credit), Landsat (public domain),
  USGS 3DEP elevation (public domain: relief, cross-sections, 3D terrain; pipeline/dem.py), OpenStreetMap roads,
  railroads, rivers and towns (ODbL: free incl. commercial, needs an on-screen "(c) OpenStreetMap contributors").
