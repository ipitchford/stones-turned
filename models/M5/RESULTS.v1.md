# M5 results (v1): adult education budget devolution and adult learning

This implements `PREREG.md`, frozen at commit 4bed0e7. The code is `estimate.py`, and every number below is read from `results/*.json`.

## Deviations
**D1.** The Isles of Scilly (E06000053) has zero 19+ apprenticeship participation in all six years, which makes its log rate undefined for the placebo outcome. It is dropped from the comparison set for every outcome, so that all outcomes use the same 71 comparison areas.
- **When found:** after the freeze, when the first run stopped on log(0).
- **Decided:** before any β was read.

## Data checks
All checks pass (`results/checks.json`).

| Check | Rule | Result |
|---|---|---|
| District totals | LAD sum of Y1 participation within 5% of the national row | Ratio 1.0001 to 1.0002 in every year |
| Matching | At least 95% of LAD-year rows map to an area | 99.7% map; the unmapped rows are the "z" (outside England or unknown) rows |
| Completeness | Every area has all six years | Every area has all six years with a positive population |

**Areas:** 7 treated areas (6 mayoral combined authorities and Greater London) and 71 comparison areas.

## E1: primary, area level, 2016/17–2018/19 against 2019/20–2021/22

| Outcome | β (log rate) | % change | Permutation p | 95% band (MDE) | Classification |
|---|---|---|---|---|---|
| Y1: Education and training participation, 19+ | −0.067 | −6.5% | 0.18 | ±10.5% | not distinguishable from zero |
| Y2: Community learning participation, 19+ | 0.008 | +0.8% | 0.91 | ±15.6% | not distinguishable from zero |
| Y3: Education and training achievements, 19+ | −0.061 | −5.9% | 0.26 | ±11.2% | not distinguishable from zero |
| P1: Apprenticeships participation, 19+ (placebo) | −0.024 | −2.4% | 0.62 | ±10.2% | not distinguishable from zero |

**Flags:**
- Placebo confounded: no (P1 p = 0.62).
- Pre-trends for Y1: none. The E2 mean of the 2016/17 and 2017/18 leads is +0.022, permutation p = 0.43.

## E2: event study for Y1
These are log differences against 2018/19, treated minus comparison areas.

| Year | Estimate |
|---|---|
| 2016/17 | +0.005 |
| 2017/18 | +0.039 |
| 2019/20 | −0.061 |
| 2020/21 | −0.058 |
| 2021/22 | −0.038 |

**Y2 (community learning)** swings from −0.18 in 2019/20 to +0.21 in 2020/21, which is consistent with how differently community learning was disrupted in 2020. Its E1 average is not informative.

## E3: London excluded (6 treated areas)

| Outcome | % change | p | Classification |
|---|---|---|---|
| Y1 | −8.0% | 0.12 | not distinguishable from zero |
| Y2 | −0.6% | 0.95 | not distinguishable from zero |
| Y3 | −7.7% | 0.18 | not distinguishable from zero |
| P1 | −4.7% | 0.38 | not distinguishable from zero |

## E4: LAD level (288 LADs, 70 treated)

| Outcome | % change | Cluster SE (by area) | Area permutation p |
|---|---|---|---|
| Y1 | −3.8% | 0.034 | 0.52 |
| Y2 | −0.3% | — | 0.97 |
| Y3 | −2.9% | — | 0.66 |
| P1 | +3.2% | — | 0.60 |

The LAD sample keeps only LADs with a positive count and a population in every year.

## What M5 can and cannot say
**Can say:**
- Over the first three years, adult participation in AEB-funded education and training in the seven first-wave devolved areas did not change by a detectable amount relative to areas where DfE kept the budget.
- The point estimate is negative (about −6.5%), but the design could only detect changes larger than about ±10%.
- Community learning and achievements show no detectable change either.
- The placebo outcome (apprenticeships, never devolved) and the pre-period show no sign of area-specific shocks.

**Cannot say:**
- That devolution had no effect: a change of up to about 10% either way cannot be ruled out.
- Anything about the quality, mix, value or labour-market results of the learning: there are no local destination data.
- Anything about years after 2021/22, or about the later waves.
- Whether COVID-19, which falls inside the post-period, affected treated and comparison areas differently. London's exclusion (E3) does not change the reading.
