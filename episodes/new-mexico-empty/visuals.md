# New Mexico: visual inventory (round 1, 2026-12-11)

Licences: PD / CC0 / CC BY / "no restrictions" only (pipeline/commons.py rule). NOT CC BY-SA, NOT NC, no Getty/AP.
Size rule: long side >= 1,400 px (sizes below are the Commons originals, checked with the Commons API on 2026-12-11).
Searches: `tools/find_media.py` into build/media/nm/<subject>/ (65 queries; candidates.md + sheet.jpg in each folder),
then every Commons title re-checked with the API for size and licence (528 files >= 1,400 px) plus category sweeps
(White Sands, Chaco, Lea/Eddy County, Rio Grande, Clovis, Elephant Butte). Nothing is downloaded into the episode yet.
Avoid (user rejections): false-colour satellite scenes (MODIS burn scars, so `Burn Scar in New Mexico (MODIS 2022-05-23)`
and the other MODIS fire images are NOT listed), small or faint drawings, HABS/HAER drawing sheets (HABS/HAER *photographs*
are fine; the La Cienega acequia HAER sheets and the Acoma HABS sheets are rejected), tintypes and grim small portraits,
census enumeration-district maps and other unreadable scans.
Not yet used elsewhere in the channel for the same meaning: check the Texas and Oklahoma episodes before reusing any
Lee/Collier/Rothstein frame; no Texas/Oklahoma picture is repeated below.
Library of Congress web search returns 403 from this machine (as in the Oklahoma round): LOC items are listed only through
their Commons copies. Several LOC/NARA files exist on Commons as .tif only: convert, or fetch the archive JPG.

## Satellite views to make (Sentinel-2 true colour, summer unless noted; label only what is seen)

| View | lon, lat | What it must show | Best date idea |
|---|---|---|---|
| Elephant Butte, full vs nearly empty | -107.19, 33.15 (reservoir, ~40 km long) | white "bathtub ring" and exposed lake floor vs a full lake; the dam at the south end | full: Jun 2019 or Jul 2023 (after the wet 2023 melt); low: Sep-Oct 2022 or Sep 2025. Wipe pair, same crop |
| Green Rio Grande ribbon through Albuquerque | -106.65, 35.08 | the bosque as a thin green line in brown desert, the city grid, the Sandias on the east | late Jun or early Jul (cottonwoods in leaf), also an Oct frame for gold |
| Rio Grande dry reach | -106.66, 34.95 (south of Albuquerque, Isleta to Belen) | the river bed turning pale/sand in July 2022 | mid-Jul 2022 vs mid-Jul 2019 |
| Trinity Site | -106.4752, 33.6773 | the pale blast-area circle in the Jornada plain, the McDonald Ranch to the SW, nothing else for kilometres | clear summer day; wide shot (50 km) then close (3 km) |
| Jornada del Muerto | -106.8, 33.4 | 90 mi of flat basin between the river and the mountains; I-25 and the river on its west side | Sep, low sun |
| Santa Fe | -105.94, 35.69 | the old plaza grid, the Sangre de Cristo foothills, the "empty" land around | autumn |
| Los Alamos mesas | -106.30, 35.88 | finger mesas cut by canyons, townsite on one mesa, the Valles Caldera to the west | early autumn |
| Permian well-pad grid, Lea County | -103.6, 32.3 (e.g. south-west of Hobbs; find the densest area on imagery) | a regular grid of tiny square well pads and caliche roads on flat rangeland; the "rich ground" shot | any summer; add a 2010 Landsat/Sentinel pair if a true-colour early scene is clear |
| Hermits Peak / Calf Canyon burn area, TRUE colour only | -105.4, 35.75 | dark burned slopes vs green unburned forest, Hermits Peak, the Gallinas canyon | Sentinel-2 true colour late Jun 2022 (no smoke) vs Jun 2021. Never the false-colour version |
| Center pivots and dairies near Clovis | -103.2, 34.4 | green circles, dairy lagoons, Cannon AFB runway to the west | Jul; for the PFAS beat |
| Santa Teresa (data campus) | -106.68, 31.85 | the border-edge industrial flats, desert around, the Franklin Mountains and El Paso to the south | latest clear scene |
| White Sands and the missile range | -106.3, 32.9 | white dunes, the dark lava flows, the long basin, no towns | summer |
| Catron County | -108.4, 33.9 | huge mountain forest with one thin road (US 60) and tiny Reserve | summer |

