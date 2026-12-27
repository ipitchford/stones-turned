# M4 results: decision latency and schedule drift in major infrastructure (v2)

This run follows the pre-registration frozen at commit 150da72 (`PREREG.md`). Code: `estimate.py` for the pre-registered analyses and `posthoc.py` for the labelled post-hoc analyses. Outputs are in `results/`. An independent re-implementation from the pre-registration alone is in `reimpl/`. Sol's adversarial review is in `REVIEW_SOL.md`. v1 of this file is kept as `RESULTS.v1.md`.

**What v2 changes.** v2 answers Sol's review: three major findings, six moderate and three minor, all accepted. Four were code defects, each a departure from the pre-registration, and are fixed in `estimate.py` (marked `v2` in the code):
- **O5, footer rows:** three non-project rows in the register (two blank and a footer) were counted as projects.
- **O3, impossible withdrawal:** one withdrawal date fell before its own application date and was used as a negative censoring time.
- **O2, examination grouping:** the examination measure in A3 was grouped by examination-close year instead of decision year.
- **O4, non-ratings:** B2 counted non-ratings (NA, exemptions and explanatory text) among the rated comparison group.

None of these four changes any pre-registered classification. The other findings concern what the results may be said to show: M1, M2, M3, O1 and O6 are corrected in the wording below, and N1–N3 are dealt with in the text or in post-hoc PH4.

## Data
- **A. Planning Inspectorate register of NSIP applications,** downloaded 2026-12-21. The file has 293 rows, of which 290 are projects; the other three are two blank rows and a footer.
  - **Application dates:** 213 projects have one. Of the 77 without one, 69 are at the pre-application stage and 8 are withdrawn.
  - **Outside the cohorts:** one application, from 2010.
  - **Quarantined row:** TR0510002 has a withdrawal date 23 days before its application, and later stages recorded. Its withdrawal date is treated as missing.
- **B. Government Major Projects Portfolio releases:** 2020–2024 departmental releases plus the NISTA annual report data for 2024-25 and 2025-26.
  - The release labelled 2020 holds September 2019 data; the later releases are at 31 March.

## Re-implementation
The independent re-implementation was written from the pre-registration alone. It reproduces every v2 statistic in A1–A4 and B1–B2, apart from bootstrap intervals, which use different random-number streams.

It had independently handled three of the points Sol raised: it counts 290 projects, ignores the TR0510002 withdrawal and groups examinations by decision year. So v2 now agrees with it where v1 did not.

v1 also had a reader bug, found by comparison with the re-implementation: single-project departmental files were read as transposed. It was fixed before v1 was committed.

One post-hoc figure still differs between the two implementations: the PH1 High-reading Red-minus-others gap is 1.11 years here against 0.99 there. Both classify it the same way, and the difference has not been investigated.

## Part A: consent for nationally significant infrastructure

**Checks passed:**
- All 187 complete cases have their dates in stage order.
- All 212 acceptance decisions were made within the statutory 28 days.

**A1: time from application to decision,** Kaplan–Meier by application cohort:

| Cohort | Applications | Decided | Withdrawn | Undecided | Median (days) | 75th percentile (days) |
|---|---|---|---|---|---|---|
| 2011–2014 | 53 | 53 | 0 | 0 | 502 | 533 |
| 2015–2018 | 40 | 39 | 1 | 0 | 506 | 628 |
| 2019–2022 | 50 | 49 | 0 | 1 | 562 | 835 |
| 2023–2026 | 69 | 45 | 2 | 22 | 533 | 657 |

