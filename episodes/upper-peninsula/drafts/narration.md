# Michigan's Upper Peninsula - narration draft v2 (2026-12-12)

The user OK'd gate 1 on 2026-12-12. Title: "Why Almost Nobody Lives in Michigan's Upper Peninsula". The user also asked to
make the ending good, because ElevenLabs does emotion well.
Written to docs/hook-guide.md, docs/script-rules.md and ~/.claude/youtube/voice.md.
Opening A comes from openings.md (hook_check 6/6; A, B and C all score 6/6). The user picked A on 2026-12-13, asked
for no changes ("olduğu gibi kalsın") and OK'd the text for the ElevenLabs read.
Sources are in [brackets] and point to the sections of research.md (Verified numbers, New facts 2026-12-12, Facts
found, Script-time facts). build_script.py strips them.
[ASK] marks an engagement question: the paragraph gets an `ask` and a question card.
Counts are spelled out for the voice. Years stay as digits.
v2 = v1 (2,417 words, projected at only 13.7 min) plus sourced material (Jackson and Congress, Burt's solar compass, the Fitzgerald's size, Whitefish Point, the ferries, Detroit vs Washington, ages 65+, Wyoming, and):
- the Boy Governor; the 1842 treaty; C&H's share of US copper and its company town; mine deaths in 1911; the National
  Guard; the Quincy hoist;
- Seney; public forest by our count; Isle Royale; the Lightfoot song; the bridge record; the one interstate;
  K.I. Sawyer; Yoopers and pasties.
The ending is written for the ElevenLabs read: one recap in a single breath that pays off every teaser, then short
picture lines, a quiet line that lands, the question, and the hand-off to the end card (Northern Maine, MaiFqokoUdM).

## Hook (curious)

[OPENING A - fifty-first state; first picture: SB 1248 card over the painted map, the U.P. turns red]
P0: In December 2026, a Michigan senator filed a bill to make the northern part of his state America's fifty-first state. That northern part is the Upper Peninsula, bigger than nine American states. Yet only three percent of Michigan's people live there. Most people blame the snow. But in 1910 the winters were just as long, and about a ninth of Michigan lived up here. So why does almost nobody live in Michigan's Upper Peninsula? [SB 1248 (Bridge Michigan 2026-12-09); Gazetteer land 16,378 sq mi > 9 states; census 2020 3.0 %; 1910 11.6 %]

P1: The peninsula covers nearly a third of Michigan's land. For every square mile of it, there are about eighteen people. In the rest of Michigan, there are about two hundred and forty. [Gazetteer 28.9 %; density 18.4 vs 243]

P2: And it never really emptied out. For a hundred years, it has held roughly three hundred thousand people, about as many as the city of Pittsburgh, while the rest of Michigan nearly tripled. Somewhere around 1920, the people simply stopped coming. [census 1920 332,556, 2020 301,608; rest of Michigan 3,335,856 -> 9,775,723 = x2.93; Pittsburgh ACS 2024 307,670]

P3: Along the way, we will find a copper county that lost seven of every ten people. A Christmas party in 1913 that ended on a staircase. A winter with almost four hundred inches of snow. And an ore ship that vanished on Lake Superior with twenty-nine men, without ever sending a distress call. [Keweenaw 7,156 (1910) -> 2,046 (2020) = -71 %; Italian Hall; 390.4 in; Fitzgerald]

P4: Today on Ink & Orbit, we follow the copper, the iron and the lake, to see why the people stopped coming. The first reason is that Michigan never wanted this land at all.

## 1. The Land Michigan Did Not Want (curious)

P5: In 1835, Michigan and Ohio nearly went to war over a narrow strip of land along their border. Inside it was the lake port of Toledo. [Toledo War: michigan.gov DMVA; Wikipedia]

P6: Michigan's acting governor, Stevens Mason, was twenty-three years old. People called him the Boy Governor. He sent about a thousand militiamen to hold the strip, and Ohio sent its own. The only real casualty was a Michigan deputy sheriff, stabbed in a Toledo tavern while he tried to make an arrest. He survived. [Wikipedia Stevens T. Mason (born Oct 27, 1811; ~1,000-1,200 militia); Toledo War (deputy Joseph Wood stabbed by Two Stickney, not fatal); DMVA "more saber-rattling than shooting"]

