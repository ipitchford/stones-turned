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

## Notes for the rebuild
- `gmpp/` holds one CSV per department per release; `gmpp_manifest.json` gives the page each came from, which with the file name fixes the release year. Some files list projects in rows and others in columns. Files dated 2020 are the September 2019 data. Snapshot dates: September (year + 0.72) for 2012 to 2019, March (year + 0.22) for 2021 to 2026.
- Whole-life cost is the baseline whole-life cost column in GBP million. End date is the latest approved end date.
- Link projects by ID where there is one and by normalised name otherwise, joining the two where a project has both.
- Report for k = 1, 3 and 5, for all projects and for infrastructure: number of pairs, median, mean (of log changes, turned into a percentage), cost-weighted change, share up by more than 10%, median and mean slip in years, share later, share a year or more later, each main figure with a 95% interval. Then the out-of-sample test for cost and for slip.
