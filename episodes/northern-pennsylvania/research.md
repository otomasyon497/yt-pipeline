# Northern Pennsylvania: research (17 Jan 2027 long video; topic approved by the user 2026-12-14, demand re-checked 2026-12-18)

Region: the state's own "Pennsylvania Wilds", 12 counties (Cameron, Clarion, Clearfield, Clinton, Elk, Forest, Jefferson, Lycoming,
McKean, Potter, Tioga, Warren; the state also counts part of Centre, left out here). Sullivan (13/sq mi) is just east of it: show it
on the map but keep the numbers to the 12, said once in the video. Deep core for the map: Cameron, Forest, Potter, Sullivan.

## Population and land (VERIFIED 2026-12-18; data/make_population.py -> data/population.tsv; Census counts, PEP v2025, 2020 Gazetteer)
- Wilds 12: land 10,245 sq mi = 22.9 % of Pennsylvania (bigger than Maryland 9,711 or New Jersey 7,355). People 481,664 (July 2025)
  = 3.69 % of 13,059,432. Density 47 per sq mi vs 365 in the rest of the state (almost 8 times).
- **FEWER PEOPLE THAN IN 1900:** 499,856 (1900) -> 518,803 (1910) -> 539,497 (1980 high) -> 481,664 (2025). The state went from
  6,302,115 to 13,059,432 (x2.07). Share: 7.93 % (1900) -> 4.85 % (1950) -> 3.69 % (2025).
- Below their own peak: Sullivan -51.7 % (12,134 in 1900 -> 5,856), Potter -48.1 % (30,621 in 1900 -> 15,897), Cameron -44.9 % (7,644
  in 1910 -> 4,211, the least populous county in the state: CHECK it is the smallest; yes in our tsv for the 19 counties, confirm for
  all 67), Forest -40.1 % (11,039 in 1900), McKean -31.2 % (56,673 in 1940), Jefferson -31.4 %, Clearfield -24.3 % (103,236 in 1920).
- Forest County 4,946 (2000) -> 7,716 (2010): the jump is SCI Forest, a state prison at Marienville, first inmates 28 Oct 2004
  (DOC). Count inmates in the 2010/2020 census (group quarters, Census API P5/P42) before saying "one in three".
- 2020-25: deaths beat births in EVERY one of the 12 (PEP components in the tsv; e.g. Potter 822 births, 1,263 deaths).
- Lowest densities in the state (sq mi of land): Cameron 10.6, Sullivan 13.0, Potter 14.7, Forest 15.5.

## Our measurements (VERIFIED 2026-12-18, data/measure_land.py)
- PUBLIC LAND (USGS PAD-US 4.1 Fee layer, fed + state + local, inside the 12): **34.1 %**. State forests (DCNR) 17.1 % = 1.13 M acres,
  Allegheny National Forest 7.8 % = 514,033 acres (matches the USFS 513,175), State Game Lands 6.1 % = 404,013 acres, state parks
  0.8 %, other state 2.5 %. Cameron 59.6 %, Clinton 57.2, Elk 53.1, Forest 47.5, Potter 42.0, Warren 32.6, Lycoming 32.0, McKean
  31.1, Tioga 25.5, Clearfield 22.0, Jefferson 12.4, Clarion 7.0. (1.7 % more with an unknown manager is NOT counted.)
- FLAT LAND (3DEP 0.001 deg, slope under 5 deg; same method as WV 19.4 %, Ohio 80.2 %): region 39.7 % (mean slope 8.3 deg, median
  ground 508 m). Cameron 24.0 %, Potter 24.2 %, Lycoming 34.1, Clinton 34.8 ... Clarion 51.4, Forest 51.6. Lancaster County (farm
  country, for scale) 82.6 % at 132 m. -> honest story: not a wall of mountains like WV; a HIGH plateau (500-600 m) whose flat tops
  are cold and thin-soiled, cut by deep valleys where the towns had to squeeze in. Potter and Cameron: only a quarter is flat.
- PRISON (Census 2020 PL P5): Forest County 6,973 people, 2,653 of them in adult correctional facilities = 38 % (2010: 2,179 of
  7,716). SCI Forest (Marienville) took its first inmates 28 Oct 2004 (DOC). Without them Forest has ~4,300 people.
- SMALLEST COUNTIES of all 67 (PEP 2025): Cameron 4,211, Sullivan 5,856, Forest 6,614 (Fulton 14,483 next): the three least
  populous counties in Pennsylvania are all here.
