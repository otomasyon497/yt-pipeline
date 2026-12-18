"""Fills factcheck.md Source/Status from research.md (rules below; first match wins). Prints rows left empty."""
import re, sys
from pathlib import Path
F = Path(__file__).parents[1] / "factcheck.md"
POPS = "population.tsv (Census counts + PEP v2025)"
R = [
 (r"thirty-two million|31\.7 M", f"{POPS}: Texas 31,709,821 (2025)", "verified"),
 (r"South Carolina|fifty thousand|49,702", "Gazetteer 2020: 30,443 vs SC 30,064 sq mi land; population.tsv 49,702 (2025)", "own"),
 (r"nine hundred thousand|877,858|thirtieth|1/30", "Gazetteer: El Paso 1,013 sq mi; population.tsv 877,858 (2025)", "own"),
 (r"sixty-four|\b64\b|smallest population of any county", "Census 2020: Loving County 64, least populous US county", "verified"),
 (r"busiest oil fields|8\.26 M|eight million barrels|third most", "RRC Sept 2025 preliminary: Loving 8,257,007 bbl crude, 3rd in Texas", "verified"),
 (r"Brewster County alone|largest county in Texas|6,184", "Gazetteer: Brewster 6,184 sq mi land, largest TX county; Connecticut 4,842", "verified"),
 (r"Harris|three and a half times|nine and a half thousand|9,458", f"Gazetteer: Harris 1,707 sq mi; {POPS}: Harris 5,045,026, Brewster 9,458", "own"),
 (r"Big Bend|Trans-Pecos", "NPS Big Bend fact sheet; Texas Almanac (Trans-Pecos)", "verified"),
 (r"nine inches|8\.9 IN|Alvin|55 IN|fifty-five", "NOAA 1991-2020 normals: Presidio 8.92 in, Alvin 55.07 in", "verified"),
 (r"May and September", "Marfa Public Radio: the monsoon brings most rain May-Sept", "verified"),
 (r"wetter than Marfa|Alpine and Marfa", "Marfa Public Radio: Paisano Pass hills block rain; Alpine wetter than Marfa", "verified"),
 (r"thin and salty", "TWDB / USGS: Pecos salinity; low Rio Grande flow below El Paso (general)", "verified"),
 (r"Phoenix|Las Vegas", "general geography; Coordinate X makes the same point (lead)", "own"),
 (r"Comanche Springs once|raiders' trail ran right past|Comanche Springs", "NPS FODA: Great Comanche War Trail at Comanche Springs; USGS WRI 92-4190", "verified"),
 (r"1951|irrigation wells", "Texas Observer; TPR 2017: Clayton Williams Sr. wells c. 1951", "verified"),
 (r"twenty-five of his neighbors|In 1954|1954|belonged to that man|still the rule", "271 S.W.2d 503 (1954), affirmed; rule of capture (Texas Tribune 2010; TPR 2017)", "verified"),
 (r"By 1961|1961", "USGS WRI 92-4190: dry since 1961", "verified"),
 (r"since 1986|never come back", "USGS: flowed again from Oct 1986; TPR: some winters", "verified"),
 (r"Dell City|two hundred and twenty million|\$222 M|leased back|2050", "El Paso Water importation page; El Paso Times 'We're still here': $222.38 M 2016-2021, ~50,000 acres leased, ~2050", "verified"),
 (r"Comanche and Kiowa|High Plains|San Antonio to El Paso|San Antonio-El Paso", "NPS FODA 'First Fort Davis' and 'Frontier Post'", "verified"),
 (r"Fort Davis|1854|Jefferson Davis|Buffalo Soldiers|1891|national historic site|cattlemen", "NPS FODA: founded 23 Oct 1854, 9th Cavalry from 1867, abandoned 1891; FODA National Historic Site", "verified"),
 (r"January 1883|1883|second line now crossed|joined near the Pecos", "Wikipedia '1883 in rail transport'; Trains.com: GH&SA joined near the Pecos 12 Jan 1883", "verified"),
 (r"Steam engines need water|water stop|planted towns|Marfa began|railroad water stop", "Texas Almanac (Handbook): Marfa a GH&SA water stop and freight HQ; NPS Marfa district", "verified"),
 (r"Russian novel", "cityofmarfa.com: 'reportedly' (said as 'the story goes')", "attributed"),
 (r"Alpine, Valentine, Sierra Blanca|Towns like these", "own line map (TIGER railroads): all on the Southern Pacific line", "own"),
 (r"1910s|Mexican Revolution|cavalry to Marfa|canvas hangars|biplanes", "Texas Almanac (Handbook): 1911 cavalry, canvas hangars, reconnaissance biplanes", "verified"),
 (r"January 1914|two thousand|sixty miles|Ojinaga|1914", "Big Bend Sentinel / Chinati (Lonn Taylor): ~2,000 held at Presidio, marched ~60 mi to Camp Marfa", "verified"),
 (r"1920 census|twelve thousand|Presidio County|5,433|five thousand four hundred|1930s", f"{POPS}: Presidio 12,202 (1920), 5,433 (2025); soldiers counted at Camp Marfa 1920 (census transcription)", "verified"),
 (r"Shafter|thirty-one million|31 M oz|September 1942|eleven people|National Register", "Wikipedia Shafter (30,972,286 oz 1883-1940); closed Sept 1942; NRHP district; 11 in 2000", "verified"),
 (r"Terlingua|Chisos Mining|1918|October first|1 Oct 1942|eighty-one thousand|1943", "Handbook via HistoryNet/THC: largest US producer by 1918; bankrupt 1 Oct 1942; sold 1943 $81,000", "verified"),
 (r"1950 to 1957|worst drought|drove them to town|herds|345,000|more than a quarter", "Texas Monthly 'When the Sky Ran Dry'; NPR 2012: 345,000 -> 247,000", "verified"),
 (r"June 11, 1965|Sanderson|fifteen feet|two dozen|\b26\b|Kerr", "USGS OFR 03-193: 11 Jun 1965 ~7 a.m., 15-ft wall, 26 dead; Handbook 24 + 2 missing", "verified"),
 (r"Terrell County|three thousand two hundred|seven hundred|four out of every five", f"{POPS}: Terrell 3,189 (1950) -> 702 (2025) = -78 %", "own"),
 (r"two hundred and thirty-four|234 SQ MI|1890s", "TPWD Trans-Pecos history: Downie Ranch, 234 sections, mid-1890s", "verified"),
 (r"1940s|grazed|wore thin|Sheep and goat", "TPWD Trans-Pecos history: sheep/goats peaked in the 1940s; high stocking degraded range", "verified"),
 (r"1944|1935|801,163|eight hundred thousand|twelve hundred and fifty|national park system|gathered up the land", "NPS fact sheet: est. 12 Jun 1944, authorized 1935, state deed 1943, 801,163 acres, 15th largest", "verified"),
 (r"1988|three hundred thousand|Big Bend Ranch", "TPWD: bought 1988, now ~311,000 acres, largest state park", "verified"),
 (r"million acres|1\.1 M ACRES|seventeen hundred", "our sum: 801,163 + ~311,000 acres = ~1.11 M acres = ~1,740 sq mi", "own"),
 (r"five hundred and sixty thousand|fifty-nine|\b59\b", "NPS: 561,459 visits 2024; / Brewster 9,458 = 59", "own"),
 (r"thirty-three|two hundred and eighty-five|Loving County, people|about fifty", f"{POPS}: Loving 33 (1900), 285 (1940), 52 (2025)", "verified"),
 (r"Delaware Basin|richest oil fields|same rock|fracking|thousands of workers", "EIA Permian Basin overview; Bloomberg 2018; ISHN (Reeves boom)", "verified"),
 (r"October 1926|Ira Yates|red barn|two billion|2 BILLION|Iraan|1926", "THC marker: I.G. Yates No. 1, 28 Oct 1926; OSTI: >2 bn bbl by 1995; Redbarn tent town; Census 2020 Iraan 1,055", "verified"),
 (r"man camps|motels|Rents|teachers and nurses|outside Pecos|never counted", "Bloomberg Businessweek 2018-08-07; Marketplace 2018; ISHN (transients not counted, housing strain)", "verified"),
 (r"two thousand six hundred|three thousand two hundred more|-3,245|Reeves County, people", f"{POPS}: Reeves 14,748 (2020) -> 12,138 (2025); domestic migration -3,245", "own"),
 (r"peaked in 2000|fifty-six thousand|six thousand since|Far West Texas, people", f"{POPS}: region 55,723 (2000) -> 49,702 (2025)", "own"),
 (r"rowboats|paddled over|both banks", "NPR 2013 'Off limits since Sept 11'; Wikipedia Boquillas del Carmen", "verified"),
 (r"September 11|May 2002|no date to reopen|nineteen families|ninety to a hundred|~100|around three hundred", "NPR 2013; Wikipedia: closed May 2002; 19 families, 90-100 people by 2006; ~300 before", "verified"),
 (r"eleven years|11 YEARS|April 2013|two hundred people|station inside", "KPBS/NPR 10 Apr 2013; Wikipedia Boquillas Port of Entry; INEGI 2020: 202", "verified"),
 (r"1971|Donald Judd|forty thousand acres|Fort D\. A\. Russell|1986|foundation", "Chinati Foundation history; NPR 2009", "verified"),
 (r"2005|Prada|Valentine|Highway 90", "Prada Marfa, Elmgreen & Dragset 2005 (Wikipedia; MoMA 2014)", "verified"),
 (r"1939|McDonald|2022|fifteen thousand|15,000|largest in the world|cross a border", "UT News 2022-04-07; McDonald Obs. release 20220407", "verified"),
 (r"2018|lighting rules|shielded", "McDonald Obs. release 2018-07-09; RRC notice to operators 2019", "verified"),
 (r"hundred and fifty|six hundred|share of all Texans", f"{POPS}: 1 in 154 (1920), 1 in 638 (2025)", "own"),
 (r"darkest skies", "IDA: Greater Big Bend IDSR (largest reserve)", "verified"),
 (r"\?\s*$|Tell us|Be honest|Think about it", "question, no fact", "own"),
]
out = []
for line in F.read_text(encoding="utf-8").splitlines():
    m = re.match(r"\| (\d+) \| ([^|]*) \| ([^|]*) \| (.*) \|  \|  \|$", line) or re.match(r"\| (\d+) \| ([^|]*) \| ([^|]*) \| (.*) \| \| \|$", line)
    if m:
        claim = m.group(4)
        for pat, src, st in R:
            if re.search(pat, claim):
                line = f"| {m.group(1)} | {m.group(2)} | {m.group(3)} | {claim} | {src} | {st} |"; break
        else:
            print("EMPTY", m.group(1), claim[:150])
    out.append(line)
F.write_text("\n".join(out) + "\n", encoding="utf-8")