## Data maps to draw (geo/make_regions.py style)

1. Population dot map of New Mexico, one dot per ~250 people (Census 2020 blocks / county 2025 estimate): a bead chain
   along the Rio Grande plus pockets at Farmington, Las Cruces, Hobbs and Clovis; everything else empty (N5, N16, N17).
2. Land ownership by agency (PAD-US / BLM SMA): federal (BLM, USFS, DoD, NPS, DOE), state trust, tribal, private. Four colours;
   big federal blocks (WSMR, Gila, Carson, Santa Fe NF), tribal blocks (Navajo, Jicarilla, Mescalero), small private fields.
3. Rio Grande corridor counties (Bernalillo, Sandoval, Santa Fe, Valencia, Doña Ana...) highlighted vs the rest: share of the
   state's people living within the river counties.
4. Camino Real de Tierra Adentro, Mexico City -> Zacatecas -> Chihuahua -> El Paso -> the Jornada del Muerto -> Santa Fe, with
   1598 Oñate, Robledo's death, the Jornada, and the 1,600-mile scale bar (N30, N35). Santa Fe Trail (1821) as a second line.
5. Land grants: Spanish/Mexican grants drawn as outlines on the state (about 295 grants), with the Maxwell Grant (1.7 million acres
   claimed), the Sangre de Cristo Grant, the Tierra Amarilla grant, Catron's holdings as a shaded group; before/after 1848-1904
   (use the DPLA Sangre de Cristo map as a source, redraw in our style).
6. Territory of 1850 (Texas boundary dispute, Gadsden 1853, Arizona split 1863) vs the state of 1912 at a glance; 62 years as a
   territory as a timeline bar next to the other 47 states' waits.
7. Trinity and downwind: blast point, McDonald Ranch, Carrizozo, Tularosa, Ruidoso, Socorro, Alamogordo; the fallout plume
   direction (NE) and the distance rings (RECA, N-fact for downwinders); Los Alamos 100 mi to the north.
8. County population change 2020-2025 (choropleth): Catron, Harding, Mora, De Baca, Hidalgo down; Sandoval, Doña Ana, Lea, Eddy up
   (N126, N127).
9. Elephant Butte storage chart (percent full by year, 1990-2026), with the 2022 low and the 2023 recovery; and the Rio Grande
   flow at Albuquerque (USGS gauge) with the July 2022 zero.
10. Size comparison: Catron County vs Hawaii, Harding County vs Delaware at true scale (cold open, N16-N17).
11. Oil: monthly crude output 2010-2025 (65.6 to 805 million barrels), Lea + Eddy share of the total, with the severance tax
    line (N119-N121).

## Real pictures by reason (Commons titles exact; size = original px; licence)

### 1. One thin river in a high, dry land (N22, N12, N10, N27, N107)
- Gorge and river: `File:Rio Grande Gorge Bridge with big horn sheep.jpg` 4608x3456, CC0; `File:Rio Grande Gorge Bridge, Taos, New Mexico.jpg`
  4620x3346, CC BY 4.0; `File:Rio Grande Gorge and Sangre de Cristos.jpg` 2816x2112, CC BY 2.0 (the river cut into a flat dry plateau).
- The bosque in the city: `File:Rio Grande River Trail Albuquerque NM 2023-10-16 16-22-34 1.jpg` 8256x5504, CC BY 4.0; `File:Corrales Sunset (38062677036).jpg`
  7360x4912, CC BY 2.0; `File:Rio Grande River at Truth or Consequences NM.jpg` 3264x2448, CC0.
- Moving river clip: `File:Rio Grande River at Pilar, New Mexico August 2022.webm` 1920x1080, CC BY 3.0 (check it is the same summer the river dried in Albuquerque: the contrast).
- Elephant Butte low: `File:Elephant Butte reservoir showing bathtub ring, December 2017.jpg` 2816x2112, CC BY 2.0 (the clearest "ring");
  `File:Elephant Butte Reservoir (48046893151).jpg` 6000x4000, CC BY 2.0 and `(48046975187)` 6000x3392 (May 2018 set); the dam: `File:Elephant Butte Dam LCCN2014701639.jpg`
  5747x4129, PD; construction `File:Elephant Butte Dam in New Mexico, 1916.jpg` 2074x1230, no restrictions.
