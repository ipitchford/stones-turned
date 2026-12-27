# M4 results: decision latency and schedule drift in major infrastructure (v1)

This run follows the pre-registration frozen at commit 150da72 (`PREREG.md`). Code: `estimate.py` for the pre-registered analyses and `posthoc.py` for the labelled post-hoc analyses. Outputs are in `results/`. An independent re-implementation from the pre-registration alone is in `reimpl/`.

## Data
- **A. Planning Inspectorate register of NSIP applications,** downloaded 2026-12-21: 293 rows.
  - 213 projects have an application date. The 80 without one are pre-application cases.
  - One application, from 2010, falls outside the pre-registered cohorts.
- **B. Government Major Projects Portfolio releases:** 2020–2024 departmental releases plus the NISTA annual report data for 2024-25 and 2025-26.

## Re-implementation
The independent re-implementation reproduced every Part A statistic exactly. After one bug in `estimate.py` was fixed, it also reproduced every Part B statistic, apart from bootstrap intervals, which use different random-number streams.

The bug was in the file reader. v1 of the reader treated files from departments with a single project as transposed, which wrongly failed the 2023 and 2024 vintages. The fix is recorded in the code.

## Part A: consent for nationally significant infrastructure

**Checks passed:**
- All 187 complete cases have their dates in stage order.
- All 212 acceptance decisions were made within the statutory 28 days.

**A1: time from application to decision**, Kaplan–Meier by application cohort:

| Cohort | Applications | Median (days) | 75th percentile (days) |
|---|---|---|---|
| 2011–2014 | 53 | 502 | 533 |
| 2015–2018 | 40 | 506 | 628 |
| 2019–2022 | 50 | 562 | 835 |
| 2023–2026 | 69 | 533 | 657 |

- **Log-rank test, 2011–14 against 2019–22:** p = 1.5 × 10⁻⁶. The medians differ by 60 days.
- **Classification:** **lengthened**.
- **Competing-risk sensitivity:** treating withdrawal as a competing risk leaves the cohort medians unchanged.
- **2023–2026 cohort:** many of its cases are still undecided (censored), so its figures are provisional.

**A2: which stage grew.** Change in mean stage length between stages ending in 2012–15 and in 2020–23:

| Stage | Change (days) | 95% interval |
|---|---|---|
| S1 acceptance | +1.5 | 0.5 to 2.4 |
| S2 pre-examination | +48.7 | 30.9 to 66.8 |
| S3 examination | +11.8 | 2.3 to 22.9 |
| S4 recommendation | +1.1 | −1.8 to 4.0 |
| S5 ministerial decision | **+129.3** | 44.5 to 220.8 |

- **Total:** the stage changes sum to +192 days.
- **Main contributor:** **S5**, the ministerial decision after the Examining Authority's recommendation.

**A3: statutory deadlines.** Decisions issued more than 92 days after the recommendation, by year of decision:

| Years | Late decisions | Share | 95% interval |
|---|---|---|---|
| 2012–15 | 2 of 45 | 4.4% | 1.2% to 14.8% |
| 2016–19 | 5 of 33 | 15.2% | 6.7% to 30.9% |
| 2020–23 | 22 of 49 | 44.9% | 31.9% to 58.7% |
| 2024–26 | 25 of 59 | 42.4% | 30.6% to 55.1% |

Examinations over six months: none in 2012–19 or 2024–26, and 5 of 49 in 2020–23 (10.2%).

**A4: sectors, decisions 2016–2026.**
- **Energy (n=90):** median decision stage 92 days, median total time 528.5 days.
- **Transport (n=49):** median decision stage 92 days, median total time 538 days.
- **Other sectors:** water and waste have one decision each, and there were no business or other decisions.

## Part B: schedule drift on the Government Major Projects Portfolio

**Checks:**
- **Vintages kept:** 2020–2024 pass, with 87.7–95.8% of end dates parseable.
- **Vintages failed:** 2025 (72.8%) and 2026 (73.8%) fail the pre-registered 80% rule and are dropped. Their end dates are often given as a range ("Low / Mid / High") or withheld (see PH3).

**B1, 2020–2024: 248 projects in at least two vintages.**
- **Movement:** 44.4% had a later end date at their last appearance than at their first, and 29.0% had moved by a year or more.
- **Median slip:** 0.0 years, because most projects' approved end date did not change within this window.
- **Infrastructure and Construction against other projects:** the difference in median slip is 0.0 years, with a 95% interval from 0.0 to 0.79.

**B2, early warning.**
- **Comparison:** projects first rated Red or Amber/Red against others.
- **Median slip:** 0.49 years against 0.0 years, with a 95% interval for the difference from 0.0 to 1.25.
- **Classification:** under the pre-registered rule, **not predictive**. The lower bound is exactly zero, not above it.

## Post-hoc analyses
These are not pre-registered; they were written after the results above were seen.

**PH1: range end dates read at their Mid value, all seven vintages (294 projects).**
- **Movement:** 59.5% slipped, and 45.2% by a year or more.
- **Median slip:** 0.81 years, or 0.28 years per year on the portfolio.
- **Infrastructure against other projects:** +0.42 years, with an interval from −0.41 to +1.75.
- **Red or Amber/Red against other projects:** +1.16 years, with an interval from +0.08 to +1.74.
- **High-value reading:** reading the ranges at their High value gives the same picture.

This reading reverses B2. It rests on the two latest vintages, which the pre-registration excluded because their end dates are partly ranges, and on a choice of point within each range.

**PH2: is the decision-stage increase driven by redeterminations?**
- **Medians:** the median decision stage was 90, 91, 92 and 92 days in the four periods. The typical decision is on the statutory deadline.
- **Late tail:** the 75th percentile rose from 92 days (2012–15) to 242 days (2020–23).
- **Long cases:** 15 decisions took more than a year. They include A303 Stonehenge (1,289 days), A38 Derby Junctions, Manston Airport and Norfolk Vanguard, several of which were redetermined after legal challenge.
- **Without long cases:** excluding decisions over 365 days, the mean decision stage still rose by 39 days, with an interval from 15 to 64.

**PH3: end dates not published as dates.** These are rows withheld under the Freedom of Information Act, given as a range, or given as text.

| Vintage | Share not published as a date |
|---|---|
| 2020 | 4.2% |
| 2021 | 3.3% |
| 2022 | 7.3% |
| 2023 | 12.3% |
| 2024 | 12.3% |
| 2025 | 27.2% |
| 2026 | 26.2% |

## What M4 can and cannot say
- **Consent:**
  - Consent for nationally significant infrastructure took longer for applications made in 2019–22 than for those made in 2011–14: a median of 562 days against 502, with a longer tail.
  - The largest single contributor was the ministerial decision stage. From 2020 to 2026 more than two in five decisions came after the statutory three-month deadline, against about one in twenty-two in 2012–15.
  - The typical decision is still made on the deadline. The change is a growing minority of long delays, some of which follow legal challenge.
- **Major projects:**
  - **Pre-registered result:** within 2020–2024, about two in five projects' approved end dates moved later, and three in ten moved by a year or more.
  - **Early warning:** whether an early Red or Amber/Red rating predicts slip depends on including the 2025–26 data with range end dates, so it is not established.
  - **Disclosure:** the end-date data have become less complete. About a quarter of end dates in the two latest releases are not published as dates.
- **Limits:** M4 does not observe pre-application time, which is not in the register; costs; or projects outside the portfolio. It identifies no causes.
