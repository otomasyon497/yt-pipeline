# New Mexico - fact-check of narration draft v1 (2026-12-11)

Checked: `drafts/narration.md` (v1, P0-P75, not locked) and `openings.md` (A, B, C) against `research.md` (N1-N133) and
primary sources where reachable. Standards: `.claude/skills/fact-check/SKILL.md` (no script.json yet, so no claim_log run).
Status: OK = verified or fair as spoken / ATTRIBUTE = true but must say who says so / FIX = wrong, unsupported, over-precise
or a quote we cannot match word for word (exact replacement given) / CHECK = could not verify.

New sources opened in this pass (all fetched 2026-12-11; calc scripts in the session scratchpad):
- U.S. Census Bureau, Vintage 2025: state file NST-EST2025-ALLDATA.csv and county file co-est2025-alldata.csv
  (www2.census.gov/programs-surveys/popest/datasets/2020-2025/...); 2020 Gazetteer county file (land and water, summed
  by state): Hawaii land 6,422.5 / land+water 10,969.9 sq mi; Delaware 1,948.6 / 2,488.8; Rhode Island 1,033.9 / 1,545.0;
  Catron County land 6,924.2; Harding County land 2,125.5; New Mexico 121,312.7 / 121,593.2 (5th on both measures)
- Treaty of Guadalupe Hidalgo, full text, Article VIII: avalon.law.yale.edu/19th_century/guadhida.asp ; NM State Records
  Center and Archives, "Land Grants": srca.nm.gov/land-grants/ (quotes Article 8 with "not established there")
- U.S. v. Sandoval, 167 U.S. 278 (1897) and U.S. v. Maxwell Land Grant Co., 121 U.S. 325 (1887), Cornell LII full opinions
- NPS: "History and Significance of El Camino Real de Tierra Adentro"; "Trinity Test Downwinders"; "Manhattan Project Site
  Selection"; "New Mexico: Elephant Butte Dam and Spillway"; "Indigenous Diplomacy: The Ute-Comanche Treaty of 1786"
- DOE OSTI: "Los Alamos: Site Selection" and "The Trinity Test" (osti.gov/opennet/manhattan-project-history/...)
- U.S. Army, White Sands Missile Range "About": home.army.mil/wsmr/index.php/about
- GAO-04-59 executive summary (southwestbooks.org/gao04es.htm mirror); GAO-01-951 (govinfo.gov HTML)
- U.S. Commission on Civil Rights, "Language Rights and New Mexico Statehood": languagepolicy.net/archives/nm-con.htm
  (loads with a plain client; a browser user-agent gets 403)
- House History, Art & Archives, "Overview of New Mexico Politics, 1848-1898"; High Country News, Gulliford, 7 Feb 2013
- Act of 16 June 1906, 34 Stat. 267, ch. 3335, secs. 23-24 (statute scan: dheller.org/Timeline-files/US-Statutes/v34/c59/s1/pub/ch3335-p267.pdf)
- KOB, "Compensation for Tularosa Downwinders finally achieved in 'Big Beautiful Bill'" (July 2025); U.S. DOJ, RECA page
  (justice.gov/civil/common/reca: "All claims must be filed by December 31, 2027")
- NM Governor's Office release, 28 May 2026, "U.S. Supreme Court approves Rio Grande compact settlement"
- EIA annual crude oil field production, New Mexico, U.S., Texas (release 30 Nov 2026)
- NASA Earth Observatory, "Rio Grande Runs Dry, Then Wet" (23 Aug 2022); NOAA NCICS "New Mexico State Climate Summary"
- Encyclopedia of the Great Plains, "Maxwell Land Grant" (Montoya); AP via KSL (2017) on the courthouse raid; NMAI
  magazine "The Genízaro Pueblo of Abiquiú" (2020)
- NMED, Highland Dairy "Depopulation Removal Plan and Application Narrative" (12 May 2022), env.nm.gov PDF
- Rockefeller Institute, "Giving or Getting? ... Balance of Payments" 2025 edition (FFY 2023 data), rockinst.org PDF, table read
- Via search summaries only (not opened): NPS Camino Real brochures (83 carts out, 61 at journey's end; npshistory.com English
  text, NPS Spanish brochure); Catron County created 25 Feb 1921 (county records, Wikipedia); Project Jupiter bond vote
  (KRWG Aug/Sept 2025, Bond Buyer, Albuquerque Journal incl. Oct-Nov 2026 breach notices); Tina Cordova's Senate (2018,
  2019) and House (2021) testimony; LFC/SIC handouts on Land Grant Permanent Fund sources; USFS on the Las Dispensas burn
  (Gallinas Canyon, about 12 miles northwest of Las Vegas); USDA on the Gila; Vargas 1692/1693 (NPS park histories);
  LANL FY2025 economic impact (16,487 workers); CNM history text on Lt. Gov. E. Lee Francis in June 1967
- Blocked for scripts: gao.gov (Access Denied), web.archive.org (429), languagepolicy.net with a browser user-agent (403);
  govinfo has no GAO-04-59 HTML at the standard path

## Claims

