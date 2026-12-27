# M10: review by Claude, 23 December 2026, and response

The reviewer was a separate Claude instance that had not built the model and was asked to find faults. This is not a review by a second kind of model: that is still to be done, and will be filed as `REVIEW_SOL.md`. Figures in the review are those of the version it read.

## Response

1. Corrected: concentrated designs added, and the verdict restated.
2. Corrected.
3. Corrected: all awards on 2023 prices.
4. Restated with its share of ten years' spending, the spread assumed, and the precision that real designs reach.
5. Corrected: the sentence has gone and the cases are described.
6. Added as a fourth policy. It changed Recommendation 10.1.
7. Corrected: budget stated, one design used throughout.
8. Rounded; the assumptions are stated on the card.
9. Corrected: average for each firm offered a voucher.
10. Added: the result to 2024.
11. The card says "about"; the approximation is in PREREG.md.
12. Recorded in PREREG.md and on the card.
13. Corrected.

---

# M10 review

## Verdict

**Sound with corrections, several of them major.** The code runs as written and every number in CARD.md reproduces. Three conclusions survive every correction: the after-the-event comparison cannot tell success from failure, spreading the money over half the poorer councils cannot be tested, and vouchers are too small to test on output. Four things do not stand. (a) "Neighbourhoods: 21% at best" is true only of the one way of spreading the money that was tried; the same GBP 4.5bn put into fewer, larger projects is detected about 83% of the time. (b) The 14,240 neighbourhoods needed contradicts the card's own simulation by a factor of nearly four. (c) Cash awards from 2014 to 2017 are set against GDP in 2023 prices, which inflates the headline GBP figures by about a quarter. (d) The value-of-testing paragraph changes units without saying so, leaves out the assumption that sets the answer, and assumes a precision that none of the council designs tried reaches. The blind rebuild shares all four faults because they are written into its specification.

"My runs" below means separate scripts in the scratch folder `work_c/`, using the project's raw data. Simulated shares carry about +/-2 to 4 points of simulation error.

## Findings

### 1. MAJOR. "Choosing neighbourhoods by lot: 21% at best" is a result of the design tried, not of neighbourhood trials
- **Where:** `part_cd.py:23` (projects fixed at GBP 7.5m, half always funded); `headlines.py:12` (`small_area_best` = 1,200 areas, 1 in 2); `cards.py`, bullet "Choosing neighbourhoods by lot".
- **What is wrong:** the plan says designs will be tried with the money "spread evenly or concentrated ... at the same total cost". That was done for councils (1 in 2, 1 in 4) but not for neighbourhoods, and the gap is not disclosed.
- **Effect:** same code, same data, same total of GBP 4.5bn, 1,200 eligible neighbourhoods, yardstick effect:

| Projects funded | Size each | Found |
|---:|---:|---:|
| 600 (as in the card) | GBP 7.5m | 21% |
| 300 | GBP 15m | 51% |
| 225 | GBP 20m | 65% |
| 180 | GBP 25m | 76% |
| 150 | GBP 30m | 83% |

  With no true effect the last design gives a false positive 3% of the time (2.5% expected). So a neighbourhood design does pass the 80% standard. This supports the "support has to be concentrated" part of the verdict in PREREG.md, but it contradicts "at best" and any reading that neighbourhood trials fail.
- **Correction:** replace the bullet with: "**Choosing neighbourhoods by lot** (added after the results). With GBP 4.5bn spread over 600 projects of GBP 7.5m, a good programme is found 21% of the time. The same money in 150 projects of GBP 30m finds it about 83% of the time." Add the limit that jobs moved from the next neighbourhood would be counted as gains. Amend the verdict line: the council designs fail; a concentrated neighbourhood design does not.

### 2. MAJOR. "Neighbourhood projects of GBP 7.5m about 14,240" contradicts the card's own simulation
- **Where:** `part_e.py:11,13,19`.
- **What is wrong:** the formula divides by the output of the *average* neighbourhood (mean 3,856 jobs), which gives an effect of 0.66%. The simulation in `part_cd.py:21` averages the percentage effect across actual neighbourhoods, most of them much smaller (median 2,500 jobs), which gives 1.30%. The number needed goes with the square. At 600 a group the formula implies about 8% power, not the 21% on the same card.
- **Effect:** on the simulation's basis about **3,750 in each group (7,500 in all)**, not 14,240 (28,480 in all). That still exceeds the 6,791 that exist, but only just: with all 6,593 used and half funded, my run finds the effect 71% of the time. For GBP 30m projects the number is about 250 a group.
- **Correction:** compute n from the mean of log(1 + extra jobs / jobs in 2019) over the eligible neighbourhoods. The voucher figure has the same weakness (average turnover of GBP 773,000 with a standard deviation of GBP 1.49m), so 72 million is probably too high as well; the data to fix it are not in the project.

