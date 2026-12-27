# M8: does it matter for output where new homes are built?

1.5 million homes are added to England over five years. The number is the same in every scenario; only location differs.

**Areas.** English local authorities (2024 boundaries) grouped: London (TLI); Greater Manchester (TLD33 to TLD37); West Midlands (TLG31 to TLG39); West Yorkshire (TLE41 to TLE45); South Yorkshire (TLE32 to TLE35); Merseyside (TLD71 to TLD74); North East cities (TLC41 to TLC44); West of England (TLK51, TLK52, TLK61); every other ITL3 area alone. `lookup.json` maps authorities to ITL3.

**Data.** Homes: Live Table 125 (31 March each year). Net additions: Live Table 122, 2015-16 to 2024-25. Authorities merged since 2001 must be rebuilt from their former districts; national totals must equal the published England rows. Barnsley and Sheffield have two codes (E08000016 = E08000038; E08000019 = E08000039). Population: `pop_lad.csv`, all ages. Output per job and jobs: the ONS productivity workbook (Table B3 and Productivity Jobs), 2024. Price to earnings ratio: Table 5c, mean of 2021 to 2025. Local housing need: the December 2024 table, new standard method (England 370,408).

**Scenarios (shares of the 1.5 million).** (1) past: net additions 2015-16 to 2024-25; (2) method: local housing need; (3) stock: homes in 2025; (4) unaffordable: homes times max(ratio - 5, 0); (5) productive: homes, only in the areas with the highest output per job, taken in order until they hold 20% of homes (the area that crosses the line is included); (6) cities: homes, only in the seven city areas named above other than London, plus Nottingham (TLF14, TLF16). No area's homes may grow by more than 15%; the excess is shared among the other areas in the scenario, then among all.

**Step 1.** Regress the log change in population, 2004 to 2024, on the log change in homes and in output per job, weighted by 2004 population share. Report the coefficient on homes with a 95% interval (HC3). Then fit population on homes alone for 2004 to 2014, predict 2014 to 2024 (scaled to the national total) and report the weighted root mean squared error against equal growth.

**Step 2.** For each scenario: l = k log(H_new / H_now), less a constant so that national population is unchanged. Effect on output, as a share of output = sum of s (exp(l) - 1) W^q + sum of y (exp(e l) - 1), where s is the population share, W output per job relative to the average of all areas, y the output share, k the response of population to homes, q the share of an area's output lead that passes to newcomers, and e the net gain from density.
Central: k 0.9, q 0.3, e -0.01. Draws (4,000): k uniform 0.6 to 1.2; q uniform 0.1 to 0.5; e = uniform(0.02, 0.06) - uniform(0, 0.13).
Report each scenario less scenario 1: central, 5th and 95th percentiles, in % and in GBP billion (output per job times jobs, England, 2024).
