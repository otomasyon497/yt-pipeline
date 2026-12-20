# Salton Sea: research (started 2026-12-20, for 7 Feb 2027 23:00 UTC)

Topic chosen by the user 2026-12-20 after the same-day demand check (PASS 9, all on topic; competitors.md).
Working title: "Why Almost Nobody Lives at the Salton Sea" (42 characters).
Right after Mojave (31 Jan): same southern California desert. Mojave's California City chapter is the same story type as
Salton City: tell Salton City through the WATER (the shore it was sold on walked away), not as "a planned city that failed".

## Our own numbers
- People, census 2000 / 2010 / 2020 (data/places.py, Census API):
  Shore places: Salton City CDP 978 / 3,763 / 5,155; North Shore CDP 3,585 (2010 3,477); Desert Shores 792 / 1,104 / 1,128;
  Salton Sea Beach 392 / 422 / 508; Bombay Beach 366 / 295 / 231; Niland (5 mi from the shore) 1,143 / 1,006 / 756.
  Shore sum 2020 (Salton City + North Shore + Desert Shores + Salton Sea Beach + Bombay Beach) = 10,607; with Niland 11,363.
  Say: "about ten thousand people live on its shores".
  Around it, 2020: Indio 89,137; Coachella 41,941; Palm Springs 44,575; Palm Desert 51,163; Cathedral City 51,493;
  La Quinta 37,558; Desert Hot Springs 32,512; Rancho Mirage 16,999; Indian Wells 4,757; Mecca 8,219; Thermal 2,676;
  Oasis 4,468 -> Coachella Valley places sum 385,498 (unincorporated areas not included; "about 400,000" is safe only
  with that caveat -> say "nearly 400,000").
  Imperial Valley: El Centro 44,322; Calexico 38,633; Brawley 26,416; Imperial 20,263; Calipatria 6,515; Westmorland
  2,014. Imperial County 142,361 / 174,528 / 179,702.
  Mexicali municipality (INEGI census 2020): 1,049,792 (2000 764,602; 2010 936,826) - Wikipedia "Mexicali Municipality",
  DataMexico, citypopulation.de.
- Lake level, USGS gauge 10254005 "Salton Sea nr Westmorland", daily since Oct 1987 (data/level.py, USGS Water Data API):
  highest in the record -226.6 ft (8 Apr 1995). Yearly means: 2003 -228.45; 2010 -231.31; 2017 -235.50; 2018 -236.40;
  2020 -237.78; 2023 -240.22; 2025 -242.60; 2026 (to 25 Jul) -243.30; last value -244.0 (25 Jul 2026).
  -> about 15 ft lower than in 2003; the fall sped up after 2017 (2003-2017: ~0.5 ft/yr; 2018-2025: ~0.9 ft/yr).
- Climate, 1991-2020 NOAA normals (data/climate.py): annual rain Imperial airport 2.38 in, Brawley 2.38, El Centro 2.53,
  Indio 2.92, Thermal 2.96, Palm Springs 5.11 (Los Angeles 14.25, San Diego 9.79). Mean daily high over the year:
  Brawley 89.8 F, Thermal 88.7, El Centro 88.7 (Los Angeles 74.8, San Diego 70.9).

## Stories (sources; web-checked 2026-12-20)
Main source: U.S. Bureau of Reclamation, "A Salton Sea Chronology (Prehistory-2015)", January 2016
(resources.ca.gov/docs/salton_sea/Salton_Sea_Chronology_(Prehistory-2015).pdf). Below "BoR" = that document.

### The basin and the accident
- ~700 AD Lake Cahuilla forms when the Colorado silts its outlet and swings north; many wet and dry cycles (BoR). ~1500 a
  big flood made it "26 times the size of the current Salton Sea"; its old waterline is still visible on the mountains (BoR).
- 1840-1891: floods form short-lived lakes up to 100,000 acres (BoR).
- 1892 New Liverpool Salt Company mines salt west of the railroad station "Salton" (BoR).
- 1901 California Development Company builds the Alamo Canal (gravity, Colorado River -> Imperial Valley); 1904 silt
  blocks it; 1905 the temporary diversion is breached by a series of floods, the river turns into the Salton Basin (BoR).