### 3. MAJOR. Cash awards are compared with GDP in 2023 prices
- **Where:** `part_ab.py:10,22,30`; `part_cd.py:5,10` (`BUD`); `part_e.py:9,12`. Table 11 of the ONS file is "in 2023 money value, per head". The awards are cash sums announced from 2014 to 2017.
- **What is wrong:** GBP 1 of award in those years is worth about GBP 1.25 in 2023 prices (implied deflator for England, 2023 = 1: 0.778 in 2014, 0.788 in 2015, 0.804 in 2016, 0.850 in 2019). Yearly GDP per GBP 1 of grant is therefore overstated by about a quarter, and the council trials are made to look harder than they are.
- **Effect** (award x 1.25; the exact factor depends on the spending profile, and 1.18 to 1.28 covers the plausible range):

| Figure | Card | Corrected |
|---|---:|---:|
| Yearly GDP per GBP 1 | 2.6 [-4.8, 10.0] | about 2.1 [-3.9, 8.0] |
| Smallest detectable effect | 10.6 | about 8.5 (8.3 to 8.8) |
| Times the yardstick | "over 50" | about 42; write "over 40" |
| Best council design tried | 16% | about 20% |
| 147 councils, 1 in 2, GBP 2 per GBP 1 | 83% | about 95% |
| Councils needed in each group | 7,216 | about 4,600 |

  The "+0.7% per GBP 100" is right as a cash figure; say "in cash". No conclusion about councils changes.
- **Correction:** deflate each round's award to 2023 prices before computing the dose, `BUD` and the council support per unit; restate the figures; say which prices are used.

### 4. MAJOR. The value-of-testing sentence cannot be read correctly as written, and its precision is out of reach for the council designs
- **Where:** `part_cd.py:25-33`; `part_e.py:25-30`; `cards.py`, bullet "What testing is worth".
- **Units change without notice.** Everywhere else on the card "per GBP 1" means yearly GDP per GBP 1. Here it means the total benefit over ten years, discounted. An error of GBP 0.50 here is about GBP 0.06 a year. On the same scale the yardstick programme is worth GBP 1.72, and the after-the-event comparison has an error of about GBP 33 as coded.
- **The GBP 1.40 is a ten-year total.** It is set against ten years of budget worth GBP 8.61, so it is about 16% of the money. "GBP 1.40 for each GBP 1 of yearly budget" will be read as a yearly return of 140%.
- **The assumption that sets the answer is missing.** An "even chance of being worth its cost" fixes the mean, not the spread. The spread used is 0.75. With the same even chance the value is 0.23, 0.79, 1.40, 2.02 or 3.22 as the spread goes from 0.25 to 1.5. Also unstated: the trial runs at a tenth of full scale, the evaluation costs 2% of one year's budget, and the result measured in the trial is assumed to last ten years. If the trial takes five years, the window used for councils and for the yardstick, the GBP 1.40 falls to 0.96.
- **The precision assumed is not achieved.** The model's own output (`part_e.json`, "precision") gives an error of 6.15 for the council trial and 4.23 for 600 neighbourhood projects. Only the grants to very small firms (0.39) beat 0.50. The card omits this.

| Trial | Error | Value of testing | Cases where testing loses |
|---|---:|---:|---:|
| Assumed in the card | 0.50 | 1.40 | 14 of 30 |
| 600 neighbourhood projects of GBP 7.5m, as coded | 4.23 | 0.28 | 21 of 30 |
| 147 councils, 1 in 2, as coded | 6.15 | 0.19 | 24 of 30 |
| 150 neighbourhood projects of GBP 30m (finding 1) | about 0.60 | 1.32 | 14 of 30 |

- **Effect on the verdict:** PREREG.md records "Part D passes" on the count of 14 of 30. At the precision of the designs simulated in Part C the same count is 21 to 24 of 30, which fails it. (Counting only cells where rolling out at once is the better choice: 11 at an error of 0.50, 15 at 6.15.)
- **Correction:** "Suppose a scheme has an even chance of being worth its cost, and the true benefit could easily be GBP 0.75 either side of GBP 1 for each GBP 1 spent. A three-year trial at a tenth of full scale, before roll-out, is then worth about GBP 1.40 over ten years for each GBP 1 of one year's budget, or 16% of the ten-year cost. That needs a trial that measures the ten-year benefit with a standard error of GBP 0.50. The council trials above have an error of about GBP 6, and testing is then worth about GBP 0.20." Qualify the Part D verdict in PREREG.md.

