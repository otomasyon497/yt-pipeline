# Mojave Desert: research (started 2026-12-19, for 31 Jan 2027 23:00 UTC)

Region on screen and in every number: EPA Level III ecoregion 14 "Mojave Basin and Range" (US EPA, public domain), four
states (CA, NV, AZ, UT). geo/measure_population.py -> geo/mojave.geojson. Said in the video: "the Mojave, drawn the way
ecologists draw it". Las Vegas lies inside it: it is the exception the video explains, not something left out.
Our Nevada video (nevada-empty) already told Las Vegas 1905/1931, Hoover Dam, Area 51 and the test site: one line each at most.

## Our own numbers
- Area 49,301 sq mi (EPA L3 polygon, equal-area EPSG:5070; includes Lake Mead/Mohave water). 2020 Gazetteer (sum of counties):
  Mississippi total 48,436; Pennsylvania total 46,054; New York land 47,124 / total 54,559; North Carolina land 48,623;
  Alabama land 50,647. Say: "bigger than Mississippi" or "bigger than Pennsylvania" (both true on total area).
- People (2020 census, block groups whose centre of population lies inside): 3,657,878 in 2,117 block groups.
  By state: Nevada 2,312,380; California 1,034,008; Utah 168,324; Arizona 143,166. Clark County (Las Vegas) 2,265,461 = 62 %.
  California parts: San Bernardino 543,783; Los Angeles (Antelope Valley) 403,758; Kern 82,505; Riverside 3,335; Inyo 627.
- 90 % of the people live in 124 cells of 0.05 deg = 1,195 sq mi = 2.4 % of the region. The other ~97.6 % (~48,100 sq mi)
  holds ~366,000 people = ~7.6 per sq mi. Say: "nine in ten of them live on about two percent of it".
- Rain, 1991-2020 NOAA normals (data/rain.py): Los Angeles Downtown 14.25 in; Burbank 13.91; Lancaster 5.90; Las Vegas 4.18;
  Needles 4.32; Twentynine Palms 3.87; Barstow-Daggett 3.77; Death Valley 2.20.
  Max temperature normal: Death Valley 92.0 F, Needles 88.1, Barstow 82.1, LA 74.8.
