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