- Jornada del Muerto, the empty plain (Robledo, Gruber; N10, N12): `File:Jornada del Muerto Plain - Flickr - aspidoscelis (3).jpg` 3600x2400, CC0 (10 near-identical frames; pick one or two with road/horizon).
- Ditches and water as life (acequias): `File:La Canova Acequia North.jpg` 2592x3888, PD; `File:La Canova Acequia New Mexico.jpg` 1611x1428, PD;
  FSA Lee/Collier frames of villages that depend on the ditch: `File:Washing along the irrigation ditch, Chamisal, New Mexico LCCN2017742770.tif` 4327x3032, PD;
  Collier's Trampas: `File:Trampas. New Mexico. The wife and daughter of Juan Lopez, the majordomo (mayor), doing the family washing. Water is precious; ...` (full title on Commons; large, PD).
- Gap: no free photo of the dry river bed in Albuquerque in July 2022 and none of Albuquerque rainfall; carry with the Sentinel-2 pair and the USGS gauge chart. AP/Getty/Albuquerque Journal pictures exist but are not free.

### 2. The end of a 1,600-mile road (N30, N35, N36, N39, N42)
- The trail itself (NPS, PD, mostly 5760x3840): `File:El Camino Real de Tierra Adentro NHT (9442764795).jpg`, `(9445536658)`, `(9445542162)`, `(9445549312)`, `(9445703062)` (portrait 3840x5760);
  `File:El Camino Real de Tierra Adentro National Historic Trail (46326935275).jpg` 7200x5400; `File:El Camino Real de Tierra Adentro National Historic Trail, New Mexico (36695139496).jpg` 3291x2131.
- Missions at the end of the road: `File:Pecos Mission Church Ruins.jpg` 4032x3024, CC0; `File:Salinas Pueblo Missions National Monument, New Mexico (32d1139a-a705-4417-97b8-37050d23601a).jpg` 1680x1120, PD
  (just above the limit; the Gran Quivira NPS frames beside it are larger, check sizes); Pecos: `File:Views at Pecos National Historical Park, New Mexico (00bfed11-2a70-4bc7-92e4-a34a73c92b99).jpg` 3072x2048, PD.
- The people the road met: `File:Acoma Sky City,Oct.06,2009 B.jpg` 5616x3744, CC BY 2.0; `File:Street view of the pueblo of Acoma, 1886 (CHS-4534).jpg` 5123x3976, PD (a real 1886 street, readable);
  `File:Taos Pueblo (33890581268).jpg` 5616x3744, CC BY 2.0.
- Pueblo Revolt 1680: `File:Loren Mozley Pueblo Revolt 1680 installed 1936 ABQ NM.jpg` 4845x1469, PD (a WPA-era mural; wide, bright, readable; crop to its centre or pan across).
- The end-of-road capital: `File:The Palace of the Governors at the Plaza in Santa Fe, NM (5f2409da-dba5-4060-ab49-47b36ce7753b).JPG` 2272x1704, PD (NPS).
- Genízaro village: `File:Abiquiú (9109682979).jpg` 4752x3168, CC BY 2.0; `File:2-27-2014 Overlooking Abiquiú on 2-27-2014 - 007.jpg` 3888x2592, CC BY 2.0. High Road village for the Hispano frontier: `File:El Santuario de Chimayó (33401363320).jpg` 4288x2848, CC BY 2.0.
- Comanche raids (N38-N39): `File:Comanche Feats of Horsemanship-George Catlin.jpg` 1400x1155 (at the limit, PD; check the painting reads clearly); better `File:War on the Plains Comanche vs Osage by George Catlin 1834.png` 2048x1352, PD.
- Gap: no free photo of the Camino Real caravan era, of Oñate, Robledo's grave or of a genízaro (the 1749 Abiquiú family list is a document, not readable). Use the map and the NPS trail frames.

