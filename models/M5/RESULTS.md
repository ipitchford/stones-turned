# M5 results (v2): adult education devolution and adult learning

This implements `PREREG.md`, frozen at commit 4bed0e7, as revised after Sol's adversarial review (`REVIEW_SOL.md`).
- **Code:** `estimate_v2.py`. Every number below is read from `results_v2/*.json`.
- **Earlier version:** v1 (`RESULTS.v1.md`, `estimate.py`, `results/`) is kept unchanged for the record.
- **Point estimates:** every registered E1/E3 point estimate is identical in v1 and v2. The review changed how the outcome is described and how the uncertainty is computed, not what was estimated.

## What the outcome measures (review finding C1, accepted)
Y1 and Y3 are DfE's **19+ "Education and training" category**: adult further education other than apprenticeships and community learning, counted by learner residence.
- The local data have no funding-source field, so the category cannot be restricted to the devolved adult education budget. It also includes provision outside that budget, such as advanced-learner-loan courses and nationally run traineeships.
- No local AEB-only series was found in the 2021/22 release: the AEB table there is national only.
- M5 therefore estimates the change in **adult education and training participation** in the devolved areas, not an effect on AEB-funded participation as such.
- v1 called Y1 "AEB-funded"; that was wrong.

## Deviations and post-review changes
**D1 (registered after the freeze, before any β was read).** The Isles of Scilly (E06000053) is dropped from every outcome. Its 19+ apprenticeship counts are suppressed ("low", meaning fewer than 5) or absent in every year, so its log rate cannot be formed. v1 described them as zero; that was wrong (review O2).

**Changes made after the review:**
- **R1 (M1):** the confirmatory permutation p now relabels the 7 treated areas over all 78 areas in the fitted sample. v1's controls-only placebo p is reported alongside it.
- **R2 (M3):** the 95th percentile of |β_perm| is reported as a null quantile. It is not a minimum detectable effect and not a confidence interval. Its log endpoints are converted separately.
- **R3 (O1):** each pre-period lead gets its own permutation p.
- **R4 (O2):** suppressed cells are counted (Y2 11, P1 8), and Y2 is bounded by filling them with 0 and with 4.
- **R5 (O3, N1):** E4 aggregates abolished LADs to their 2021 successors before the balance rule. Christchurch is corrected to BCP.
- **R6 (O4):** E4 SEs use the CR1 correction, and all four are printed.
- **R7 (N2):** the national-total check is reported both with and without the outside-England/unknown row.

## Data checks (all pass)
- **District totals:** the sum of LAD Y1 participation, including the outside-England/unknown row, is 1.0001–1.0002 of the national row. Excluding that row it is 0.982–0.998. Both are within the registered 5% rule.
- **Matching:** 99.7% of LAD-year rows map to an area. The unmapped rows are the outside-England/unknown pseudo-LAD.
- **Completeness:** every area has all six years.
- **Population:** derived from rounded counts and indicative rates. Sol found the alternative denominators move β by less than 0.0003 (review N3).
- **Areas:** 7 treated (6 mayoral combined authorities and Greater London) and 71 comparison areas.

## E1: primary, area level, 2016/17–2018/19 against 2019/20–2021/22

| Outcome | β (log) | % change | Permutation p (full relabel) | Controls-only placebo p | 95th pct of null \|β\| (as %) | Classification |
|---|---|---|---|---|---|---|
| Y1: Education and training participation, 19+ | −0.067 | −6.5% | 0.16 (0.16–0.18 across seeds) | 0.18 | −8.8% / +9.7% | not distinguishable from zero |
| Y2: Community learning participation, 19+ | +0.008 | +0.8% | 0.92 | 0.92 | −14.3% / +16.7% | not distinguishable from zero |
| Y3: Education and training achievements, 19+ | −0.061 | −5.9% | 0.25 | 0.26 | −9.6% / +10.6% | not distinguishable from zero |
| P1: Apprenticeships participation, 19+ (placebo) | −0.024 | −2.4% | 0.62 | 0.62 | −9.1% / +10.1% | not distinguishable from zero |

- **Y2 with suppressed cells set to 4 instead of 0:** β = 0.0082 rather than 0.0083, p = 0.92.
- **Placebo test:** did not reject (P1 p = 0.62).
- **Pre-period test:** the registered mean-lead test for Y1 did not reject (mean +0.022, p = 0.41). The individual leads give p = 0.87 (2016/17) and 0.14 (2017/18).

With three pre-period years and seven treated areas, these tests have little power, so not rejecting them does not establish parallel trends.

## E2: event study for Y1 (treated minus comparison, log difference against 2018/19)

| Year | Estimate |
|---|---|
| 2016/17 | +0.005 |
| 2017/18 | +0.039 |
| 2019/20 | −0.061 |
| 2020/21 | −0.058 |
| 2021/22 | −0.038 |

For Y2, the year-specific contrasts change sign, from −0.18 in 2019/20 to +0.21 in 2020/21, so the three-year average masks large year-to-year variation. M5 does not explain that pattern.

## E3: London excluded (6 treated areas)

| Outcome | % change | p (full relabel) | Classification |
|---|---|---|---|
| Y1 | −8.0% | 0.11 | not distinguishable from zero |
| Y2 | −0.6% | 0.95 | not distinguishable from zero |
| Y3 | −7.7% | 0.16 | not distinguishable from zero |
| P1 | −4.7% | 0.36 | not distinguishable from zero |

## E4: LAD level, successor LADs (296 LADs, 70 treated, 78 area clusters)

| Outcome | % change | Cluster SE (CR1, by area) | Area permutation p |
|---|---|---|---|
| Y1 | −3.8% | 0.037 | 0.46 |
| Y2 | −0.4% | 0.097 | 0.96 |
| Y3 | −3.0% | 0.041 | 0.61 |
| P1 | +3.1% | 0.076 | 0.66 |

The area-level (−6.5%) and LAD-level (−3.8%) estimates of Y1 differ. The estimand depends on the unit (review M2):
- E1 weights each of the 7 devolved regions and 71 upper-tier comparison areas equally.
- E4 weights each district equally.

## What M5 can and cannot say
**Can say:**
- Over the first three years after the adult education budget was devolved (2019/20–2021/22), adult (19+) participation in education and training among residents of the seven first-wave areas did not change by an amount distinguishable from zero, relative to the rest of England outside the later waves.
- The point estimate is negative, at −6.5% at area level and −3.8% at district level. A gap that size or larger would arise in about one in six random assignments of seven areas.
- Adult achievements and community learning show no distinguishable change either.

**Cannot say:**
- That devolution had no effect. The design has seven treated units and three pre-period years, and gives no confidence interval or power calculation.
- Anything about AEB-funded learning as such, because the outcome includes provision outside the devolved budget.
- Anything about quality, course mix, value or labour-market results, because there are no local destination data.
- Anything about years after 2021/22 or the later waves.
- Whether COVID-19, which falls inside the post-period, hit the treated and comparison areas differently.
- That the treated and comparison areas are exchangeable. They are units of different kinds: whole city regions against single upper-tier authorities.
- What full exposure to devolved administration did. 2019/20 may have been transitional: the budget was apportioned between the ESFA and the devolved areas (S0066), and Sol's review reports that ESFA's 2019/20 rules kept central funding for some resident learners that year, so the estimate is an intention-to-treat contrast for living in a devolved area (review O5, added 2026-12-22; there is no funding-source field with which to code actual exposure).
