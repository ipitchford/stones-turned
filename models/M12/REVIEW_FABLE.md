# M12: second review and response

Reviewer: Fable 5.2 (Anthropic), 23 December 2026. It is a different model from the one that built the analysis, but it comes from the same company, so it does not replace a review by a model made elsewhere. The review below is its own text, unedited. The response comes first.

## Response

- **F1 (inflation): accepted.** The real rise is given as between 5.4% and 13.8%.
- **F2 (cost of delay): accepted.** Two ended programmes were removed, and the card says that delay also puts off costs. The figure is now up to GBP 4.4bn and could be nothing after allowing for that.
- **F3 (comparisons, not projects): accepted.** Figures by project were added.
- **F4 (a few very long moves): accepted** and on the card.
- **F5 (label change): noted.** Most of the difference is High Speed 2, which was already tested.
- **F6: no change needed.** No forecast is given.

Corrected calculations: `after_second_review.py`, results in `results/second_review.json`. The planned analysis and its results were left as they were.

---

# M12 review: how far the costs and dates of major projects move

Reviewer model: **Fable 5.2 (model ID `claude-fable-5-2`)**. Second reviewer; I did not open `REVIEW_CLAUDE.md`, `reviews/` or `STATUS.md`. Working files: `WORK/fable/work_M10_M12/` (`m1.py` to `m6.py`).

## 1. Verdict

**Sound with corrections.** Starting from `results/panel.csv` I rebuilt the comparisons, the weighted and median changes, the shares, the delays and both forecast tests with my own code, and every figure on the card matches (intervals differ only by resampling noise). I found no false joins: no project has two rows in one list, and all 48 projects linked across differently named departments are successions or renames. Two results on the card claim more than they can. The inflation line treats every published cost as if it were in the prices of its own year, when the lists are at least partly in cash terms that already include expected inflation, so "5.4%, not distinguishable from no change" is a floor, not an estimate. And the "GBP 5.8bn lost from a year's delay" is a loss of gross benefits that ignores the costs deferred by the same delay and includes two programmes that had already ended. Neither changes the descriptive findings.

## 2. Findings

**F1. Moderate. The inflation adjustment assumes costs are in the prices of the year of each list; where they are cash figures it over-corrects.** `added.py` lines 19 to 21; card "Inflation" and "Data".
- What is wrong: `r1 = wlc1/exp(dl)` removes the whole rise in general prices between the two lists. That is right only if each list restates costs in that year's prices. Cash (outturn) whole-life costs already contain the inflation expected over the life of the project, so only inflation that was not expected should be removed. The lists themselves say they are cash: a 2018 return in the raw files states that its whole-life cost figures "are presented in undiscounted nominal terms", and the plan says costs are "nominal in the releases to 2024 or 2025". The card's data sentence has the logic the wrong way round ("changes include inflation where the lists use cash prices").
- Effect: "Allowing for it, the total rose 5.4% [-4.1, 12.6], which is not distinguishable from no change" is the lowest the real rise could be, not a central figure. The true real rise lies between 5.4% and 13.8%. A check that does not depend on the assumption: comparisons ending by 2019, when inflation was steady at 1% to 2% a year and so largely expected, show a rise of 11.5% (59 comparisons); those ending from 2021 show 16.8% (90).
- How checked: `m6.py` reproduces prices +8.1% and real +5.4% [-3.5, 12.7]; the split by period is from the same pairs.
- Correction: card to say "If every cost were in the prices of its own year, the rise after inflation would be 5.4% [-4.1, 12.6]. Costs in the lists are mostly cash figures that already allow for expected inflation, so the real rise is between that and 13.8%. In the years of steady inflation to 2019 it was 11.5%." Fix the data sentence.

