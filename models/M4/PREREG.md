# M4 pre-registration: decision latency and schedule drift in major infrastructure

Frozen on 2026-12-21, before any duration, slippage or deadline statistic was computed. Up to the freeze, the only things examined were column names, the count of projects at each stage, file layouts and whether ID fields exist. Data hashes are in `data/raw/m4_probe/SHA256SUMS.txt`.

## Question
The 2012 review asked government to "inject urgency and purpose into the planning system" (Recommendation 55), and to settle airport capacity and energy policy decisively (Recommendations 60 and 61). M4 asks two questions:
- **Consent:** where time is spent in the consent process for nationally significant infrastructure projects (NSIPs), and whether that has changed since 2012.
- **Delivery:** how far the scheduled end dates of government major projects move once they are on the portfolio.

M4 is descriptive and does not identify causes.

## Data
- **A. Planning Inspectorate register of NSIP applications.** This is the complete download from national-infrastructure-consenting.planninginspectorate.gov.uk, taken on 2026-12-21: 293 projects. Its fields are the dates of application, acceptance, examination start, examination close, recommendation, decision and withdrawal, plus application type and stage.
- **B. Government Major Projects Portfolio (GMPP) data,** from the GOV.UK "Major projects data" collection: 196 CSV releases, plus the NISTA annual report data for 2025-26.
  - **Confirmatory panel:** releases that carry a GMPP ID, which are the 2020 to 2024 departmental releases and the NISTA annual report data for 2024-25 and 2025-26. That gives up to 7 vintages.
  - **Excluded:** the 2013–2019 releases have no ID and are not used.

## Part A: consent timeline
**Units:** Development Consent Order applications with a date of application.

**Sector:** the first two letters of the application-type code (EN energy, TR transport, WA/WW water, WS waste, BC business and commercial, other).

**Stage durations,** in days, each computed only when both dates exist:
- **S1 acceptance:** application to acceptance.
- **S2 pre-examination:** acceptance to examination start.
- **S3 examination:** examination start to close.
- **S4 recommendation:** examination close to recommendation.
- **S5 decision:** recommendation to decision.
- **T total:** application to decision.

**Data checks** (positive control): dates must be in non-decreasing stage order for at least 95% of complete cases, and at least 90% of S1 values must be 28 days or less, the statutory acceptance period plus no allowance. If either check fails, Part A is reported as data-limited and its results are not interpreted.

**A1 (trend in total time).**
- **Estimate:** Kaplan–Meier time from application to decision, by cohort of application year: 2011–2014, 2015–2018, 2019–2022 and 2023–2026.
- **Censoring:** cases still undecided are censored at 2026-12-21, and withdrawals are censored at the withdrawal date. A sensitivity analysis treats withdrawal as a competing risk using cumulative incidence.
- **Reported:** the KM median and the 75th percentile for each cohort, and a log-rank test of 2011–2014 against 2019–2022.
- **Rule:** if the 2019–2022 median exceeds the 2011–2014 median and the log-rank p-value is below 0.05, the result is "lengthened". If the medians differ by less than 30 days, it is "no material change". Otherwise it is "inconclusive".

**A2 (which stages).**
- **Grouping:** for each stage, the mean and median duration are computed by the calendar year in which that stage ended, which avoids selecting on later completion. Years are grouped as 2012–2015, 2016–2019, 2020–2023 and 2024–2026.
- **Reported:** each stage's change in mean duration between 2012–2015 and 2020–2023, with a bootstrap 95% interval (2,000 resamples, seed 20261221).
- **Classification:** the stage contributing most to the change in the sum of stage means is the "main contributor".

**A3 (statutory deadlines).**
- **Measures:** by year of decision, the share of decisions issued more than 92 days after the recommendation (the statutory three months), and the share of examinations lasting more than 184 days (six months).
- **Reported:** shares for 2012–2015, 2016–2019, 2020–2023 and 2024–2026, each with a Wilson 95% interval.

**A4 (sector).**
- **Measure:** median S5 and median T, by sector, for decisions in 2016–2026.
- **Reported:** descriptive only, with no test.

## Part B: schedule drift on the GMPP
**Units:** GMPP IDs. IDs are matched after upper-casing and removing whitespace.

**Vintage order:**

| Vintage | Release |
|---|---|
| 2020 | departmental releases |
| 2021 | departmental releases |
| 2022 | departmental releases |
| 2023 | departmental releases |
| 2024 | departmental releases |
| 2025 | NISTA annual report 2024-25 data |
| 2026 | NISTA annual report 2025-26 data |

**End date:** the "latest approved end date" field, or the "End Date" field in NISTA releases. Values are parsed as dates. Unparseable values, including text such as "commercial", are set to missing and counted.

**Data checks** (positive control):
- At least 90% of IDs must be unique within each vintage.
- At least 80% of rows must have a parseable end date in each vintage used.
- The 2026 vintage must contain at least 150 projects.

A vintage that fails is dropped and the drop is reported.

**B1 (drift).**
- **Sample:** projects appearing in at least two vintages with parseable end dates.
- **Slip:** the end date at the last appearance minus the end date at the first appearance, in years.
- **Reported:** the share with slip greater than 0, the share with slip of at least 1 year, the median slip, and the median slip per year on the portfolio. These are given overall and for the "Infrastructure and Construction" annual-report category against all others, with a bootstrap 95% interval for the difference in medians (2,000 resamples, seed 20261221).

**B2 (early warning).**
- **Sample:** projects whose first-vintage IPA Delivery Confidence Assessment is recorded.
- **Comparison:** median slip for Red or Amber/Red against all other ratings, with a bootstrap 95% interval for the difference.
- **Rule:** the rating is "predictive" if the interval excludes zero and the difference is positive.

**Costs.** Releases state whole-life costs on different price bases, and some do not state the basis. Cost escalation is therefore not a confirmatory outcome of M4. Cost claims in Chapter 6 come from read sources.

## Reporting
- **Deviations:** any departure from this plan is reported as a deviation.
- **Post-hoc analyses:** these are labelled post hoc and kept apart from the results above.
- **Checks:** an independent re-implementation from this document alone, and an adversarial review by Sol, follow the run.