### 5. MAJOR. "Mostly schemes already known to be good or bad" is not what the 14 cases are
- **Where:** `cards.py`, last sentence of "What testing is worth"; `part_cd.json`, `voi`.
- **What is wrong:** in 9 of the 14 cases the chance that the scheme is worth its cost is between 21% and 84%. Examples: mean 1.2, spread 0.5, a 66% chance (testing loses 0.18); mean 1.5, spread 1.0, 69% (loses 0.40); mean 2.0, spread 1.5, 75% (loses 1.47). Eleven of the 14 are schemes expected to be *good*; three are expected to be bad.
- **Effect:** the card hides the result that cuts against testing first: delay costs more than it saves for a promising scheme even when there is a one in three chance that it fails.
- **Correction:** "Testing first was the worse choice in 14 of the 30 cases. In 11 of them the scheme was expected to be worth more than its cost, and in some of those it still had a one in three chance of failing: the delay cost more than the mistake avoided."

### 6. MODERATE. A choice that matters for Recommendations 10.1 and 14.2 was left out
- **Where:** `part_cd.py:26-27`; the three policies in PREREG.md.
- **What is wrong:** "roll out at once" is assumed never to be evaluated or stopped for ten years. Rolling out with an evaluation, and stopping after three years if it fails, is not among the choices. The recommendations ask for evaluation, not for delay.
- **Effect:** with the same inputs that policy equals testing first at a mean of 1, and beats it by 0.52, 1.30 and 2.61 at means of 1.2, 1.5 and 2. Against rolling out blind it loses only the 0.02 cost of the evaluation, in four cells. So the 14 losing cells count against *waiting*, not against *evaluating*. It needs a comparison group, for example areas funded later in an order drawn by lot, and the precision caveat in finding 4 applies.
- **Correction:** add the fourth policy, or say on the card that the calculation compares testing first with never checking at all.

### 7. MODERATE. The council bullet mixes two designs and leaves out the budget
- **Where:** `part_cd.py:12-14`; `cards.py`, "Choosing councils by lot".
- **What is wrong:** "no design ... more than 16%" is the best design (50 councils, 1 in 4 funded). The next sentence, "GBP 2 ... 83%", is a much weaker one (147 councils, 1 in 2), which finds the yardstick effect 4.6% of the time. Under the best design tried, as coded, an effect of GBP 0.50 is found 67% of the time, GBP 1 97%, and GBP 2 always.
- "No design" means none of the six tried. Power rises as the same money goes to fewer councils: with 147 eligible and a randomisation test, 5 funded councils give about 39% and 3 give about 58% (as coded). Those are awards of GBP 0.9bn to 1.5bn per council, so this is a limit on the wording, not a practical design.
- The money being shared, GBP 4.54bn or half the fund, drives every figure here and is not on the card. Nor is the GBP 62m per council behind "about 7,216".
- **Correction:** "Sharing GBP 4.5bn, half the Local Growth Fund, none of the six designs tried found a good programme more than 16% of the time [20% after finding 3]. The best of them would find an effect of GBP 1 per GBP 1, five times the yardstick, 97% of the time."

### 8. MODERATE. The firm numbers rest on a borrowed spread, a shorter horizon and complete data
- **Where:** `part_e.py:10,15`; `cards.py`, "What can be tested".
- **Spread.** The 0.90 is backed out of a rounded standard error (0.022) for *turnover* growth over 24 months in the Growth Vouchers trial, after the authors of that trial trimmed the top 1%. Those firms average 7.3 staff and about GBP 270,000 of output. The same spread is applied to firms with output of GBP 1m and GBP 2.5m, whose growth normally varies less, so 3,187 and 19,918 are probably too high. Rounding alone moves 199 between 190 and 208.
- **Horizon.** Councils are judged over five years and neighbourhoods over four, but firms over two. If the spread grows with the square root of time, a five-year test needs about 500 firms a group, not 199.
- **Missing data.** Only 8,855 of the 20,283 firms that completed the trial's application had turnover at 24 months (44%). At that rate 199 with data means recruiting about 456 a group.
- **The grant.** GBP 315,000 is the average Smart grant per *project* (GBP 531m over 1,688 projects, S0107). A total of 2,703 organisations shared them, or GBP 196,000 each, and 22% of the firms had no revenue, so their percentage growth is undefined. The card gives no source.
- **Correction:** round to "about 200", "about 3,000" and "about 20,000". Add: "assuming two-year growth varies as much as among the small firms in the Growth Vouchers trial, and that every firm can be followed. In that trial fewer than half could." Give the source of the GBP 315,000 and call it an average per project.

### 9. MODERATE. The voucher is misdescribed
- **Where:** `part_e.py:14`; `cards.py`, "vouchers for advice worth GBP 566, the average used in the Growth Vouchers trial's calculation".
- **What is wrong:** GBP 566 is not in the trial paper (S0083). It is this model's product of the mean value claimed (GBP 1,714) and take-up (33%). The vouchers were worth up to GBP 2,000.
- **Effect:** the 72 million is firms *offered* a voucher. If every firm used one, the number is about 7.9 million a group. Still impossible.
- **Correction:** "vouchers for advice, worth GBP 1,714 on average to the third of firms that used them (GBP 566 for each firm offered one), about 72 million".