P7: President Andrew Jackson removed Mason from office, and that autumn Michigan's voters elected him governor anyway. Then Congress, where Ohio had votes and Michigan had none, settled the fight in 1836. Ohio would keep Toledo. Michigan could join the Union only if it gave the strip up, and as compensation it would get most of the Upper Peninsula: forest, swamp and rock that few people in Michigan had ever seen. [Toledo War; Wikipedia Stevens T. Mason (removed by Jackson Aug 1835, elected governor Oct 1835); a territory had only a non-voting delegate; the eastern U.P. was already Michigan Territory]

P8: In September, a convention in Ann Arbor voted the deal down. In December, a second convention met in the same town and accepted it. People still call it the Frostbitten Convention. A few weeks later, in January 1837, Michigan became the twenty-sixth state. [Michigan Manual: first Convention of Assent Sept 26-30, 1836; "Frost-Bitten Convention" Dec 14-15, 1836; statehood Jan 26, 1837]

P9: It looked like a bad trade. Toledo sat on Lake Erie, on the water route to New York. The Upper Peninsula was cut off from the rest of Michigan by water, and from almost everything else by distance. [Erie Canal 1825]

P10: And the land itself was the first problem. Much of the peninsula sits on ancient rock, the southern edge of the Canadian Shield, under thin, often sandy soils. The growing season lasts about a hundred days, and in the western uplands even less. Forests grow well here. Most crops do not. [MSU Extension ~100 days; soil survey <90 days western uplands; thin acidic soils; forages = backbone of U.P. farming]

P11: [ASK] So put yourself in 1836. Would you rather have the busy harbor at Toledo, or a huge, wild peninsula far to the north?
[ASK card: "Toledo's harbor, or the wild north?"]

P12: Nobody in Michigan knew yet what was inside that rock. Within five years, a young state geologist would find out, and the bad trade would start to look like a fortune.

## 2. The Copper Boom (tension)

P13: The second reason is copper. It filled the Upper Peninsula, and then it emptied the places it had filled. In 1841, that geologist, Douglass Houghton, reported copper in the rocks of the Keweenaw Peninsula. [NPS copper timeline; Wikipedia Douglass Houghton]

P14: The next year, in a treaty signed at La Pointe, Ojibwe leaders gave up the western Upper Peninsula. They kept the right to hunt, fish and gather there. The United States took the land, and its copper. [Treaty of La Pointe, Oct 4, 1842 (Wikipedia; Bad River Band; MSU geogmich "Indian land cessions"; MTU "On Whose Land We Live": coerced, driven by mining interests); usufruct rights kept]

P15: In 1843, a Detroit merchant hauled a single lump of pure copper out of the woods near the Ontonagon River. It weighed about thirty-seven hundred pounds. The federal government claimed it, and it is still in the Smithsonian's collection. Thousands of prospectors followed. It was one of the first great mining rushes in American history, six years before the gold rush in California. [Ontonagon Boulder 3,708 lb, Julius Eldred 1843, federal claim, Smithsonian (Wikipedia; MSU geogmich; SI Archives); NPS Keweenaw: one of the first mineral rushes in the US, six years before the California gold rush; MSU geogmich: thousands of prospectors 1843-1846]

P16: The newcomers were not the first miners here. Native people had dug copper on the Keweenaw for thousands of years, and the prospectors used their ancient pits as guides. It was the oldest metal mining anywhere in the Americas. [NPS "Indigenous mining": first metal mining in the Western Hemisphere; pits as guides]

P17: From 1845 to 1887, no region in the United States produced more copper. The biggest company was Calumet and Hecla. In the 1870s, its mines alone produced about half of all the copper in the country. [NPS Keweenaw: largest copper region 1845-1887; NPS C&H industrial core: "nearly half" in the 1870s; Wikipedia: more than half 1871-1880]

P18: Its town, Calumet, filled with immigrants from across Europe, from Cornwall to Finland. By 1910, Houghton County had about eighty-eight thousand people. [MTU "An Interior Ellis Island"; county census 88,098]

P19: Calumet and Hecla built much of the town itself. By 1914, it had put up about twelve hundred houses for its workers, ten schools, a hospital and a library. The company wanted its miners to stay, and it wanted control. [SAH Archipedia, Calumet Unit (by 1914: ~1,200 houses, ten schools, hospital, 35,000-volume library); NPS: perks "to attract and retain a workforce", "both seeking to control and to support"]

