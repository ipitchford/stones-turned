# M12: how far major projects slip and overrun (pre-registration)

Written 2026-12-23. M4 (same data) already showed end dates moving on releases from 2020 to 2026, and that was known. Cost changes had not been examined, nor any release before 2020.

## Questions
1. How much do the published whole-life costs and end dates of government major projects change from year to year, and in which kinds of project?
2. Can past changes predict later ones?
3. What do they imply for the projects listed in 2026?

## Data
Government Major Projects Portfolio data, releases 2013 to 2024, and NISTA annual report data for 2025 and 2026. Projects are matched across releases by normalised project ID where there is one, and by normalised name within department before IDs were published. Costs are as published: nominal in the releases to 2024 or 2025, and in 2024/25 prices where the release says so. No change is computed across a break in price basis.

## Measures
- **Cost:** log change in whole-life cost between releases k years apart, k = 1 to 5. Zero, missing and exempt costs are left out. Changes larger than a factor of 10 either way are treated as data errors, counted and left out; a check keeps them in.
- **Time:** change in end date, in years, over the same pairs.
- **Groups:** the four portfolio categories (infrastructure and construction; government transformation and service delivery; military capability; ICT).

## Analysis
1. Distribution of k-year changes by group: mean, median, 10th, 25th, 75th and 90th percentiles; share of projects with cost up by more than 10%; cost-weighted mean change. Intervals by bootstrap over projects.
2. **Out-of-sample test.** Using only pairs that end by the 2019 release, predict for every project in the 2019 release its change by 2022 (k = 3) from its group's past distribution. Score: coverage of the 50% and 80% intervals, median error, and pinball loss against the forecast "no change". The model passes if the coverage is within 10 points of nominal and its pinball loss beats "no change".
3. **Forecast.** For the projects in the 2026 release, the distribution of total cost change and of slippage over the next 5 years, by simulation, with projects' changes drawn from their group and a common yearly shock estimated from the data. Published only if the out-of-sample test passes; if it fails, the forecast is reported as not usable and the descriptive results stand.
4. **Cost of delay.** For infrastructure projects with published monetised benefits: the fall in the present value of benefits from one year of delay at the Treasury's 3.5% discount rate, taking benefits as published.

## Limits known in advance
Projects enter and leave the portfolio, and leavers may be finished, cancelled or simply no longer reported. Changes in published cost can be changes of scope as well as overruns. Departments withhold some figures.

## What counts against Recommendation 11.3
If the median and the cost-weighted mean change in infrastructure costs are both indistinguishable from zero, the claim that costs are systematically set too low is not supported by this portfolio.

## Amendment 1 (2026-12-23, after the panel was built, before any change in cost or date was computed)
- 14 snapshots: September of 2012 to 2019, then March of 2021 to 2026. Gaps are measured in actual years; a gap in [k-0.5, k+0.5) counts as k years.
- Projects seen only before 2018 have no published category. They are grouped by department: transport and energy as infrastructure, defence as military, the rest as "other". Transformation and ICT are pooled with "other" for the forecast, giving three groups.
- The 2026 release gives costs in 2024/25 prices, so no cost change ends in 2026. End dates do.
- The out-of-sample test predicts the change from the 2019 to the 2022 release (2.5 years, k = 3) from pairs with k = 3 that end by 2019.

## Corrections (2026-12-23, after the results)
- Five files were given the wrong release year, because the year was read from the file name and not from the page that carries it: 2012 had 125 projects and now has 181, 2016 had 87 and now has 139. Three files give dates with the month first and had been read with the day first. Both faults were found by comparing the panel with the independent rebuild's. Infrastructure cost change over three years: still 14.5% weighted and 1.1% median; interval 4.8 to 22.1 (was 4.2 to 21.5). All projects: 13.3% weighted, 6.1% median (were 12.6% and 6.8%).
- The plan says that names are matched within department. The analysis matches them across departments, because departments are renamed and projects pass to their successors (BEIS to DESNZ, MHCLG to DLUHC and back); all 85 projects matched across department names are cases of that kind. Matching strictly within one department name splits those projects in two and gives 17.2% weighted (8.7 to 25.3) and 0.6% median for infrastructure (`results/linking.json`).
- Changes in end date of more than 30 years are left out as errors, which the plan did not say. One infrastructure comparison over three years is affected (Priority School Building Programme, 2013 to 2016).

## After review (2026-12-23)
- **Correction.** Four files have the pound sign saved as another character, and 50 costs had been read as missing. Entries that give low, mid and high figures now use the middle one, as the rebuild did. Infrastructure cost change over three years: 13.8% (4.9 to 21.2), median 1.1%.
- **The cost forecast now passes the preset test,** by one project out of 54, and the end-date forecast still fails. The plan would allow a cost forecast to be published. None is given, because the independent rebuild failed the same test.
- **The plan's test against Recommendation 11.3 is met at five years** (both intervals include no change) and not at three. Both are on the card.
- **Benefits.** Two programmes say that their benefits are not discounted (GBP 94bn). They are left out of the cost of delay. Two entries far above the figure in their own notes (DRIVE35, Automotive Transformation Fund) take the figure in the note. The cost of a year's delay falls from GBP 9.9bn to GBP 5.8bn.
- **Added:** general inflation over the same periods, the median delay, and the total with the two dropped comparisons.
- Projects keep the first category they were given, so the emergency services network counts as infrastructure although the 2026 list calls it ICT.


## Added 23 December 2026, after the second review (Fable 5.2)

The calculations in `after_second_review.py` were decided on after the results were known, in answer to the points in `REVIEW_FABLE.md`. They are corrections and extra checks, not planned tests.
