# Michigan (upper-peninsula-2): every shot looked at on 25 December 2026 (stills of run 51807167710; times of that run)

Wrong or misleading (must be mended before the full render)
- [x] 2:54 c03p01s02 "Douglass Houghton, state geologist" shows a STEAMER of that name -> portrait `File:Douglass houghton from bentley.jpg` (1398x1646, public domain)
- [x] 5:44 c03p14s01 same photograph as 4:21 (Tamarack mine), old picture with the year chip "1968" -> another picture (Calumet today), no chip
- [x] 9:39 c04p11s02 "The Tilden mine today" shows the town of Ishpeming; the pit lies at the lower right -> move the view (about -87.61, 46.45), look at it
- [x] 11:04 c05p06s01 question "A 32-foot winter" over a Marquette lighthouse without snow, the question box covers the building -> a snow picture
- [x] 17:42 c08p04s01 thin strip, caption "around 1900" and chip "1910" -> crop to 16:9 or another picture, one date
- [x] 7:21 c04p03s02 Soo Locks: the locator shows ONTARIO -> centre of the view into Michigan
- [x] 4:49 c03p10s02 handwriting in the photograph says 74 dead, we say 73 -> crop the writing away

Poor pictures
- [x] 7:49 c04p05s02 and 16:47 c08p01s03 Gary postcard looks like two torn strips -> another free picture of Gary's steel works
- [x] 12:16 c05p11s01 thin strip on grey -> an ice picture (Coast Guard icebreaker), the text speaks of the frozen road
- [x] 10:26 c05p03s01 the backdrop shows the scan's colour bar -> media/winter.jpg
- [x] close satellite pictures are dark green with a grey-purple lake (2:33, 5:54, 8:45, 8:56, 10:31) -> bright look for them too, one fixed curve (no steps between layers)

Words on pictures
- [x] 4:34 c03p09s01 caption across the ship's decks -> framed print; 14:10 c06p08s01 and 17:03 c08p01s06 "Ironwood" over the traffic light -> framed print
- [x] chapter titles over the outlined region: 6:33 (c04p01s01), 14:15 (c07p01s01), 16:36 (c08p01s01) -> move the view
- [x] 2:36 c02p08s01 COPPER HARBOR beside the locator window -> move the view a little north
- [x] plain dark number cards: give the fitting ones a backdrop picture

## Chosen pictures (all public domain, looked at in the contact sheets aday1-3; helpers build/sayfa.py, klasor.py, tamad.py)
- 2:54 c03p01s02 `Douglass houghton from bentley.jpg`
- 5:44 c03p14s01 `Copper Country Trail - Calumet & Hecla Warehouse Number 1 - NARA - 7717778.jpg` (the company's own house), no year chip
- 7:49 c04p05s02 `Baseballspieler vor einem Stahlwerk in Cleveland 07-1973.jpg` "Cleveland, July 1973", full screen
- 8:45 c04p08s03 `Diamond Match is America's oldest operating match company...` (read its description first) instead of the satellite picture
- 10:20 c05p02s02 backdrop `Churches of Oak and Seventh Streets (...)` (Calumet in snow)
- 10:31 c05p03s02 map short, then `Copper Country Trail - Snow Chart - NARA - 7717791.jpg` (the sign itself)
- 11:04 c05p06s01 `Copper Country Limited (24173081762).jpg` "Calumet, January 1967", framed, question at the side
- 12:16 c05p11s01 `ICE BREAKER DVIDS1076399.jpg` at "for months every year," (St. Marys River, January 2004); before it Marquette's harbour cropped to 16:9
- 16:47 c08p01s03 `STEEL PLANT. (FROM THE SITES EXHIBITION...` (Gary 1973; read the description), photo_unfade
- 17:03 c08p01s06 `Historic Walking Tour of Downtown Calumet with a Ranger (...)`
- 17:42 c08p04s01 `Beside Calumet's Michigan House ...` (old house and horse sledge laid over today's snowy street)
- backdrops for number cards: 5:29 `Quincy 2 Shaft-Rockhouse Interior (...)`, 14:58 a K.I. Sawyer bomber, 16:09 the Michigan capitol, 9:29 forest, 12:36 ferry, 15:51 Pictured Rocks, 14:03 Marquette
- words of number cards and charts must be gone BEFORE the next picture fades in (pipeline, not only this episode)

All points above are in build_script.py (evening of 25 Dec), checked by episode_check. Also new: words of number cards and charts come after the card
covers the shot before it and are gone before the next one fades in (components/CardDrift.tsx, CardWords); close satellite pictures in daylight
(gibs.daylight); long holds split with pictures of the Library of Congress and the National Park Service. Next: stills run with these changes,
look at every shot again, then the full render.

## Second look (stills of run 51815000446, 20:10): much better; still to mend
- [x] aerial photographs (NAIP) too blue: 5:48, 6:53, 8:56, 9:40, 10:31, 14:49 -> no water painting there, less blue in the woods
- [x] Sentinel-2 lake in two colours at 2:33 -> paint water by the WorldCover water mask
- [x] wide maps still dark satellite: 1:47, 1:58, 12:29, 15:53 -> relief up to ~27 degrees or views of 21.6
- [x] quiet region names under labels: 3:24, 6:33 (`:quiet`); 6:33 region touches the chapter title; 9:57 title over the peninsula; 2:44 long caption
- [x] 5:44 year chip "1968" on today's warehouse; 7:04 cut lettering at the postcard's foot; 7:27 locator shows Canada
- [x] captions on the picture: 12:18 (mast), 14:46, 17:03, 17:26, 17:42 -> framed or shorter; 16:47 purple -> photo_unfade
- [x] question card and tags must be gone before the next shot fades in (2:32, 16:35) -> renderer

## Third look (stills of run 51822536694, 20:57): mended
- [x] water of close pictures one even blue by the water map (Fayette 8:16, Mackinac Bridge 13:28 with a green rim, Houghton canal), pits keep their turquoise
- [x] woods of aerial photographs without the blue haze also where it was strong (Seney 8:56, Negaunee 6:53, White Pine 5:50)
- [x] satellite days keep their own summer colour (no pull to the year's brown median), one light per map
- [x] 4:21 year chip off, 4:58 funeral card without its border and handwriting, 5:20 one marker, 5:29 shaft house behind 9,300 FEET, 6:28 quiet name, 12:29 both halves right of the title

## Fourth look (stills of run 51826112055, 21:24, all 17 sheets): one fault, mended
- [x] 8:55 the swamp at Seney pale turquoise: the summer of 2025 lies under haze there; sentinel.clear_mosaic takes the summer before by itself (2 August 2024)
- [x] 0:38 the chapter's title lay on Ohio: the camera now starts beside the title (maps.beside_title)
- everything else good: even blue water, no blue woods, single markers, captions under the frames, words gone before the next picture