P20: The work was dangerous. In 1911 alone, sixty-three men died in the Copper Country's mines, more than one a week. In July 1913, thousands of miners walked off the job. They wanted an eight-hour day, better pay, and an end to a new drill that one man had to run alone, where two men had worked before. [1913strike.mtu.edu: 63 deaths in 1911, "over one per week"; BLS 1914; Bentley ~9,000 / gompers ~15,000 -> "thousands"]

P21: The governor sent in the entire Michigan National Guard, more than two thousand five hundred soldiers. The strike dragged on into the winter. [BLS 1914: "the whole National Guard of the State, over 2,600 men"; michigan.gov DMVA "The copper strikes"]

P22: On Christmas Eve, the strikers' families held a party for their children, upstairs in the Italian Hall in Calumet. Someone shouted fire. There was no fire. In the crush on the stairway, seventy-three people died. Most of them were children. [1913strike.mtu.edu; Michigan historical marker; 73 dead, 59 children]

P23: No one ever found out who shouted. The strike ended in April 1914. By 1920, Houghton County had lost about sixteen thousand people. [marker: never identified; county census 88,098 -> 71,930]

P24: Then copper got harder to sell. Prices fell after the First World War, and mines in the West chased the same buyers. By 1930, Houghton County was down to about fifty-three thousand people. [NPS timeline 1901-1950; NBC 2006; census 52,851]

P25: And the Keweenaw's mines had to go ever deeper. At the Quincy mine, the Number Two shaft followed the copper down at a slant for almost nine thousand three hundred feet. In 1920, the company installed the largest steam hoist in the world to haul rock up from it. In 1931, in the Depression, the mine shut down. [ASME landmark 96: skipways almost 9,300 ft, largest mine hoist in the world, 1920 until the mine closed in 1931; Wikipedia Quincy Mine No. 2 Shaft Hoist House]

P26: Calumet and Hecla held on until a strike in 1968. Its mines never reopened. White Pine, the last of the big old copper mines, closed its underground workings in 1997. [NPS timeline page 4: 1968 strike, mines closed 1969; White Pine underground suspended 1997]

P27: From space, you can still see what the boom left behind. At Gay, on the shore of Lake Superior, black sand from the old stamp mills has drifted about five miles down the coast, toward a reef where lake trout spawn. [EGLE "Saving Buffalo Reef": ~5 miles toward Buffalo Reef; lake trout and whitefish spawning]

P28: Keweenaw County, at the very tip of the peninsula, had more than seven thousand people in 1910. Today it has about two thousand. [county census 7,156 -> 2,046 (2020); PEP 2025 2,186]

P29: [ASK] If you had been a young miner in Calumet in 1914, would you have stayed and waited for the mines, or left for the car factories of Detroit?
[ASK card: "Wait in Calumet, or leave for Detroit?"]

P30: Copper built the northern tip of the peninsula. Farther south, two other riches were already leaving by ship.

## 3. Iron and Pine, Shipped Away (calm)

P31: The third reason is that the peninsula's riches turned into money somewhere else. On September 19, 1844, a surveyor named William Burt watched his compass needle swing wildly near what is now Negaunee. Burt had invented his own solar compass, which works from the sun, not from magnetism, so the survey went on. And under his feet was iron ore. [Michigan historical marker; MSU geogmich Marquette Iron Range; Wikipedia William Austin Burt (solar compass patented 1836; Teal Lake 1844)]

P32: The next year, a company from Jackson, in southern Michigan, staked the first iron mine there. Over the following decades, mines spread across three iron ranges, and towns like Ishpeming, Negaunee and Iron Mountain grew up around the pits. [Jackson Mine 1845; Marquette, Menominee and Gogebic ranges]

P33: But the ore needed a way out. Lake Superior sits about twenty-one feet higher than Lake Huron, and the rapids at Sault Sainte Marie blocked every ship. In 1855, the first lock opened there. That August, a ship called the Columbia carried the first load of iron ore through it: a hundred and thirty-two tons. [USACE 21 ft; MSU geogmich "The Soo Locks"; Michiganology; American Heritage (brig Columbia, Aug 1855, 132 tons)]

P34: In the locks' first hundred years, more than three billion tons of iron ore passed through. [NMGL "The Soo Locks - One Hundred Years Ago - Summer 1955": more than three billion tons of iron ore since 1855]

P35: And that is the catch. The ore sailed to steel mills on the lower lakes, in cities like Cleveland and Gary. The furnaces, the factories, and most of the jobs that iron created were built there, hundreds of miles from the mines.