| Para | Claim (as spoken) | Source (research id / URL) | Status | Fix |
|---|---|---|---|---|
| P0 (A) | "Catron County, New Mexico, is bigger than the whole state of Hawaii." | N17; Gazetteer: Catron land 6,924 sq mi vs Hawaii land 6,422.5, but Hawaii's land + water is 10,970 sq mi (the figure a viewer finds first: "10,931 sq mi") | FIX | "Catron County, New Mexico, has more land than the whole state of Hawaii." (map compares land at true size, so the picture is fine) |
| P0 (A) | "Only about thirty-eight hundred people live in it." | N17; CEN-V25 3,827 (2020 base 3,579, growing about 50 a year) | OK | V2026 (late Dec 2026) may put it near 3,900; robust option: "Fewer than four thousand people live in it." |
| P0 (A) | "named after a lawyer who was once the biggest landowner in New Mexico" | N61: one source (Albuquerque Journal 2024), "owner or part-owner"; P33 itself hedges "by one count" | ATTRIBUTE | "It is named after a lawyer who was once called the biggest landowner in New Mexico." |
| P0 (A) | "America's fifth-largest state" | N2; Gazetteer: 5th by land (121,313) and by land + water (121,593), after AK, TX, CA, MT | OK | |
| P1 | "more than a hundred and twenty-one thousand square miles ... about two point one million people" | N2; CEN-V25 2,125,498 | OK | |
| P2 | "About two in three live in the counties along one river" | N12; recomputed CEN-V25: 9 river counties 65.7 % of people, 25.2 % of land | OK | |
| P2 | "Thirteen counties, covering forty percent of the state, hold just five percent of its people." | N13; recomputed: 13 counties under 5 per sq mi = 40.6 % of land, 5.0 % of people | OK | |
| P3 | "In 2025, New Mexico was one of only five states that got smaller." | N5; CEN-V25 state file: CA -9,465, HI -2,132, VT -1,858, NM -1,276, WV -1,255 (PR also fell, not a state). Vintage 2026 (due late Dec 2026) re-estimates 2024-25; a -1,276 change can flip | FIX | "In the Census Bureau's estimates for 2025, New Mexico was one of only five states that got smaller." |
| P4 | "a missile range bigger than Delaware and Rhode Island put together" | N84; Army WSMR "About": "3,200 squares miles (roughly the size of Rhode Island and Delaware)". Land DE + RI = 2,982 sq mi (smaller), but land + water = 4,034 sq mi (bigger than WSMR) | FIX | "Along the way, we will find a missile range about the size of Delaware and Rhode Island put together." |
| P4 | Ranch families a dozen miles from the first bomb, told nothing, offered compensation only in 2025 | N92 (NPS: 13 miles; not informed until after Hiroshima and Nagasaki); N95; DOJ RECA | OK | |
| P4 | "a fire the government lit itself, the biggest in the state's history" | N113 (USFS review: Las Dispensas prescribed burn; 341,735 acres, largest on record) | OK | |
| P6 | "Pedro Robledo died on the trail north, near today's border with Texas" | N32; NPS-ELCA: he died "at the upper end of the Mesilla Valley" (Paraje de Robledo, north of Las Cruces, roughly 35-40 miles from the Texas line) | FIX | "In 1598, a Spanish officer named Pedro Robledo died on the trail north, in what is now southern New Mexico." |
| P6 | "the first European known to die on that road on what is now American soil" | NPS-ELCA: "the first European to die from the rigors of traveling El Camino Real on what would later become U.S. soil" | OK | |
| P7 | Average elevation about 5,700 ft, fourth among the states | N20 (USGS 1980 table; scan jumbled, research round-2 item 2 open) | OK | keep "about" |
| P7 | "Across most of the center and the west, less than fifteen inches of rain and snow" | NOAA-SCS: "most areas in the central and west receiving less than 15 inches of precipitation" | OK | |
| P8 | River valleys among the driest, under ten inches | NOAA-SCS: "less than 10 inches in the southern desert and the Rio Grande and San Juan Valleys" | OK | |
| P9 | Bernalillo County: almost a third of New Mexicans on one percent of the land | N10; recomputed 31.4 % / 1.0 % | OK | |
| P10 | South of Socorro, ninety miles with no water and no grass; Jornada del Muerto; "reportedly" after Bernardo Gruber, 1670 | N27; NPS-ELCA ("90-mile desert shortcut", "without fresh water or animal forage", Gruber "reportedly") | OK | |
| P11 | 1916 dam; more than two million acre-feet; largest irrigation reservoir in the world when built | N28; NPS Elephant Butte page ("completed ... in 1916"; "more than 2.2 million acre feet"; "the largest irrigation reservoir in the world at the time of construction") | OK | |
| P11 | "a dam across the river below that desert" | Elephant Butte Dam stands on the river beside the Jornada (the desert runs from about Fra Cristóbal to Rincón, east of the river), not below it | FIX | "In 1916, Americans finished a dam across the river beside that desert." |
| P13 | Camino Real ran 1,600 miles north from Mexico City; "royal road of the interior" | N30; NPS-ELCA ("Royal Road to the Interior Land"; 1,600 miles) | OK | |
| P14 | 1598, Oñate; soldiers, families, friars, servants, thousands of animals; 83 carts set out, 61 arrived, about six months | N31; NPS-ELCA (129 soldiers and families, friars, servants and slaves, more than 80 carts, thousands of livestock); NPS brochure: "starts with 83 laden carts. By the six month journey's end, only 61 carts remain" (via search) | OK | |
| P15 | Santa Fe founded 1610, oldest state capital | N34; NPS Santa Fe pages ("oldest capital city in the United States", founded 1610) | OK | |
| P16 | Caravans every three to seven years; about six months; ten miles a day | N35; NPS-ELCA verbatim | OK | |
| P17 | Colony stayed small and by the river beside the Pueblos | general (N36 context) | OK | |
| P18 | 10 Aug 1680; several thousand; missions burned; 21 Franciscans; around 400 colonists; nine days; 400 miles to El Paso | N36 (NPS-ELCA: all but the 400); N37 (around 400; sources split on whether the friars are inside it) | OK | |
| P19 | "They returned in the 1690s" | Vargas: ceremonial reentry of Santa Fe Sept 1692, resettlement Dec 1693 (NPS park histories via search) | OK | |
| P19 | Raids kept towns packed close; Abiquiú, northwest of Santa Fe, first settlers driven out by Ute and Comanche attacks | N39, N41, N42; NMAI ("Repeated attacks from Ute and Comanche peoples forced the colonists to abandon the village") | OK | |
| P20 | 1754, the governor gave the land to Genízaros; 16,000 acres; definition of Genízaro | N39, N40; NMAI: "the Spanish gave Genízaro and Hopi families 16,000 acres" | OK | optional, more exact: "to Genízaro and Hopi families" |
| P22 | Feb 1786, Ecueracapa rode into Santa Fe and the two sides made peace; villages spread east within a few years | N42 (NPS: arrived 25 Feb 1786, terms accepted); N43 (San Miguel del Bado grant 1794, Sandoval opinion) | OK | |
| P23 | About 60,000 Spanish-speaking people by 1848; two and a half centuries | N45; USCCR ("an estimated 75,000 ... 60,000 in New Mexico"); 1598-1848 = 250 years | OK | |
| P25 | Article Eight: the property of Mexicans in the new territory "shall be inviolably respected" | N47; treaty text: "property of every kind, now belonging to Mexicans not established there, shall be inviolably respected" (absentee owners). For Mexicans who stayed, Art. VIII says they keep their property ("retaining the property which they possess"). SRCA quotes it with "not established there" | FIX | "Article Eight made a promise: Mexicans who stayed could go on "retaining the property which they possess."" Document card: that line from the first paragraph of Art. VIII (or the full "inviolably" sentence including "not established there") |
| P26 | Village grant: house lots, small fields along a ditch, a huge common for pasture, timber and firewood | GAO-01-951 (common lands for "hunting, pasture, wood gathering, or watering"); Sandoval opinion (allotments in varas to 58 settlers); house site + irrigable plot per 1937 USDA study (via search) | OK | |
| P27 | 1854 Surveyor General; about 180 claims, confirmed 46 | N48; SRCA verbatim ("considered approximately 180 claims (excluding Pueblo grants) and confirmed 46") | OK | (strictly he recommended and Congress confirmed; SRCA's wording is fine) |
| P28 | 1891 Court of Private Land Claims; 282 claims, 82 confirmed | N49, N50; SRCA and FJC verbatim | OK | |
| P29 | 1897, San Miguel del Bado, on the Pecos; more than 300,000 acres | N55; LII: decided 24 May 1897, "containing 315,300 acres" | OK | |
| P29 | "common land not divided among the settlers before 1846 belonged to the government" | LII: unallotted lands "remained the property of the king"; the jus disponendi "remained in the government, and passed to the United States". The cut-off in the case is the change of sovereignty (the government argued "prior to the date of the treaty"), not 1846 | FIX | "The Court held that common land never divided among the settlers had stayed government land, and so passed to the United States." |
| P29 | "Only about five thousand acres stayed in private hands." | N55: only Wikipedia (which misdates the case to 1896); no primary or GAO figure found; GAO full report blocked | CHECK | Safe now: "Only the settlers' own small plots stayed in private hands." (restore "about five thousand acres" only after Bowden 1969 or the CPLC decree confirms it) |
| P30 | Commons became public land, later the Carson and Santa Fe national forests | N56; GAO-04-59 (3.42 M acres of community-grant claims "became part of the U.S. public domain") | OK | |
| P31 | 2004 federal auditors; 5.3 M acres; virtually all lost: sold, lawyers' fees, split up in court, seized for taxes | N53; GAO-04-59 verbatim ("it appears that virtually all of the 5.3 million acres ... confirmed to the 84 non-Pueblo Indian community grants has since been lost"; voluntary transfers, contingency fee agreements, partitioning suits, tax foreclosures) | OK | |
| P32 | Santa Fe Ring of lawyers and officials ran the territory about twenty years; business = land grants: buying, inflating, selling on | N60; House History ("from 1865 through the late 1880s"; "purchasing, inflating, repackaging, and marketing a score of land grants") | OK | |
| P33 | "Lawyers in these cases were often paid in land." | GAO-04-59 lists "contingency fee agreements between heirs and their attorneys" as one way land was lost; no source measures "often" | FIX | "Some lawyers in these cases took a share of the land as their fee." |
| P33 | By one count, Catron owner or part-owner of about three million acres, the biggest landowner in New Mexico | N61 (attributed as spoken) | OK | |
| P34 | "Under Mexican law, its two original owners could claim at most about ninety-seven thousand acres." | N57, N58; this was Interior Secretary Delano's 1871 ruling and the U.S. government's argument; the Supreme Court (121 U.S. 325) called the 22-league limit "entirely unsupported" and upheld the 1,714,764.94-acre patent. Stated as settled law it contradicts the Court | FIX | "In 1871, the Interior Secretary ruled that under Mexican law, its two original owners could claim only about ninety-seven thousand acres. In 1887, the Supreme Court upheld a title to one point seven million: more than seventeen times as much." |
| P34 | Hundreds of settlers, many with homestead papers, evicted | N59; EGP ("hundreds of settlers, many with final homestead rights, were evicted") | OK | |
| P34 | "In 1888, a fight in the Stonewall Valley left at least two people dead." | N59; EGP ("two men died"; others say three). Stonewall is in Las Animas County, Colorado: the grant crossed the line (opinion: "partly in the territory of New Mexico and partly in the state of Colorado"). In a New Mexico chapter a viewer will place it in New Mexico | FIX | "In 1888, a fight in the Stonewall Valley, on the Colorado side of the grant, left at least two people dead." (map: put the marker north of the state line) |
| P35 | "When Catron died in 1921, the state gave its biggest new county his name." | Catron County was created 25 Feb 1921 (county records, Wikipedia, via search); Catron died 15 May 1921 (N61): the county was named while he was alive | FIX | "In 1921, the year Catron died, the state named its biggest new county after him." |
| P35 | "That is the county bigger than Hawaii, with thirty-eight hundred people." | as P0 | FIX | "That is the county with more land than Hawaii, and thirty-eight hundred people." |
| P36 | 5 June 1967; armed men led by Tijerina; came to arrest the DA; shot a state policeman and the jailer; hostages; Carson National Forest; governor sent the Guard | N63; AP via KSL ("Gov. David Cargo eventually ordered a convoy of the New Mexico National Guard") | OK | CNM's history text says Lt. Gov. E. Lee Francis was acting governor that first day; to avoid the conflict: "The state sent in the National Guard." |
| P38 | Territory: no senators, no vote for president, governor appointed in Washington | Organic Act of 9 Sept 1850 (9 Stat. 446, sec. 2: governor appointed by the President with Senate consent; one non-voting Delegate); territories have no electoral votes (Const. Art. II) | OK | |
| P39 | Territory Sept 1850; state 6 Jan 1912 | N67, N69 (House History; NARA) | OK | |
| P39 | "That is sixty-two years, longer than any other state in the lower forty-eight." | 9 Sept 1850 to 6 Jan 1912 = 61 years 4 months. House History: "over 60 years - the longest of any contiguous state" | FIX | "That is almost sixty-two years, longer than any other state in the lower forty-eight." (P40's "sixty-two years" is the historian's own count and stays; chapter title and P73 may round) |
| P40 | State historian counted four constitutions, some fifteen bills, six delegations, sixty-two years | N70; HCN verbatim (Hendricks: "four constitutions and four referenda, some 15 congressional proposals, two enabling acts, six delegations to Washington, and 62 years") | OK | spoken paraphrase, no quote card |
| P41 | Railroads and mining against state taxes; cattle barons wanted free grass; Congress's historians: "longstanding prejudice" | N72 (American Heritage, secondary); N68 (House History verbatim: "longstanding prejudice against its Spanish-speaking, Roman Catholic inhabitants") | OK | |
| P42 | 1875 Chicago newspaper writer: northern New Mexicans "insolent and lazy"; priests ruled over "ignorant and half-civilized people" | N71; HCN: David Grey, Chicago Inter-Ocean, 4 July 1875: "the men there were 'insolent and lazy'"; "Catholic priests wield an unbounded influence over these ignorant and half-civilized people." Words match HCN; the 1875 page itself not read (quote card) | ATTRIBUTE | "In 1875, a Chicago newspaper writer called the men of northern New Mexico "insolent and lazy," and wrote that priests held sway over "ignorant and half-civilized people."" Card source line: "Chicago Inter-Ocean, 4 July 1875, as quoted in High Country News (2013)" |
| P43 | 1906: "Washington offered a deal": one big state; NM yes; Arizona no, about 16,000 to 3,000 | Act of 16 June 1906, 34 Stat. 267, secs. 23-24: Congress put "Shall Arizona and New Mexico be united to form one State?" to both territories on 6 Nov 1906 (joint state to be named Arizona). USCCR: NM 26,195 to 14,735; AZ 16,265 against, 3,141 for | OK | more exact: "In 1906, Congress offered a deal" |
| P44 | Arizona's protest: "people of a different race, many of whom do not speak the English language" | N74; USCCR verbatim (Protest Against Union of Arizona with New Mexico, presented to Congress 12 Feb 1906) | OK | card source: "Protest to Congress, 12 Feb 1906, as quoted by the U.S. Commission on Civil Rights" |
| P45 | 1910, Beveridge, chair of the Senate committee on the territories: "the curious continuance of the solidarity of the Spanish-speaking people" | N75; USCCR verbatim (1910 Senate Committee on Territories; "committee chairman, Senator Albert Beveridge of Indiana") | OK | |
| P46 | Congress demanded public schools always be taught in English; constitution: no one loses the vote for being unable to speak English or Spanish | N76; USCCR verbatim (Enabling Act: "always be conducted in English"; Art. VII sec. 3: "inability to speak, read or write the English or Spanish languages") | OK | |
| P46 | "For twenty years, every state law was printed in both languages." | N77; NM Const. Art. XX sec. 12 required it; HCN "required to be published". Actual practice not checked | FIX | "For its first twenty years, every state law had to be published in both languages." |
| P47 | 1850 about 61,000; 1910 about 327,000 | N46 (1850 count covers a territory that then included most of Arizona) | OK | optional: "In 1850, the territory, which then included most of Arizona, counted about sixty-one thousand people." |
| P49 | Five federal agencies hold almost a third | N79; CRS-FL FY2024: 31.6 % | OK | |
| P50 | State trust about one acre in eight; tribal about one in ten; about 43 % private; nearly six in ten government or tribal | N81-N83; recomputed NMSU map: trust 11.7 %, tribal 10.5 %, private 43.3 %, government + tribal 56.7 % | OK | |
| P51 | WSMR more than 3,200 sq mi, the Army's biggest range, the largest fully instrumented open-air test range in DoD | N84, N85; Army "About" ("more than 3,200 square miles"; "17 percent of all Army land"; "the largest fully instrumented, open-air test range in the Department of Defense") | OK | |
| P52 | 1924, at Aldo Leopold's urging, the Gila became the world's first designated wilderness | N87; USDA Forest Service centennial pages | OK | |
| P53 | General Leslie Groves saw "obvious security advantages" in a secluded hideaway | N89; OSTI: "He recognized that ... there were obvious security advantages in isolating the bomb research at some secluded hideaway": OSTI's narrative, not Groves's words | FIX | "General Leslie Groves saw clear security advantages in hiding the work at a remote site." (no quotation marks, no quote card) |
| P53 | Oppenheimer proposed a mesa with a boys' boarding school; Army bought it for 440,000 dollars | N90; NPS ("proposed ... a location on a mesa above the canyon that was home to the Los Alamos Ranch School, a boarding school for boys"; 25 Nov 1942 War Department approved the purchase "for $440,000") | OK | |
| P54 | Jornada del Muerto; 5:30 a.m., 16 July 1945; more than twenty thousand tons of TNT | N91; OSTI (5:30 a.m.; Jornada del Muerto; 21 kt); LANL 2021 24.8 kt | OK | |
| P55 | Ranch families about a dozen miles away; tens of thousands within fifty miles; rainwater from roofs; nobody warned them | N92, N93; NPS verbatim (13 miles; "not informed about the test until after"; rooftop cisterns) | OK | |
| P55 | "The official story was an accident with stored ammunition." | NPS: press release "described the explosion as an accident involving ammunition and pyrotechnics" (release: "a remotely located ammunition magazine") | OK | |
| P55 | Fallout over an area about two hundred and fifty miles long | NPS: "an area about 250 miles long and 200 miles wide" | OK | |
| P56 | "Tina Cordova's family lived downwind." | Cordova testimony (Senate 2018/2019, House 2021, via search): her father was four, living in Tularosa in 1945, later died of cancer; she counts four generations with cancer | OK | more concrete option: "Tina Cordova's father was four years old, living in Tularosa, when the bomb went off." |
| P56 | She survived cancer; co-founded a group in 2005; it took twenty years | N94; KOB ("Cordova helped start the group in 2005"); 2005-2025 | OK | |
| P56 | "In July 2025, Congress expanded the radiation compensation law to cover New Mexicans for the first time." | N95; RECA has covered uranium miners, millers and ore haulers in New Mexico since 1990 (DOJ page lists NM uranium mines). New in 2025: downwind coverage for the whole state (1 year present between 24 Sept 1944 and 6 Nov 1962). KOB's "for the first time includes New Mexicans" is loose | FIX | "In July 2025, Congress expanded the radiation compensation law to cover New Mexico's downwinders for the first time." |
| P56 | "This is a historic event," she said. | KOB verbatim | OK | |
| P56 | "The program is set to end in 2027." | DOJ RECA: "All claims must be filed by December 31, 2027"; KOB: funding ends 2028 | FIX | "New claims must be filed by the end of 2027." |
| P57 | Los Alamos and Sandia labs employ more than thirty thousand people | N96 (LANL FY2025: 16,487 workers); N97 (Sandia FY2025: 16,320, about 12,900 in Albuquerque; total includes California) | OK | (two-lab total 32,800; New Mexico-only about 30,000) |
| P57 | "By one estimate, New Mexico gets more federal money per resident, after taxes, than any other state." | N99 = Rockefeller FFY 2022 edition. Newest edition read (Giving or Getting? 2025, FFY 2023): NM 2nd per resident (+16,178) behind Virginia (+16,650); NM 1st in federal spending per dollar of federal taxes (2.91) | FIX | "By one estimate, New Mexico gets back almost three federal dollars for every dollar its people pay in, more than any other state." (check for a 2026 edition before lock) |
| P57 | Los Alamos County has the highest household income in New Mexico | N98 (ACS 2020-2024) | OK | |
| P60 | Lea and Eddy; 2025 about 2.2 million barrels a day, 16 % of U.S. oil; only Texas more; fifteen years earlier about a twelfth | N119; EIA (release 30 Nov 2026): NM 804,950 kbbl = 2.21 Mb/d; U.S. 4,986,606 = 16.1 %; TX 2,102,613; 2010 65,569 = 1/12.3 | OK | |
| P61 | By an industry count about seventy percent from federal land | N88 (API, attributed as spoken) | OK | |
| P61 | Main school fund, built on oil from state trust land, about forty billion | N122 (40.8 bn, 31 May 2026); LFC/SIC handouts: oil and gas royalties 90-99 % of contributions | OK | optional: "built on oil and gas from state trust land" |
| P62 | Fifth-highest poverty rate; 49th of 50 for children | N123 (ACS 2025, CRS R48943; margins overlap); N125 (KIDS COUNT 2026) | OK | |
| P63 | Last week of July 2022, dry in Albuquerque first since 1983; another forty-four miles south | N107; NASA verbatim (5-mile stretch; "12 miles of the river near Los Lunas and 32 miles in Socorro County") | OK | |
| P64 | Aug 2025 Elephant Butte less than four percent full, close to a record low | N108 (ICN 29 Aug 2025); NASA: also 4 % at end of July 2022 | OK | |
| P65 | "Texas sued ... The case went all the way to the Supreme Court." | N103; Texas v. New Mexico was filed directly in the Supreme Court (original jurisdiction, 2013); it did not climb through lower courts | FIX | "Downstream, Texas took New Mexico straight to the Supreme Court. It said wells in southern New Mexico were pumping water that belonged to Texas." (drop "The case went all the way to the Supreme Court.") |
| P65 | May 2026, justices approved a settlement that makes NM pump less groundwater; AG: could have owed Texas billions | N105, N106; Governor's release 28 May 2026 (approved "Tuesday"; Torrez: "could have faced billions of dollars in liability to Texas"); groundwater cut 18,200 acre-feet within 10 years (ICN) | OK | |
| P66 | Ogallala too thin for big irrigation wells across much of it | N110 (NMBGMR OFR-591) | OK | |
| P66 | Air Force base foam poisoned Art Schaap's wells near Clovis | N112; NMED removal plan (PFAS, quarantine since Oct 2018) | OK | |
| P66 | "In 2022, his whole herd, three thousand six hundred and sixty-five cows, had to be put down." | NMED plan (12 May 2022): "More than 3,000 dairy cows have died on the dairy at this point in time and another 617 adult cows are to be euthanized". 3,665 is the total loss over four years, not one 2022 cull | FIX | "By 2022, his herd was gone: more than three thousand cows had died under quarantine, and the last six hundred had to be put down." |
| P67 | 6 April 2022 Forest Service planned burn in the mountains near Las Vegas, NM; escaped; merged with a pile-burn fire; contained in August; almost 342,000 acres; largest in state history | N113; USFS (Gallinas Canyon, about 12 miles northwest of Las Vegas; contained 21 Aug; 341,735 acres) | OK | |
| P68 | Mora villages, grants of the early 1800s, more than half of homes heated with wood; hundreds of homes and buildings; Congress about 5.5 billion | N116 (NBC 2023); N115 (conflict -> "hundreds"); N117 (3.95 + 1.5 = 5.45 bn) | OK | |
| P70 | More deaths than births every year since 2021; more leave for other states than arrive; only arrivals from abroad keep it above 2020 | N6, N7, N133; CEN-V25 recomputed: natural change -3,305 / -4,045 / -785 / -1,225 / -1,885 (2021-25); domestic -2,267 in 2025; since the 2020 base domestic -10,540, natural -11,473, international +29,745; 2,125,498 vs base 2,117,492 | OK | true as of V2025; international migration fell to +2,879 in 2025, so date it against V2026: "By the Census Bureau's latest estimates, more New Mexicans die each year than are born, and it has been that way every year since 2021." |
| P71 | State forecasters: peak around 2035; Mora to lose about two-thirds by 2050 | N126, N127 (UNM-GPS 2024: Mora -64 %) | OK | optional: "The state university's forecasters" |
| P72 | "a county has approved a hundred-and-sixty-five-billion-dollar project for an AI data campus" | N130; Doña Ana County voted 4-1 on 19 Sept 2025 for industrial revenue bonds of up to 165 bn: a ceiling on the developers' planned spending over about 30 years; the county invests nothing (KRWG, Bond Buyer). Lawsuits pending; county sent "potential breach" notices Oct-Nov 2026 (ABQ Journal) | FIX | "Meanwhile, at Santa Teresa near the Texas border, a county has approved up to a hundred and sixty-five billion dollars in bonds for an AI data campus." |
| P72 | People already arguing about its water | NPR 14 June 2026 (N130); water petition to the NM Supreme Court Aug 2026 (CBD, via search) | OK | |
| P73 | "Then the government kept nearly six acres in ten, tested a bomb on some of it, and pumped oil from under it." | 57 % = federal + state + tribal land (N81); tribal land is not the government's, and federal alone is about a third; companies pump the oil | FIX | "Then federal, state and tribal land took nearly six acres in ten, a bomb was tested on some of it, and oil was pumped from under it." |
| P73 | Rest of the recap (one river, six-month road, commons lost to courts, lawyers and the government, sixty-two years, river running short) | as P8, P16, P29-P31, P39, P63 | OK | |
| P74 | Some families have held on for more than four hundred years | 1598 to 2026 = 428 years; Pueblos far longer | OK | |
| B | "In July 2022, the Rio Grande stopped flowing in Albuquerque ... for the first time in almost forty years." | N107; NASA (5-mile stretch, first since 1983) | OK | |
| B | "Most New Mexicans live in the counties along it." | N12 (65.7 %) | OK | |
| B | "Harding County is bigger than Delaware, and about 600 people live there." | N16; Harding land 2,125.5 sq mi vs Delaware land 1,948.6, but Delaware land + water 2,488.8 > Harding (about 2,126). V2025 617 | FIX | "Harding County has more land than Delaware, and about six hundred people live there." |
| C | "the United States promised that the property of every Mexican in New Mexico would be inviolably respected" | as P25 (Art. VIII: "inviolably respected" covers Mexicans "not established there") | FIX | "In 1848, the United States promised that Mexicans who stayed in New Mexico could keep the property they owned." |
| C | "Yet today almost none of the land later confirmed to the old village grants still belongs to those villages." | N53 (GAO 2004: "virtually all ... has since been lost"); about 35 grants still own about 200,000 acres, roughly 4 % (NM legislative handout 2015, via search) | OK | |
| C | Catron County, named after the lawyer who made a fortune from those grants | N60, N61 | OK | |
| C | "is bigger than Hawaii and has about 3,800 people" | as P0 | FIX | "...has more land than Hawaii and has about 3,800 people." |

## Counts
OK 78 / ATTRIBUTE 2 / FIX 25 / CHECK 1 (106 rows).

## Main fixes
1. Area comparisons hold only for land, not total area: Catron vs Hawaii (P0, P35, opening C), Harding vs Delaware
   (opening B), WSMR vs Delaware + Rhode Island (P4; the Army itself says "roughly the size of"). Say "more land than" /
   "about the size of". This changes the hook sentence of A and C, not the title.
2. P35: Catron County was created on 25 Feb 1921, three months before Catron died: it was named while he was alive.
3. P25 and opening C: the "inviolably respected" line in Article VIII is about Mexicans "not established there"; quote the
   "retaining the property which they possess" line instead, or show the full sentence.
4. P34: the 97,000-acre "limit" was the Interior Secretary's 1871 ruling and the government's argument, which the Supreme
   Court rejected; say who ruled it. Also put Stonewall (1888) in Colorado.
5. P66: Schaap's 3,665 cows died over four years of quarantine; only the last 617 were put down in 2022.
6. P56: RECA covered New Mexico uranium workers since 1990; 2025 was the first cover for New Mexico's downwinders; claims
   close at the end of 2027 (DOJ), so "the program ends in 2027" is wrong.
7. P72: Doña Ana County approved up to 165 bn in industrial revenue bonds, not "a project"; the county has since sent
   breach notices (Oct-Nov 2026), so keep the line short and dated.
8. P57: newest Rockefeller edition ranks New Mexico 2nd per resident (Virginia 1st) but 1st per tax dollar (2.91).
9. Smaller wording fixes: P6 Robledo not "near the Texas border"; P11 "beside" the desert; P29 holding not tied to 1846,
   "five thousand acres" unverified; P33 "often paid in land"; P39 "almost sixty-two years"; P46 "had to be published";
   P53 Groves words are OSTI's (no quote marks); P65 original-jurisdiction case; P73 "the government kept" is wrong for
   tribal land.

## Vintage 2026 risk (Census release due late December 2026)
- P3 is the only line that can flip: the one-year change is -1,276 and will be re-estimated. Use the dated wording above.
- P70 is robust (five straight years of natural decrease) but should name the Census Bureau's estimates.
- P0/P35 Catron 3,827 grows about 50 a year: "fewer than four thousand" never goes stale. Harding 617 ("about six
  hundred"), the state's 2.1 million and the county shares in P2/P9 are safe. Re-run the census script after the release.

## Repeats between the hook and the chapters
- Planned callbacks, fine: Catron/Hawaii (P0 -> P35), Jornada (P10 -> P54), Elephant Butte "largest irrigation reservoir"
  (P11 -> P64), "nearly six acres in ten" (P50 -> P73), P4 teasers -> P51, P55-P56, P67 ("biggest in the state's history"
  twice; vary one).
- Opening B spends P63 (the dry river) in the first sentence; if B is chosen, rewrite P63 as a callback ("Remember the dry
  riverbed in Albuquerque?") and B's Harding-vs-Delaware sits seconds before P4's Delaware + Rhode Island: change one.
- Opening C uses the Article VIII promise (P25) and the GAO loss (P31); if C is chosen, P25 and P31 become callbacks.

## Notes for research.md
- N17/N16/N84: record land-only comparisons (Hawaii land + water 10,970 sq mi; Delaware 2,489; DE + RI 4,034).
- N61: Catron County created 25 Feb 1921 (before Catron's death on 15 May 1921).
- N47: Article VIII full text; "inviolably respected" applies to Mexicans "not established there".
- N58: the Supreme Court rejected the 22-league (97,424-acre) limit; the limit is Delano's 1871 ruling.
- N59: Stonewall Valley War was in Colorado.
- N95: DOJ claim deadline 31 Dec 2027; RECA already covered NM uranium workers.
- N99: Rockefeller 2025 edition (FFY 2023): NM 2nd per capita (16,178), 1st per tax dollar (2.91).
- N112: NMED plan: more than 3,000 cows died during the 2018-2022 quarantine; 617 euthanized under the 2022 plan; herd 5,281 head
  in 2018 including heifers, calves and bulls.
- N130: Oct-Nov 2026 breach notices to the Project Jupiter developers.
- N55: "about 5,000 acres" still needs Bowden (1969) or the CPLC decree.
- USCCR page loads with a plain client (languagepolicy.net blocks browser user-agents); quotes N74, N75, N76 confirmed verbatim.

## On-screen text, stage 2 (2026-12-11): every card and label traced to research.md

| On screen | Fact | Status |
|---|---|---|
| 3,827 PEOPLE; Catron 6,924 sq mi, Hawaii 6,423 | N17 (geo/make_regions.txt: 3,827 / 6,924) | OK |
| 121,313 SQ MI | N2 (121,312.75) | OK |
| 66 % of the people (nine river counties); 13 counties: 41 % of land, 5 % of people | N12, N13 (recomputed in make_regions.txt: 65.7 % / 25.2 %; 40.6 % / 5.0 %) | OK |
| Five shrinking states map; −1,276 | N5 | OK |
| DE + RI at the same scale on the range | N84 + Natural Earth areas (make_regions.txt) | OK |
| < 15 IN, < 10 IN | N22 | OK |
| 31 % ON 1 % | N10 | OK |
| 2.2 MILLION ACRE-FEET | N28 | OK |
| 83 → 61; EVERY 3-7 YEARS | N31, N35 | OK |
| 16,000 ACRES (Abiquiú, 1754) | N40 (narration checked) | OK |
| ~60,000 (1848) | N45 | OK |
| Treaty Art. VIII clipping ("retaining the property which they possess") | N47; treaty text (National Archives / Avalon transcription) | OK |
| 180 / 46; 282 / 82 | N48, N50 | OK |
| 315,300 ACRES | N55 | OK |
| 5.3 MILLION ACRES | N53 | OK |
| ~3 MILLION ACRES | N61 | OK |
| Maxwell 97,424 vs 1,714,765 acres | N57, N58 | OK |
| 5 JUNE 1967; two shot, hostages | N63 | OK |
| 1850 → 1912; House History clipping | N67-N69, N68 (verbatim) | OK |
| Arizona vote 16,265 / 3,141; Arizona protest and Beveridge clippings | N73, N74, N75 (verbatim) | OK |
| NM constitution Art. VII sec. 3 clipping; 20 YEARS | N76, N77 | OK |
| 61,547 / 327,301 | N46 | OK |
| Federal acres by agency (13.49 / 9.23 / 1.06 / 0.47 / 0.33 M) | N79 | OK |
| ~43 % PRIVATE; SMA map shares federal 34.0 / state 11.8 / tribal 10.7 % | N81-N83; make_regions.txt | OK |
| $440,000 (Nov 1942) | N90 | OK |
| Press release clipping ("ammunition magazine") | N92 (release text, 16 July 1945) | OK |
| Fallout arrow ~250 miles, NE (approx.) | N93 (250 x 200 mi, heaviest on Chupadera Mesa, NE of the site) | OK, labelled approx. |
| JULY 2025; "This is a historic event."; END OF 2027 | N95; narration checked | OK |
| ~$3 FOR $1 | N99 (narration checked) | OK |
| Los Alamos $147,100 | N98 | OK |
| 16 %; 2.2 M b/d; 65.6 → 805 M barrels | N119 | OK |
| $40.8 BILLION | N122 | OK |
| 49th OF 50 | N125 | OK |
| 1983 → 2022; +44 MILES | N107 | OK |
| < 4 % FULL | N108 | OK |
| MAY 2026 settlement | N105 + narration check | OK |
| 341,735 ACRES; started by the USFS; NIFC perimeter (339,869 GIS acres) | N113, make_regions.txt | OK |
| "a real catastrophic loss"; $5.45 BILLION, about half paid | N116, N117 | OK |
| Births minus deaths 2021-2025; +29,745 from abroad | N6, N7 | OK |
| Projection 2.144 / 2.165 / 2.099 M; Mora 4,185 → 1,497 | N126, N127 | OK |
| $165 BILLION | N130 | OK |
