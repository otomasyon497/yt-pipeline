# West Virginia coal country: research (3 Jan 2027 long video; user chose the topic 2026-12-13)

## Demand (topic_radar --check, 2026-12-13): PASS 6
"Thousands of Appalachians Are Leaving Their Homes" Ethan McCoy clCUcU6WQu8 554k (390x, 81 d); "Why Nobody Lives in
HARLAN COUNTY, KY Anymore" American Hometown wPigQcStF_Y 80k (28x); RocaNews "Inside West Virginia's Most Remote Holler"
bsxnSBI0Uu4 13.7M (11x) and "Empty River Towns" 2FwkTdi8_7s 2.9M; Geoff "Why West Virginia Is Emptying Out"
RT8_g8TAJ94 788k. Title idea: "Why Almost Nobody Lives in West Virginia's Coal Country" (54).

## Rival transcripts (downloaded 2026-12-13, youtube-transcript/)
ethan-mccoy/thousands-of-appalachians-are-leaving-their-homes-the-reason-will-shock-you; american-hometown/
why-nobody-lives-in-harlan-county-ky-anymore; geography-by-geoff/why-west-virginia-is-emptying-out; rocanews/
inside-west-virginias-most-remote-holler; rocanews/inside-west-virginias-empty-river-towns. -> competitors.md (TODO).

## Data so far
- data/wv_counties_2020.tsv: Census API 2020 PL P1_001N, 55 counties (CENSUS_API_KEY works; never print it).
  State 2020: 1,793,716.
- 1950 county counts: the old cencounts txt (wv190090.txt) is 404 at both known paths. Next: the 1950 Census of
  Population Vol. 1 state chapter on www2.census.gov/library/publications/decennial/1950/population-volume-1/
  (find West Virginia's file; vol-01-51.pdf exists, check which state it is), or county pages' cited census tables.

## To research (primary sources first)
- Only state below its 1950 population? (1950: 2,005,552 to check); McDowell County 1950 vs 2020 (98,887 -> 19,111 to check).
- Coal jobs and output: MSHA employment/production files (keyless), EIA/BLS once the user adds keys (asked 2026-12-13).
- Mountaintop removal: NASA Earth Observatory Hobet mine Landsat series; Landsat via Planetary Computer.
- Blair Mountain 1921, Buffalo Creek 1972, company towns/scrip, mechanisation 1950s, out-migration (Hillbilly Highway),
  opioids (DEA ARCOS shipments, Charleston Gazette-Mail), 2016 floods, terrain (little flat land).
- Pictures: LOC FSA/OWI coal camp photos (public domain), Commons >= 1,400 px, NASA images.

## Rules for this script (new, 2026-12-13): docs/hook-guide.md 14-18 (one-map hook, 3-4 numbers in minute 1,
17-20-word sentences, map-pointing lines, new teaser phrase); hook_check 10 checks; episode_check flow_rules.

## Coal (EIA API v2 coal/aggregate-production, WV, all ranks + all mine types; data/wv_coal_eia_2001_2025.tsv)
| Year | Short tons | Average employees | Mines |
|---|---|---|---|
| 2001 | 162,415,815 | 16,579 | 304 |
| 2008 | 157,778,087 | 22,034 | 301 |
| 2015 | 95,632,900 | 15,490 | 151 |
| 2020 | 67,227,591 | 11,418 | 135 |
| 2025 | 80,847,131 | 13,342 | 151 (underground 65.6 M t / 10,477 workers; surface 15.3 M t / 2,865) |
Older history (1863-2000, peak employment ~1940s): WV Office of Miners' Health, Safety and Training / WV Geological
Survey tables or MSHA; to fetch.

## Population (verified 2026-12-13)
- FRED state series (Census), 1950 vs 2025: West Virginia is the ONLY state below its 1950 population (2,006k ->
  1,766k, ratio 0.88). DC (not a state) 0.861; next lowest state Iowa 1.234. data/states_pop_1950_vs_latest_fred.csv
- Census counts: 1950 2,005,552 | 1960 1,860,421 | 1970 1,744,237 | 1980 1,949,644 | 1990 1,793,477 |
  2000 1,808,344 | 2010 1,852,994 | 2020 1,793,716 | PEP v2025 estimate 2025: 1,766,147.
  Sources: Forstall, "Population of Counties by Decennial Census: 1900 to 1990" (Census Bureau 1995, cencounts
  wv190090.txt via Wayback 2017 copy), Census API 2000/2010 SF1 + 2020 PL, PEP co-est2025-alldata.
- Counties (data/wv_counties_1900_2025.tsv): 40 of 55 below 1950 in 2025; 32 peaked in 1950 or earlier.
  McDowell 98,887 (1950 = peak) -> 16,878 (2025) = -82.9 % | Logan 77,391 -> 30,375 = -60.8 % | Mingo 47,409 ->
  21,455 = -54.7 % | Fayette 82,443 -> 38,165 = -53.7 % | Wyoming 37,540 -> 19,801 = -47.3 %.
  Growing: Berkeley +359.6 %, Jefferson +267.2 % (Eastern Panhandle, Washington commuter belt), Putnam +170.6 %.
- PEP v2025 components, July 2020 - July 2025: births 85,003, deaths 132,923 -> natural change -47,920; net domestic
  migration +17,349; international +5,102. TURN: today the decline is deaths over births, not people leaving.
- BLS LAUS, Oct 2026: labour force participation 53.8 %, lowest of the 50 states (MS 54.4, NM 56.6, AL 56.8;
  highest NE 69.2). data/states_lfpr_bls_laus.csv

## Coal jobs and output
- Peak employment 1940: 130,457; record production 1997: 181,914,000 tons (WV Office of Miners' Health, Safety and
  Training, "Mining in West Virginia: a capsule history", minesafety.wv.gov).