- Before the flood the basin floor/surface ~240 ft below sea level (Carpelan 1958, in BoR). 1907 Southern Pacific repairs
  the breach; USGS records the surface at 197 ft below sea level (BoR). Closure date varies by source (late Jan to 11 Feb
  1907) -> say "early 1907". Lake ~316,000 acres then (rival; CHECK) -> say "about 500 square miles"? NO: not verified.
- Southern Pacific trains crossed on a trestle during the flood; tracks had to be moved (BoR photo caption; Earth Magazine
  "Benchmarks: July 26, 1905, rising Salton Sea swamps Southern Pacific").
- 1909: 12,000 acres, 9,000 of them under the sea, added to the Torres Martinez reservation; 2000 settlement act paid the
  tribe for land drowned by drainage (BoR).
- 1924/1928 Coolidge's Public Water Reserve Orders 90 and 114 set aside the lands under the sea "as a permanent drainage
  reservoir for agricultural and surface water runoff from the Imperial and Coachella Valleys" (BoR). 1968 state law
  (AB 461): primary use of the sea = collection of agricultural drainage, seepage and other flows (BoR).
  -> The lake's legal job is to be a drain.

### Fish, birds, salt, smell
- 1917 mullet seining (WWI); 1941-45 mullet to coastal markets because U-boats made ocean fishing hazardous (BoR).
- 1950-56 corvina and other ocean fish introduced; afterwards only tilapia adapts into the 21st century (BoR). 1951 sargo:
  very productive until 1958 (BoR).
- Salinity: ~38 ppt 1974; ~40 ppt 1985; ~45 ppt 1995; ~57 ppt May 2015 (BoR). Pacific ~35 ppt. Today "about twice the
  ocean" (CHECK a 2024-25 value: SSMP 2026 Annual Report, section A.3).
- Die-offs: 1992 an estimated 150,000 eared grebes, cause not determined; 1996 avian botulism: 15-20 % of the western
  white pelican population and more than 1,000 endangered brown pelicans; Aug 1998 7.6 million tilapia and croakers
  (algae bloom, oxygen) (BoR).
- 10 Sep 2012: rotten-egg smell across Los Angeles and the San Fernando Valley, ~150 miles away; South Coast AQMD samples
  showed hydrogen sulfide highest at the sea and falling with distance; officials stopped short of certainty (CBS/AP,
  Christian Science Monitor 11 Sep 2012, NBC LA, LAist).