P36: Some tried to keep the work up here. In 1867, an iron company built a whole town called Fayette on the shore of Lake Michigan: about five hundred people around its blast furnaces, burning the surrounding hardwood into charcoal to make iron. By 1891, the trees near the town were used up and demand for iron had fallen, so the furnaces went cold. Most of the families moved away. Today the whole town is a state park. [Michigan DNR Fayette Historic Townsite: Jackson Iron Co. 1867-1891, ~500 people, ~230,000 t pig iron, hardwood depleted, demand fell; state park 1959]

P37: The pine forests went the same way. Lumber crews cut the Upper Peninsula's white pine, and by 1910 almost all the big pine was gone, cut down or burned. [MSU Extension/MTU history of state forests; NPS Pictured Rocks logging history]

P38: Cutover land burned easily, and so did the towns built on lumber. In August 1896, a fire swept into Ontonagon and destroyed most of the town. About two thousand people lost their homes, and the match company that owned the big sawmills never rebuilt them. [MiGenWeb Ontonagon 1896 fire; MTU archives blog 2020-08-14; Diamond Match]

P39: Land companies then sold the cutover to settlers as farmland. Near the old lumber town of Seney, a developer dug long ditches to drain a huge swamp and sold the land as farms. On that thin, sandy soil, the farms failed, and the land went back to the state. In 1935, it became a national wildlife refuge. [USFWS Seney NWR "About us" and refuge brochure: Great Manistique Swamp, land company ditches, farms abandoned, state ownership, refuge 1935]

P40: All over the peninsula, owners stopped paying taxes on worn-out land, and it went back to the state. In 1931, the federal government made two national forests out of the cutover, the Hiawatha and the Ottawa. Together they cover almost two million acres. Add the state forests, and by our count more than a third of the peninsula is public forest. [Michigan Forests Forever timeline (tax reversion); USFS Hiawatha (Jan 16, 1931), Ottawa (Jan 27, 1931); 894,836 + 993,010 acres; MSU Extension ~1.8 M acres state forest in the U.P.; own sum 3.69 M of 10.48 M acres = 35 %]

P41: Iron mining goes on, but it is down to a single big mine. The Empire Mine went idle in 2016. Only the Tilden, near Ishpeming, is still digging. [Empire idle Aug 2016; Tilden = last active iron mine in the U.P. (MSU geogmich)]

P42: Copper, iron and pine all left the same way, by water. The fourth reason is the water itself: the lake that buries the peninsula in snow, closes its shipping lanes, and has swallowed hundreds of ships.

## 4. The Lake That Sets the Rules (tension)

P43: Lake Superior is the largest freshwater lake in the world by area. It holds about a tenth of the fresh water in all the world's lakes and rivers, and it runs life along the whole northern shore of the peninsula. [NPS PIRO "Lake Superior"; Minnesota Sea Grant / Lakepedia: ~10 % of the world's fresh surface water]

P44: In winter, cold air crosses the open water, picks up moisture, and drops it as snow on the first high ground it meets. On the Keweenaw, a normal winter brings more than two hundred inches. [averages 200-270 in; Delaware ~240 in since 1910]

P45: In the winter of 1978 to 1979, an unofficial gauge there recorded three hundred and ninety inches. A painted sign beside the highway at Mohawk shows that much snow stacked up: more than thirty-two feet. [Keweenaw County snow thermometer, Mohawk; Delaware station 390.4 in]

P46: The lake also closes. Every winter, the Soo Locks shut from mid-January to late March, and the ore boats stop. [USACE: locks closed Jan 15 - Mar 25]

P47: Even a national park keeps the lake's calendar. Isle Royale, an island out in Lake Superior, belongs to Michigan's Keweenaw County. Every year it closes completely, from November to the middle of April. No other national park does that. [NPS ISRO operating hours: closed Nov 1 - Apr 15; NPCA: the only site designated a national park that closes in winter]

P48: [ASK] Could you live through a winter when thirty-two feet of snow fell? Or would one season be enough?
[ASK card: "A 32-foot winter: stay or leave?"]

P49: And the lake can kill. On November 9, 1975, the freighter Edmund Fitzgerald left Superior, Wisconsin, with about twenty-six thousand tons of iron ore pellets, bound for Detroit. When she was launched in 1958, she was the largest ship on the Great Lakes. [National Geographic; MPR 2026-11-10; Wikipedia SS Edmund Fitzgerald (largest on the Great Lakes at her launch, June 7, 1958)]

