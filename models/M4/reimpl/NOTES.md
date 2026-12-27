# M4 independent re-implementation: notes

These notes cover the re-implementation built from `models/M4/PREREG.md` and `data/raw/m4_probe/` only. I did not open `models/M4/estimate.py`, `models/M4/results/`, `claims/` or `labels/`.

- Code: `reimpl.py`. To run it: `OMP_NUM_THREADS=1 python3 -I models/M4/reimpl/reimpl.py`
- Output: `results_reimpl.json`.
- Libraries: numpy 2.x and scipy, used only for the χ² tail. lifelines is not installed, so Kaplan–Meier, log-rank, Aalen–Johansen CIF, Wilson intervals and the bootstrap are implemented by hand.
- Bootstrap: percentile method, groups resampled independently, 2,000 resamples, `numpy.random.default_rng(20261221)`.

## Data checks

| Check | Result |
|---|---|
| SHA256SUMS.txt | 198/198 files match |
| `gmpp/nista_ar_2025-26.csv` | Byte-identical to `6a4fb28da6586e258d371bfd_NISTA_Major_Projects_Annual_Report_2025-2026_Data.csv`, which is the manifest's file. It is used once. |
| GMPP encodings (2020–2026 files) | 75 utf-8-sig, 13 cp1252, 1 latin-1 (the 2020 MoJ file) |
| PINS file | 293 rows = 290 projects + 3 footer rows (two blank rows and a "quality guide" note). The PREREG's "293 projects" counts the footer. |
| PINS dates | All ISO `YYYY-MM-DD`. 0 parse failures. |
| Part A units (date of application present) | 213. Sectors: Energy 139, Transport 65, Water (WA + WW) 4, Waste 3, BC 2, Other 0. |
| A check: stage order | 187/187 complete cases (all six dates present) are non-decreasing (100%): **pass** |
| A check: S1 ≤ 28 days | 212/212 (100%, max 28): **pass**. Part A is interpretable. |
| Negative stage durations | 0 |
| B check: ID uniqueness | All vintages pass, ≥98.9% unique. The only duplicate is DEFRA_0014_2021-Q4 in 2021, and both rows give the same end date. The 2026 vintage has 2 rows with a blank ID. |
| B check: 2026 size | 189 rows (187 distinct IDs): **pass** |
| B check: parseable end date (strict reading) | 2020: 95.8%; 2021: 96.7%; 2022: 92.7%; 2023: 87.7%; 2024: 87.7%; **2025: 72.8% FAIL; 2026: 73.5% FAIL** |
| B check: parseable end date (Mid-of-range reading) | 2025: 85.9%; 2026: 84.6%. All 7 vintages pass. |

## Ambiguities in the PREREG and how I resolved them

1. **Vintages of the two NISTA files.** The manifest tags both with `year` "2025". I assigned the vintage from the page and file name: `/nista-annual-report-2024-2025` (`nista_annual_report_data_2425.csv`) is vintage **2025**, and `/nista-major-projects-annual-report-2025-26` is vintage **2026**.
2. **The "2020" departmental release holds September 2019 data.** File names say "September_2019" and the IDs carry the suffix "1920-Q2". I kept the PREREG label 2020. Slip-per-year uses differences between vintage labels, so 2020→2021 counts as 1 year although it is about 1.5 years of real time. No sensitivity was run, because the as-at date of the 2025-26 data is not certain.
3. **2020 layout.** The manifest calls it "row", but it is transposed, with GMPP IDs in the first row. Empty spreadsheet columns (90) are dropped. The last row, a cost-methodology note, is ignored.
4. **Range end dates in the NISTA releases (load-bearing).** Values such as "Low: dd/mm/yyyy, Mid: …, High: …" occur in 28 rows in 2025 and 23 in 2026. The PREREG says only "parsed as dates; unparseable … set to missing".
   - **Primary (literal) reading:** a range is not a date, so it is set to missing. 2025 and 2026 then fail the 80% check and are **dropped**, leaving 2020–2024.
   - **Sensitivity "mid":** use the Mid date; if there is no Mid, treat as missing. All 7 vintages are kept.
   - **Sensitivity "high":** use High, else Mid.
   - B1 and B2 change materially with this choice (see the headline numbers). This needs an owner decision or a deviation note.
