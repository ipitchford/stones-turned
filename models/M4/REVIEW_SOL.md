# Adversarial review of M4

Scope: `PREREG.md` at commit `150da72` (SHA-256 `e7b054b512e77177f1bfd4a349cd39b6a29952d2982e96ab61fa7ff723d0c0b2`), the current `estimate.py` and `posthoc.py`, every JSON output in `results/`, and the frozen Planning Inspectorate and GMPP inputs. I did not open `reimpl/`. All entries in `data/raw/m4_probe/SHA256SUMS.txt` passed. Independent recomputation with Python 3.13/statsmodels reproduced the reported Kaplan–Meier quantiles, log-rank statistic, Aalen–Johansen cumulative incidence, Wilson intervals, and the implemented bootstrap calculations. The linked Planning Inspectorate data-quality workbook could not be retrieved through the available network routes; field behavior below is established from the frozen register cells and official decision records.

## Critical

No critical finding identified.

## Major

### M1. The claimed S5 “main contributor” is not robust to redeterminations and reverses under the report's own sensitivity

**Evidence.** `results/a2.json:119-150` gives S5 a +129.31-day change and names it the main contributor; `RESULTS.md:36-47,113-115` repeats that conclusion. But `results/posthoc.json:65-72` reports only +38.97 days for S5 after excluding S5 observations over 365 days, while the preregistered S2 change is +48.74 days (`results/a2.json:32-59`). The register pairs the original recommendation with a later redetermination in, for example, `data/raw/m4_probe/pins/applications.csv` cells TR010025 (`Date of recommendation` 2020-01-02; `Date of decision` 2023-07-14), TR010022 (2020-07-08; 2023-08-17), TR020002 (2019-10-18; 2022-08-18), and EN010079 (2019-09-10; 2022-02-11). The official [A303 Stonehenge redetermination letter](https://nsip-documents.planninginspectorate.gov.uk/published-documents/TR010025-004262-230713_A303_Stonhenge_So.pdf#page=2) records an original decision on 2020-11-12, its quashing, and the later redetermination. The government's [Offshore Wind Champion report](https://www.gov.uk/government/publications/accelerating-deployment-of-offshore-wind-farms-uk-offshore-wind-champion-recommendations/seizing-our-opportunities-independent-report-of-the-offshore-wind-champion) likewise records Norfolk Vanguard's original decision on 2020-07-01 and revised DCO on 2022-02-11.

**Impact.** Applying the report's own `S5 <= 365` sensitivity changes the “main contributor” from S5 (+38.97 days) to S2 (+48.74 days). The long register interval combines initial ministerial consideration, litigation, and redetermination; it is not solely “the ministerial decision after the Examining Authority's recommendation.” The broader A1 classification is more robust: as a coarse sensitivity, dropping every case with S5 over 365 days changes the old/new KM medians from 502/562 to 501/539 days and gives log-rank p = 2.45 × 10^-6. Thus this defect changes the stage-attribution conclusion, not the direction of A1.

**Fix.** Identify redetermined cases and distinguish the first decision from the final/redetermined decision. Report initial-decision latency and post-quashing/redetermination time separately. At minimum, state that the preregistered “main contributor” classification changes to S2 under PH2 and withdraw the unqualified S5 attribution in `RESULTS.md:47,114-115`.

### M2. “After the statutory deadline” is not observable from these fields

**Evidence.** The preregistered observable is expressly “more than 92 days” (`PREREG.md:44-46`), and the code implements that fixed cutoff (`estimate.py:213-223`). `RESULTS.md:49-58,114` converts it into decisions “after the statutory three-month deadline.” But [Planning Act 2008, section 107(3)-(8)](https://www.legislation.gov.uk/ukpga/2008/29/section/107) permits the Secretary of State to set a later deadline, more than once and even after the existing deadline. `data/raw/m4_probe/pins/applications.csv` has recommendation and decision dates but no extension-deadline field.

**Impact.** The reported 2/45, 5/33, 22/49, and 25/59 counts are valid counts of intervals over 92 days. They are not counts of legal deadline breaches: some or all long cases may have had formally extended deadlines. The central claim that “more than two in five decisions came after the statutory ... deadline” is therefore unsupported by the supplied data and cannot be repaired numerically from this snapshot alone.

**Fix.** Throughout, call the measure “more than 92 days after recommendation.” If legal lateness is to be claimed, collect the published section 107 extension statements case by case and compare each decision with its operative deadline.

### M3. Part B's headline is for a selected set of repeatedly disclosed IDs, not GMPP projects generally

**Evidence.** The preregistration defines units as GMPP IDs and requires at least two parseable vintages (`PREREG.md:52-53,76-79`). `RESULTS.md:71-74,116-119` instead calls the 248 observations “projects” and generalizes the 44.4% share. Across the kept 2020-2024 vintages there are 374 unique normalized IDs: 248 have at least two parseable end dates, 109 have only one, and 17 have none. Parseability also falls from 95.8% to 87.7% before the two newest vintages fail altogether (`results/b_checks.json:3-110`). IDs are not perfectly project-stable: the exact same project names “PHE Science Hub,” “GP IT Futures Programme,” “Local Health and Care Records,” and “National Proton Beam Therapy (PBT) Service Development Programme” change from `DH_...` IDs in the 2020 DHSC file to `DOH_...` IDs in the 2021 file (for example `data/raw/m4_probe/gmpp/5f070094e90e0712c446b105_DHSC_Government_Major_Projects_Portfolio_data_September_2019.csv`, row/column `DH_0017_1112-Q1`, versus `data/raw/m4_probe/gmpp/60ed6e8de90e0764d3614427_DHSC_Government_Major_Projects_Portofolio_Data_March_2021.csv`, row `DOH_0017_1112-Q1`).

**Impact.** The 44.4% estimate describes 248 IDs (66.3% of the 374 IDs observed in kept vintages) that survived the repeated-observation and disclosure filters. Projects entering late, leaving quickly, changing ID, or withholding dates are selectively omitted or truncated. Because missingness and portfolio exit can depend on project status, the direction of bias is not identified. The supplied files do not support extrapolation to all GMPP projects.

**Fix.** Say “248 normalized IDs with at least two parseable end dates in 2020-2024.” Add an inclusion flow with the 374/109/17 counts, reconcile documented ID changes with a versioned crosswalk, and bound or otherwise sensitivity-test the headline under plausible outcomes for one-date and no-date IDs. Add portfolio entry/exit, informative disclosure, ID changes, and scope/rebaselining as explicit limits.

## Moderate

### O1. The reported “Total: +192 days” is not a total-time estimate

**Evidence.** `estimate.py:191-211` estimates each stage on a different set of cases grouped by that stage's end year, then simply sums five changes. The early/late sample sizes differ across S1 through S5: 57/50, 59/50, 54/49, 51/51, and 45/49 (`results/a2.json:3-147`). `RESULTS.md:46` labels the sum “Total,” while A1 uses application-year cohorts and reports a 60-day median difference (`RESULTS.md:22-32`).

**Impact.** +192.39 is the algebraic sum of five separately selected changes in means. It is not an estimate that the total consent process increased by 192 days, nor is it a decomposition of the A1 cohort contrast. Different composition, stage-ending periods, and mean-versus-median estimands prevent that interpretation.

**Fix.** Relabel it “sum of separately estimated stage-mean changes” and state that it is not a total-duration effect. For a decomposition, use a common set of completed applications and a declared cohort/standardization scheme, then show how selection of completed cases affects the result.

### O2. A3's examination analysis departs from the preregistered grouping

**Evidence.** `PREREG.md:44-46` says the A3 measures are reported “by year of decision.” The loop at `estimate.py:215-222` groups on `p[b].year`; for examinations `b` is `exc`, so it uses examination-close year. `results/a3.json:40-76` consequently has denominators 54, 39, 49, and 57 rather than the decision-year denominators.

**Impact.** Recomputing as preregistered gives 0/45 (Wilson 95% 0-7.87%), 0/33 (0-10.43%), 5/49 (4.44-21.76%), and 0/59 (0-6.11%). The published close-year figures are 0/54, 0/39, 5/49, and 0/57. The qualitative pattern does not change, but this is an undisclosed deviation and changes three denominators and intervals.

**Fix.** Group examination overruns by `dec.year` and require a decision date, or disclose and justify examination-close-year grouping as a deviation before interpreting the output.

### O3. An impossible withdrawal date is used as a negative censoring time

**Evidence.** `data/raw/m4_probe/pins/applications.csv` cell TR0510002 has `Stage = Decision`, application 2025-10-16, acceptance 2025-11-12, examination 2026-03-10 to 2026-09-10, recommendation 2026-09-10, but withdrawal 2025-09-23—23 days before application and before every later stage. The order check omits withdrawal (`estimate.py:94-101`), while A1 uses any withdrawal when decision is missing (`estimate.py:119-124`).

**Impact.** TR0510002 is entered as withdrawn at t = -23 days even though its later fields show an application that reached recommendation. Treating the incompatible withdrawal as missing changes the 2023-2026 counts from 3 withdrawals/21 administrative censors to 2/22; the reported KM median, KM 75th percentile, and AJ 50% time happen to remain 533, 657, and 534 days. The cell also demonstrates that one register row can contain dates from incompatible episodes, plausibly withdrawal and resubmission under one reference.

**Fix.** Validate `withdrawal >= application` and reject withdrawal when later stages are present. Quarantine this row for source reconciliation; until resolved, censor the active application at the snapshot. Extend the positive control to every observed adjacent date and to stage/date consistency.

### O4. B2 treats non-ratings as the comparison group

**Evidence.** The preregistration calls for projects whose first-vintage DCA “is recorded” (`PREREG.md:81-84`). `estimate.py:349-356` treats every nonempty string as rated and puts everything not exactly Red/Amber-Red into “others.” The output therefore includes 14 `NA` values and four exemption/explanatory texts (`results/b2.json:2-47`). By contrast, the post-hoc code restricts controls to Amber, Amber/Green, or Green (`posthoc.py:64-66`).

**Impact.** The confirmatory analysis reports 231 rated IDs and 172 controls; there are only 213 actual traffic-light ratings and 154 valid controls. Recomputing with actual ratings leaves the medians (0.4928 versus 0), difference, bootstrap interval [0, 1.2485], and “not predictive” classification unchanged. Thus this is an undisclosed sample-definition error, although it does not change B2 here.

**Fix.** Enumerate the valid rating vocabulary before grouping; exclude and count `NA`, exemptions, and prose. Apply the same rule to confirmatory and sensitivity analyses and disclose the corrected 59/154 group sizes.

### O5. Three footer records are counted as projects and as missing application dates

**Evidence.** `data/raw/m4_probe/pins/applications.csv:548-550` contains two blank records and a quality-guide footer, not projects. `estimate.py:84-93,98-102` retains every `DictReader` row and reports all of them as projects. `RESULTS.md:5-8` therefore says 293 rows/projects, 213 with an application date, and 80 pre-application cases.

**Impact.** The file contains 290 project rows, of which 213 have an application date and 77 do not. Of those 77, 69 are marked `Pre-application` and eight are marked `Withdrawn`; they are not all pre-application cases. The three footer rows do not enter A1-A4 because their dates are blank, so the reported substantive estimates are unchanged; the data description and implied pre-application count are wrong.

**Fix.** Require a nonempty, syntactically valid `Project reference` (and preferably a project name) before constructing `P`. Correct the narrative counts to 290 total project rows, 213 with an application date, 69 pre-application cases without one, and eight withdrawn cases without one.

### O6. The explanation of the zero B1 median is false

**Evidence.** `RESULTS.md:71-74` says the median is zero “because most projects' approved end date did not change.” Recomputing the 248 B1 slips gives 110 positive, 110 exactly zero, and 28 negative.

**Impact.** Only 44.4%, not most, are unchanged. The median is zero because the empirical distribution crosses zero: 28 are earlier and 110 are unchanged before the 110 later observations. The numerical median and movement shares are correct, but the causal explanation of the median is not.

**Fix.** Replace the sentence with the three-way counts or shares: 44.4% later, 44.4% unchanged, and 11.3% earlier.

## Minor

### N1. The competing-risk medians are not all unchanged

**Evidence.** `RESULTS.md:33` says the competing-risk sensitivity leaves cohort medians unchanged. `results/a1.json:48-61` reports KM median 533 days and AJ time to 50% decision incidence 534 days for 2023-2026; the first three cohorts do match exactly.

**Impact.** The discrepancy is one day and does not affect any classification.

**Fix.** Say “unchanged for the first three cohorts and one day later for 2023-2026,” or “essentially unchanged.”

### N2. GMPP duplicate and manifest defects are silently tolerated

**Evidence.** ID `DEFRA_0014_2021-Q4` appears in both `data/raw/m4_probe/gmpp/60ed6b4ce90e0764c7950bf8_DEFRA_Government_Major_Projects_Portofolio_Data_March_2021.csv:22` and `data/raw/m4_probe/gmpp/60ed6cccd3bf7f568a2d937a_DFT_Government_Major_Projects_Portofolio_Data_March_2021.csv:124` with the same end date and DCA; `estimate.py:317-318` silently keeps the later manifest occurrence. The 13 September-2019/“2020” files are transposed (for example the DHSC file has IDs across physical line 1), but `data/raw/m4_probe/gmpp_manifest.json:991-1000,1068-1077` labels them `layout: row`. Finally, `data/raw/m4_probe/SHA256SUMS.txt:197-198` lists two byte-identical copies of the 2025-26 NISTA file, while only the long filename is manifested.

**Impact.** The duplicate lowers the 2021 uniqueness check to 99.45% but is value-identical, so last-write-wins does not change B1/B2. The current detector correctly reads the 2020 transposed files despite the manifest label, and the unmanifested NISTA copy is ignored. These do not change the results, but they weaken the advertised provenance and make future order-dependent changes possible.

**Fix.** Deduplicate by `(vintage, normalized ID)` only after verifying all analytic fields agree; fail on conflicts. Correct the 2020 layout metadata and remove or explicitly mark the redundant NISTA copy in the manifest.

### N3. “Per portfolio year” divides release labels, not elapsed snapshot time

**Evidence.** `estimate.py:331-335` divides slip by `last vintage - first vintage`. Yet the manifest titles identify the “2020” data as September 2019, while 2021 onward are March snapshots (for example `data/raw/m4_probe/gmpp_manifest.json:991-1000,1068-1077`). `RESULTS.md:84-87` reports the post-hoc median rate as 0.28 years per portfolio year.

**Impact.** Using approximate snapshot dates (2019-09-30, then March 31 for 2021-2026) changes the PH1-mid median from 0.2761 to 0.2698 years per elapsed year. The preregistered B1 median rate remains zero.

**Fix.** Store each snapshot date and divide by actual elapsed days/365.25; define “year on the portfolio” explicitly.
