# M8: does it matter where new homes are built? (pre-registration)

Written 2026-12-23, before any scenario or backtest was computed. Known beforehand: file layouts, and the general finding in published work that agglomeration effects are modest.

## Question
Suppose England builds 1.5 million homes in five years. How different are output, real incomes and housing costs if they go to different places? The number of homes is the same in every scenario, so only location differs.

## Areas
English local authorities grouped into labour-market areas: London as one; the areas of the seven large mayoral city regions (Greater Manchester, West Midlands, West Yorkshire, South Yorkshire, Merseyside with Halton, Tyneside with Sunderland, Durham and Northumberland, West of England with North Somerset) as one each; every other ITL3 area on its own.

## Model
Written in changes from the present, so that the result does not depend on the units in which population is measured.
- Rents: P^ = W^ L^ / H^ (homes H^ set by the scenario; households spend a share b of income on housing).
- Where people live: L^ is proportional to (W^ / P^^b)^t, with the national population fixed.
- Wages: W^ = L^^(z - d): z is the gain from density, d the loss as more workers share the same land and capital.
- Output is the sum of wages times workers.

| Parameter | Central | Range drawn | Basis |
|---|---|---|---|
| b, housing share | 0.33 | 0.25 to 0.40 | Ahlfeldt and Pietrostefani (2019) literature summary, as used by Ahlfeldt and others |
| t, response of location to real income | 3 | 1 to 6 | US and German estimates vary widely, so the range is wide |
| z, gain from density | 0.04 | 0.02 to 0.06 | Ahlfeldt and Pietrostefani (2019) recommend 0.04; Graham and Gibbons (2018) mean of 47 studies 0.046 |
| d, crowding of land and capital | 0.05 | 0 to 0.13 | 0.13 is the value implied by a 10% share of fixed land in production and mobile capital |

2,000 joint draws, uniform on the ranges. Every result is given at the central values and as the 5th to 95th percentile of the draws.

## Scenarios (1.5 million homes each)
1. **As in the past:** shares of net additions, 2015-16 to 2024-25.
2. **Government method:** shares of the official local housing need figures of December 2024.
3. **In proportion to existing homes.**
4. **Where homes are least affordable:** in proportion to homes times the excess of the price-to-earnings ratio over 5.
5. **Where output per job is highest:** in proportion to homes, in areas in the top fifth by output per job (by share of homes).
6. **The eight large city areas outside London.**
No area's stock may grow by more than 15% in five years; any excess is shared among the other areas in the same scenario, then among all.

## Reported for each scenario, against scenario 1
Output (% and £ billion a year at 2024 prices); average real income (expected value of the best location); rents nationally, in London and in the dearest fifth of areas.

## Backtest
Actual housing stock and wage changes for 2004 to 2024 are put into the model, which predicts population change by area. The baseline forecasts are (a) every area grows at the national rate and (b) population grows in line with homes. **The model passes** if its error is below (a). Relative rents: rank correlation between predicted and actual change in median house prices. A second backtest fits t on 2004 to 2014 and predicts 2014 to 2024.
Homes respond to demand as well as causing population growth, so the backtest checks the fit and does not prove causation.

## What counts against the recommendation
Recommendation 11.1 rests partly on homes being built where they are most needed. If the best scenario raises output by less than 0.1% over scenario 1, the report must say that location is a small matter **for output**. If rents in the dearest areas fall by less than 1 point more than in scenario 1, it must say the same of housing costs.

## Added after the results (2026-12-23)
**The model failed its backtest.** For 2004 to 2024 its error in predicting population by area was 8.1%, against 5.3% for equal growth everywhere and 3.8% for "population follows homes". Its predicted rents were unrelated to actual price changes (rank correlation -0.04). So its results for rents, prices and real incomes are not used, and the output results are recomputed with the rule that passed.
1. **People follow homes.** The change in population is a fixed fraction of the change in homes: central 0.9, drawn from 0.6 to 1.2, which is the 95% interval from the 2004 to 2024 data. Fitted on 2004 to 2014, it predicts 2014 to 2024 with an error of 2.0% against 2.6% for equal growth.
2. **Not all of an area's lead passes to newcomers.** The first runs gave a newcomer the full productivity of the area. An Institute for Fiscal Studies analysis finds that the gap in pay between areas at the 90th and 10th percentiles falls from 21% to 6% for the same workers. The share passed on is set at 0.3, drawn from 0.1 to 0.5.
3. Density gain and crowding are drawn as before.
4. **Jobs per resident are not passed on.** The first version of this calculation credited newcomers with each area's ratio of jobs to residents. London's is 31% above the average, mostly because people commute in. Newcomers are now assumed to work at the national rate. That cut the estimated gains to about a quarter, and only the corrected figures are used.

## After review (2026-12-23)
- **Correction.** A filter meant to skip numbers also skipped former districts with a negative year, so 6,156 homes in South Bucks, Barrow-in-Furness and Carlisle were missing from the past pattern. The total now matches the England figure of 2,260,037, and the script stops if it does not. No result moved by more than GBP 0.1bn.
- **The preset rule.** The best pattern adds 0.17% of output over the past one, above the 0.1% threshold, but 29% of draws are below it. The planned test on rents was dropped with the model that failed.
- **Departure not recorded before:** the backtest of the fuller model used output per job where the plan said wages. With earnings it fails as well (error 7.2% against 5.3%, reviewer's figure).
- The rule "population grows one for one with homes" predicts slightly better (1.9%) than the fitted one (2.0%).
- **Added:** the result at other shares of an area's lead and other values for crowding, the share of homes that reaches the chosen areas under the 15% limit, and the result without that limit.


## Added 23 December 2026, after the second review (Fable 5.2)

The calculations in `after_second_review.py` were decided on after the results were known, in answer to the points in `REVIEW_FABLE.md`. They are corrections and extra checks, not planned tests.