5. **The NISTA "End Date" may not be the same quantity as the departmental "latest approved end date".** The PREREG treats them as the same, and so did I. The ranges suggest NISTA reports forecasts. This is flagged, not changed.
6. **Date formats.** Departmental releases mix ISO dates, ISO with `00:00:00` (2024 MOD, DESNZ, DWP and others) and `dd/mm/yyyy` (2020, MOD 2021, NISTA). I parsed `dd/mm/yyyy` as UK day-first. No value had a middle field above 12, so nothing contradicts that.
7. **Uniqueness denominator.** I used distinct non-blank IDs divided by all rows. Rows with a blank ID cannot be matched and are excluded from linkage.
8. **Duplicate ID within a vintage.** I kept the first row with a parseable end date. There were no conflicts.
9. **B1 sample, and what "first" and "last appearance" mean.** I restricted to appearances in retained vintages that have a parseable end date. A project needs at least 2 of these. First and last are taken among those appearances, and an appearance with an unparseable date is skipped.
10. **Slip units.** Years = days / 365.25. Slip per year on the portfolio = slip / (last vintage − first vintage), computed per project, and the median is reported.
11. **"Infrastructure and Construction" category.** The PREREG does not say which vintage's category to use. Primary: the category at first appearance. Sensitivity: the category at last appearance. They are identical under the strict reading. Under the mid reading, 89 vs 91 projects are I&C. 2026 renames ICT, which does not affect the binary split.
12. **B2 "first-vintage IPA DCA".** This is the IPA DCA at the same first appearance used for slip. "Recorded" means one of Red, Amber/Red, Amber, Amber/Green or Green, ignoring case and whitespace ("Amber/red" and "AMBER" are accepted). Blank, NA, "Not Applicable", exemption text and early-planning text count as not recorded. The SRO DCA is never used as a substitute.
13. **The DCA scale changed from 5 points to 3 in 2022.** For projects first seen in 2022 or later, "Red" is the only high-risk category available, and "Amber" absorbs what would have been Amber/Red. I applied the rule as written, and flag that the two scales are mixed.
14. **B2 rule.** "Predictive" requires the difference in medians (Red/AR minus others) to be above 0 and the lower bound of the 95% interval to be above 0. A lower bound of exactly 0.0, as in the strict reading, counts as not excluding zero.
15. **A1: withdrawal before application.** TR0510002 has withdrawal 2025-09-23 and application 2025-10-16 (stage "Decision", undecided). The withdrawal is ignored and the case is censored at 2026-12-21. It is in the 2023–26 cohort, so the test is not affected.
16. **A1: applications outside the cohorts.** EN010011, applied in 2010, is in no cohort.
17. **A1 quantiles.** The median is the smallest t with S(t) ≤ 0.5. The 75th percentile is the smallest t with S(t) ≤ 0.25, the time by which 75% have been decided. The competing-risk sensitivity uses the time at which the Aalen–Johansen CIF for decision reaches 0.5 or 0.75.
18. **A1 rule order.** I test "lengthened" first, then "no material change" (|Δmedian| < 30 days), then "inconclusive". The rule has no "shortened" outcome.
19. **A2 grouping.** Each stage is grouped by the calendar year of its end date (S1 acceptance, S2 exam start, S3 exam close, S4 recommendation, S5 decision). T is also reported, grouped by decision year, without a CI.
20. **A2 "main contributor".** This is the stage with the largest change in mean in the direction of the total change. I also report the largest absolute change, which is the same stage here (S5).
21. **A3 examination share.** The PREREG says "by year of decision" for both measures. Primary: examinations grouped by decision year, so only decided cases count. Sensitivity: grouped by exam-close year. The two give the same 2020–23 figure.
22. **A3/A4 boundaries.** "More than 92 days" is taken as > 92 and "more than 184 days" as > 184. A4 uses decision years 2016–2026 inclusive.
23. **Redeterminations.** For redetermined DCOs (e.g. TR010025: 1,289 days; TR010022; TR020002), the register stores the final decision date. This inflates S5 and T for 2020–23. They are kept as recorded, because the PREREG gives no exclusion.
24. **Bootstrap streams.**
    - A2 uses one `default_rng(20261221)` stream across S1→S5 in order.
    - Each B comparison (B1 by first category, B1 by last category, B2) starts a fresh `default_rng(20261221)`.
    - The intervals depend on these stream choices only at the level of Monte Carlo noise.