### 3. Land taken twice (N55-N70: grants, Court of Private Land Claims, Catron and the Ring, Maxwell, Tierra Amarilla 1967)
- Catron: `File:CATRON, THOMAS BENTON. DELEGATE FROM NEW MEXICO, 1885-1897; SENATOR, 1912-1917. WALKING LCCN2016864451.jpg` 7651x10284, PD (a standing outdoor photo, the friendliest of the set);
  `File:T.B. Catron LCCN2014687553.jpg` 4129x5722, PD; the bearded studio portrait `File:CATRON, T.B. SENATOR LCCN2016858197 (cropped).jpg` 3098x4133, PD (formal; use at most once).
- Maxwell Grant (Cimarron/Rayado, NPS/Philmont, PD): `File:Lucien B. Maxwell House in Cimarron, NM (dc593b586ffe40e6b56c70c9a0f25747).JPG` 1728x1152 (just above limit);
  `File:The grounds at Lucien Maxwell House in Rayado, NM (bad15c0d2aea49359097369f3b26ec48).JPG` 4224x2376; `File:Old Jail in Cimarron, NM (88128fe51e274787856706dab09598f5).JPG` 3568x2376;
  `File:St. James Hotel in Cimarron, NM (38592df46522437b996453d55b241784).JPG` 1728x1152 (the hotel where the Santa Fe Ring's feuds ended in shootings; check N-fact before using that line).
- Tierra Amarilla 1967: `File:Reies Tijerina 1972.jpg` 2040x1392, PD; `File:Reies Tijerina 1968.jpg` 1515x2273, PD (portrait, not grim); `File:Two of the most forceful personalities in the militant Mexican American movement 1968.jpg`
  2226x2043, PD (Tijerina with Corky Gonzales, a march photo: check the caption before use); the land itself: `File:LAGUNAS CABALLO OR HORSE LAKE, 14 MILES NORTHWEST FROM TIERRA AMARILLA, NEW MEXICO - NARA - 524051.jpg`
  3000x~1800, PD (an old survey photo of the grant lands; check the date and that it reads as landscape, not as a document).
- Land-grant people today: `File:Deb Haaland visiting land grants in New Mexico 01.jpg` 4032x3024, PD (Interior Dept., 2021; shows commons land and community leaders).
- The grant villages: `File:Truchas (31363590488).jpg` 6000x4000, CC BY 2.0; `File:La Cueva, Mora County, New Mexico.JPG` 5492x3610, CC BY 4.0; `File:Mora, New Mexico.JPG` 5061x3480, CC BY 4.0.
- Conquest of 1846: `File:Kearny-Las-Vegas-Aug-1846-engraving-1882.jpg` 1856x3209, PD (engraving, large figures; Kearny reading the proclamation on the Las Vegas plaza roof); `File:Kearny Proclamation.JPG` 2736x3648 is a document: skip.
- Maps: `File:Map of the Sangre de Cristo Grant in Colorado and New Mexico - DPLA - 1e4141d556533248d11cd8c88b5a9f57.jpg` 6502x9000, PD (redraw rather than show; labels small).
- Gap: no free photo of the Court of Private Land Claims, of the 1967 courthouse raid, of the Maxwell Grant sale or of the Santa Fe Ring; the 1967 raid and the Court go on cards and the grant map.

### 4. 62 years as a territory (N75-N90: 1850-1912, statehood fights)
- `File:TAFT, WILLIAM HOWARD. SIGNING NEW MEXICO STATEHOOD BILL LCCN2016861538.jpg` 10109x8062, PD (the 1912 signing: the finish line; also `...LCCN2016861539.jpg`, 10110x8037; do not use both as separate meanings).
- Territorial town, Las Vegas NM: `File:Las Vegas NM - Plaza Hotel.jpg` 3072x2304, CC BY 2.0; `File:Mid-day traffic in Las Vegas, NM (0f90231b3d964640a8c5c1158f10d0d2).JPG` 2816x1880, PD.
- Territorial Santa Fe: the Palace of the Governors (listed in reason 2: use it here only if not used there); `File:The Plaza Obelisk in Santa Fe, NM (7bad75be-8469-43fb-a3a0-f2a190ea5d9a).JPG` 2272x1704, PD (the obelisk to Union soldiers and "Indians killed" of the territorial wars).
- Army posts of the territory: `File:Fort Union National Monument FTUN1616.jpg` 3072x2048, PD (NPS); `File:Fort Union National Monument landscape.JPG` 4000x2672, CC BY 3.0;
  `File:Ruins of Fort Craig Historic Site in Socorro County, NM (3603ebcc-cf84-4d61-bdc0-d34b009a321b).JPG` 3024x4032, PD (BLM); `File:Foundations and walls at Fort Craig Historic Site in Socorro County, NM (fe3ad60f-3b6f-4d69-a7a9-5e5c65a2dcb6).JPG` 4032x3024, PD.
- Santa Fe Trail traffic that built the territory: `File:Ruts and swales along the Santa Fe Trail in Tiptonville, NM (2) (36a37bc3a9e542b2909e568a080e59d4).JPG` 4032x3024 (PD, BLM/NPS); `File:Tecolote Ranch ruts by bluff, with pines, in New Mexico (217cef7980c24da790245568e4e92b43).JPG` 2816x1880, PD.
- Lincoln County War town: `File:Billy the Kid Trail - Historic Brick House in Lincoln - NARA - 7717377.jpg` 2924x1940, PD (do NOT use the Billy the Kid tintype: rejected in the Texas video).
- Statehood-era university: `File:Hodgin Hall (University of New Mexico), 1904.jpg` 2496x1502, no restrictions.
- Ghost-town texture of the old territory: `File:Shakespeare, New Mexico from SE 3.JPG` 2560x1371, CC0.
- Gap: no free photo of Albuquerque or Santa Fe on statehood day, of Albert Fall or Miguel Otero, or of the 1910 constitutional convention.

### 5. Land nobody can settle (N95-N115: federal, state trust, tribal, WSMR, Los Alamos, Trinity 1945)
- Trinity 1945 (US government, PD): `File:Trinity device readied.jpg` 5520x4371; `File:Trinity - Jumbo after test.jpg` 2200x1724; `File:Trinity Test - Oppenheimer and Groves at Ground Zero 002.jpg` 2622x3386;
  `File:Trinity Test Fireball 16ms.jpg` 1483x1000 (near the limit; the famous early fireball); `File:Trinity Test - Vital Components are loaded at the old McDonald Ranch for the trip to the test site.jpg` 5477x4334.
- Trinity today: `File:Crowds gathering around the Ground Zero Obelisk at Trinity Site.jpg` 5164x2823, CC0; `File:Trinity Site Obelisk National Historic Landmark.jpg` 2300x2300, PD; `File:WSMR holds Trinity Site open house 061016-A-IT218-0002.jpg` 4288x2848, PD (Army).
- McDonald Ranch house (HABS photographs, not drawings; check each is a photo): `File:EXTERIOR, EAST SIDE (FRONT) - White Sands Missile Range, Trinity Site, Vicinity of Routes 13 and 20, ...` 5000x4029, PD.
- White Sands dunes: `File:Gypsum dune field below the mountains, White Sands National Park, New Mexico.jpg` 4032x3024, CC0; `File:Rippled gypsum dune under heavy cloud, White Sands National Park, New Mexico.jpg` 4032x3024, CC0.
- Missile range: `File:White Sands Missile Range 2012.jpg` 3648x2736, CC BY 2.0; `File:Zombie Pathfinder launch from White Sands Missile Range, 15 December 2016.jpg` 1000x1500 (too small: skip); `File:Cox Range Control Center White Sands Missile Range.jpg` 3198x1270, PD.
- Los Alamos: `File:Feynman and Oppenheimer at Los Alamos.jpg` 3000x2418, PD (LANL); `File:Civilian Women's Dormitory at Los Alamos.jpg` 1600x900, PD; `File:Army-Navy E Award Ceremony 68997.jpg` 1600x1233, PD;
  `File:War Ends.jpg` 1800x1420, PD; Bandelier (the mesa neighbours): `File:Bandelier National Monument - B - Sarah Stierch.jpg` 4272x2848, CC BY 4.0.
- WIPP: `File:Waste Isolation Pilot Plant near Carlsbad (14675704291).jpg` 3168x2103, PD (DOE).
- Air bases and the Spaceport: `File:Cannon Air Force Base - Aireal View.jpg` 1600x1083, PD; `File:Spaceport America terminal - The Gateway (15094090585).jpg` 5050x3367, CC BY 2.0.
- Tribal and public land people: `File:Taos Pueblo2.jpg` 2184x1440, CC BY 2.0; `File:Acoma Sky City,Oct.06,2009 C.jpg` 5616x3744, CC BY 2.0 (use only one Acoma frame in the whole video, either here or in reason 2).
- Chaco (the first empty century; NPS): `File:Chaco Culture National Historical Park CHCU1374.jpg` 3072x2048, PD; `File:Chaco Culture National Historical Park - 55379771127.jpg` 3000x1886, CC BY 4.0.
- Gap: no free photo of Sandia/Kirtland, of the downwinders (RECA claimants) or of the 1945 Tularosa families; use the plume map and a quote card.

### 6. Rich ground, poor people, water running out (N115-N125, N107, N129; Permian, Hermits Peak fire, PFAS at Clovis, rural hospitals)
- Hermits Peak / Calf Canyon fire (USFS/InciWeb, PD): `File:Calf Canyon Hermits Peak Fire Apr 29 2022.jpg` 4032x2268; `File:Calf Canyon Fire 2022 05 03-13.54.08.312-CDT.jpg` 4032x3024; `File:Calf Canyon-Hermits Peak fires.jpg` 4032x3024;
  CC BY 4.0: `File:The Hermit's Peak - Calf Canyon Fire, as pictured from Angel Fire, NM.jpg` 5184x3456; the place before the fire: `File:Hermit's Peak.jpg` 4000x3000, CC0.
- Fire's neighbours (Mora County Complex = a 2012 fire shown as a lookalike - do not call it the 2022 fire): `File:Mora County Complex angle view.JPG` 5675x3421, CC BY 4.0 (check what the file's own caption says before use).
- Oil: gap. Commons has almost no good Permian Basin photos with a free licence (the "oil wells in New Mexico" category is empty). Candidates found: `File:Barton Motor Court, uptown on Route 180 and 62, Hobbs, New Mexico. The oil capital.jpg`
  1500x945, PD (vintage postcard with the slogan "The oil capital": readable, just above the limit); `File:Pool of Oil - panoramio.jpg` 3488x2616, CC BY 3.0 (check where this was taken before using it);
  `File:Plains Hotel and Courts, Highway 180 and 62 -- Hobbs, New Mexico.jpg` 1500x944, PD; `File:Hobbs Army Air Field 1943.jpg` 2958x3883, PD. The well-pad grid must be our own Sentinel-2 view; also search Flickr CC0/CC BY (BLM New Mexico, Carlsbad Field Office, Permian Basin Land Management Plan) in round 2.