### War
- 1944-45 B-29s of the 393rd Bombardment Squadron under Lt. Col. Paul Tibbets flew secret practice flights from Wendover,
  Utah, to drop dummies of a new bomb into the Salton Sea; 6 Aug 1945 Tibbets' Enola Gay drops the first atomic bomb on
  Hiroshima (BoR). Salton Sea Test Base (Navy); 1946 Sandia used it for ballistic tests of inert designs (Sandia, via the
  Places rival; CHECK Sandia's own page). The 'Calipatria near miss' story = LA Times via a rival: CHECK or skip.

### The Riviera
- 1955 Salton Sea State Park dedicated, then the largest state park in California, 120,682 acres (BoR).
- 1958 M. Penn Phillips maps out Salton City on the west shore: 25,000 residential lots; $4.25 million in land sales on the
  opening weekend (Wikipedia "M. Penn Phillips", cites Time 1959). Torrance Press ad, 19 May 1958: lots from $1,990,
  10 % down, "Salton Riviera". 2010 census (via Wikipedia "Salton City"): 81 % of surveyed lots undeveloped.
- 1960 North Shore Beach and Yacht Club Estates opens on the north shore, "a premier recreation site" (BoR). Albert Frey
  design (rival; CHECK).
- "More visitors than Yosemite" / 1.5 million a year: only secondary (Fox News; a UC report "more than 1.5 million annual
  visitors in the 1960s"); LAO 2018 says only "a popular recreational area, particularly between the 1940s and 1960s".
  -> attribute or drop.
- 1976/1977 Tropical storms Kathleen and Doreen, plus rising drainage and above-average rain for seven years, flood Bombay
  Beach and Salton City, "destroying the recreation/leisure infrastructure" (BoR). Bombay Beach later protected by a berm
  (secondary; CHECK date).

### The water deal and the dust
- QSA, Oct 2003: quantifies IID, CVWD and Metropolitan's shares of California's 4.4 million acre-feet of Colorado River
  water (BoR); IID 3.1 MAF; IID -> San Diego transfer = the largest farm-to-city water transfer in US history (CNBC via
  rival; Water Education Foundation "Aquapedia: QSA"; CHECK wording).
- State Water Board order 2002-0013: mitigation water to the sea for 15 years, ended 31 Dec 2017; decline expected to
  speed up from 2018 (National Geographic 2014; SDCWA; LAO 2018). Our gauge numbers confirm the faster fall.
- State Water Board staff report, May 2026: sea reduced by 41,800 acres; ~24,490 acres net exposed playa; shrinking about
  2,400 acres a year (May 2025: ~22,400 acres) (waterboards.ca.gov/board_info/agendas/2026/may/05202026-6staffrpt.pdf).
- Health: USC-led study (Environmental Research, 2024), 722 children: 24 % have asthma (national ~8 %); every 100 more
  dust-storm hours a year near the sea (<11 km) = +9.5 points in wheeze (USC Today; PubMed 39406285). UC Irvine Oct 2025:
  dust events linked to lower lung function in nearby children.
- Salton Sea Management Program (state, 2018-): dust suppression + habitat; Species Conservation Habitat ponds began
  filling 2025 (Governor's office 22 May 2025 "major restoration milestone") - CHECK acreage in the 2026 Annual Report.

### Heat underground (ending)
- Geothermal: first commercial plant 1982 (rival; CHECK); ~400 MW in 2023 (LBNL/DOE fact sheet Nov 2023).
- Lithium: LBNL-led DOE analysis (Nov/Dec 2023): total resources "more than 3,400 kilotons of lithium" with expected
  technology advances = enough for more than 375 million EV batteries; existing plants bring up ~21,500 t of lithium in
  brine a year, not recovered (energy.gov fact sheet). "18 million tons" = LCE in some reports: do not mix.
- Hell's Kitchen project (Controlled Thermal Resources): appellate court 2025 found Imperial County's environmental review
  incomplete (water, air) (CalMatters via rival; CHECK).
- Moving mud spring near Niland (W9, 2016-2019): crossed under a 75-ft steel wall into the Union Pacific main line;
  Highway 111 bypass 2019 (rival Restless Earth; National Geographic Nov 2018: ~20 ft a year). CHECK primary (2025 study,
  Caltrans) before use; it shows the San Andreas ends here = the heat that makes the lithium brine.

## Gaps to close before the script is locked
- Lake area today vs 2003 in square miles (measure ourselves: Landsat/Sentinel water mask, 1984-2025 chain for wipes).
- Basin's lowest point (rival: -278 ft); evaporation per year (~6 ft, USGS/IID); current salinity value.
- Bombay Beach berm date; Albert Frey and North Shore; Sandia page; geothermal 1982; Hell's Kitchen ruling; 1.5 M visitors.
- Photos: Commons categories Salton Sea, Bombay Beach, Salton City, North Shore Yacht Club, Salton Sea Test Base,
  Niland mud pots; Reclamation 1905-06 flood photos (PD); NASA Earth Observatory images; NAIP of the Salton City grid.

## Added 2026-12-20 evening (after the user's plan OK)
- Salinity Dec 2025: TDS 82,000-90,000 mg/l at three sampling points (California Natural Resources Agency, "Annual Report
  on the Salton Sea Program", 2026, Appendix A.3, p. 65). Ocean ~35,000 -> say "more than twice as salty as the ocean".
- Inflow: stable after mitigation flows ended in 2017 through 2022; 2023 987 thousand acre-feet; 2024 906; 2025 890
  (same report, p. 62, Table 4: "driven in large part from conservation").
- Shoreline 2025 ~ -244.5 ft NAVD88; exposed acreage in 2025 about 20,000 acres SMALLER than projected in 2018 (higher inflows
  than modelled) (same report, p. 66). -> do not dramatise "faster than expected".
- Species Conservation Habitat: ~9,500 acres at full build-out, ~15 square miles, cost nearly half a billion dollars; first
  ponds (over 2,000 acres, "a little over three square miles") filled in March 2025; construction to 2028; program goal 15,000
  acres of habitat (same report, executive summary).
- Area: Wikipedia infobox/lead "A 2023 report put the surface area at 318 square miles" (Pacific Institute 2023). Say
  "about 320 square miles" only with that source; prefer our own measured shoreline maps.
- Salton City (Wikipedia lead, ref 4): "capable of supporting 40,000 residents on 12,000 residential lots" vs M. Penn Phillips
  article "25,000 residential lots" -> sources disagree: say "planned for about 40,000 people", no lot count.
  2010 census: "81% of the surveyed lots in Salton City remain undeveloped, and 38% of the habitable residences ... unoccupied".
  1970s: shoreline buildings incl. the marina abandoned because of the rising sea (Wikipedia, ref 9/13).
- Visitors: Wikipedia "More than 1.5 million visitors visited annually at the peak" (ref 30); "more than Yosemite" only in
  press -> attribute ("by some counts") or drop.
- 1976 Kathleen "put Bombay Beach completely underwater" (Wikipedia ref 33). Berm date: not found -> say only "a dike now
  rings what is left" if a photo shows it; else skip.
- North Shore Beach and Yacht Club: Albert Frey design, opened ~1959-60 (BoR says 1960), closed after early-1980s flooding,
  restored with a $3.35 M grant and reopened 1 May 2010 as museum/community centre; National Register 2015 (Wikipedia).
- Geothermal: Salton Sea Unit 1 commercial operation 1982 (BHE Renewables); 10-11 plants, ~345 MW net / ~430 MW nameplate.
- Hell's Kitchen: 4th District Court of Appeal, 11 Aug 2026: Imperial County's approval did not show enough Colorado River
  water; remanded (California Courts newsroom; Courthouse News). Jan 2025 trial court had sided with the company. News: keep
  to one line in the ending (news topics hold worst).

## Round 2 for length (2026-12-20 night)
- Slab City: Camp Robert H. Dunlap (Marines, artillery), opened Oct 1942, ~250,000 acres; buildings removed, concrete slabs
  left; disbanded 1961 per one source (NOT 1956); Salvation Mountain by Leonard Knight begun 1984, collapsed 1989, named a
  Congressional National Folk-Art Treasure 2002 (Wikipedia "Slab City", "Camp Dunlap"; DesertUSA).
- New River: flows north from Mexicali; Regional Water Quality Control Board 7 resolution 1961 "polluted by raw sewage
  discharges from the City of Mexicali"; 1979 resolution 79-34 "gross pollution"; pathogen TMDL 2002; 2021 "conditions
  improving" (waterboards.ca.gov/rwqcb7 New River program). Inflow from Mexico = a column in SSMP 2026 Table 4.
- Birds: USFWS refuge page: 90-95 % of California's original wetlands gone -> Salton Sea a key stop on the Pacific Flyway;
  FWS species page: "most diverse array of bird species of any national wildlife refuge"; >124,000 shorebirds of 25+
  species. Refuge set aside 1930, 35,000 acres (BoR). "400 species" unverified -> do not use.
- Niland Geyser ("W9"): moving mud pot, known since 1953, moving since ~2016 toward the Union Pacific line and SR-111;
  Caltrans "SR-111 Niland Geyser Mitigation Project": temporary road + underground works, $11.7 million, ~two-week closure
  Sept-Oct 2019, reopened 10-11 Oct 2019 (dot.ca.gov District 11). Steel wall: not in these sources -> skip.
- Geothermal: BHE Renewables lists 10 plants in its Imperial Valley project (Wikipedia: 11) -> "about ten".
- IID formed 1911 to take over the bankrupt California Development Company (BoR).