- e-WV (West Virginia Encyclopedia): about 125,000 miners in 1950, under 20,000 today; the 1950 UMWA-operators
  agreement opened the mines to machines (attribute; other sources: 131,700 in 1948, Bell & York 2010).
- MSHA MinesProdYearly (coal, WV; data/wv_coal_msha_yearly.tsv, 2000-2026): 2000 16,458 employees / 164.7 M tons;
  2010 22,600 / 140.2 M; 2015 16,750 / 99.5 M; 2020 12,034 / 69.9 M; 2025 13,736 / 80.9 M.
- EIA API (data/wv_coal_eia_2001_2025.tsv): 2025 80.8 M short tons, 13,342 average employees, 151 mines.
- Deaths (capsule history): worst year 1925, 686 killed; Monongah 1907, 361; Farmington No. 9 1968, 78; Buffalo
  Creek 1972, 118 (other sources 125: check); Sago 2006, 12; Upper Big Branch 2010, 29. Paint Creek 1912-13,
  Matewan 1920 (Blair Mountain 1921 from another source).
- The state agency's own 2025 totals include contractors, quarries and prep plants (113.6 M tons, 25,310 people):
  a different scope; never mix with EIA/MSHA in one sentence.

## Who owns the land
- "Who Owns West Virginia in the 21st Century?" (West Virginia Center on Budget and Policy + American Friends
  Service Committee, 2013; property records gathered 2011), p5-9: top 25 private owners hold 17.6 % of the state's
  ~13 M private acres; in six counties the top ten own at least half the private land: Wyoming 75.8 %, McDowell
  62.7 %, Logan 60.8 %, Webster 60.8 %, Boone 59.1 %, Mingo 53.8 % (Tables 3.3-3.8); largest owner Heartwood
  Forestland Fund, 500,366 acres in 31 counties.
- Tom Miller, 1974 (cited p8-9): two dozen out-of-state corporations and land companies owned a third of the state's
  12 M private acres; out-of-state corporate interests owned at least half the land in almost half the counties;
  none of the ten largest owners was headquartered in the state; biggest: Consolidation Coal, 554,097 acres.
- Appalachian Land Ownership Task Force, 1981 (cited p8): in the sampled counties outsiders owned nearly 75 % of
  surface acres and 80 % of mineral acres; over 75 % of mineral owners paid under 25 cents an acre in annual tax.
- From the 1880s agents for out-of-state land, railroad and coal interests bought mineral and timber rights,
  leaving residents only the surface rights (p7).

## Surface mining seen from space
- Pericak et al. 2018, PLOS ONE 13(7): e0197758 (CC BY 4.0): 74 counties, 83,000 km2 of KY/TN/VA/WV; newly mined
  1985-2015 ~2,900 km2 (3.5 %); with 1976-84 data 5,900 km2 = 7.1 % of Central Appalachia; one metric ton of coal
  ~ 12 m2 of actively mined land. Yearly extent data: skytruth.org/mtr-data-files + Figshare (licence: check).
- SkyTruth 2016 (other scope: 59 counties, mountaintop removal only): 445,792 acres since 1976; 77,000 acres in
  1985 -> 272,000 in 2005; 2,789 ridges.

## How flat is it? OUR OWN MEASUREMENT (2026-12-13, tools/terrain_stats.py, USGS 3DEP at 0.001 deg ~ 90-110 m,
## area-weighted, Natural Earth state outlines minus lakes)
| | under 2 deg | under 5 deg | under 8 deg | under 15 deg | mean slope | median elevation |
|---|---|---|---|---|---|---|
| West Virginia | 5.8 % | 19.4 % | 34.6 % | 68.2 % | 11.9 deg | 423 m |
| Ohio | 62.6 % | 80.2 % | 89.5 % | 98.5 % | 2.8 deg | 283 m |
Script line: only about a fifth of West Virginia is gentler than 5 degrees, against four fifths of Ohio; the average
slope is four times steeper. On screen: "slope under 5 deg, USGS elevation data, our measurement". A 100-m grid
smooths the steepest hollow walls, so the real ground is, if anything, steeper.

## Events (verified 2026-12-13)
- Blair Mountain, Aug-Sep 1921: thousands of armed miners (estimates 7,000-20,000, e-WV: no accurate figure);
  "largest armed uprising since the Civil War" is the usual description (NPS article "The Battle of Blair
  Mountain", nps.gov/articles/000/the-battle-of-blair-mountain.htm); deaths unknown (16-100 in sources).
- Buffalo Creek, Logan County, 26 Feb 1972: Dam No. 3, a coal-waste impoundment of a Pittston subsidiary, failed;
  at least 118 dead (state government report, archive.wvculture.org/History/disasters/buffcreekgovreport.html;
  others 123-125). Pittston called it "an act of God"; investigations blamed the company.
- June 23-24, 2016 floods: 23 dead in WV (15 Greenbrier, 6 Kanawha, 1 Jackson, 1 Ohio; county table to confirm in the
  NWS Charleston report weather.gov/rlx/2016-historic-june-flooding); NWS: "thousand-year" 24-h rain in parts of
  Fayette, Nicholas and Greenbrier; White Sulphur Springs 8.29 in. in 24 h, old record 4 in. (19 Mar 1890).
- New River Gorge National Park and Preserve: designated 2020 (date to confirm: Consolidated Appropriations Act
  2021, signed 27 Dec 2020); visitors 1,709,623 (2023), record 1,811,937 (2024) (NPS news releases).
- Still to verify: ARC "only state entirely inside the Appalachian Region"; Hillbilly Highway source; N&W into the
  Pocahontas field (1880s-90s); company scrip; migrants to McDowell; Matewan 1920 toll; Hobet mine Landsat years.
