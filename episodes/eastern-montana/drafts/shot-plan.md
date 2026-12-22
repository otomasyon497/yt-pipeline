# Eastern Montana: shot plan for stage 2 (written 2026-12-22 16:15 TR, after the voice)

Order the user asked for: text (locked) -> voice (recorded, 17:39) -> pictures on their words -> ONE render. Anchors are phrases of the narration.
Rules in force: first picture clear and changed by ~4 s; nothing stands still; views up to 25 degrees; relief never closer than 0.5 degrees; a chart
starts on its words and reveals its points while they are spoken; night map followed by a non-map shot; lines start and end inside the frame; a
picture of another year or place says so in its caption; no picture twice; each new kind at most twice, 25 s apart; 4-8 photos born from the map, 2-4
then-and-now, one year stamp. Picture names and licences: pictures.md. Working shape: episodes/salton-sea/shots.py.

## Data and geometry to make first (geo/ and data/; public sources only)
| Id | What | Source |
|---|---|---|
| a | England laid over the region (P0) | Natural Earth map units (public domain) |
| b | Michigan Stadium from the air, 107,601 seats (P1), about -83.7487, 42.2658 | NAIP through naip.py |
| c | Rain map: yearly rain and snow in 5 classes (P3) | NOAA nClimGrid 1991-2020 normals; look first whether an older episode made one (eastern-oregon) |
| d | Yearly rain 1905-1925, north-east + south-east Montana (P5, P44) | NOAA nClimDiv, Montana divisions 6 and 7. If the years do not show wet 1909-1917, no chart |
| e | 160 and 320 acres on a real field (P5); 30 homesteads that become one ranch (P24); the ranch of 9,770 acres over Manhattan (P23) | own squares, true size |
| f | Hi-Line to Havre (P6); Milwaukee Road through Ingomar (P26) | rail lines of the U.S. DOT (NTAD); the dead line through its station towns |
| g | 4.5 hours of driving from Glasgow (P29) | OSRM travel times on a grid -> outline |
| h | 42 schools under 20 pupils (P30) | NCES 2023, latitude and longitude |
| i | Road Jordan-Circle, 66 miles (P31) | OSRM route |
| k | Yellowstone laid beside American Prairie (P33) | National Park Service boundary |

## Shots
- P0 photo: abandoned house under a big sky (Bowdoin / Abandoned Farmstead, check the place) | "and the map led it" map, pin Glasgow | "in a region bigger"
  England over the region (a) | "But a hundred years" film 1936, land poster (912 s) | "So why does almost" region in red