### 10. MODERATE. A planned result is missing, and the main window closes before the money was spent
- **Where:** `part_ab.json`, "2014-24"; `cards.py`, "After the event".
- The plan names 2014 to 2024 as an outcome. The result, +2.8% [-0.4, 6.1] per GBP 100, or GBP 10.5 per GBP 1 [-1.6, 22.6] (about 8.4 [-1.3, 18.1] in 2023 prices), is the nearest thing to a positive finding and is not on the card.
- The fund was paid from 2015-16 to 2020-21 (S0004; projects financially complete by March 2021), so in 2019 part of it was unspent. The "per GBP 1" is per GBP 1 *awarded*.
- The estimate allows for GDP per head in 2014 and growth from 2004 to 2014; the card does not say so. Without them it is +0.5%.
- **Correction:** add "To 2024 the figure is +2.8% [-0.4, 6.1], also not distinguishable from zero", "after allowing for starting GDP per head and earlier growth", and "part of the money had not been spent by 2019".

### 11. MINOR. The range of awards per head depends on an approximation the card does not mention
- **Where:** `part_ab.py:5-22`; "GBP 51 to GBP 306 per head".
- Partnerships overlapped when the money was awarded, but each council is put in one, from the later list. The top figure is Leeds City Region, whose award is divided by West Yorkshire's population alone; Worcestershire's is divided by three of its six districts.
- **Effect:** counting the main overlapping councils in both partnerships (my list, from general knowledge) gives GBP 51 to about GBP 257, and GBP 1.0 per GBP 1 [-7.5, 9.6] with a smallest detectable effect of 12.3, as coded. The conclusion holds. PREREG.md discloses the approximation; the card should.

### 12. MINOR. Undisclosed departure in Part D
- **Where:** `part_cd.py:27`. The plan rolls out if "the estimate is above GBP 1". The code rolls out if the average of the estimate and the prior belief is above 1.
- **Effect:** none on the 1.40 or on the 14 of 30 at an error of 0.50. At an error of 1 the plan's rule gives 17 losing cells, not 14. Record it under departures.

### 13. MINOR. Two facts
- "6,593 neighbourhoods in all" (`headlines.py:12`): 6,593 is the number with more than 500 jobs. England has 6,791 in the file.
- `rebuild_line.txt`: the rebuild's 179 councils also include Northern Ireland (138 in England, 18 in Wales, 14 in Scotland, 9 in Northern Ireland).

## Clustering and other checks that found no fault
- Councils and neighbourhoods are drawn by lot individually and compared within one time window, so no clustering correction is needed in Part C. The false positive rate at zero effect is 1.9% to 3.0% for the council designs (2.5% expected).
- Part A treats 38 areas as independent. Clustering on the nine regions raises the standard error from 1.03 to 1.30, though nine clusters are too few to rely on. It would widen the interval, not change the reading. Leaving out London changes GBP 2.6 to 2.9.
- Small-sample (t) intervals would give [-5.1, 10.3], not [-4.8, 10.0]. Not material.

## Headline numbers traced and reproduced as coded
- 38 areas; GBP 51 to 306 per head; awards checked against the 2015 table (two small differences in the sources: D2N2 GBP 1.7m, Liverpool GBP 3.0m). The odd "total" for South East Midlands in `lgf.csv` is a parsing slip that is not used; the award used, GBP 261.34m, matches the factsheet.
- +0.7% [-1.3, 2.7]; GBP 2.6 [-4.8, 10.0]; GBP 10.6; the 2014-24 result.
- 147 councils; 16% (my run 16.3%). For 147 councils with 1 in 2 funded, 4.8% in my run against 4.6%.
- Neighbourhoods 21% (my run 21.1%); 6,593; spread 0.201.
- 7,216; 14,240; 199; 3,187; 19,918; 72 million, all as the formula gives them. Trial inputs (0.022, 8,855, 75% treated, GBP 1,714, 33%, GBP 773,000) match S0083; GBP 531m and 1,688 match S0107.
- 1.40, 0.24 and 14 of 30, by exact formula instead of simulation.
- The rebuild figures quoted on the card match `reimpl/RESULTS.md`.

## Not checked
- The ratio of output to turnover (0.35), for which no source is given in the code.
- The 83% for GBP 2 per GBP 1 was read from the results file, not re-run on the same inputs; the rebuild has 87%.
- The Part B shares in `part_ab.json` (not quoted on the card) were compared with the rebuild only.
- The shares of positive evaluations quoted in PREREG.md (S0082, S0108, S0101).
