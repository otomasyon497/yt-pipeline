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

# Second research pass, 2026-12-17 (pages opened and read unless marked LEAD)

## 1964, twice in one county (VERIFIED)
- TSUNAMI, night of 27-28 Mar 1964, Crescent City (Del Norte). Great Alaska earthquake M9.2. First surge 11:50 pm, flooding like
  the harmless one of May 1960; after the second, about 40 minutes of nothing: people went back to the shore; third a little before
  1 am; the harbour drained "and people could see the seafloor in the moonlight"; the FOURTH was the largest, nearly 22 ft above low
  water (Humboldt State / Redwood Coast Tsunami Work Group, rctwg.humboldt.edu/node/1522).
- Damage: 29 city blocks with 172 businesses, 91 homes and 12 house trailers damaged or destroyed; 21 boats sunk; ~1,000 cars
  (NOAA NGDC report by Lander et al. 1993, dnr.wa.gov copy of noaa 13442). Cost 11-16 M USD by later estimates (early one 7.4 M).
- Deaths: TEN drowned in Crescent City + ONE at the mouth of the Klamath (Sgt. Donald McClure) = the plaque's eleven (NOAA).
  NPS/NPR say eleven in the town. Script: "eleven people died along this shore". California total 13 (rctwg).
- Second Street, the old heart of town: three blocks removed, a walkway, "no businesses returned to the area" (rctwg).
- FLOOD, 21-23 Dec 1964: up to 22 in of rain in 48 h in the Eel basin. Eel at Scotia 752,000 cfs ("phenomenal"), 10 ft over 1955.
  Klamath near Klamath 557,000 cfs, above 1861-62 and 1955. "The town of Klamath was virtually obliterated"; Pepperwood, rebuilt after
  1955, "was obliterated"; Weott, Myers Flat, South Fork, Stafford almost completely devastated; Weitchpec destroyed; 4,000 cattle;
  railroad shut for months (it carried ~75 % of the area's lumber) (USGS open-file report 65-130, Rantz, pubs.usgs.gov/of/1965/0130).
- Douglas Memorial Bridge (US 101) washed out; US 199 closed (NPS Redwood history ch. 12, web.archive.org copy).
- So: the SAME COUNTY lost its downtown to the sea in March and its second town to the river in December, nine months apart.
  Del Norte 17,771 (1960) -> 14,580 (1970) = -18 % (Census). Do NOT say the disasters alone caused it: mills closed too.
- Scale idea (CHECK source): 752,000 cfs is more than the Mississippi's average at New Orleans (~600,000, NPS).

## The road and the railroad
- BLM: the King Range coast "was too rugged for highway building, forcing State Highway 1 inland"; King Peak 4,088 ft, 3 miles from
  the sea; 68,000 acres, 35 miles of coast; the nation's first National Conservation Area (1970) (blm.gov/visit/king-range-...).
- Highway 1: coastal line added to the plans 1933, still drawn on the 1953 state map; moved to Rockport-Leggett in 1984
  (gribblenation + Wikipedia agree; chapter number disputed, do not quote it).
- Last Chance Grade (US 101, Del Norte): 3 miles; one-way control ~9 years until 2023; detour 8 hours (county supervisor Howard);
  tunnel about 6,000 ft, longest Caltrans ever; USD 180 M for design approved Aug 2026 (ijpr.org 21 Aug 2026); ready to build 2031
  (Caltrans release, search only); cost 2.1 bn (2024) to 2.5-3.5 bn (2026, CTC via Tunnels & Tunnelling, search only).
- Railroad: last spike at Cain Rock 23 Oct 1914; stopped 1998; the line is becoming the Great Redwood Trail (agency since 2022) (LEAD:
  scc.ca.gov/grta, Courthouse News).

## Trees
- ~2 M acres of old redwood before logging; by the 1960s almost 90 % logged; 5 % left today; Redwood NP 1968, enlarged 1978 by over
  10,000 acres (nps.gov/redw area-history).
- 1978 enlargement "put many timber workers out of work"; severance up to USD 45,000; few retrained; incomes "dropped steeply in the
  two counties"; the prison in one county "produced about 1,800 jobs" (GAO HRD-94-16BR).
- Over 250 sawmills in Humboldt County by 1950 (LEAD: state parks history pdf, not opened). Del Norte: 4 of 17 mills left when the
  prison came, unemployment 20 % (Prison Legal News 1998: attribute).
- Owl listed 1990; federal sales stopped by a judge 1991; Northwest Forest Plan 1994 (search only; region-wide job figures disputed).
- Cannabis: Humboldt farms 905 -> 721 licences in four months (Oct 2021-Feb 2022, North Coast Journal, search only).

## Water
- California gets 75 % of its rain and snow north of Sacramento; 80 % of the demand is in the southern two thirds (DWR page, read).
- Shasta Dam 602 ft, 1938-45; holds ~41 % of the CVP's stored water (USBR). Kennett lies under about 400 ft of water (JPR As It Was).
- Trinity: dams finished 1964 (the same year!); up to 90 % of the river's yearly flow at Lewiston sent to the Central Valley; 109
  miles of salmon water blocked (Federal Register 17 Nov 2000, read). Since 2000 more water stays in the river.
- Klamath dams: four removed 2022-24, 2,200 acres of lakebed freed (USGS); built 1918-62; over 400 stream miles open (USGS/NOAA);
  30,000+ salmon died in 2002; over 20,000 chinook in two years after; 2026 drought still hurts (Inside Climate News 27 Aug 2026).

## The people the government sent
- TULE LAKE (Modoc): camp for Japanese Americans, two thirds of the 120,000 were US citizens; built for 12,000, peak 18,789 (NPS).
  Modoc County had 8,713 people in 1940 and 8,426 today: the camp held MORE THAN TWICE the county (own comparison). Closed March 1946.
  Tone: plain and respectful; "incarcerated", never "lived there by choice".
- PELICAN BAY opened 1989; Del Norte 18,217 (1980) -> 27,507 (2000), prisoners are counted. 2018: ~2,600 inmates, ~1,100 staff
  (county CEDS 2020). SUSANVILLE: California Correctional Center closed by 30 Jun 2023; Lassen -19.4 % since 2010.

## Fire (OUR MEASUREMENT, VERIFIED: data/measure_fires.py, CAL FIRE/FRAP perimeters, overlaps counted once)
- 27.8 % of the seven counties burned 2000-2025 (7,497 sq mi); 11.3 % in the fifty years 1950-1999 (older maps miss some fires: say
  "on the state's maps"). TRINITY 55.4 % since 2000, 38.9 % in 2020-21 alone; Del Norte 37.6; Siskiyou 34.1; Shasta 29.4; Lassen 25.1;
  Modoc 12.7; Humboldt 9.0.
- Largest inside: August Complex 2020 (397,574 acres inside, over 1 M in all), Rush 2012, Carr 2018, Monument 2021, Dixie 2021.
- Carr 2018: started by a trailer part on the road, 111 F; an F3-strength fire tornado in Redding; 97 % of Whiskeytown burned (NPS).

## Power
- 1941: Jefferson proclaimed on the Siskiyou courthouse steps in November; newsreels came; Pearl Harbor ended it; the point was ROADS
  (Oregon Encyclopedia). Siskiyou, Del Norte, Trinity, Modoc endorsed it + Curry, Oregon. Delaplane won a Pulitzer for the story.
- Prop 50 (4 Nov 2025): about 64 % yes statewide, every North State county voted no (NSPR, preliminary). From the 2026 election the new
  District 2 joins Shasta, Siskiyou, Modoc, Trinity, Del Norte, Humboldt with Marin at the Golden Gate; Lassen stays in District 1
  (Shasta Scout, KTVU/Fox LA). Neutral wording only; no result of Nov 2026 in the script unless the certified page is opened.

## Third pass, 2026-12-17 evening (for the narration)
- Last Chance Grade: parts moved 40 ft sideways, 30 ft down since the 1930s; 449 miles / 8 hours around; one-year closure = up to 3,800 jobs,
  USD 456 M (LA Times via Yahoo, Caltrans manager Matteoli); cost 2.5-3.5 bn (CTC, Tunnels & Tunnelling 2026); a Caltrans memo says 6 hours.
- Mills: Humboldt 24 -> 160 in four years by 1949; 174 in 1953, 1.25 bn board feet (Cal Poly Humboldt special collections); about one working
  person in two in lumber in the 1950s; output peaked 1959; the shift away began early/mid 1960s "before most environmental regulations" (Hackett).
- Tallest tree 379 ft (NPS redw FAQ). Mississippi 600,000 cfs at New Orleans (NPS riverfacts).
- Douglas Memorial Bridge: western stub with its pair of concrete bears preserved (Wikipedia; confirm with NPS).
- PICTURES 1964: flood film archive.org car_000260 (public domain mark, 27:20). Tsunami: Navy report AD0455763 (government photos), a US Army
  photo of Van's Motel in NOAA 13442 (fig. 27), USGS 1960 wharf photo (public domain). Griffin / Crescent City Printing photos are COPYRIGHTED.