## Headline results

### Part A (checks pass)

**A1 (KM time from application to decision).**

| Cohort | n | Median (days) | P75 (days) |
|---|---|---|---|
| 2011–14 | 53 | 502 | 533 |
| 2015–18 | 40 | 506 | 628 |
| 2019–22 | 50 | 562 | 835 |
| 2023–26 | 69 | 533 | 657 |

- Log-rank, 2011–14 vs 2019–22: χ² = 23.1, p = 1.5e-6. The difference in medians is +60 days.
- **Verdict: "lengthened".**
- Competing-risk CIF medians are the same, except 2023–26 (534 days, P75 675).

**A2 (change in mean, 2012–15 → 2020–23, by year the stage ended).**

| Stage | Change in mean (days) | 95% CI |
|---|---|---|
| S1 | +1.5 | [0.4, 2.4] |
| S2 | +48.7 | [30.4, 66.5] |
| S3 | +11.8 | [2.4, 23.7] |
| S4 | +1.1 | [−1.8, 4.0] |
| S5 | +129.3 | [41.4, 220.1] |

- Sum of the changes: +192.4 days.
- **Main contributor: S5 (decision).**
- Mean T: 526 → 701 days.

**A3 (by decision year, Wilson 95% intervals).**

| Period | Decisions more than 92 days after recommendation | Examinations longer than 184 days |
|---|---|---|
| 2012–15 | 2/45 = 4.4% [1.2, 14.8] | 0/45 = 0% |
| 2016–19 | 5/33 = 15.2% [6.7, 30.9] | 0/33 = 0% |
| 2020–23 | 22/49 = 44.9% [31.9, 58.7] | 5/49 = 10.2% [4.4, 21.8] |
| 2024–26 | 25/59 = 42.4% [30.6, 55.1] | 0/59 = 0% |

**A4 (decisions 2016–2026).**

| Sector | n | Median S5 (days) | Median T (days) |
|---|---|---|---|
| Energy | 90 | 92 | 528.5 |
| Transport | 49 | 92 | 538 |
| Water | 1 | 270 | 711 |
| Waste | 1 | 82 | 502 |
| BC | 0 | — | — |

### Part B, primary (literal) reading: ranges are missing, 2025 and 2026 dropped, vintages 2020–2024

**B1.** 248 projects.

| | Share with slip > 0 | Share with slip ≥ 1 year | Median slip (years) | Median slip per portfolio year | Mean slip (years) |
|---|---|---|---|---|---|
| Overall | 44.4% | 29.0% | 0.00 | 0.00 | 0.51 |
| I&C (n = 77) | 46.8% | 33.8% | 0.00 | — | 1.80 |
| Others (n = 171) | 43.3% | 26.9% | 0.00 | — | — |

- Difference in medians (I&C − others): 0.00, 95% CI [0.00, 0.97].

**B2.**
- 213 projects have a recorded first DCA: Red/Amber-Red n = 59, others n = 154.
- Median slip: 0.49 vs 0.00 years. Difference 0.49, 95% CI [0.00, 1.25].
- **Verdict: "not predictive"**, because the lower bound is exactly 0.

### Part B, sensitivity reading: Mid of range, all 7 vintages kept

**B1.** 294 projects.

| | Share with slip > 0 | Share with slip ≥ 1 year | Median slip (years) | Median slip per portfolio year |
|---|---|---|---|---|
| Overall | 59.5% | 45.2% | 0.81 | 0.28 |
| I&C (n = 89) | — | — | 1.00 | — |
| Others (n = 205) | — | — | 0.59 | — |

- Difference in medians (I&C − others): +0.42, 95% CI [−0.38, 1.75].

**B2.**
- Red/Amber-Red n = 63, others n = 171.
- Median slip: 1.41 vs 0.25 years. Difference +1.16, 95% CI [0.08, 1.75].
- **Verdict: "predictive".**

The "High" reading gives a similar result: B1 median 0.92 years, B2 diff +0.99, 95% CI [0.08, 1.74], "predictive".

**Load-bearing:** how range end dates are read decides whether the 2025 and 2026 vintages survive the B checks, and that flips B2 from "not predictive" to "predictive". The B1 headline moves from a median of 0 to 0.8 years.
