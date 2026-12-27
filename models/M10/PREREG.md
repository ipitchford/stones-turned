# M10: could the Local Growth Fund's effect have been seen, and what is a proper test worth? (pre-registration)

Written 2026-12-23, before any outcome was matched to the funding. Allocations by area (rounds 1 to 3) had been read. No growth figure had been.

## Part A. Dose and response
- **Dose:** Local Growth Fund award per head, rounds 1 to 3, by Local Enterprise Partnership (LEP), from the 2016-17 factsheets and the 2015 allocation table. Northamptonshire is combined with South East Midlands. LEPs overlapped before 2020, so councils are assigned by the 2021 list; this is an approximation.
- **Outcome:** change in log real GDP per head from 2014 to 2019 (main) and to 2024; ONS GDP by local authority summed to LEPs. 37 areas.
- **Regression:** outcome on dose, log GDP per head in 2014, and growth from 2004 to 2014. Robust (HC3) errors.
- **Placebo:** the same dose against growth from 2004 to 2009 and from 2009 to 2014.
- **Reading:** not treated as a causal estimate, whatever its sign. It shows what a national evaluation done afterwards could and could not have said.

## Part B. What size of effect could have been detected
- The smallest detectable effect at 80% power and 5% significance: from the standard error, and by adding known effects to placebo periods (every five-year window from 1999 to 2014) and counting detections.
- **Yardstick:** the effect a good programme would have had. Every £1 of grant raises annual local GDP by £0.20 by the end of the window. That repays the grant in five years, and is generous.
- **Reading:** if the smallest detectable effect is more than twice the yardstick, a national before-and-after study could not have told a good programme from a useless one, and only a design fixed before the money was allocated could.

## Part C. Designs that could have worked
Simulated with real local authority data on GDP per head: the order in which areas are funded is drawn by lot (half of the eligible councils first, the rest five years later). Power for the yardstick effect with 50, 100, 150 and 200 councils, with the money spread evenly or concentrated on fewer councils at the same total cost.

## Part D. What a test is worth
A scheme costs C a year. Its benefit per £1 is uncertain: normal, mean m, standard deviation s. Three policies: roll out at once; never; test for three years at 10% scale plus an evaluation costing 2% of a year's full budget, then roll out only if the estimate is above £1. Horizon 10 years, 3.5% discount rate.
- Net value of each policy for m from 0.6 to 2.0 and s from 0.25 to 1.5, with a test error of 0.5.
- The value of testing is the gain over the better of the other two policies. The table shows where testing is **not** worth it.
- The prior for growth schemes is set from evaluations already in the source library (What Works Centre reviews: share of evaluations that found a positive effect), before the calculation is run.

## What counts against the recommendation
Recommendations 10.1 and 14.2 make evaluation a condition of funding. If testing first is worth less than rolling out at once over most of the plausible range of m and s, or if Part C shows that no feasible design would detect the yardstick effect, those recommendations need to be narrowed.

---
# Departures from the plan and additions (written 2026-12-23, after the results of Parts A to D)

1. **38 areas, not 37.** Northamptonshire was combined with South East Midlands as planned; the count in the plan was wrong.
2. **No test with 200 councils.** Only 147 councils have GDP per head below the median and more than 20,000 people, so designs stop at 150.
3. **The prior was not set before the calculation, as the plan required.** The grid was run first. The central case (mean 1, so an even chance that a scheme is worth its cost) was chosen afterwards, from reviews already in the library: 14 of 23 evaluations of business advice found a gain on at least one outcome (S0082), 8 of 17 evaluations of innovation support found an economic gain (S0108), and training raised employment or earnings in about half (S0101). Those shares do not measure value for money, so results are shown for the whole grid and the central case is not presented as an estimate.
4. **Neighbourhood trial** (jobs by small area, 2015 to 2019): added after the council designs failed.
5. **Part E** (which kinds of support can be tested, and what a test of achievable precision is worth): added after the results.

## Verdict against the preset rule
- Part D passes: testing first is worth less than the better alternative in 14 of 30 cells, fewer than half.
- **Part C fails.** No design using whole councils detected the yardstick effect in more than 16% of simulated tests. The neighbourhood design managed 21% at most.
- As the rule requires, Recommendations 10.1 and 14.2 are to be **narrowed**: a scheme should publish the smallest effect its evaluation could detect beside the effect it needs to repay its cost. Where the first is larger, the evaluation cannot answer the question, and support has to be concentrated, measured closer to the recipient, or judged another way.

## After review (2026-12-23)
- **Prices.** Awards are cash sums paid from 2015-16 to 2020-21, and GDP is in 2023 prices. Awards are now raised to 2023 prices with the ONS deflator (average of 2015 to 2020, 0.83). GDP per GBP 1 falls from 2.6 to 2.2, and the smallest detectable effect from 10.6 to 8.8.
- **Neighbourhood trials.** The plan asked for designs with the money spread or concentrated. That had been done for councils only. With the same money in fewer projects the share found rises from 28% (600 projects) to 94% (150 projects). The number needed is now worked out from the average percentage effect over actual neighbourhoods; it had been worked out for an average neighbourhood, which gave about four times too many. The rebuild repeated that fault because it was in its specification.
- **Fourth policy, added:** start at full size with a comparison built in, and stop after three years if the scheme is judged a failure.
- **Departure not recorded before:** the decision rule weighs the trial's estimate with what was expected beforehand. The plan compared the estimate alone with GBP 1.

**Verdict, restated.** Part C fails for whole councils and passes for a concentrated neighbourhood design. Part D's count (14 of 30 cases in which testing first is the worse choice) holds only for a trial as precise as GBP 0.50. In 11 of the 14 the scheme was expected to be good, so the count is an argument against waiting. It is not an argument against checking. Recommendations 10.1 and 14.2 are narrowed as before, and Recommendation 10.1 now says when a trial should come first and when a check should be built into a full start.

- **Weaker programmes, added last** (`part_f.py`, 2026-12-23), because a reader of the finished text asked how far the 94% depends on the yardstick of 20p. Same data, money and test. With 150, 225 and 300 projects the share found is 93%, 81% and 67% at 20p, 77%, 58% and 43% at 15p, 45%, 31% and 24% at 10p, and 14%, 11% and 9% at 5p. The 20p row repeats the earlier result (94%, 80%, 67%) within the error of the simulation. It was not in the clean-copy run or the independent rebuild. A direct calculation from the normal distribution, `part_f_check.py`, agrees.


## Added 23 December 2026, after the second review (Fable 5.2)

The calculations in `after_second_review.py` were decided on after the results were known, in answer to the points in `REVIEW_FABLE.md`. They are corrections and extra checks, not planned tests.