- Poor but beautiful towns: `File:Gallup (14915119844).jpg` 5060x2611, CC BY 2.0; `File:Route 66 in Gallup New Mexico in October 2015.jpg` 3661x2475, CC BY 3.0.
- Homesteaders, 1940 (FSA/OWI, Russell Lee, PD): `File:Russell Lee, Jim Norris, homesteader, Pie Town, New Mexico, 1940.jpg` 4447x3062; `File:School children singing. Pie Town, New Mexico, October 1940.jpg` 4447x3025; `File:Pie town homesteader dugout.jpg` 3500x2503.
- High Road poverty then: Lee at Peñasco, NARA (PD): `File:Taos County, New Mexico. Children play in the Penasco schoolyard...` (see full title; 3000 px wide); sheep and herders: `File:Taos County, New Mexico. Sheep herd, Arroyo Hondo...  - NARA - 521947.jpg` ~3000 px wide.
- Clovis (PFAS, the dairies and Cannon): `File:Aerial view of Clovis, New Mexico skyline.jpg` 5146x3279, CC BY 4.0; `File:BNSF Clovis Rail Yard, New Mexico.jpg` 5280x3718, CC BY 4.0; `File:Welcome to Clovis (32131961440).jpg` 6000x4000, CC BY 2.0. No free photo of the dairies or the PFAS plume: a map and the quote card.
- Railroad that made the south-east (FSA, Delano, PD): `File:Jack Delano - Santa Fe R.R. near Melrose, New Mexico.jpg` 7036x5133; `File:West bound Santa Fe RR freight train waiting in a siding to meet an east bound train, Ricardo, New Mexico.jpg` 6961x5153.
- Rural hospitals (N129): no photo found.

