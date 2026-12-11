# Oklahoma Panhandle: visual inventory (round 1, 2026-12-11)

Licences: PD / CC0 / CC BY / "no restrictions" only (pipeline/commons.py rule). NOT CC BY-SA, NOT NC.
Size rule: long side >= 1,400 px (sizes below are the Commons originals, checked with the Commons API on 2026-12-11).
Searches: `tools/find_media.py` into build/media/okp/<subject>/ (round 1, 26 queries) and build/media/okp2/<subject>/
(round 2, 30 queries); candidates.md + sheet.jpg in each folder. Nothing here is downloaded into the episode yet.
Avoid (user rejections): false-colour satellite scenes, small unreadable drawings, technical/architectural drawing
sheets (e.g. the HABS "PLAN OF BANKING ROOM FOR BOISE CITY NATIONAL BANK" sheet), grim portraits.
Do not reuse Texas-video pictures for the same meaning (Spearman Black Sunday photo, Amarillo FSA, Lange Coldwater).

## Satellite and map views (Sentinel-2 true colour, summer unless noted)

| View | lon, lat | What it must show | Note |
|---|---|---|---|
| Whole Panhandle strip, 3 counties | -101.5, 36.75 (wide, ~300 km) | the 166 x 34 mi rectangle between KS/CO and TX | painted outline on top; true colour only |
| Optima Lake bed | approx -101.13, 36.66 (4.5 mi NE of Hardesty; find the dam on imagery) | the 3-mile earth dam and a mostly dry basin | the hero shot of chapter "water"; add a Landsat pair (1980s vs 2024) if a true-colour 1980s scene exists |
| Center pivots, Texas County | -101.6, 36.85 (between Hooker and Goodwell) | dense green circles | compare with dry-land squares in Cimarron County (-102.4, 36.75) |
| Guymon + Seaboard plant | -101.48, 36.69 (plant on the town's NE side; locate on imagery) | the town on an empty plain; feed yards/lagoons nearby | label only what is identified on the image |
| Black Mesa | -102.998, 36.932 | the dark basalt cap, the mesa edge, Carrizo Creek | true colour, low sun if possible |
| Kenton and the Cimarron valley | approx -102.962, 36.906 | the hamlet under the mesa, the green river line | ties to the 1863 Baca sheep camp (P25) |
| Boise City square | -102.511, 36.730 | the courthouse square where the 1943 practice bombs fell | the four lights around the square (P66) |
| Beaver Dunes | approx -100.52, 36.84 (north of Beaver) | sand dunes on the Beaver River | Dust Bowl "the land moves" beat |
| Rita Blanca grassland vs farms | -102.6, 36.55 (south Cimarron County) | grassland blocks next to ploughed squares | the federal buy-back (P93) |
| Texhoma on the state line | -101.786, 36.504 | a town cut by the 36°30' line | Texhoma depot-on-the-line story (P37) |
| Starbuck fire scar | Gate, -100.05, 36.85 -> NE into Kansas | burned ground, March 2017 | use NASA Earth Observatory "Ashland in Ashes" (89886) true-colour Landsat, or Sentinel-2 2017-03-20 |

## Data maps to draw (geo/make_regions.py style)

1. The 36°30' Missouri Compromise line running west from the Missouri bootheel; Texas's pre-1850 claim (north to 42°)
   cut back to 36°30' / 103° in 1850 (P1).
2. Kansas Territory's first proposed south line at 36°30' -> moved to 37° in 1854 (P2): animate the line sliding north,
   leaving the empty strip. The single best "why it exists" picture.
3. The leftover rectangle: 36°30'-37° N, 100°-103° W, labelled "Public Land" as on the old government maps (P3);
   the Cherokee Outlet to the east (P8 confusion); New Mexico Territory on the 103rd meridian (P5).
4. 1890: whole strip = "Seventh County" / Beaver County, O.T.; 1907: split into Cimarron, Texas, Beaver (P18, P20).
5. Cimarron County touching four other states (P59).
6. Santa Fe Trail Cimarron Route across Cimarron County with Willowbar Crossing, Cold Spring/Autograph Rock, Camp
   Nichols (P21-P24).
7. Rock Island diagonal line Liberal -> Hooker -> Optima -> Guymon -> Goodwell -> Texhoma (1901-02) and the towns that
   moved to it (P30).
8. Population chart 1907/1910-2020 per county (P40-P42, P87): Texas County up, Cimarron and Beaver down by more than half.
9. OWRB water-level change map 1982-2022 redrawn as county medians (-29.5 / -9.4 / -0.1 ft) with the -114.4 ft well (P78).
10. Size comparison: Panhandle (5,709 sq mi) vs Connecticut (5,567 sq mi) at true size (P70).
11. Distance map: Boise City to Santa Fe 210 mi, Denver 299 mi, Oklahoma City 340 mi (P45).
12. Hay Meadow: Hugoton and Woodsdale (KS) above the 37° line, Wild Horse Lake below it, Paris (TX) far to the SE (P84-P85).

## Real pictures by chapter idea (Commons titles exact; size = original px; licence)

### 1. The leftover strip (1850-1890): boundaries, No Man's Land, "Tarbox, Texas", Cimarron Territory, Hay Meadow
- Old maps showing the strip as "Public Land" (crop to the strip; whole maps are huge and sharp):
  - `File:General Land Office. Indian Territory - Department of the Interior - btv1b531926543.jpg` 10305x7865, PD, 1887
  - `File:Indian Territory - NARA - 112061614.jpg` 10356x8259, PD, 1885
  - `File:1883 Indian Territory, by S. Augustus Mitchell, from the Digital Commonwealth.jpg` 8796x6929, PD, 1883
  - `File:Map of Indian Territory - DPLA - 67b4fbb2c75ce20ddac7f7d9e9fd5611.jpg` 10491x8481, PD, 1883
  - `File:Gray's New Map of Texas and Indian Territory 1876 UTA.jpg` (size to check), PD, 1876
  - 1890, the strip joined to Oklahoma Territory: `File:Map of Indian Territory and Oklahoma. LOC 2012586269.jpg` 9309x7225, PD;
    `File:Map Of Indian Territory And Oklahoma. 1890. Julius Bien & Co. Lith. N.Y. Eleventh Census Of The United States. (IA dr map-of-indian-territory-and-oklahoma-1890-julius-bien-co-lith-ny-el-3548000).jpg` 9565x7510, PD
  - Check on each map that the strip label is readable in the crop (user rejects unreadable small drawings).
- The empty plain today: `File:High Plains in Oklahoma west of Guymon.JPG` 3264x2448, PD (2009);
  `File:Highway 412 In The Oklahoma Panhandle.JPG` 3264x2448, PD; `File:Oklahoma Panhandle Road.jpg` 2272x1704, CC BY 2.0;
  `File:Driving the Oklahoma panhandle.jpg` 2272x1704, CC BY 2.0.
- Cattle era: `File:CowboysAnchorD.jpg` 2492x1462, PD, 1917 (Anchor D cowboys; P28) - check the caption date vs. the 1880s ranch.
- Hay Meadow / Beer City / Cimarron Territory: NO usable pictures found (OHS photo of Dr O. G. Chase is OHS-owned, not free).
  Carry these with maps (Hugoton, Woodsdale, Wild Horse Lake, Paris TX) and the 1890 census map.

### 2. The trail and the first settlers (Santa Fe Trail, Autograph Rock, Camp Nichols, the Bacas, Black Mesa)
- Autograph Rock (NPS NTIR, PD, 2,816 px): `File:S. Brown 1859 inscription at Autograph Rock (0fedcde56f2c4191a39bca23376a5816).JPG`,
  `File:Shaded inscriptions at Autograph Rock (dcf6a2d272374d4d8048b3964afe94f3).JPG`,
  `File:Notches on rock face at Autograph Rock (620d9f1eb0a74890bc147860584db42a).JPG`,
  `File:Protruding rock face at Autograph Rock (3017dc2bd33f42c4bfdd2e45b4047f78).JPG` (portrait 1880x2816),
  `File:Field leading into Autograph Rock (7e03bd06b2f14b6daf426eea969b096f).JPG`;
  `File:H.G. Howard at Autograph Rock outside Boise City, OK (3f03654350af423988ad0681fca19f05).JPG` 4032x3024, PD;
  `File:Autograph Rock - panoramio - Photog.jpg` (+ (2), (3)) 3008x1960, CC BY 3.0.
  Avoid the wayside-sign / donation-box shots (signs = text on screen).
- Cimarron Route ruts (NPS, PD, 4000 px) - NOTE these are in the Cimarron National Grassland, KANSAS, caption as
  "the same trail, a few miles north": `File:Ruts and Swales at the Cimarron National Grassland (89366f03570d4e61949d94d966eb70cd).JPG`,
  `File:Ruts and swales out on the Cimarron National Grassland (87697d4226054dc99a7c8ee9316e0421).JPG`.
- Kit Carson (Camp Nichols, 1865): `File:Kit Carson by Charles DeForest Fredricks, c. 1863, albumen silver print, from the National Portrait Gallery.jpg`
  (title truncated in search output - confirm), 2657x4502, PD. Camp Nichols itself: nothing usable (no ruins; private land).
- Black Mesa (CC BY 2.0, 5184x3456, Dec 2015 set): `File:Black Mesa 2015-12-09 - 13 (23360353460).jpg`, `- 6 (23028978323).jpg`,
  `- 3 (23629978276).jpg`, `- 4 (23656047525).jpg`, `- 7 (23360362760).jpg`; summit marker `File:Black Mesa, Oklahoma high point.jpg`
  4000x3000, CC BY 2.0. Black Mesa topo maps (1424 px) are small -> skip.
- Kenton: `File:Kenton Oklahoma whole town.JPG` 3264x2448, PD (2009) - the "31 people" shot;
  `File:Kenton Mercantile 2024.jpg` 1938x1512, CC0; `File:Kenton Church 2024.jpg` 2016x1512, CC0;
  `File:Sign in Kenton Church Times.JPG` 3264x2448, PD (Mountain-time sign? check - if it is the church-times sign, it shows the time-zone quirk).

### 3. The paper boom (1901-1930): railroad towns, the Boise City brochure fraud, homesteads
- Sanborn fire-insurance maps (LOC, PD, 6450x7650) = the towns at their peak: `File:Sanborn Fire Insurance Map from Boise City, Cimarron County, Oklahoma, 1919, Plate 0001.jpg`;
  `File:Sanborn Fire Insurance Map from Hooker, Texas County, Oklahoma, 1911, Plate 0001.jpg`;
  `File:Sanborn Fire Insurance Map from Beaver, Beaver County, Oklahoma, 1919, Plate 0001.jpg`;
  Texhoma 1913/1922/1930 plates (town on the state line). Use as close crops, not whole sheets.
- Hooker today: `File:Hooker, Oklahoma.jpg` 4032x2688, CC BY 4.0 (2024); Hooker wood-frame elevator
  `File:Hooker Woodframe Grain Elevator from SE 1.JPG` 2560x1050, CC0.
- Boise City: `File:Cimarron County Courthouse.jpg` 3264x2448, PD (2009) (the square the bombs fell on, and the
  "stolen courthouse"); `File:Longhorn Hotel Boise City Oklahoma.JPG` 3264x2448, PD; `File:Boise City water tower.jpg` 2661x1774, CC BY 4.0.
- Homestead life: `File:Sod House Museum April 2024.jpg` / `File:Sod House April 2024.jpg` 2016x1512, CC0 (Oklahoma
  Sod House Museum, Aline - NOT in the Panhandle; caption generically); OPSU `File:Franklin Hall 1.jpg` 2576x1932, CC BY 3.0.
- Gap: no free photo of the 1908 Boise City brochure itself (the OHS has prints; not free).

### 4. The dust (1930s): Guymon's rain service, the "dust bowl" dateline, Caroline Henderson, the Cobles
- Rothstein, Cimarron County, April 1936 (LOC FSA/OWI, PD, very large):
  - `File:Farmer walking in dust storm Cimarron County Oklahoma.jpg` 7858x7754 (the Coble photo, P77)
  - `File:Dust storm CimarronCounty OK.jpg` / `File:Farmer walking in dust storm Cimarron County Oklahoma1.jpg` 7284x7120 (variants - pick the cleanest scan)
  - `File:An abandoned farm, Cimarron County, Oklahoma, 8b38302a.jpg` 4298x4242
  - `File:Son of farmer in dust bowl area, Cimarron County, Oklahoma, 8b38282.jpg` 4123x3322 (a child's face - check it is not "grim")
- NARA 1930s, PD (TIF only on Commons; convert or fetch the NARA JPG): `File:Dust Storms, "Dust Storm Near Beaver, Oklahoma" - NARA - 195354.tif`
  2000x1171 (14 July 1935); `File:Removing drifts of soil which block highways near Guymon, Oklahoma. - NARA - 196417.tif` 2000x1603 (c. 1942? check date).
- `File:Dust Bowl in Texas County, Oklahoma.jpg` 1600x1265, PD - check what it shows and its origin before use.
- Federal Dust Bowl county map (NRCS, PD): `File:Map of states and counties affected by the Dust Bowl, sourced from US federal government dept. (NRCS SSRA-RAD).svg` - redraw in our style.
- Grassland buy-back: `File:Rita Blanca National Grassland from West High Lonesome Lane, Dallam County, Texas.jpg` 1800x1200, CC BY 4.0;
  `File:Rita Blanca NG Pronghorn.jpg` 3014x2009, CC BY 2.0; USFS 1968 map `File:Panhandle National Grasslands (Rita Blanca National Grassland) Oklahoma and Texas. LOC gm69002823.jpg` 8477x6031, PD.
- Gaps: no free photo of Black Sunday in Guymon or Boise City (OHS's C. A. Tidwell and Minneapolis PL photos are OHS-held);
  no free portrait of Caroline Henderson found (Mount Holyoke archive - rights unknown); no Geiger photo.

### 5. The bombs and the gas (1943-1960s)
- B-17s (USAAF, PD): `File:Nighttime maintenance training on a B-17 at Amarillo Army Airfield.jpg` 1608x928 (1943, Texas Panhandle, at night - fits the 12:30 a.m. raid);
  `File:B-17Gs 381st BG en route to target c1944.jpg` 1800x1397. No photo of the Dalhart field or of the Boise City damage found.
- Boise City square today: courthouse photo above; the replica bomb memorial - no free photo found (gap).
- Gas: `File:GuymonOK Phillips66 Well No1.jpg` 3380x1901, CC BY 2.0 (2019, Guymon); `File:GuymonOK RockIslandRailroadCaboose.jpg` 3440x1935, CC BY 2.0.
  Helium: the HAER Amarillo helium-plant sheets are drawing sheets -> rejected type; skip.

### 6. The water leaves, the people move (Optima, Ogallala, Guymon vs Kenton)
- Optima: `File:USACE Optima Lake and Dam.jpg` 1500x989, PD (USACE, 1986) - just above the size limit; the only free photo.
  Main carrier = Sentinel-2 views of the dry basin + the USACE quote on screen.
- Center pivots: `File:Kansas - Oklahoma Center Pivot Irrigation Corridor, United States (34731310832).jpg` 15582x15842, CC BY 2.0 (2017) -
  satellite composite: CHECK it is true colour before use (false colour is rejected). Otherwise Sentinel-2 (see table).
- Guymon today: only building/NRHP shots (`Danholt (Guymon, Oklahoma)` CC0 2,000-2,500 px wide but short; `File:Hotel Dale April 2024.jpg` 2016x1512, CC0).
  Gap: no free photo of Guymon's streets, the Seaboard plant, hog barns or the immigrant community -> use satellite + map + census chart.
- Beaver River / dunes: `File:Beaver River US83 Crossing.jpg` 3024x4032, CC0 (2024; a dry riverbed? check);
  `File:Beaver Lake at Beaver Dunes Park Oklahoma.jpg` 4032x3024, CC0; `File:Beaver Dunes State Park - panoramio.jpg` 5338x1128, CC BY 3.0 (panorama, crop).
- Felt (the Cobles' town) today: `File:Felt School April 2024.jpg` 2016x1512, CC0 - a then-and-now pair with the 1936 Coble photo.
- Fire: NASA Earth Observatory 2017 `File:The Fast Fire Threat (153689 - nwokfire amo 20170306 lrg).jpg` 4133x3307, PD (Aqua MODIS, 6 Mar 2017 - the Starbuck smoke plumes; check true colour);
  2026 CIRA GOES animations "Fast-Moving Wildfire in the Oklahoma Panhandle (CIRA 2026-02-17).png" 1920x1080, PD (a Feb 2026 Panhandle fire - NOT yet researched; check which fire before use).
- Wind: no free Panhandle wind-farm photo found (gap); Wind Catcher was never built anyway.

## Rejected / not found
- Too small or wrong subject: Black Mesa topo maps (1424 px, drawings), Optima Lake search hits other than the USACE photo,
  "Black Mesa State Park" hits = Black Mesa, ARIZONA (Peabody coal) - do not use; "Beaver River" hits = Minnesota/PA/Alberta;
  "Camp Nichols" hits = unrelated people named Nichols; "Hardesty" hits = people named Hardesty; "Felt" hits = felt rugs/erasers.
- Technical drawings (user rule): HABS Boise City National Bank plan sheet; HAER Amarillo helium plant sheets; census enumeration-district maps (unreadable).
- Not found as free files: any OHS collection photo (Black Sunday Boise City/Guymon, Dr O. G. Chase, Hooker 1937 storm, Three Sisters,
  Black Mesa 1928), Seaboard plant, Wild Horse Lake, Beer City, the Boise City bomb memorial, Caroline Henderson.
- Library of Congress API search failed from this machine (JSON blocked); LOC FSA items beyond the Commons copies were not listed.
  Round 2: search LOC by hand for more Rothstein April 1936 Cimarron County frames (e.g. buried fences/machinery) and Russell Lee / Lange Panhandle work.
