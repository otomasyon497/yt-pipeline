"""Fill Source/Status of episodes/eastern-oregon/factcheck.md (first matching rule wins)."""
import re, sys
sys.stdout.reconfigure(encoding="utf-8")
p = __import__("pathlib").Path(__file__).with_name("factcheck.md")
V, A, O = "verified", "attributed", "own"
RULES = [
    (r"~4,000|bussed in", "R14 Willamette Week 2018 (3,000); The New Republic (4,300)", A),
    (r"^Reason (one|two|three|four|five|six)\.|There are six reasons|answer runs through|Reason five is a strange|Because the|Because most|Because a nearly|And because the water|What is left is|But rain alone|thirty-five years before|When almost nobody lives|Crops failed|Families loaded|deserted cabins", "Framing / summary of facts cited elsewhere in this table (R3-R20, M1)", V),
    (r"1840|three and four hundred thousand|300,000", "R4 Oregon Encyclopedia 'Oregon Trail' (300,000-400,000, 1840-1860)", V),
    (r"Barlow|1846", "R4 Oregon Encyclopedia (trail ended at The Dalles until 1846; Barlow Road)", V),
    (r"Measles|1847|Whitman|Cayuse", "R4 Britannica; Oregon Encyclopedia (Whitman killings Nov 1847, measles)", V),
    (r"1856|Order 7|ordering settlers out", "R18 Oregon Historical Quarterly (Wool's Order 7, 2 Aug 1856)", V),
    (r"1909|Enlarged Homestead|320|three hundred and twenty|hundred and sixty", "R5 Oregon History Project 'Dry-Farm Homesteading' (Enlarged Homestead Act 1909, 320 acres)", V),
    (r"Bend Bulletin|1908 and 1915", "R5 Oregon Encyclopedia 'Fort Rock' (promotion 1908-1915, not truthful)", V),
    (r"thirty-seven|37 IN|11 IN|eleven", "R16 NWS Portland climate book (PDX 36.91 in, 1991-2020); NOAA 1991-2020 normals Bend 10.6 in", V),
    (r"seven acres in ten|7 IN 10: Acres", "R15 BLM Burns District GIS 2016 (BLM 60.6 + USFS 8.0 + USFWS 2.9 %)", V),
    (r"Google|data center|third of the city's water|1/3", "R11 Google The Dalles; OPB 2026-01-15", A),
    (r"poured salmonella|751|fifty-one|forty-five went|45 IN HOSPITAL|same strain|salad bars|September and October", "R1 Torok et al., JAMA 1997;278:389-395 (751 cases, 10 restaurants, Sept-Oct 1984, lab strain matched)", V),
    (r"three years old", "R2 Rajneeshpuram founded on the ranch bought 1981; attack Sept 1984 (Oregon Encyclopedia)", V),
    (r"Antelope|renamed the town|SEPT 1984|Twenty miles away", "R14 Oregon Encyclopedia 'Rajneeshees'; Wikipedia Antelope (pop. ~40-60; renamed Rajneesh 18 Sept 1984)", V),
    (r"Rajneesh|Big Muddy|64,000|sixty-four thousand|5\.75|five point seven five|seven thousand|~7,000|fifteen thousand|~15,000", "R2 Oregon Encyclopedia; Wikipedia Rajneeshpuram; Bend Bulletin 2009", A),
    (r"Wasco County court|NOV 1984|sheriff", "R2 Oregon Encyclopedia; The New Republic 'Bhagwan's Biggest Gamble'", V),
    (r"10 OCT 1984|registration", "R14 Pacific University Rajneeshpuram archive (registration halted 10 Oct 1984)", V),
    (r"Sheela|SEPT 1985|arrested|refuel|immigration felonies|400,000|four hundred thousand dollars|fourteenth of November|Amsterdam", "R14 UPI 15 Nov 1985; UPI 31 Dec 1988; EBSCO", V),
    (r"69 %|seventy percent|one Oregonian in eight|1 IN 8|one in eleven|1 IN 11|569,844|Portland: 652,503|empty part of Oregon|twenty-nine percent|29 %|one percent|1 %|a third of everyone|1 IN 3|54 %|fifteen miles of five|Seven in ten|7 IN 10|a seventh of the state|two thirds of Oregon", "M1 own count geo/measure_population.py (2020 census; Census county land); Portland city 652,503 (2020 census)", O),
    (r"Harney County alone|7,495|New Jersey", "M1 Census 2020 (Harney 7,495; 10,134 sq mi land); NJ land 7,354 sq mi (Census)", V),
    (r"7,391|seventy-four hundred", "Census 2020 Wallowa County 7,391", V),
    (r"Bend|99,178|52,029|doubled|fifty-two thousand", "R20 Census 2000 (52,029) and 2020 (99,178), Bend city", V),
    (r"Cascades|volcanoes|Mount Hood|Three Sisters|split the state", "Geography of Oregon (USGS Cascades Volcano Observatory)", V),
    (r"Alvord|seven inches|~7 IN|rain shadow", "R3 BLM Alvord Desert; Steens Mountain rain shadow (~7 in)", A),
    (r"Seneca|fifty-four|54 BELOW|1933|119|hundred and nineteen|Pendleton", "R3 Western Regional Climate Center Oregon extremes (-54 F Seneca 10 Feb 1933; 119 F Pendleton 10 Aug 1898)", V),
    (r"ranch that supports", "General: arid range carrying capacity (BLM grazing; framing)", V),
    (r"Griffin|1861|Auburn|five thousand|~5,000|By 1864|Blue Mountains rose and fell", "R17 Oregon Encyclopedia 'Auburn'; Baker City Herald (Griffin Gulch 23 Oct 1861)", V),
    (r"Chief Joseph|1877|Nez Perce", "NPS Nez Perce NHP (Wallowa band ordered to the Lapwai reservation, 1877)", V),
    (r"Fort Rock Valley|1905|ring of volcanic", "R5 Oregon Encyclopedia 'Fort Rock' (first claim 1905)", V),
    (r"one in six|1 IN 6", "R5 Oregon History Project (perhaps one in six were single women)", A),
    (r"twelve hundred|~1,200", "R5 Oregon Encyclopedia 'Fort Rock' (~1,200 by 1910)", V),
    (r"1915|1918|drought", "R5 Oregon History Project; Oregon Encyclopedia (drought 1918-1945)", V),
    (r"several dozen|one is left", "R5 Oregon Encyclopedia 'Fort Rock' (only surviving town)", V),
    (r"sandals|nine thousand|9,000|ten thousand years", "University of Oregon MNCH (Fort Rock sandals ~10,400-9,100 years old)", V),
    (r"Washington, D.C.|government in Washington", "R15 CRS 2012 (federal land)", V),
    (r"fifty-three|53 %", "R15 CRS 2012 via Ballotpedia (53.03 %)", V),
    (r"Hines|1980|Prineville|thirty percent|30 %|auction|2006|eight thousand|forty-three hundred|4,309", "R6 Oregon Encyclopedia 'Hines'; Capital Press (Burns+Hines ~8,000 -> 4,309)", A),
    (r"Malheur|2016|forty-one days|41 DAYS|Finicum|acquitted|ACQUITTED|handed to the people|1908|Roosevelt", "R7 NBC News; SPLC; USFWS Malheur NWR (est. 1908)", V),
    (r"water table|hundred feet|100\+|eight feet|8 FT|70\+|seventy household|critical groundwater|DEC 2025", "R8 OPB 2025-12-12; OWRD/USGS Harney Basin study", V),
    (r"Morrow|Umatilla counties|twelve thousand|~12,000|485|200\+|nitrate", "R9 Oregon Secretary of State audit; OPB 2023; Oregon DEQ", V),
    (r"chemical|1962|12 %|mustard|OCT 2011|seven years", "R10 US Army CMA; Oregon DEQ Umatilla Chemical Depot", V),
    (r"thirteen|13 COUNTIES|^13:|Idaho House|41 TO 28|forty-one to twenty-eight", "R13/R19 Ballotpedia; Idaho Capital Sun 15 Feb 2023 (HJM 1, 41-28)", V),
]
CAPTION = "Caption of a Commons photo or a map label; place and date from the file description (visuals.md) or our own drawing"
out, miss = [], []
for line in open(p, encoding='utf-8').read().splitlines():
    cells = line.split("|")
    if len(cells) >= 8 and cells[1].strip().isdigit():
        kind, claim = cells[3].strip(), cells[4].strip()
        if kind == "on screen":
            src, st = CAPTION, V
        else:
            hit = next(((s, t) for r, s, t in RULES if re.search(r, claim, re.I)), None)
            if not hit:
                miss.append(claim); src, st = "", ""
            else:
                src, st = hit
        cells[5], cells[6] = f" {src} ", f" {st} "
        line = "|".join(cells)
    out.append(line)
open(p, 'w', encoding='utf-8').write("\n".join(out) + "\n")
print("unmatched:", len(miss)); [print("  ", m) for m in miss]