- AUSTIN (Potter): 482 people in 2020 (Census PL); "approximately 2,500" when the dam broke (ASDSO). Emporium (Cameron's seat) 1,923.

- GAS WELLS (OUR COUNT, data/count_wells.py on PA DEP's SPUD Data Report 2000-01-01..2026-12-17, unconventional, drilled): whole
  state 15,424; **Wilds 12: 3,643** (Tioga 1,313, Lycoming 1,268, Elk 251, Clearfield 153, McKean 150, Potter 138, Cameron 125,
  Clinton 120); next door Susquehanna 2,230, Bradford 2,035. Wilds by year: 61 (2008) -> 557 (2010) -> **757 (2011, peak)** -> 387
  (2012) -> 55-145 a year since 2016. Meanwhile the 12 went 511,629 (2010) -> 481,664 (2025) = -29,965; Tioga 41,981 -> 40,502,
  Lycoming 116,111 -> 112,587, Bradford 62,622 -> 59,600.
- Forest share of Pennsylvania: 57 % (16.6 M acres, USFS FIA resource update, 2020 data; 58 % of land without water) -> use
  "almost three fifths" or "57 percent". The c. 1907 low (32 %) still needs a primary (DCNR / Forest Service history).
- Cherry Springs: DCNR history page says Gold Level International Dark Sky Park in June 2008, "the second in the world"; Wikipedia says
  11 Jun 2007. Use "one of the first International Dark Sky Parks" unless DarkSky's own page settles it (its listing shows 2008).
- Kinzua people moved: ~600 Seneca (Wikipedia), "150 families" (WNY PBS), "more than 600 families" (Ohi:yo' project) = conflict.
  Script: "hundreds of Seneca families" unless a Corps / Seneca primary gives a number. Two resettlement sites: Jimersontown and
  Steamburg (New York). Construction from Oct 1960; dam done 1965; reservoir filled 1966-67; court allowed the taking 14 Apr 1958.

## Primary pages read 2026-12-18
- AUSTIN DAM (ASDSO "Dam Failures and Lessons Learned", damfailures.org, read): concrete gravity dam, 50 ft high, 544 ft long, built
  May-Nov 1909 on Freeman's Run for the Bayless Paper Mill, "the primary employer"; budget $85,000, owner pressed the engineer to cut
  costs; slid and cracked in Jan 1910 (18 in at the toe, 31 in at the crest) and was NOT properly repaired; 15-17 Sep 1911 rains filled
  it; 30 Sep the level was within half an inch of the spillway, leakage rising; the mill superintendent refused to open the outlet;
  collapse between about 2:00 and 2:15 pm; Austin and Costello "effectively destroyed"; **78 dead**; damage $3-6 M. Engineer Hatton:
  "poor judgment upon my part".
- PITHOLE (PHMC-style marker "Pithole City Vanishes", erected 2026 by Friends of Drake Well, hmdb 314700, read): fires (18 buildings
  on First Street, April 1866), production under 1,000 barrels a day, **280 people in 1870**, charter annulled after 7 years, land once
  valued at $2 million bought by the county commissioners for **$4.37** in 1878; buildings moved or sold as lumber.
- KINZUA (National Archives "Text Message" blog, read the summary): **16 Sep 1966** the Corps "drowned over 10,000 acres of Seneca
  land" in Pennsylvania and New York; the 1794 Treaty of Canandaigua, signed by George Washington, recognized it as Haudenosaunee land.

## Leads from search 2026-12-18 (NOT verified: open a primary source before a line goes into the script)
- OIL. Pithole (Venango County, just west of the 12): Frazier well 7 Jan 1865, town laid out May 1865; ~15,000 people (PHMC marker
  says "a boom town of 15,000"); price glut to $2.50/barrel 1866; 281 people in 1870 (census); borough charter revoked Feb 1877; land
  sold back to the county 1878. Primary: PHMC marker text (hmdb 314700 / explorepahistory marker 1-A-9D), Drake Well Museum.
- Bradford field (McKean): producing wells 4,000 -> 11,200 (1879-80); ~23 M barrels in 1881; "77 % of the world's oil in 1881" vs "83 %
  / 90 % of US output" = disputed shares, do not use without a primary; McKean's population nearly x5 in the 1880s (CHECK against our
  tsv: 1880 is not in Forstall's 1900-90 file, need 1880 census); "exhausted" by 1900, 2 M barrels in 1906 (DCNR Mineral Resource
  Report 21?). "First billion-dollar oil field" = museum slogan, attribute or drop.
- LUMBER (from the Atlas transcript; check each): Penn's Woods > 90 % forest in 1682; c. 32 % in 1907 (search: "by 1900 more than
  60 % lost"); Williamsport mills sawed > 8 bn ft of white pine 1868-1906; Susquehanna Boom finished 1851, ~7 miles, 352 cribs, held
  up to 300 M board feet; 1894 flood broke it; removed 1909. Fires ~350,000 acres a year in the early 1900s. "Pennsylvania Desert".
  Rothrock first Commissioner of Forestry 1895; purchase law 1897; first state forest purchase 1898, Young Womans Creek (Sproul SF)
  (DCNR, read in search); 443,000 acres by 1904; state forests now ~2.2 M acres. Laquin last log 6 Aug 1925, abandoned by 1941;
  Masten last log 18 Sep 1930.
- AUSTIN DAM (Potter County), Sat 30 Sep 1911: concrete dam of the Bayless pulp and paper mill; 78 dead (Greene & Christ 1998; range
  50-149; early press "600"); town ~3,000 that day (CHECK; 2,300 in 1910 census?); mill rebuilt then closed 1944 (CHECK); Austin today
  ~500 (2020 census, CHECK). Primary: USGS/ASCE case study (damfailures.org case-study austin-bayless), 1911 newspapers (Chronicling
  America), Austin Dam Memorial Association. Photos: LOC has 1911 flood photos (CHECK PD).
- PUBLIC LAND. Allegheny National Forest: proclamation 1675, 24 Sep 1923; 513,175 acres now; bought under the Weeks Act 1911
  (412,000 acres approved Dec 1921; "about $1 an acre" expected); nicknamed the "Allegheny Brush-patch". State Game Lands: CHECK
  acreage in the 12. CCC: Pennsylvania had more camps than any state but California (Atlas: check NPS/CCC legacy).
- ELK: 50 elk from Yellowstone by train, 26 Jan 1913 (PGC); 177 released 1913-26; native elk gone by 1867-77 (accounts vary); herd
  ~1,400 now (PGC). Benezette (Elk County).
- THE ROAD WENT SOUTH: I-80 Keystone Shortway dedicated 17 Sep 1970 at Milesburg, 313 miles (FHWA "byday" fhbd0917); an interstate
  along the northern tier (US 6) was once identified as part of I-84 (CHECK primary: FHWA / PennDOT history). No east-west interstate
  across the north today (CHECK: US 15 north of Williamsport signed I-99 since 2014? find the date).
- KINZUA DAM (Warren County): built 1960-65, Army Corps; closed / flooding Sep 1966 (National Archives blog) vs "completed Dec 1965";
  over 10,000 acres of the Allegany Reservation (nearly one third) condemned; ~600 Seneca (about 150 families) moved; the Cornplanter
  Tract (Pennsylvania) mostly under water; the 1794 Treaty of Canandaigua broken (courts: Congress may override treaties); hamlets
  Kinzua, Corydon, Sugar Run, Cornplanter; townships Kinzua and West Corydon dissolved. Primary: USACE Pittsburgh District page,
  National Archives "Text Message" blog, Seneca Nation. Then-and-now: USGS historical topo (Kinzua / Cornplanter quads, pre-1960).
- GAS: unconventional wells 2004 - Apr 2016: 6,751 statewide, Lycoming 933, Tioga 913 (DEP table); permits by Mar 2015: Bradford 3,575,
  Tioga 1,818, Lycoming 1,709. -> MEASURE ourselves from the DEP SPUD Data Report (current counts per county). Bradford 62,622 (2010)
  -> 59,600 (2025) in our tsv even with the most wells. Bradford is NOT in the 12: decide whether the gas chapter shows Tioga + Lycoming
  (in the 12) with Bradford next door.
- DARK SKY: Cherry Springs State Park (Potter), International Dark Sky Park 2008 (CHECK DarkSky.org). Night lights (VIIRS) for the hook.
- Cameron County: "fewest people of any county in Pennsylvania" (CHECK all 67).

## Chapter idea (to test against the research)
0 hook: twice the people statewide since 1900, fewer here (night-lights map: the dark between Pittsburgh, Erie, Buffalo, Scranton,
  Harrisburg) | 1 the ground: a plateau cut into deep valleys, thin soil, little flat land (OUR measurement) | 2 oil came first: Pithole,
  Bradford | 3 the trees: the cut, the "desert", Austin 1911 | 4 the state bought the wreck: state forests, ANF, game lands, CCC, elk
  (OUR measurement: public share) | 5 the road went south (I-80) and the river was dammed (Kinzua 1965) | 6 the gas came, the people
  did not (wells vs people, deaths over births) | ending: the forest came back, the people did not; the darkest sky in the East.

## TODO, in this order
1. Measurements: public land share of the 12 (PAD-US), flat land (3DEP, same method as West Virginia / N. California), forest share
   (NLCD 2021), night lights. 2. Austin 1911 primaries. 3. Kinzua primaries + topo then/now. 4. Pithole + Bradford primaries.
5. Lumber primaries (DCNR, PHMC). 6. Gas wells per county (DEP SPUD). 7. I-80 / I-84 history. 8. Prison count in Forest County.
9. Photos and film per chapter (LOC, PA State Archives via Commons, HAER). Then outline + word budget, 5 titles, 3 openings -> gate 1.

# Second pass, 2026-12-18 afternoon (pages read unless marked)
- FOREST LOW: 32 % of Pennsylvania (about 9.2 M acres) in 1907 (Penn State forest facts; Philadelphia Inquirer forest map) vs about
  90 % before settlement; 57-59 % today (USFS FIA 2020: 57 %; Penn State: 59 %, steady since 1965). Script: "about a third" in 1907,
  "almost three fifths" today. 1908: almost a million acres burning (search only: attribute or drop).
- AUSTIN, more (NWS State College centenary page, read): dam a half-mile above Austin, built 1909 for the Bayless Pulp and Paper Mill;
  trouble from the start (flooding downstream Jan 1910); 30 Sep 1911 a SUNNY day, reservoir full and spilling; a small hole on the
  western end; burst in the afternoon (NWS 2:30 pm; ASDSO 2:00-2:15 pm -> script says "that afternoon"). Austin "nearly 3,000" by 1910
  (PHMC-type marker, search), "approximately 2,500" (ASDSO), 2,000 (NWS) -> script: "a mill town of a few thousand people". 78 dead
  (ASDSO). The mill survived the 1911 flood and a 1942 flood (marker, search; closure year still unverified: do not say). Second
  deadliest flood in Pennsylvania after Johnstown 1889 (Wikipedia: CHECK before use or drop). Do NOT use NWS's water volume.
- PITHOLE, more (American Oil & Gas Historical Society, read): Frazier well gushed 7 Jan 1865, 650 barrels a day, "the first U.S. oil
  gusher"; more gushers 17 and 19 Jan (~800 a day); lots sold at $3,000 per half acre; ~3,000 teamsters hauled barrels; first oil
  pipeline 1865 (five miles to a railroad). Peak population: the "Pithole City" markers say 15,000; sources range 10,000-20,000 ->
  script "around fifteen thousand people, by the historical marker's count" or "thousands". 280 in 1870 and $4.37 in 1878 (marker,
  read earlier).
- BRADFORD OIL (search, 2026-12-18): AOGHS: output peaked 1881, "more than 27 million barrels ... more than 75 percent of the world's
  total output that year"; a museum page says 77 % of the world (1881); the Penn-Brad Oil Museum: 83 % of US output (other baseline).
  Harper: "the world's first giant oil field", ~85,000 acres in McKean County PA and Cattaraugus County NY. Script: "for a moment in
  1881, the field around Bradford produced about three quarters of all the oil on Earth" -> attribute to the oil historians (AOGHS);
  open aoghs.org/stocks/engineers-petroleum-company or the Bradford page before the script locks.
- WILLIAMSPORT MILLIONAIRES: the 1947 PHMC marker says it "at one point boasted more millionaires per capita than any other city in
  the United States"; a dozen towns make the same claim -> script: "it claimed more millionaires per person than any city in
  America" (the claim, never the fact). Millionaires' Row on West Fourth Street (lumberheritage.org). Logs came by rail more cheaply
  than by river by the late 1880s (marker).
- PEPPER HILL FIRE (NWCG "6 Minutes for Safety" day-in-history + wildfire.gov Lessons Learned, search): 19 Oct 1938, crews from the
  Hunts Run CCC camp (S-132) near Emporium, Cameron County; a fire run caught nine, killed eight, injured one; fuels dry after a drought
  and an early frost; memorial along Route 120 ("CCC Memorial Highway"); marker in Emporium 2016. Wildland firefighters still study it.
- KINZUA, more (search): Kennedy's reply to Seneca President Basil Williams, 9 Aug 1961 (American Presidency Project): construction
  would continue, flood control needed, help offered with relocation. 1964: the Corps moved the memorial and the remains of Cornplanter
  and more than 300 of his people (Wikipedia via search: CHECK). Johnny Cash, "As Long as the Grass Shall Grow" (Peter La Farge), 1964
  album Bitter Tears, about the Seneca and the dam (CHECK).