### Ending: empty counties and the data centre (N126-N133)
- Harding County: `File:Harding County Courthouse (Mosquero, New Mexico).JPG` 5445x3451, CC BY 4.0; `File:Roy, New Mexico village limit sign.JPG` 5669x2752, CC BY 4.0 (the sign on an empty plain is the "617 people" picture);
  `File:Harding County line sign.JPG` 3199x4000, CC BY 4.0.
- Mora County: `File:Mora, New Mexico.JPG` 5061x3480, CC BY 4.0 (also listed in reason 3: use once); `File:Mora County New Mexico Court House.jpg` 2256x1692, PD; `File:Wagon Mound, Mora County, New Mexico (f68b77bd-155d-451f-6774-7590fa81c178).JPG` 1920x1440, PD.
- Catron County: `File:The Dia Foundation field office in Quemado, New Mexico on 26 November 2023.jpg` 3995x2971, CC BY 4.0; `File:Huge collection of tools in a store in Chloride, a ghost town in New Mexico, USA - July 2013.jpg` 6000x4000, CC BY 2.0 (Sierra County, so caption as "a ghost town").
- Santa Teresa data campus (Project Jupiter): no free photo of the site. The search only finds CBP border-wall images (PD, 6720x4480 etc., "Santa Teresa Border Wall Replacement Project (26561600767).jpg") which show construction machinery on the border, NOT the data centre: do not use under the data-centre line. Use Sentinel-2 + a text card with the 165-billion figure (N130).
- Spaceport (N132): `File:Spaceport America terminal - The Gateway (15094090585).jpg` 5050x3367, CC BY 2.0 (counted in reason 5; do not repeat).

