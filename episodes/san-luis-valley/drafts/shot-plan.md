# San Luis Valley: shot plan for stage 2 (written 2026-12-23 05:45 TR, while the voice is being read)

Order the user asked for: text (locked, OK of 23 Dec) -> voice (recorded) -> pictures on their words -> ONE render. Anchors are phrases of the narration.
Rules in force: docs/script-rules.md and the list on top of episodes/eastern-montana/drafts/shot-plan.md (first picture clear and changed by ~4 s; nothing stands
still, quote cards drift since 23 Dec; views up to 25 degrees; relief never closer than 0.5 degrees; charts only while spoken; night map followed by a non-map
shot; lines start and end inside the frame; no picture twice; each special kind at most twice; 4-8 photos born from the map, 2-4 then-and-now, one year stamp).
Working shape: episodes/eastern-montana/shots.py + helpers.py (copied here). Pictures with names and licences: drafts/pictures.md (to be written).
NEW against Montana: never the same devices in the same order; the signature picture of this video is the EMPTY STREET PLAN.

## Data and geometry to make first (geo/ and data/; public sources only)
| Id | What | Source |
|---|---|---|
| a | Every road of Costilla County as one glowing net that draws itself (P25, short in P0 and P47) | TIGER/Line 2025 county 08023 (build/slv_tiger, 3,671 miles); as a picture layer like the rain map of Montana, or as routes: look at pipeline/maps.py first |
| b | New Jersey at true size laid over the six counties (P1) | geo/new_jersey.geojson, moved in an equal-area projection (Montana: England recipe in geo/make_extra.py) |
| c | Height profile west-east through Alamosa: San Juan Mountains - valley floor - Sangre de Cristo (P5, the bowl of cold air) | `profile` shot, USGS 3DEP |
| d | The ranch: Baca National Wildlife Refuge + the part inside the park; the national park (P16, P20, P21) | US Fish and Wildlife Service and National Park Service boundaries (public domain) |
| e | Living map of the six counties, 1920-2025 (P36 or P44, once) | geo/county_population.json |
| f | Rio Grande from the San Juans through the valley to New Mexico and Texas (P14, P47) | Natural Earth |
| g | Delaware under water, same scale beside the valley (P10) | Census + Natural Earth |
| h | Arrow over the mountains to Denver / Douglas County (P17, P22) | own, ends inside the frame |
| i | Homes and people of Costilla County: 40,000 lots, 2,423 homes, 3,679 people (P26-P27) | research.md S4, S6; numbers on the street plan, not a card |

## Places checked from the air (NAIP 2023, all clear)
- Loop streets, no houses: 37.253 N 105.503 W, span 0.045 (FIRST PICTURE; Eleventh St 37.2509,-105.5064; Arapaho Ave 37.2441,-105.5154; Sioux Ave 37.2582,-105.5244; Thirteenth St 37.2439,-105.5157)
- Grid 37.06 N 105.735 W span 0.06 | diagonal streets 37.415 N 105.655 W span 0.06 | grid with a few houses 37.49 N 105.52 W span 0.06 | Forbes' hill streets 37.355 N 105.365 W span 0.05
- To check: green circles near Center (37.75 N 106.1 W), alligator farm near Mosca, San Luis and La Vega (37.20 N 105.42 W), Crestone / Baca Grande streets (37.97 N 105.69 W), Highlands Ranch in Douglas County (39.54 N 104.97 W)

