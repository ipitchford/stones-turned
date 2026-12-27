# M7 blind replication results

Generated 2026-12-23T17:59:37+00:00 from `SPEC.md` and `data/` only. 
Inference uses 299 authority-cluster bootstrap draws 
and 95% percentile intervals.

## Baseline results

Shares are reported in percentage points (pp). Y2 and Y3 are per 1,000 dwellings.

| Outcome | Headline (0 to 5) | Longer run (3 to 7) | Average pre-trend (-8 to -4) | Joint pre-trend p | Interpretation flag |
|---|---:|---:|---:|---:|---|
| Y1 — Refusal share, major dwellings | -3.62 pp [-6.21, -0.90] | -2.76 pp [-6.00, 1.02] | -0.53 pp [-2.58, 1.38] | 0.469 | none |
| Y2 — Net additional dwellings per 1,000 stock | 0.419 [-0.575, 1.307] | 0.181 [-1.037, 1.371] | -0.368 [-0.836, 0.113] | 0.102 | none |
| Y3 — Major dwelling permissions per 1,000 stock | 0.001 [-0.024, 0.030] | -0.016 [-0.051, 0.024] | -0.004 [-0.023, 0.016] | 0.261 | none |
| P1 — Refusal share, householder developments | -0.05 pp [-0.90, 0.80] | -0.43 pp [-1.83, 0.80] | -0.36 pp [-0.83, 0.09] | 0.439 | none |

The bracketed figures are 95% percentile bootstrap intervals.

## Primary tests and pre-specified assessment

- Y1: centered bootstrap p = 0.010; Holm-adjusted p = 0.020.
- Y2: centered bootstrap p = 0.417; Holm-adjusted p = 0.417.

**Assessment: supports 11.1.** At least one interpretable primary outcome is beneficial and significant after Holm correction, while P1 is reassuring under the stated operational rule.

The Y2 pre-adoption mean is 8.058; its 10% smallest effect of interest is 0.806 per 1,000. The approximate 80%-power MDEs are 3.93 pp for Y1 and 1.403 per 1,000 for Y2.

## Fixed robustness checks

Each cell below is the headline estimate with its 95% percentile interval.

| Check | Y1 | Y2 | Y3 | P1 |
|---|---:|---:|---:|---:|
| Never-treated plus authorities treated at least six years later | -0.82 pp [-4.36, 3.43] | 0.513 [-0.346, 1.438] | 0.007 [-0.027, 0.041] | -0.16 pp [-1.47, 1.15] |
| Outcomes demeaned by two-region group and year | -2.75 pp [-5.25, -0.05] | 0.373 [-0.594, 1.252] | 0.001 [-0.025, 0.030] | -0.03 pp [-0.87, 0.85] |
| Financial years 2020-21 and 2021-22 excluded | -3.62 pp [-6.21, -0.90] | 0.419 [-0.575, 1.307] | 0.001 [-0.024, 0.030] | -0.05 pp [-0.90, 0.80] |
| No anticipation; base year g-1 | -4.58 pp [-6.53, -2.50] | -0.313 [-0.991, 0.319] | -0.036 [-0.056, -0.016] | -0.37 pp [-0.92, 0.22] |
| First-adoption dates after 31 March 2012 only | -2.49 pp [-6.75, 1.59] | 0.897 [-1.180, 2.551] | 0.016 [-0.021, 0.051] | 0.31 pp [-1.05, 1.54] |
| Authority effects weighted by base-year dwelling stock | -3.53 pp [-6.19, -0.62] | 0.164 [-1.085, 1.232] | 0.000 [-0.023, 0.025] | 0.19 pp [-0.74, 1.14] |
| Replacement-plan dose | unavailable: no replacement dates in supplied files | — | — | — |

The COVID-year exclusion is exactly identical to baseline: after applying the minimum-ten-controls rule, no estimable baseline group-time cell uses financial year 2020 or 2021 as its base or comparison year.