**F2. Moderate. "A year's delay to every one of them would lose GBP 5.8bn" is gross of deferred costs and includes programmes that had already ended.** `added.py` lines 9 to 14; card "What delay costs".
- What is wrong, first: delay pushes back costs not yet spent as well as benefits. The 30 of the 33 projects with a published cost have whole-life costs of GBP 151bn against benefits of GBP 171bn. If all costs moved with the benefits the net loss would be 3.4% of the difference, about GBP 0.7bn; with part of the cost already sunk the answer lies between GBP 0.7bn and GBP 5.8bn. The card's stated reason for calling GBP 5.8bn "an upper figure" (other projects may not discount) is a different one.
- Second: two of the 33 had end dates on or before the date of the 2026 list, so cannot be delayed by a year: Nature for Climate Fund (end 31 March 2025, benefits GBP 30.2bn on a cost of GBP 1.27bn, a ratio of 24) and Flood and Coastal Erosion Risk Management (31 March 2026, GBP 12.0bn). Together GBP 42.2bn, a quarter of the total. Without them the gross figure is GBP 4.4bn. The Nature for Climate Fund entry is the largest single item (18%) and was not queried, though two other entries with ratios of 11 and 18 were replaced from their notes.
- Third: most of the largest remaining items are grant programmes (Affordable Homes, Housing Infrastructure Fund, decarbonisation schemes), where "a year's delay" has no clear meaning and part of the benefit has already been delivered.
- How checked: `m5.py` and `m6.py` (reproduce 33 projects, GBP 171.08bn, GBP 5.785bn; list costs, ratios and end dates).
- Correction: "a year's delay lowers the present value of benefits not yet delivered by 3.4%. For 31 infrastructure projects still under way with usable published benefits (GBP 129bn) that is up to GBP 4.4bn, before allowing for the costs that the same delay would defer; net of those it could be close to nothing (their published costs, GBP 145bn, exceed their benefits)." Or drop the total and keep the 3.4%.

**F3. Minor. "149 comparisons" are overlapping windows on 57 projects, and the shares are shares of windows.** `estimate.py` line 14. A project in many lists contributes up to 9 three-year comparisons (median 2), and the same event is counted more than once (Thameslink's eight-year move of end date appears three times; High Speed 2's rise from GBP 42.6bn to GBP 55.7bn twice). The intervals are right because resampling is by project. But "in 36% of comparisons cost rose by more than a tenth" and "53% moved later" are not shares of projects. By project: 61% of the 57 had a higher summed cost at the later date, and the median project's change was +2.5%; mean delay by project 1.8 years, median 1.1. The card's wording ("comparisons") is accurate; a reader may still take it as projects. Add the by-project figures.

**F4. Minor. The delay average is carried by a few redefinitions.** Four infrastructure comparisons moved by more than ten years (Spherical Tokamak +21, New Hospital Programme +15, Transpennine +13, Magnox -12.5). Without them the mean is 1.4 years rather than 1.6. The card already gives the median (0.1), so the reader is warned.

**F5. Minor. The label of the cost column changed in the September 2015 list** (from "Total budgeted whole life costs" to the same "including Non-government costs", then "Baseline" from 2016). The 27 comparisons that span the change rose 20%; the other 122 rose 11.3% [0.1, 20.6], median 0.4%. Most of the difference is High Speed 2, which the card already tests, so I do not count this as a fault, but the three-year interval without those comparisons only just excludes zero and the card could say so.

**F6. Minor. Stated as tested, not a fault:** the forecast test for cost passes with 32 of 54 inside the 50% range (33 would fail) and 47 of 54 inside the 80% range; for dates 39 and 50 of 62, where 29 of the 62 changes are exactly zero, which is why the 50% range over-covers. The card reports the pass as marginal and gives no forecast, which is the right call.

## 3. Numbers traced

All from `results/panel.csv` with my own pairing code (`m2.py`, `m4.py`, `m5.py`, `m6.py`).

| Number on the card | Theirs | Mine |
|---|---|---|
| Lists; projects linked | 14; 740 | 14; 740 |
| Infrastructure, three years: projects, comparisons | 57; 149 | 57; 149 |
| Total cost change | 13.8% [4.9, 21.2] | 13.8% [4.8, 21.9] |
| Median | 1.1% [0.0, 7.2] | 1.1% [0.0, 7.2] |
| Up more than a tenth; more than doubled; within a tenth | 36%; 5%; 54% | 36.2%; 5.4%; 53.7% |
| General prices; rise after inflation | 8%; 5.4% [-4.1, 12.6] | 8.1%; 5.4% [-3.5, 12.7] |
| Five years: projects, total, median | 23; 21% [-5, 43]; 6.6% [0.0, 27.4] | 23 (67 comparisons); 20.5% [-3.6, 40.7]; 6.6% [0.0, 24.4] |
| Delay mean; median; later; unmoved | 1.6 [1.0, 2.1]; 0.1; 53%; 44% | 1.59; 0.13; 52.8%; 43.5% |
| All projects, three years | 12.7% [7.3, 18.4]; median 4.8% [0.8, 10.8] | 12.7% [7.3, 18.6]; 4.8% [0.6, 10.4] |
| Forecast test, cost | 59%, 87% of 54 | 32 and 47 of 54 (59.3%, 87.0%); loss 0.0930 against 0.1190 |
| Forecast test, dates | 63%, 81% of 62 | 39 and 50 of 62 (62.9%, 80.6%); loss 0.620 against 0.700 |
| Dropped rises of over tenfold (infrastructure) | 2 | 2 (High Speed 2 2012 to 2015; emergency services network 2013 to 2016) |
| Benefits used; loss from a year | 33; GBP 171bn; GBP 5.8bn | 33; GBP 171.08bn; GBP 5.785bn |
| Left out as undiscounted | GBP 94bn | GBP 93.5bn |