- P1 Montana, right side lit, 91,702 people | "would fit into a" stadium (b) | "It has fewer people" two numbers: region 121,265 -> 91,702, the rest 427,624 -> 1,052,992
- P2 Crow tipi village c. 1898 ("the people who refused") | "But the first reason" STORM loop (assets/made/storm_46.60_-106.50_be44c6c2)
- P3 rain map (c), Rockies wet, plains dry | "Glasgow gets about thirteen" 13.4 against 36.6 inches (Des Moines), two numbers on the map
- P4 grass (Dry Arm) | "with buffalo on it" NATURE FILM, bison | "By the early 1880s" three reservations | "At Wolf Point, by" pin, 300+
- P5 rain chart (d) | "In that first wet" 160 -> 320 acres on a field (e) | "The railroads had empty" poster | "They gave prizes for" film 1936, wheat (468 s)
- P6 Hi-Line to Havre, 250 families (f) | "all together an area" the six states filled in | "They built shacks from" homestead photo | question card "Would you have stepped"
- P7 14 counties appear, 1913-1920 | "In 1913, more than" Fort Peck Reservation in gold
- P8 plough / tractor film | "Then, in the spring" poster of 1917 (Food Administration) | end on dry ground
- P9 HABS homestead, BORN FROM THE MAP | "The drought began in" north turns red, then all | "Then came 1919" year stamp, 25 -> 2.4 bushels
- P9b film 1936, buried farm (1273 s) | "Prairie fires burned" fire photo (say what it is) | "One homesteader, William" print of an empty farm
- P10 214 banks closed | "Eleven thousand farms" film 1936, cars leaving (1379 s) | "When the census counted" Montana -2 %, neighbours +3, +16, +5, +9 (Census 1920, 1930)
- P11 Cameron's pictures on a board | P12 Terry THEN AND NOW, Prairie County 3,941 -> 1,112, median age 57.8 | P13 question over the empty house
- P14 82,000 came, 70,000 left | "And yet, twice more" map to the dam and the base
- P15 dam from the air | "and the water behind" whole lake, 134 miles | "In 1933, in the" OLD MAP TO TODAY, 1914 -> 2021 | "By the summer of" film c. 1937 or NARA air photo 1936, 10,546 against 11,181
- P16 NARA air photo of the camps, 16 Feb 1935 | "That November, a photograph" the spillway (never the LIFE cover) | P17 before / after the slide, 1938; "Eight of them died" 8 and 6
- P18 lake at rest | P19 B-52 (US Air Force) and the base from the air; arrow north | P20 St. Marie from the air: 1,225 homes, $424 each | P21 closer: rows of empty houses, 489
- P22 cattle and rider, then Garfield County
- P23 ranch over Manhattan (e) | P24 thirty squares, then one (e); cattle | P25 Garfield + Delaware + Rhode Island; 61 cattle a person; "Its most famous" T. rex, pin north of Jordan
- P26 Milwaukee Road, Ingomar | P27 the line goes dark west of Miles City; Ingomar's bank | P28 school, hospital
- P29 pin and shape of 4.5 hours (g); Scobey, Wolf Point | P30 Jordan; "Across the eighteen counties," 42 dots appear (h)
- P31 Terry in snow | "Three of these eighteen" three counties red | "And in January 2026" Jordan; road to Circle, 66 miles (i); question card
- P31b flight Glasgow-Billings, $2.86 million, 13 a day | P32 night map, then bison
- P33 American Prairie: Phillips County, 603,657 acres; Yellowstone beside it (k) | P34 cattle, the sign's words as text | P35 May, September, December on the map | P36 cattle, bison, question card | P37 map without colors
- P38 LIVING MAP 1930-2025 | P38b Big Horn, Rosebud; Colstrip YEARS (12 of the 20 years); three counties +18 %, fifteen -37 %
- P39 Crow, 1,674 -> 11,000 | P40 way home from Oklahoma 1878, line drawn as it is told | P41 coal 1973 (Documerica), school wall, 11-0, 99 % | P42 Fort Peck 1913 -> 1975, bison of 2019 | P42b Crow map of 1921 | P43 three reservations glow, names on their words
- P44 the wet years again (short), one ranch, bank / train / hospital in three cuts | P45 Cameron, America at night, last picture: the homestead

## Recipes for a-k (2026-12-22 17:25 TR; to be written as geo/make_extra.py, using write() of geo/make_regions.py)
- England, Yellowstone: true size. Project with an equal-area projection centred on the shape itself, read the same metres in one centred on Montana, back to
  longitude and latitude (translate() in EPSG:5070 is only good inside the US).
- Homesteads: real survey squares, not drawn ones. BLM PLSS sections (gis.blm.gov, Cadastral/BLM_Natl_PLSS_CadNSDI, layer 2 = section). One section = 640
  acres = two homesteads of 320. 5 x 3 sections in Garfield County = 30 homesteads (9,600 acres; the average ranch has 9,770). 160 -> 320 acres: a quarter
  and a half of one section of wheat land near Scobey.
- Ranch over Manhattan: a square of 9,770 acres = 6.288 km a side, centred on the island.
- 4.5 hours: OSRM's demo speeds are far too slow out here (Billings 6.15 h for 277 miles), so take ROAD DISTANCE up to 270 miles (4.5 h at 60 mph): Great
  Falls 271 and Billings 277 lie just outside, Regina in Canada (231) inside: the narration says "no American city".
- 42 schools: Urban Institute API, schools/ccd/directory/2023/?fips=30 (latitude, longitude, enrollment < 20, public, the 18 counties), small discs in one file.
- Rail: FRA/NTAD North American Rail Network lines (ArcGIS service): Hi-Line = BNSF through Glasgow to Havre; the Milwaukee Road may be there as abandoned.
- Six states of P6: union of the counties 25, 50, 33, 24, 10, 44 in cb_2023_us_county_5m.
- Rain chart: data/climdiv.py (years 1905-1920, normal 13.6). Rain map: a new shared map layer "rain" (like "night") from NOAA 1991-2020 station normals.
- Cheyenne way home, 1878: Darlington/Fort Reno 35.57,-98.0; Ogallala 41.13,-101.72; Fort Robinson 42.67,-103.47 (Morning Star); Fort Keogh 46.38,-105.89 (Little Wolf).
