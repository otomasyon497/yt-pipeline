# Far Northern California: research (10 Jan 2027 long video; topic approved by the user 2026-12-14)

Region to define and measure: the counties north of the Sacramento Valley floor. Candidate set: Del Norte, Siskiyou, Modoc,
Humboldt, Trinity, Shasta, Lassen (7) + Mendocino, Tehama, Plumas as "maybe". Decide by the map, state it in the video.

## Search notes so far (leads, NOT verified: open a primary source before a line goes into the script)
- State of Jefferson: Gilbert Gable (mayor of Port Orford), Randolph Collier; roadblock on US 99 south of Yreka 27 Nov 1941;
  governor John Childs 4 Dec; ended after Pearl Harbor (Oregon Encyclopedia oregonencyclopedia.org/articles/state_of_jefferson).
- Highway 1: King Range "too rugged for highway building" (BLM page); King Peak 4,088 ft, 3 miles from the sea; Route 56 extended
  1933; turns inland near Rockport. No primary engineering record found yet.
- From rivals, to check: Northwestern Pacific railroad 23 Oct 1914, closed 1998; Last Chance Grade tunnel 2.5-3.5 bn USD;
  Redwood NP 1968/1978; Kennett; Shasta Dam 1938-45; two thirds of the rain / three quarters of the people.

## Chapter idea (to test against the research)
0 hook (1964, hit twice) | 1 the valley ends at Redding (terrain, measured) | 2 the coast that refused a road and a port |
3 1964: the wave and the flood | 4 the water went south (Shasta, Trinity, Kennett) and the Klamath dams came down |
5 trees: boom, parks, owl, cannabis | 6 whose land (federal share), fires | 7 Jefferson 1941 -> 2025 | ending

## TODO, in this order
1. Data: county population 1900-2025 (Census API + PEP co-est2025 + Forstall 1900-90), region share of people vs land; flat-land
   share from 3DEP; federal land share (BLM SMA). 2. 1964 tsunami + flood (NOAA/NCEI, USGS, CA DWR). 3. Klamath dams (KRRC, FERC,
   USGS). 4. Shasta/Kennett/Trinity (USBR). 5. timber jobs, Redwood NP (NPS), owl (USFWS). 6. fires (CAL FIRE). 7. Prop 50 result.

## 1964 (search results 2026-12-14; open the primary pages before use)
- Tsunami, Crescent City, night of 27-28 Mar 1964: 11 dead in the town (NPR); 13 in all California (NOAA NCEI via NBC); 29 blocks
  inundated, nearly 300 homes/businesses damaged or destroyed (AGU abstract 2013AGUFMNH43A1733V); wave ~20-21 ft.
  Primary: nps.gov/parkhistory/online_books/redw/history12b.htm (Redwood NP history: 150 stores/motels destroyed or badly damaged).
- Christmas flood, 21-23 Dec 1964: Eel at Scotia 752,000 cfs; 47 dead over the wider event (NPS) vs 19 (Wikipedia: scope differs);
  towns Klamath (15 ft under water), Pepperwood, Weott, Myers Flat, Orleans ...; 16 state highway bridges, most on US 101.
  Primary: USGS OFR 65-130 (Rantz), pubs.usgs.gov/of/1965/0130/report.pdf; nps.gov/redw/learn/historyculture/thenandnow7.htm;
  nps.gov/parkhistory/online_books/redw/history12a.htm.

## Population and land (VERIFIED 2026-12-14; data/make_population.py -> data/population.tsv; Census counts, PEP v2025, 2020 Gazetteer)
REGION = the seven northernmost counties: Del Norte, Siskiyou, Modoc, Humboldt, Trinity, Shasta, Lassen.
- Land 26,298 sq mi = 16.9 % of California, BIGGER THAN WEST VIRGINIA (24,041). People 433,981 (July 2025) = 1.10 % of 39,355,309.
  16.5 people per sq mi vs 300 in the rest of the state (18 times). (GTA's "size of Ohio" uses a wider region: do not copy.)
- Share of California's people: 1900 5.24 % -> 1950 1.68 % -> 2000 1.23 % -> 2025 1.10 %. All seven counties are smaller than in 2020.
- The seven lost 13,998 people 2020-25. Components (Apr 2020-Jul 2025) are in the tsv: deaths beat births in EVERY one of the seven.
- Own peaks: Modoc 9,686 (2010; 9,678 in 1950 already) -> 8,426; Lassen 34,895 (2010) -> 28,117 = -19.4 % (prisons: CCC Susanville
  closed 2023, CHECK); Del Norte 17,771 (1960) -> 14,580 (1970) = -18 % across 1964 (tsunami, flood, mills: CHECK the cause).
- Humboldt 1960 104,892 -> 1970 99,692; Trinity 9,706 -> 7,615 in the same decade.

## Klamath dams (search 2026-12-14; leads, open the pages before use)
- Four dams out by autumn 2024; "largest dam removal project completed to date", > 640 km of habitat reopened (USGS publication page
  "rewilding upper klamath river basin rapid recolonization chinook salmon following"). Over 20,000 chinook went up past the old dam
  sites in two years (Inside Climate News, 27 Aug 2026). 2026: low snow, warm water, a parasite outbreak = not a fairy tale.
- OURS: Sentinel-2 wipes of Copco / Iron Gate reservoirs (summer 2022 full -> summer 2024/2026 river). Reservoir area: look up (KRRC/FERC).
## Politics, the live end of the Jefferson story (Wikipedia/Ballotpedia via search; CHECK with the CA Secretary of State)
- Prop 50 (Nov 2025) redrew the congressional map. CA-1: 2 Jun 2026 special (old lines) James Gallagher (R) 62.1 %; 3 Nov 2026 general
  (new lines) Mike McGuire (D) 58.98 % vs Gallagher 41.02 % (provisional). New CA-1: Harris 54.5-42.3 in 2024.
  Which far-north counties went to which new district: CHECK the map (statute AB 604). Tell it neutrally: who represents
  the north, no party judgement.
## Tools ready: data/measure_land.py (slope: 3DEP; federal: BLM SMA layer 1 of
  gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_LimitedScale/MapServer)

## Federal land (OUR MEASUREMENT, VERIFIED 2026-12-14, BLM SMA inside the seven counties)
- 54.9 % of the region is federal (USFS 42.6, BLM 9.9, NPS 1.6, FWS 0.7). Trinity 75.8 %, Del Norte 70.8, Modoc 63.5, Siskiyou 62.4,
  Lassen 56.5, Shasta 40.1, Humboldt 22.2.
- Klamath town 1964 (NPS thenandnow7.htm, read): flood "wiped out the town"; up to 15 in of rain in 24 h; 47 deaths over five states;
  Douglas Memorial Bridge: two sections and the northern approach washed away. Crescent City: 32 tsunamis recorded since 1933,
  five with damage; Front Street "obliterated" in 1964.

## Flat land (OUR MEASUREMENT, VERIFIED 2026-12-14, 3DEP 0.001 deg, slope under 5 degrees)
- Region 35.5 % (mean slope 11.7 deg). Trinity 5.0 % (under 2 deg: 1.7 %), Humboldt 10.0, Del Norte 10.1, Siskiyou 30.3, Shasta 34.9,
  Lassen 55.1, Modoc 73.2 (a lava plateau at 1,464 m median: flat but high and dry). For scale: West Virginia 19.4 %, Ohio 80.2 %.
  -> honest story: the WEST has no flat ground, the EAST has flat ground but no water, harbour or road.
