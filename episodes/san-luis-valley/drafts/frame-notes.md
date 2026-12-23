# San Luis Valley: what the frame sheet showed (storyboard run 51239468142, 2026-12-23) and what to change before the ONE render

Motif (new): the gold net (`streets`) = what was drawn and sold; the net goes out = what is there. Use it where the words are about streets or lots, not everywhere.

| Time | Shot | Problem | Change |
|---|---|---|---|
| 0:15 | P0 GRID | pale beige, thin lines, not read at a glance | net: grid_streets.geojson (tools/streets_geo.py --seen) |
| 0:19 | P0 HILLS | the same | net: hills_streets.geojson |
| 2:54 | P8 canal in Center | caption "Center, in the middle of the valley" was already at 1:00 | "An irrigation canal in Center" |
| 3:36 | P10 Delaware step | red "-1.4 MILLION" and blue "DELAWARE" side by side, touching | clear=True on that step, DELAWARE right of the shape |
| 4:04 | P12 map | Alamosa outside the frame: the courthouse photo is not born from the map | view centre lat 37.62 |
| 5:35 | P16 "That sounded harmless" | beige aerial, says nothing | photograph (San Luis Creek / refuge water) |
| 5:54 | P17 | "AS MUCH" printed twice, over each other | same place (-106.14, 37.77) in both steps |
| 8:22 | P26 "It began in the" | beige aerial | net grows while "cut into lots" is said |
| 8:34 | P26 Forbes "almost 8,000 lots" | beige aerial | net on the hills (-105.345, 37.385) |
| 8:51 | P27 "other companies" | beige aerial | photograph |
| 9:07 | P28 "What did not come" | beige aerial | photograph, or keep only the close step |
| 9:31 | P29 "Three companies" 70 % | beige aerial | county on the relief map with 70 %, other view than 8:54 |
| 9:44 | P30 "nobody erased the streets" | beige, brown circles | net over a dense part (view 0.12-0.17) |
| 9:54 | P30 "Five acres cost" | beige | a five-acre square drawn to scale (142 m), "5 ACRES", price callout |
| 10:03 | P31 800 people | beige, no house to see | photograph of a home out there |
| 10:27 | P32 "After all this" | beige | photograph |

| 13:51 | P41 "That little ditch also answers" | dull green-brown aerial, second one of the same town in 10 s | photograph, or stay on the ditch picture |
| 14:05 | P41 "never find on a lot in the desert" | beige | net (a lot in the desert), or a photograph of an empty lot |
| 14:32 | P42 | check the names: "THE LAND" may be printed twice | look at the big frame (storyboard_17) |
| 16:03 | P47 "The next time you see an ad" | beige | net: the opening comes back (callback) |

All ten sheets looked at (0:00-16:21). Everything not in the table is right: places, names, charts, living map, cards.
Order of work: table -> validate.py + build_script -> `naip_store.py --collect` (new views) -> `run.py names` -> commit + push -> ONE full render.

## Decisions (2026-12-23, 07:40 TR)
DONE in shots.py: P8 caption, P10 Delaware (clear), P12 frame + callouts at lat 37.90, P17 "AS MUCH" in one place. P42 was right (THE LAND + THE MOUNTAIN).
Net (gold, `streets`), four times after the opening: P0 one wide grid for "the plots along ... most of the buyers never came" (net goes out on "never came", HILLS shot dropped);
P26 Forbes "almost 8,000 lots"; P30 "nobody erased the streets" (wide, dense); P47 "The next time you see an ad" (callback).
Relief instead of beige: P29 (70 %, 7,600 buyers) on the county. Square of 5 acres to scale: P30 "Five acres cost around".
Photographs wanted (PD / CC0 / CC BY, 1920 px): P16 "That sounded harmless", P26 "It began in the sixties" (old ranch), P27 "other companies were selling the same dream" (land for sale sign?),
P28 "What did not come with the five acres was water" (dry ground), P31 800 people (home without a power line), P32 "After all this", P41 "That little ditch", P41 "a lot in the desert".

## Final choices (07:45 TR), in work
- P16 "That sounded harmless": photo smith_res (Blanca Peak over blue water: hints at the water he wanted).
- P26: first shot = hills net ("cut the desert into small pieces"); then the relief map with two steps, "ALMOST 8,000 LOTS" on the second; the separate Forbes aerial goes.
- P27 "the same dream": photo valley1972 (rainbow over a ranch, San Luis Valley, May 1972, NARA; unfade).
- P28: photo sage (sagebrush, Baca refuge) for "What did not come..."; "You had bought a square on a map" = the five-acre square on the aerial, "5 ACRES".
- P30 price: stat card "$6,000-10,000". P31 800 people: aerial (-105.655, 37.415) where homes on the lots are seen, callout stays.
- P32: photo pinon (dry land above the Rio Grande's canyon). P40 "NO. 1": relief map that widens on "Everyone who came later".
- P41 "That little ditch": aerial (-105.448, 37.2005, 0.080) with the People's Ditch drawn in blue (USGS NHD, public domain; geo/lines.json "ditch"); aspens photo on "and the mountain also".
- Not used: the 1972-73 land-for-sale signs from Oregon and Florida (they name real sellers; must not stand beside the fraud verdict).

Changed again (07:50): P26 first = photo landsale72 (a LAND FOR SALE sign in the empty desert near Blythe, California, May 1972, NARA 549039; no seller's name, phone number cropped away), Forbes aerial with the hills net stays.
P30: stat card for the price, then photo sunflowers (Crestone Peaks, dunes) on "somebody who sees the picture".
P31 "at least eight hundred people ... without a power line": night-lights map, Costilla County dark beside Alamosa (then a photo). No pale aerial view without a net, a line or a square is left (naip_store --collect prints PALE).