P50: The next day, a storm caught her on the open lake. That evening, about seventeen miles from Whitefish Point, the Fitzgerald vanished from the radar of the ship behind her. She never sent a distress call. All twenty-nine men aboard died. [National Geographic; Arthur M. Anderson radar]

P51: She was not the first. Every ship sailing into or out of Lake Superior has to pass Whitefish Point. Of the five hundred and fifty known wrecks in Lake Superior, more than two hundred lie along the shore between Whitefish Point and Munising. It is known as the Shipwreck Coast. [Great Lakes Shipwreck Historical Society: 550 known wrecks, >200 Whitefish Point - Munising; every vessel entering or leaving Lake Superior passes Whitefish Point]

P52: A year later, a song about her by the Canadian singer Gordon Lightfoot reached number two in America. In 1995, her bell was raised from the wreck. It is on display today in the shipwreck museum at Whitefish Point. [Billboard Hot 100 peak no. 2, 1976 (Wikipedia; NPR 2025-11-06); GLSHS: bell raised 1995]

P53: For the peninsula, the lake was the road for everything it sold. And for months every year, that road was frozen, closed, or dangerous.

P54: But even in summer, simply getting to the Upper Peninsula took more patience than most people had.

## 5. An Island Until 1957 (calm)

P55: The fifth reason is a five-mile gap between Michigan's two halves: the Straits of Mackinac. For a hundred and twenty years after statehood, no bridge crossed it. [1837-1957]

P56: From the 1920s, cars crossed on state ferries. The trip took about forty-five minutes, but at the busiest times the wait could last up to eighteen hours. In deer season, the line of cars once stretched about fifteen miles back from Mackinaw City. [mackinacbridge.org history; CBS Detroit; michiganology "The Mighty Mac"; hmdb 131770]

P56b: The newest state ferry, the Vacationland, could carry about a hundred and fifty cars and break the winter ice. Trains crossed on a ferry of their own, the Chief Wawatam, which carried railroad cars over the straits from 1911 until 1984. [hmdb 138126 + Wikipedia Vacationland (nearly 150 cars and trucks, icebreaker, in service 1952); Wikipedia SS Chief Wawatam (train ferry and icebreaker, 1911-1984)]

P57: [ASK] Back then, would you have waited eighteen hours in that line, or turned around and taken your vacation somewhere else?
[ASK card: "Wait 18 hours, or turn back?"]

P58: The Mackinac Bridge opened on November 1, 1957, and the state ferries stopped the same day. The Vacationland made the last crossing. It is about five miles long, and it is still the longest suspension bridge between anchorages in the Western Hemisphere. [mackinacbridge.org: 26,372 ft, ferries ended Nov 1, 1957; Wikipedia Vacationland: last official state ferry crossing Nov 1, 1957; ASCE historic landmark]

P59: The bridge fixed the crossing. It could not fix the distance. As the crow flies, Ironwood, at the western end of the peninsula, is closer to the capitals of Minnesota and Wisconsin than to its own, in Lansing. It is even farther from Detroit than Detroit is from Washington, D.C. [own great-circle distances: St. Paul 175 mi, Madison 237 mi, Lansing 377 mi; Ironwood - Detroit 452 mi, Detroit - Washington 394 mi]

P60: Only one interstate highway enters the Upper Peninsula, and it runs about fifty miles, from the bridge to the Canadian border at Sault Sainte Marie. Even today, the peninsula's biggest city, Marquette, has only about twenty-one thousand people. [Wikipedia I-75 in Michigan: the only Interstate in the U.P.; AARoads: 50.5 mi St. Ignace - International Bridge; ACS 2020-24 Marquette 21,325]

P61: By the time the bridge opened, most of the old copper mines had already closed. The peninsula had settled into the shape it has today.

## 6. Frozen at Three Hundred Thousand (calm)

P62: The sixth reason is the quietest one: today, more people die in the Upper Peninsula than are born there. From 2021 to 2025, there were about nineteen thousand deaths and twelve thousand births. All fifteen of its counties had more deaths than births. [PEP vintage 2025: births 12,176, deaths 19,427; every county negative]