Full longer-run, average-pretrend, event-study, support, and interval results for every estimated robustness variant are in `RESULTS.json`.

## Data and estimator checks

- 326 input authorities; 322 remain after dropping cohorts smaller than three.
- Dropped cohort years: [2024, 2025].
- Non-missing authority-years: Y1 7604, Y2 7756, Y3 7763, P1 7775.
- Before reading the real outcomes, the estimator passed a deterministic synthetic-panel test (known ATT = 2), a hand-calculated weighted-mean test, and numeric-parser checks.

## Ambiguities and choices

1. **Exact no-covariate group-time estimating equation.** Used the panel two-period DID: the cohort mean change from base to t minus the eligible-control mean change over the same two years, using complete cases for those two years.

2. **Meaning of the minimum 10 controls.** Required at least 10 distinct eligible authorities with non-missing outcomes in both the base year and comparison year. The focal cohort is always excluded from its own control group, including in placebo years.

3. **Cohort-size weights with outcome missingness.** Weighted each group-time cell by the number of cohort authorities actually contributing a two-period change, not the nominal cohort size.

4. **Bootstrap implementation.** Used an ordinary authority-cluster bootstrap represented by multinomial authority multiplicities. Original cohort and cell eligibility were held fixed; means and aggregation weights were re-estimated in every draw.

5. **Bootstrap p-values for the two primary outcomes.** Used two-sided centered bootstrap p-values, with a plus-one correction, then applied Holm's step-down correction to Y1 and Y2. Percentile intervals remain the specified unadjusted 95% intervals.

6. **Pre-trend joint test.** Used a Wald test of the five aggregated event effects (-8 through -4) against zero, with covariance estimated from the cluster bootstrap and a chi-square reference distribution using the covariance rank.

7. **P1 sparse-decision rule.** Applied the explicit fewer-than-three-decisions rule only to Y1. P1 is missing only when its denominator is zero or a required quarterly cell is missing.

8. **All-four-quarters rule with non-numeric cells.** Required all four distinct calendar-quarter rows and all four numeric values for the numerator and denominator components used by an outcome.

9. **Nearest earlier dwelling stock.** Used stock at 31 March of financial year t as directed by Amendment 1; if that cell was unavailable, used the nearest earlier non-missing stock for the same authority, as allowed by the original outcome definition.

10. **Within-region demeaning.** Formed two regions (London/South East/East of England versus all other regions) and subtracted the unweighted available-authority mean separately for each financial year before estimating effects.

11. **Controls in the at-least-six-years-later robustness check.** Required a control adoption year at least six years after the later of the comparison year and base year; never-treated authorities also qualify.

12. **No-anticipation robustness controls.** Changed the base to g-1 and required controls to be untreated after the later of base and comparison years, with no additional clean-period gap.

13. **Post-NPPF adoption cutoff.** Included treated cohorts whose exact first-adoption date is after 31 March 2012; earlier-treated authorities remain in the universe but can never qualify as not-yet-treated controls.

14. **Dwelling-stock weighting.** Used the authority's stock in the cell's base year for treated and control means and for cohort aggregation, avoiding a post-treatment weight.

15. **Pre-adoption mean for the Y2 smallest effect of interest.** Used the unweighted mean of all available treated-authority Y2 observations strictly before each authority's adoption year.

16. **Meaning of a P1 effect of similar size.** Treated P1 as reassuring only when its headline interval includes zero and its point estimate is smaller than 3 percentage points in absolute value.

17. **Smallest effect the design could have detected.** Reported the conventional two-sided 5% test, 80% power approximation (1.96 + 0.84) times the bootstrap standard deviation.

18. **Replacement-plan dose robustness check.** Not estimated: the supplied files contain first-adoption dates only and no second/replacement-plan event dates.

## Reproduction

Run `python3 -I rebuild.py` from this directory. The script reruns its tests before loading the supplied outcome files, fixes the random seed, and rewrites both result files.