## Shots
- P0 loops from the air, slow push | "and even an Eleventh Street," the name on its street | "This valley has more" hill streets of Forbes' lots | "sold long ago, through" grid | "So why does almost" region in red
- P1 whole valley, Rio Grande draws itself | "New Jersey has nine" New Jersey laid over it (b), two numbers on the map | "That is fewer than" 1940 / 2025 on the map, Colorado grows around it
- P2 three pictures on one board: water, street, mountain ("for the water, for the land and for a mountain") | "The first piece is" snow / frost picture
- P3 winter in Alamosa (US Fish and Wildlife Service) | "On two hundred and" 226 nights on the map; "That is seventy nights" Denver 156 | P4 US map with Alaska, -33 F; year stamp 1948
- P5 height profile (c), cold air sinks on "At night the cold" | P6 Phoenix and Alamosa on one map, 7.2 and 7.4 inches; question card
- P7 alligators, "Co mosca gator farm1.jpg" and "farm2.jpg" (public domain, 1536x1024, BORN FROM THE MAP) | "One winter morning" 87 F against -18 F | P8 steam / warm pond
- P9 circles from space (Sentinel-2, then NAIP) | "Potatoes need about" 20 inches against 2-3 | potato field / harvest | P10 falling water: Delaware (g), 1.4 million | P11 farmers, dry field | P12 2031 on the map; courthouse of Alamosa
- P13 quote card with the judge's words; question card | P14 the river (f), 1938 signing year, "sixty percent" | P15 map to the ranch
- P16 ranch (d) from the map; mountains | P17 200,000 acre-feet, arrow to Denver (h); STOP AWDI as our own sticker drawing | P18 92 % ; water court | P19 1995 | P20 dunes (NPS, Documerica 1972), park boundary (d) | P21 dunes at evening | P22 Highlands Ranch from the air, arrow, 2022 | P23 question card over a potato field | P24 map to Costilla County
- P25 THE STREET PLAN draws itself (a), 3,671 miles, 1 mile a person | P26 Fort Garland, Forbes' hill streets | P27 lots against homes on the street plan (i) | P28 dry ground, water tank | P29 quote card with the FTC's words; the FTC building | P30 streets from the air THEN AND NOW (first aerial photographs?) | P31 winter dusk, single cabin | P32 pan up to the mountain
- P33 villages under La Sierra, year stamp 1844 | P34 long strips from the air (visible near San Luis: check), quote on the picture | P35 mountain, fence; "closed it with a fence" | P36 4,219 -> 3,091, living map (e) | P37 Colorado Supreme Court, 2002 | P38 the ridge, 20 miles, 5 feet against 8 | P39 question card
- P40 San Luis, People's Ditch, "No. 1" | P41 ditch, strip, snow, grass: board | P42 the three pieces come back on ONE map (water, land, mountain light up on their words): the payoff of the loop | P43 Crestone stupa / temple | P44 1970 -> 2025; ditch cleaning | P45 cranes (film if a public one exists)
- P46 valley at dusk, the three pieces go dark one after the other | P47 loops from the air again (second and last use), the river flows on into New Mexico

## State and next steps (2026-12-23 05:50 TR)
- Voice: `tools/eleven_voice.py full san-luis-valley --yes` runs (48 paragraphs); then `seams`, `listen`, commit voice/, real word times for the anchors.
- Photo lists: build/slv_pics/list.json (Wikimedia, only public domain / CC0 / CC BY, 1200 px and more; made by build/slv_pics/cats.py). Strong ones by name: "Sangre de Cristo Ranches.JPG"
  (Forbes' lots), "Abandoned house 6-mile road san luis valley (16814693105).jpg", "RANCH IN THE SAN LUIS VALLEY - NARA - 544888.jpg" and "SAN LUIS VALLEY AFTER RAIN ..." (Documerica 1972),
  "San Luis Valley and lake, with the Sierra Blanca ..." (1874), "Map of the San Luis Valley showing contours of elevation and a..." (1897), "Rio Grande Canal.JPG", "Meadow outside San Luis, Colorado - panoramio.jpg",
  "San Luis, Colorado - panoramio.jpg", "Sanchez Reservoir.JPG", "Alamosa, CO.jpg", "Rio Grande in Alamosa, Colorado.JPG", "Culebra Peak closeup.jpg", "FORT GARLAND, COLORADO - NARA - 5240xx.jpg" (1874),
  "Colorado State Highway 142 - panoramio.jpg", 135 pictures of Monte Vista refuge (cranes, winter), 42 of Alamosa refuge, 23 of Baca refuge (the ranch!), "Co mosca gator farm1/2.jpg".
- SIGNATURE PICTURE (P25): new kind "streets" for `made` film shots in pipeline/moving.py + schema.Made: the roads of a county (TIGER/Line, public domain; every road once, main roads first,
  then outward) grow as glowing lines over dark ground with a running counter of miles that stops on the real total (3,671); used for any later episode with empty subdivisions as well.
- 2026-12-23 05:45 TR: VOICE DONE (48 paragraphs, 957 s of speech, about 17 min with pauses and cards; about 6,970 credits). The text is LOCKED. `made` kind "streets" built (pipeline/moving.py, schema.Made,
  MovingOverlay unit "MILES OF ROAD"), picture stored: {"kind": "streets", "county": "08023", "view": {"lon": -105.452, "lat": 37.32, "span": 1.75}} -> counter ends on 3,671. NEXT: seams (5 joins listed by
  `eleven_voice.py seams`), then photos by hand -> drafts/pictures.md, geometry a-i, shots.py stage 2, episode_check, chart_check, one render.
- Seams: 5 small steps, fewer than Montana (8) and Salton (6), both fine -> nothing to re-read. Photo lists complete (build/slv_pics/list.json, 660 usable files): dunes 325, Monte Vista cranes 135 + 36,
  Blanca Peak 19, Rio Grande 28, Conejos 24, Center 5 ("Center, Colorado water tower and irrigation canal.JPG"), "Abandoned house monte vista (16767387006).jpg", "The low-slung Alamosa County Courthouse in Alamosa, ...",
  "Costilla County Courthouse.JPG", "Irrigation ditch north of Sanford, Colorado.JPG", "Blanca Wetlands and Blanca Peak (29279068390).jpg", "Colorado State Highway 159.JPG". NEXT: contact sheets (build/slv_pics/sheet.py), choose per sentence.