- Places, census 2000 / 2010 / 2020 (data/places.py):
  California City 8,385 / 14,120 / 14,973; Lake Havasu City 41,938 / 52,527 / 57,144; Bullhead City 33,769 / 39,540 / 41,348;
  St. George 49,663 / 72,897 / 95,342; Victorville 64,029 / 115,903 / 134,810; Hesperia 62,582 / 90,173 / 99,818;
  Apple Valley 54,239 / 69,135 / 75,791; Lancaster 118,718 / 156,633 / 173,516; Palmdale 116,670 / 152,750 / 169,450;
  Barstow 21,119 / 22,639 / 25,415; Needles 4,830 / 4,844 / 4,931; Ridgecrest 24,927 / 27,616 / 27,959;
  Twentynine Palms 14,764 / 25,048 / 28,065; Boron 2,025 / 2,253 / 2,086; Mojave 3,836 / 4,238 / 4,699;
  Baker CDP 735 (2010) / 442 (2020); Searles Valley CDP 1,885 / 1,739 / 1,565; Trona CDP 18 (2010) / 11 (2020) (the CDP is
  only the old core; the town's people are counted in Searles Valley CDP); Pahrump 24,631 / 36,441 / 44,738;
  Las Vegas city 478,434 / 583,756 / 641,903; Henderson 175,381 / 257,729 / 317,610.

## Stories (sources; web-checked 2026-12-19)
### The wall and the rain
- Mojave = smallest and driest of the four North American deserts (Wikipedia "Mojave Desert"; USGS OFR 2004-1007 "more arid
  conditions than other American desert regions"). Say "the driest of North America's deserts" only with USGS wording -> safer:
  "drier than America's other deserts". NPS (Joshua Tree, "deserts"): defined by latitude, elevation, geology and indicator
  plants; "synonymous with the Mojave Desert is the Joshua tree".
- Death Valley 134 F on 10 Jul 1913 (WMO-listed record; disputed by some climatologists) -> "the hottest temperature ever
  recorded on Earth, officially".

### Dead lakes and salt towns
- Lake Manly (Death Valley): ice-age lake, ~100 miles long and ~600 ft deep (NASA Earth Observatory; Water Education Foundation;
  Wikipedia: depth estimates unreliable) -> "about a hundred miles long". Fed by the Amargosa, at times the Mojave and the Owens
  River via Searles and Panamint (USGS 2024 paleohydrology). Lake Manix overflow cut Afton Canyon (USGS OFR 01-245).
  Winter 2023-24 / 2025: a shallow lake came back briefly after record rain (CBS; NASA SWOT PIA26184).
- Borax: Harmony Borax Works, late 1883/1884-1888/89; twenty-mule teams hauled borax 165 miles to the railhead at Mojave, about
  ten days each way (NPS "Twenty Mule Teams"; California landmark 652 "20-mule-team borax terminus").
- Boron: first claim 1913 after boron nodules found while drilling a water well; underground until 1957, then open pit (U.S.
  Borax, now Rio Tinto). California's largest open-pit mine (NASA Earth Observatory); "among the largest borate mines in the
  world"; NASA: with mines in Argentina ~40 % of world supply. Do NOT say "half the world's borax".
- Trona (Searles Lake): American Trona Corporation company town 1914; WWI = only reliable US potash source; American Potash &
  Chemical 1926; Kerr-McGee 1974 did not want a company town; Searles Valley Minerals 2004 (Wikipedia "Trona"; Searles Valley
  Minerals; PBS SoCal "Trona's boom, bust and uncertain future"). Many workers commute from Ridgecrest.

### Built to cross
- Old Spanish Trail 1829 (rivals used it: skip or one line).
- Atlantic & Pacific Railroad (later Santa Fe, now BNSF), 1883: water stops and sidings named alphabetically west to east:
  Amboy, Bristol (later Bengal), Cadiz, Danby, Edison (later Essex), Fenner, Goffs, Homer, Ibis, Java (PBS SoCal Artbound "Ghosts
  of the alphabet railroad towns"; HMdb 310173). Names vary by source: say "named in alphabetical order, A for Amboy, B, C for
  Cadiz, D for Danby..." without the disputed B/E names.
- Route 66 1926; Amboy ~65 people by 1940 (rival; CHECK); Roy's Motel and Cafe 1938; I-40 to the north opened 1972-73 ->
  say "in the early 1970s". Bessie Burris sold Amboy Feb 2005 to Albert Okura (Juan Pollo) for $425,000 cash (Wikipedia Amboy;
  Planetizen 2007). Roy's reopened 28 Apr 2008.
- Kelso Depot (Union Pacific, 1924) now Mojave National Preserve visitor center (NPS) [CHECK year on NPS page].
- Baker: Death Valley record honoured by a 134-ft thermometer (1991; dark 2012, relit 10 Jul 2014) (rival California Uncut;
  CHECK). Baker CDP 735 -> 442 (2010 -> 2020, our numbers).

### The water passes through
- Los Angeles Aqueduct: completed 1913 by the city's water bureau under William Mulholland; opened 5 Nov 1913 at the Sylmar
  cascades before ~30,000 people; "across the Mojave Desert ... by gravity alone"; Jawbone Siphon >8,000 ft across the Mojave
  (ASCE landmark page; LADWP). Length 222-235 miles by source -> "more than two hundred miles". Mulholland "There it is. Take
  it." = not verified: do NOT quote.
- Colorado River Aqueduct (Metropolitan Water District): from Lake Havasu (Parker Dam; lake filling from 16 Oct 1938) 242 miles
  to Lake Mathews; water first flowed Jan 1939; deliveries to the coast from 17 Jun 1941 (USBR Parker Dam page; Wikipedia; MWD
  fact sheet). Rivals used the Arizona National Guard story: skip.
- Mojave River: about 110 miles, flows underground for most of its length; surfaces where bedrock forces it up, e.g. Afton
  Canyon; ends in Soda Lake (USGS OFR 2004-1007; Wikipedia; Berkeley paper).
- Mojave Basin adjudication: lawsuit 30 May 1990 by the City of Barstow and Southern California Water Company; judgment
  10 Jan 1996 ("physical solution" to an overdraft since at least the 1950s); basin ~3,400 sq mi, 5 subareas; California
  Supreme Court 2000 "City of Barstow v. Mojave Water Agency" (Mojave Water Agency documents).

### Washington's desert
- Mojave desert tortoise listed threatened 2 Apr 1990 (USFWS 1990 news release; final rule): threats incl. road building,
  energy and mineral development, off-road vehicles.
- California Desert Protection Act, signed 31 Oct 1994: Death Valley and Joshua Tree monuments became national parks, Mojave
  National Preserve created (NPS says 1.6 M acres; statute ~1.42 M; BLM 1.4 M -> say "one and a half million acres" or avoid);
  "preserve, not park" compromise allowed hunting and grazing (NPS JOTR page). Affects ~9.2 M acres (BLM).
- Fort Irwin: 8 Aug 1940 FDR set aside ~1,000 sq mi as the Mojave Anti-Aircraft Range (Camp Irwin); National Training Center
  activated 16 Oct 1980; training area ~1,200 sq mi (San Bernardino County history; HMdb marker). Mock towns: two Iraqi/Afghan
  "cities" and a dozen villages peopled by hundreds of paid role players (NPR 2009 "Army hires actors for live combat drills");
  ~400 actors, about half Iraqi or Afghan natives (DVIDS); Medina Wasl, Medina Jabal (RFE/RL). The training area = "the box".
- China Lake: Naval Ordnance Test Station Inyokern established 8 Nov 1943; Naval Weapons Center 1967; NAWS China Lake 1992; more
  than 1.1 million acres, larger than Rhode Island; the Navy's largest single landholding; 38 % of Navy land worldwide (NAVFAC;
  CNIC; Ridgecrest briefing).
- Edwards AFB: STS-1 Columbia touched down on Rogers Dry Lake 14 Apr 1981; 54 operational shuttle missions landed at Edwards
  (AFTC history; NASA). Yeager 1947 = rivals used: one line at most.

### What the emptiness is for
- Goldstone (NASA Deep Space Network), inside Fort Irwin: created 1958 by JPL for the Pioneer probes; site chosen because it is
  remote from power lines and free of radio and TV interference, natural bowl-shaped terrain for shielding (NASA history; NPS
  "Pioneer Deep Space Station", Goldstone Dry Lake). 64-m DSS-14 "Mars antenna" (built 1960s, Rohr contract 1963; enlarged to
  70 m for Voyager 2's Neptune flyby in 1989) (NASA). Pioneer dish = National Historic Landmark 1985.
- Airliner storage: Mojave Air & Space Port and Victorville's Southern California Logistics Airport (former George AFB) store
  airliners in the dry air (Wikipedia; AirlineGeeks "Inside Victorville airport, 400 pandemic-stricken airliners", 2020). Qantas
  flew most of its 12 A380s to Victorville from July 2020 (Australian Aviation); later some returned to service, two dismantled.
- Ivanpah solar (opened 2014): PG&E agreed in Jan 2025 to end two contracts (closure of 2 of 3 units from 2026) BUT the CPUC
  rejected the termination (Resolution E-5429) -> status unclear: do NOT say it is closing.

### Where people did go
- Lake Havasu City: Robert P. McCulloch (chainsaws, outboard motors) bought 3,353-3,500 acres at Pittsburgh Point; city history
  1963/1964 (HMdb: founded 1 Feb 1964); bought London Bridge 18 Apr 1968 for $2,460,000, ~$7 M more to move it; rededicated
  10 Oct 1971 (Wikipedia; History.com). 2020: 57,144 people. It sits on the Colorado River's Lake Havasu, the very lake the
  Colorado River Aqueduct starts from.
- California City: master plan by real-estate developer and sociology professor Nat Mendelsohn, 1958; ~80,000-82,000 acres
  bought; plan for ~400,000 residents; park with a 26-acre artificial lake, two golf courses (Mental Floss; Atlas Obscura). Land
  area 203.6 sq mi (2020 Gazetteer) = third in California after Los Angeles (469.5) and San Diego (325.9): VERIFIED. 2020: 14,973.
- St. George (Washington County, UT): third-fastest-growing US metro 2010-2020 (+30.5 %) (KSL); fastest in several single years.
  City 49,663 -> 95,342 (2000 -> 2020).
- Victor Valley at the top of the Cajon Pass (Victorville 64K -> 135K, 2000-2020); Antelope Valley (Lancaster, Palmdale; Edwards,
  Plant 42) [CHECK Plant 42 / B-2 before use].

## Added for draft 1 (web-checked 2026-12-19)
- Mohave people: "Pipa Aha Macav", the people by the river; lower Colorado River, centred on the Mohave Valley; farming was the
  main livelihood, maize the chief crop, planted in silt left by spring floods (NPS MOJA "Mojave Tribe"; Encyclopedia.com).
  Today Fort Mojave Indian Tribe and Colorado River Indian Tribes. Say "for centuries" (dates differ by source).
- Lake Manly 2024: after Hurricane Hilary (Aug 2023, 2.2 in) and winter storms, 4.9 in fell on the valley floor in six months
  (park average ~2 in a year); kayakers in Feb 2024 (AP, Fortune); early March winds blew the lake ~2 miles north and it dropped
  fast; boating closed (NPS news releases "Lake Manly", "Water levels are lower"). Came back again late 2025 (AccuWeather).
- East Branch, California Aqueduct: leaves the main aqueduct in the Antelope Valley, through Alamo/Pearblossom/Mojave Siphon to
  Silverwood Lake (Cedar Springs Dam 1971), ends at Lake Perris, Riverside County (DWR SWP South). Mojave Water Agency imports
  water through it to recharge groundwater (MWA "State Water Project").
- Cadiz: land and water rights since the 1980s; pump from under the Cadiz and Fenner valleys, 43-mile pipeline to the Colorado
  River Aqueduct (2012 approval); 2018 court ruling against the BLM approval through Mojave Trails; Dec 2024 State Lands
  Commission rejected a lease for the northern pipeline; 2025 renamed "Mojave Groundwater Bank"; Chemehuevi and Fort Mojave
  tribes opposed (CBD; Earthjustice; PBS SoCal "The Trouble with Cadiz"; AP Dec 2026).
- Ivanpah and the tortoise, 2011: surveys predicted ~20-30 tortoises, 150-173 found after rains; permit limit 38 reached; BLM
  suspension notice 15 Apr 2011 on two-thirds of the site; new biological opinion June 2011, company bought more compensation land
  (KQED 2011; PBS NewsHour; USFWS June 2011).
- Twentynine Palms (MCAGCC): largest Marine Corps base; 935-1,190 sq mi by source -> "more than a thousand square miles"
  (Wikipedia 1,102; Marines 2024 ~1,190). Post Order 343, 20 Aug 1952.
- SpaceShipOne flight 15P, 21 Jun 2004: first privately funded human spaceflight, 100 km (62 mi), pilot Mike Melvill; Scaled
  Composites, Mojave; landed at what is now the Mojave Air and Space Port (NPR 2004; History.com; Guinness).
- Old Spanish Trail: Antonio Armijo's trading party left New Mexico in Nov 1829; woolen goods west, horses and mules east
  (NPS Old Spanish Trail National Historic Trail).
- Goldstone Pioneer station: mothballed 1981, National Historic Landmark 1985 (Wikipedia; NPS).

## Gaps to close before the script is locked
- Federal share of the region: BLM Surface Management Agency layer clipped to mojave.geojson (geo step).
- Mohave people (Aha Makhav) along the Colorado River: one sourced line for the "who was here first" beat (Fort Mojave tribe).

## Added 2026-12-19 afternoon (after the user's plan OK)

### Who holds the land (our measurement)
- geo/measure_federal_tiles.py: BLM national Surface Management Agency map (cached tiles, level 9, ~250 m pixels),
  each pixel inside the EPA L3 14 region classed by legend colour (97.9 % of pixels classed). Shares: BLM 40.7 %,
  NPS 22.2 %, private or unknown 13.6 %, DOD 12.8 %, USFWS 2.5 %, other federal 2.3 %, state 1.7 %, USBR 1.5 %,
  USFS 1.4 %, BIA 1.2 %, local 0.2 %. Federal total 83.4 % -> narration "more than eight acres in ten", "about one in
  seven is private". Spot checks: Lancaster, California City, Victorville, Barstow, Las Vegas, Wonder Valley = private
  (white); Kelso Dunes = NPS; Fort Irwin = DOD; open land near Ludlow = BLM.
- NOT used: USGS small-scale federal lands (fedlanp010g, 2014) gave 90.5 % because its BLM outlines swallow towns
  (geo/measure_federal.py, kept for the record). BLM SMA query service: BLM/state layers still "Unable to complete
  operation" on 2026-12-19 17:30 TR.

### Small Tract Act cabins (Wonder Valley) -> P25b
- Act: 43 USC 682a, ch. 317, 52 Stat. 609 (1938); amended 1954 (68 Stat. 239); repealed by FLPMA, Pub. L. 94-579
  s.702, Oct. 21, 1976 (law.justia.com 43 USC 682a-682e notes).
- Bellesi (BLM, Public Lands Foundation archive doc 1306): enacted "in response to requests by primarily World War I
  Servicemen who wanted to move out in the desert for health and recreational purposes"; after WWII Southern
  Californians wanted acreage "to get away from the smog and burgeoning population centers"; thousands of requests
  pending by 1959; some 4,000 classified small tracts later auctioned.
- Wikipedia, Wonder Valley: parcels of up to five acres to citizens willing to build a residence, business or
  recreational structure; "Thousands of cabins and other structures built by homesteaders ... have since been left
  abandoned"; an early-2000s cleanup demolished hundreds of abandoned structures.
- Rival: Johnny Roads QMsPQu4yhmg "Why Thousands of Tiny Cabins Are Scattered Across This Desert" (445K, 29 days).
  Their $5 lease / $10-80 an acre / ~4,000 cabins figures are NOT used (no primary source read).