- **Log-rank test, 2011–14 against 2019–22:** p = 1.5 × 10⁻⁶; the medians differ by 60 days. Classification: **lengthened**.
- **Competing-risk sensitivity:** treating withdrawal as a competing risk gives the same medians for the first three cohorts and one day more (534) for 2023–26.
- **Robust to long cases:** dropping every case whose decision stage exceeded 365 days still gives medians of 501 and 539 days, with log-rank p = 2.5 × 10⁻⁶ (Sol's recomputation).
- **2023–26 cohort:** a third of its cases are undecided, so its figures are provisional.

**A2: which stage grew.** Change in mean stage length between stages ending in 2012–15 and in 2020–23. Each stage is estimated on the cases whose stage ended in those years, so the samples differ by stage.

| Stage | Change (days) | 95% interval |
|---|---|---|
| S1 acceptance | +1.5 | 0.5 to 2.4 |
| S2 pre-examination | +48.7 | 30.9 to 66.8 |
| S3 examination | +11.8 | 2.3 to 22.9 |
| S4 recommendation | +1.1 | −1.8 to 4.0 |
| S5 recommendation to decision | +129.3 | 44.5 to 220.8 |

- **Sum of changes:** the separately estimated changes sum to +192 days. This is not an estimate of the change in total consent time, which A1 measures.
- **Main contributor:** by the pre-registered rule it is **S5**, but the result is **not robust**.
  - S5 as recorded in the register runs from the Examining Authority's recommendation to the final decision. For cases that were quashed and redetermined, that span includes the first decision, the litigation and the redetermination. Examples are A303 Stonehenge, A38 Derby Junctions, Manston Airport and Norfolk Vanguard.
  - Excluding decision stages over 365 days, the S5 change falls to +39.0 days (15.1 to 64.2; PH2), below the S2 change of +48.7 days.
  - The register does not separate the first decision from a redetermination, so neither stage can be named the main contributor with confidence.

**A3: the decision and examination stages against their statutory periods,** by year of decision. The register records no extensions under section 107 of the Planning Act 2008, which allows the Secretary of State to set a later deadline. These are therefore counts of intervals longer than the statutory period, not of legal deadline breaches.

| Years of decision | Decision more than 92 days after recommendation | Share | 95% interval |
|---|---|---|---|
| 2012–15 | 2 of 45 | 4.4% | 1.2% to 14.8% |
| 2016–19 | 5 of 33 | 15.2% | 6.7% to 30.9% |
| 2020–23 | 22 of 49 | 44.9% | 31.9% to 58.7% |
| 2024–26 | 25 of 59 | 42.4% | 30.6% to 55.1% |

Examinations longer than 184 days: 0 of 45, 0 of 33, 5 of 49 (10.2%; 4.4% to 21.8%) and 0 of 59 in the same four periods.

**A4: sectors, decisions 2016–2026.**
- **Energy (n=90):** median decision stage 92 days, median total time 528.5 days.
- **Transport (n=49):** median decision stage 92 days, median total time 538 days.
- **Other sectors:** water and waste have one decision each, and business has none.

## Part B: schedule drift on the Government Major Projects Portfolio

**Checks:**
- **Vintages kept:** 2020–2024 pass, with 87.7–95.8% of end dates parseable.
- **Vintages failed:** 2025 (72.8%) and 2026 (73.8%) fail the pre-registered 80% rule and are dropped. Their end dates are often a range ("Low / Mid / High") or withheld (PH3).

**B1, 2020–2024.**
- **Inclusion flow:** 374 normalised GMPP IDs appear in the kept vintages.
  - 248 (66.3%) have parseable end dates in at least two vintages and form the B1 sample.
  - 109 have a parseable end date in one vintage only, and 17 in none.
- **Movement, for those 248 IDs:**
  - 110 (44.4%) had a later end date at their last appearance than at their first;
  - 110 (44.4%) were unchanged;
  - 28 (11.3%) had an earlier end date;
  - 29.0% had moved later by a year or more.
- **Median slip:** 0.0 years. The median falls among the unchanged cases.
- **Infrastructure and Construction against others:** the difference in median slip is 0.0 years (95% interval 0.0 to 0.79).
- **Scope:** these figures describe the 248 IDs, not the portfolio as a whole. Projects that entered late, left quickly, withheld dates or changed ID are under-represented. Because entry, exit and disclosure may depend on how a project is going, the direction of any bias is unknown.
- **ID changes:** remapping the 10 DHSC IDs whose prefix changed from DH_ to DOH_ gives 250 IDs, of which 44.0% moved later (PH4).

**B2, early warning.**
- **Comparison:** 213 IDs with a traffic-light rating in their first vintage, after 35 are excluded: 17 blank, 14 "NA" and 4 exemption or explanatory texts. Of the 213, 59 were first rated Red or Amber/Red and 154 otherwise.
- **Median slip:** 0.49 years against 0.0 years. The difference has a 95% interval from 0.0 to 1.25.
- **Classification:** under the pre-registered rule, **not predictive**, because the lower bound is zero rather than above it.

## Post-hoc analyses
These were not pre-registered; they were written after the results above were seen.

**PH1: range end dates read at their Mid value, all seven vintages (294 IDs).**
- **Movement:** 59.5% slipped, and 45.2% by a year or more.
- **Rate:** the median slip is 0.81 years, which is 0.28 years per year on the portfolio by release label, or 0.27 per elapsed year using snapshot dates.
- **Infrastructure:** +0.42 years against other projects (−0.41 to +1.75).
- **Early warning:** Red or Amber/Red against Amber, Amber/Green or Green is +1.16 years (+0.08 to +1.74).
- **High reading:** reading ranges at their High value gives a similar result.

This reading reverses B2. It rests on the two latest vintages, which the pre-registration excluded because their end dates are partly ranges, and on a choice of point within each range.

**PH2: long decision stages.**
- **Typical decision:** the median decision stage was 90, 91, 92 and 92 days in the four periods, so the typical decision falls on the statutory period.
- **Tail:** the 75th percentile rose from 92 days (2012–15) to 242 days (2020–23). Fifteen decision stages exceeded a year; the longest was A303 Stonehenge at 1,289 days.
- **Excluding stages over 365 days:** the mean decision stage still rose by 39 days (15 to 64).

**PH3: end dates not published as dates,** whether withheld under the Freedom of Information Act, given as a range or given as text: 4.2%, 3.3%, 7.3%, 12.3%, 12.3%, 27.2% and 26.2% for the 2020 to 2026 vintages.

**PH4: data integrity.**
- **Duplicates:** one ID appears twice within a vintage, with identical values.
- **ID crosswalk:** the DH_ to DOH_ remapping is reported under B1 above.

## What M4 can and cannot say
- **Consent:**
  - Applications made in 2019–22 took longer to reach a decision than those made in 2011–14: a median of 562 days against 502, with a longer tail. This survives excluding the longest decision stages.
  - The interval between the Examining Authority's recommendation and the decision lengthened in its tail. More than two in five decisions in 2020–26 came more than 92 days after the recommendation, against about one in twenty-two in 2012–15.
  - The register cannot show whether those decisions breached a deadline, because extensions are not recorded. Nor can it show how much of the lengthening is redetermination after a successful legal challenge.
  - Pre-examination time (S2) also lengthened, by about seven weeks on average.
- **Major projects:**
  - Among 248 project IDs with end dates published in at least two of the 2020–2024 releases, about two in five had their end date moved later, about two in five unchanged and one in nine earlier; three in ten moved later by a year or more. This is not an estimate for the whole portfolio.
  - Whether an early Red or Amber/Red rating predicts slip depends on including the 2025–26 data with range end dates, so it is not established.
  - End dates have become less fully published: about a quarter of end dates in the two latest releases are not published as dates.
- **Limits:** M4 does not observe:
  - pre-application time, which is not in the register;
  - deadline extensions;
  - the date of a first decision that was later quashed;
  - costs;
  - projects outside the portfolio.

  It identifies no causes.