P63: Young adults leave. Researchers at Michigan Tech found that in recent decades, about six thousand more people aged twenty-five to thirty-four moved out than moved in, every decade. The peninsula gained people nearing retirement instead. [MTU, Winkler & Petersen, "Migration in Michigan's Upper Peninsula": net out-migration of ~6,000 aged 25-34 per recent decade; gains at 55-74]

P64: The peninsula has lost big employers, too. In 1995, the Air Force closed K.I. Sawyer, a bomber base near Marquette, and about five thousand jobs went with it. [AFCEC BRAC page: closed Sept 1995; Minneapolis Fed 1998: ~5,000 jobs incl. military, 900 civilian; B-52s]

P65: Across the peninsula, more than a quarter of the people are sixty-five or older. In Ontonagon County, where the sawmills burned in 1896, half the people are now over sixty. It is the oldest county in Michigan. [PEP vintage 2025 (cc-est2025-agesex): 65+ share U.P. 25.7 % vs Michigan 20.5 %; Ontonagon median age 60.1]

P66: In Houghton County, one person in four still reports Finnish roots, more than a hundred times the share for the whole country. The descendants of the miners are still here. There are just fewer of them. [ACS 2020-24 B04006: Houghton 25.3 %, US 0.18 %]

P67: Since 2020, newcomers have just about balanced the losses, and the Upper Peninsula is holding steady at about three hundred thousand. Others come only part of the year. In Keweenaw County, four of every ten homes are seasonal homes, empty for much of the year. [PEP vintage 2025: +0.3 % (domestic +6,489, international +1,753, natural -7,251); ACS B25004/B25001 Keweenaw 41.0 %]

P68: And visitors keep coming. Pictured Rocks, America's first national lakeshore, gets close to a million visits in a typical year. [NPS PIRO: 910,939 in 2023, record ~1.3 M in 2021; first national lakeshore 1966]

P69: The feeling of being far from Lansing is old, too. In the 1970s, politicians from the peninsula campaigned for a new state called Superior. In 1975, voters in Marquette and Iron Mountain turned it down. [Wikipedia "Superior (proposed U.S. state)": Jacobetti; Nov 1975 votes in Marquette and Iron Mountain; Great Lakes Echo 2020-04-02; Bridge Michigan 2026-12-09]

P70: In December 2026, the idea came back as Senate Bill twelve forty-eight. Its sponsor, Senator Ed McBroom, points to energy costs, closed prisons, and a long history of indifference and paternalism. As a state, the peninsula would have about half as many people as Wyoming, the smallest state today. The bill is not expected to pass. [Bridge Michigan / Michigan Public 2026-12-09: reasons; "unlikely to advance"; PEP vintage 2025: U.P. 303,960 vs Wyoming 588,753 = 0.52]

P70b: [ASK] So what do you think: should the Upper Peninsula become its own state, or stay part of Michigan?
[ASK card: "Its own state, or stay with Michigan?"]

## Ending: The People Who Stay (calm)

P71: So why does almost nobody live in Michigan's Upper Peninsula? Because Michigan took it as a consolation prize, on land too thin to farm. Because its copper, iron and pine made fortunes, and those fortunes were spent somewhere else. Because the lake that carried them away also buries the land in snow and shuts its shipping for months. Because for a hundred and twenty years, there was no bridge. And because the young keep leaving, while the people who stay grow older.

P72: Drive north across the bridge today, and the boom is still there to see. The shaft house on Quincy Hill. The quiet roads of Keweenaw County. The snow sign at Mohawk. The Fitzgerald's bell at Whitefish Point. And in Calumet, a stone archway in a small park, where the Italian Hall once stood. [NPS Keweenaw; Italian Hall memorial park (archway kept after the 1984 demolition)]

P73: The people who stayed call themselves Yoopers, from the letters U.P. In 2014, the word made it into the dictionary. And their pasties, the meat pies Cornish miners once carried underground, are still sold all over the peninsula. [Merriam-Webster 2014 (MPR / AP 2014-05-19); MTU "The Cultural Context of the Pasty"]

P74: In 1910, their winters were just as long. What changed was everything the peninsula had to sell.

P75: [ASK - pinned comment] So here is our question: if you could live anywhere up here, would you go for the quiet, the lake and the forests? Or would the winters keep you away?

P76: If the Upper Peninsula pulled you in, Northern Maine has the same forests, the same long winters and the same empty roads. That is the story to watch next. And every Sunday, we draw one more place where almost nobody lives.