Also checked: no linked project has two rows in any list; of 48 projects whose department name differs across lists after tidying, all are successions or renames (for example BEIS to DESNZ, MHCLG to DLUHC, Cabinet Office to DSIT); only 2 of the 149 infrastructure comparisons rely on the department rule rather than a published category; the 2012 list contains one cost a thousand times too large (Equitable Life Payment Scheme, 59,173,700), which is outside infrastructure and would be dropped by the tenfold rule; the 2025 file's cost column carries no price-basis label and the 2026 file says 2024/25 real prices, as the code assumes.

Not checked: the building of `panel.csv` from the 196 raw files (dating of each file, the month-first date rule, the reading of costs and pound signs); "with the two dropped rises 19%", "without High Speed 2 11.7% [2.3, 20.6]" and the strict-linking figure 16.5% [8.8, 23.8] (read from `added.json` and `linking.json`, not recomputed); whether the 2025 list is in cash prices.

## 4. How to make it better

1. **Which price basis do departments actually use?** Data: the two NISTA files already in the project (`nista_annual_report_data_2425.csv`, cost column unlabelled; `NISTA_Major_Projects_Annual_Report_2025-2026_Data.csv`, costs "presented in 2024/25 real prices"), and the costs narratives in each list. Method: for projects whose narrative says the cost "remained unchanged" between the two lists, compare the two figures; a ratio of 1 means the earlier list was already in constant prices, a ratio below 1 by the size of expected inflation over the project's remaining life means it was cash. Classify departments, then apply the inflation adjustment only where it belongs. What would change the advice: if most infrastructure costs prove to be cash figures, the "after inflation" line goes and the 13.8% (11.5% in the steady years) stands as the measure of costs set too low; if most are constant-price, the 5.4% stands and Recommendation 11.3 loses its three-year support.

2. **Do the projects that vanish or go quiet differ from those that stay?** Data: the same panel; `wlc_raw` records "Exempt" where a cost is withheld, and leaving the list is visible. Method: for each project, take the cost change up to its last published figure and compare projects that then withheld their cost or left with those that kept reporting (a hazard model of leaving or withholding on prior cost growth and delay, clustered by project). What would change the advice: if rising costs predict withholding (as High Speed 2 after 2019 suggests), the 13.8% is biased downward and the card should say by roughly how much; if they do not, the "weak spot" about leavers can be played down.

3. **How do published forecasts compare with final outturn, rather than with later forecasts?** Data: National Highways post-opening project evaluations (forecast and outturn cost and opening date for each road scheme; public), Network Rail enhancement reporting, and National Audit Office reports on individual programmes. I am confident the road evaluations exist; I am not sure there is one consolidated table. Method: reference-class comparison of outturn with the figure at the investment decision, set beside the M12 three-year and five-year changes for the same kinds of project; compare with the Treasury's optimism-bias uplifts (Mott MacDonald 2002, Review of Large Public Procurement in the UK). What would change the advice: if outturn overruns for roads and rail are close to the uplifts already required, the case is for applying existing guidance, not new rules; if they exceed them, 11.3 is strengthened.

Reading that bears on interpretation: Flyvbjerg, Holm and Buhl (2002), "Underestimating costs in public works projects: error or lie?" (Journal of the American Planning Association), for the classic finding and its reference point (the decision to build); and Love and Ahiaga-Dagbui (2018), "Debunking fake news in a post-truth era: the plausible untruths of cost underestimation in transport infrastructure projects" (Transportation Research Part A), who argue that measured overrun depends heavily on which baseline is used and on scope change. M12 measures change between successive published baselines, which is a third thing again, and the card should say which of these it is.