## Counts (distinct photo/clip candidates >= 1,400 px, licence-clean, readable on a phone)
| Reason | Candidates |
|---|---|
| 1 One thin river | 16 |
| 2 End of the road | 15 |
| 3 Land taken twice | 14 |
| 4 Territory | 14 |
| 5 Land nobody can settle | 23 |
| 6 Rich ground, poor people, water | 22 |
| Ending (empty counties, data centre) | 9 |
Total about 110 listed, about 60 good after dropping duplicates of one scene and the documents/maps. Weakest: reason 6 (oil, dry river, PFAS, the Albuquerque 2022 low are all unphotographed in free sources), then reason 3 (no pictures of the Court, the Ring, the 1967 raid).

## Licence traps and rejects
- Los Alamos badge photos and `Los Alamos Project Main Gate, 1943.jpg` are marked just "Attribution" on Commons (LANL-credited, wording unclear): NOT used; confirm the exact licence before any use.
- CC BY-SA files are filtered out by find_media; some NPS "Views at..." files are PD (NPS), fine. Flickr CC BY 2.0 sets (Elephant Butte, Truchas, Taos Pueblo) need the credit line in our credits (and the descriptions carry no credits by the user's rule: credits go on the end card / pinned comment as the project already does).
- The "Land of sunshine" 1904 and other Internet Archive book plates show up as "No restrictions"; they are drawings/halftones and small: skipped.
- HABS/HAER drawing sheets (Acoma 83 sheets, La Cienega acequia, Trinity base-camp plan sheets) and census enumeration maps (Catron, Harding 1940/1950) are rejected types; the Trinity McDonald Ranch HABS *photographs* are acceptable.
- All MODIS and CIRA fire images (burn scar, pyrocumulus GIFs) are false colour or low resolution: rejected (the user's rule).
- Mora County Complex (2012) vs Hermits Peak (2022): caption carefully, they are different fires.
- Border-wall photos at Santa Teresa are the wrong subject for the data campus.
- LOC web search is blocked (403) from this machine: Collier/Lee/Delano frames are listed through Commons; more exist at loc.gov and should be fetched by hand in round 2 (Lee: Pie Town, Chamisal, Taos County series 1940-43; Collier: Trampas, Peñasco; Rothstein 1940).
- Round 2 to do: oil/Permian photos (BLM New Mexico Flickr, EIA/DOE), a free Hermits Peak aftermath photo (USFS BAER, FEMA), Rio Grande dry July 2022 (USGS, Bureau of Reclamation), dairies or Clovis PFAS (Air Force/DoD), Santa Teresa campus (county planning docs), Navajo and Mescalero land, downwinders (NPS/NIH/NCI), Court of Private Land Claims (NARA).
