# Adversarial review of M1

Scope: `PREREG.md` through Amendment 3, `RESULTS.md`, `estimate.py`, `synth_control.py`, `reimpl/REIMPL.md`, `data/m1/SOURCES.md`, `panel.csv`, and `treatment.csv`. Read-only checks used `python3 -I`. Severity reflects the risk to the registered verdict or to the claimed evidential status.

## Critical

### 1. The artifacts do not establish that Amendments 1–3 were fixed before outcomes were seen

**What is wrong.** `RESULTS.md` says that all three amendments were hashed before any outcome was examined, but these are local, untrusted hash files in a repository with no commits. A hash proves content identity, not when the content existed. The original hash and the Amendment 1 and 2 hashes do match successive prefixes of the present `PREREG.md`, which supports append-only drafting through Amendment 2. Amendment 3 is different: `PREREG.amend3.sha256` does not match the current file, `PREREG.amend3b.sha256` does, and the intermediate Amendment 3 text has not been preserved. The available artifacts therefore cannot prove what changed between 3 and 3b or exclude access to the outcomes before those choices were made.

**Evidence.** The assurance is at `PREREG.md:3`, `PREREG.md:54`, `PREREG.md:61`, `PREREG.md:76`, and `RESULTS.md:3`. A filesystem/hash check found: raw GVA was present at 14:41, APS at 14:42, business-demography files at 14:43–14:44, and `panel.csv` at 14:56–14:57; the Amendment 3 hash was created at 14:59 and Amendment 3b/current `PREREG.md` at 15:03. The result files followed at 15:05–15:07. `git status --short` showed every study artifact untracked and `git log` reported no commits. Prefix SHA-256 checks reproduced `PREREG.sha256`, `PREREG.amend1.sha256`, and `PREREG.amend2.sha256`; only the current full document reproduced `PREREG.amend3b.sha256`. This does not show that outcomes were in fact viewed; it shows that the claimed pre-outcome chronology is not auditable. Amendment 3 is consequential because it changes the primary base and creates the “full-exposure” estimand (`PREREG.md:77-82`).

**Could it change a verdict?** Potentially, because Amendment 3 changes the primary estimator. In this dataset, a read-only B=999 rerun with the originally registered g-1 base gave ATT -0.01525, 95% CI [-0.03482, 0.00243], still **inconclusive**; thus this particular change did not flip the observed primary verdict.

**Fix.** Describe Amendment 3 as post-data-acquisition and pre-estimation unless an independently timestamped record can prove more. Preserve every exact version, including 3 and 3b, in an externally timestamped registry or signed append-only history. Have an independent analyst rerun the frozen original and every amendment-defined estimator, and report them side by side.

## Major

### 2. The primary aggregation weights were not registered, and defensible readings change the estimate and can change the verdict

**What is wrong.** The registration specifies “the simple average over all post-treatment group-times” but gives no formula (`PREREG.md:28`). The code weights every `(g,t)` ATT by the number of LADs in cohort g (`estimate.py:70-76`). This also weights a cohort once for every observed post period, so the 37-LAD 2017 cohort receives eight sets of weight while the 23-LAD 2024 cohort receives one. The weighting choice was disclosed only after estimation (`RESULTS.md:21-24`) and copied by the reimplementation (`reimpl/REIMPL.md:20-23`). Calling it a Callaway–Sant'Anna “simple” aggregation does not cure the registration ambiguity: the written phrase also naturally admits equal group-time weights, while another common target first averages within cohort and then weights cohort averages by cohort size.

**Evidence.** A read-only reconstruction found:

- implemented weighting: -0.01896, 95% CI [-0.03784, 0.00095] (inconclusive);
- equal weight for every post-treatment `(g,t)`: -0.00874, bootstrap 95% CI [-0.03073, 0.00606] (inconclusive);
- equal weight over post periods within each cohort, then cohort-size weighting: -0.02060, bootstrap 95% CI [-0.03776, -0.00108] (negative).

The same 999 cluster-resampling draws and seed were used for the two alternative intervals. Cohort mean ATTs ranged from +0.0388 for 2021 to -0.0326 for 2024, so the weighting is substantively important.

**Could it change a verdict?** Yes. The cohort-average-then-size-weighted reading produces a CI wholly below zero, changing the primary verdict from inconclusive to negative. Equal group-time weighting changes the point estimate by more than one percentage point but remains inconclusive.

**Fix.** Treat the primary aggregate as under-specified, not uniquely pre-registered. State the exact weighting formula and target population prospectively in any new registration. For this study, report all three aggregates and do not label one of their differing verdicts as the uniquely pre-registered verdict.

### 3. The reported “randomisation inference” is an unmatched placebo exercise, not valid design-based randomisation inference

**What is wrong.** The code removes all actually treated LADs, selects upper-tier areas only from the never-treated controls, and assigns the observed treatment timings to those placebo areas (`estimate.py:102-120`). It never permutes the observed assignment over a stated eligible assignment universe containing the actual treated groups. There is no known random assignment mechanism here—the deals were selected and negotiated—so the resulting rank is not a design-based randomisation p-value. The `+1` Monte Carlo correction at `estimate.py:161-164` cannot make that reference distribution exact. In addition, the original registration required contiguous groups “of similar size” (`PREREG.md:30`), but Amendment 1 and the code reduce this to drawing uniformly from upper-tier areas with at least two LADs (`PREREG.md:54-56`; `estimate.py:107-114`), with no size matching.

**Evidence.** The actual treated-cluster LAD counts are `[2,3,3,4,4,5,5,6,6,7,10,17]`. The eligible placebo pool produced by the code has 18 areas with sizes `[5,5,5,5,6,6,7,7,7,7,8,8,10,11,11,12,12,12]`; it cannot resemble the five treated clusters of size 2–4 or the size-17 East Midlands cluster. `RESULTS.md:13-18`, `RESULTS.md:46-47`, and `RESULTS.md:59-60` nevertheless report the quantities as RI p-values and say RI is the guide.

**Could it change a verdict?** It does not mechanically change the bootstrap-CI primary verdict, but it can change every RI-based inference. That matters most for the employment result at p=0.044 and for the deal-year check at p=0.08. Neither should be treated as crossing or narrowly missing an inferential threshold on the present reference distribution.

**Fix.** Relabel the current calculation as an unmatched in-space placebo diagnostic and do not interpret it as a valid p-value. A replacement must predefine an exchangeable eligible universe, include the observed assignment, match or block on cluster size and relevant geography, preserve timing multiplicities, and justify the assignment mechanism. If no credible assignment mechanism exists, omit randomisation p-values and use appropriately qualified few-cluster inference/sensitivity analysis.

### 4. The smoothing correction and “full-exposure” label rest on an unverified filter, and the results overstate what the synthetic check proves

**What is wrong.** The only documented fact is that ONS uses a weighted five-year moving average; the weights and alignment are unknown (`SOURCES.md:28`). Amendment 3 correctly uses conditional language for a *centred* window, but then treats g-3 as the correct base, calls e>=2 “full exposure,” and states categorically that smoothing biases the ATT toward zero (`PREREG.md:77-82`). Those conclusions depend on the filter. With a trailing five-year filter, e=2 is not fully exposed; with other weights or dynamic effects, the direction and magnitude of bias need not match the claimed 10% attenuation. There is also an unresolved source contradiction: the archived workbook's `Contents!A29` says both smoothed and unsmoothed current-price estimates are provided, while `SOURCES.md:28` says only the smoothed LAD series is published; the workbook in the archive contains only the smoothed A1/A3 sheets. The missing/elsewhere/erroneous unsmoothed statement was not resolved.

**Evidence.** `smooth_check.py:1-16` assumes a centred `(1,2,3,2,1)/9` filter, a constant +5% step, six panels per row, and B=99. `PREREG.md:87-96` generalises that small synthetic exercise, and `RESULTS.md:53` turns it into “recovered about 90% of a true effect” and claims smoothing cannot explain the absence of a positive effect. The 2024 cohort supplies 23 of 72 treated LADs but only e=0, whose five-year smoothed value necessarily has material pre-treatment content under any ordinary backward or centred five-year average. The read-only g-1 rerun remained inconclusive, but that does not validate the unknown filter or recover an unsmoothed estimand.

**Could it change a verdict?** The checked g-1 sensitivity did not change the current primary verdict. An actual unsmoothed series, a different filter alignment, or removal of contaminated e=0/e=1 observations could change the estimate and interval. The present defect already changes the strength of the narrative conclusion even if the formal verdict remains inconclusive.

**Fix.** Obtain the ONS filter definition or written confirmation, and locate or definitively rule out the workbook's referenced unsmoothed estimates. Until then, rename e>=2 as an assumed-centred-filter sensitivity, remove the categorical “toward zero” and “90% recovered” claims, and report sensitivities across plausible centred and trailing filters, including exclusion of the 2024 e=0 cohort.

## Moderate

### 5. There is no registered equivalence threshold for either secondary outcome, but the code manufactures “pre-registered verdicts” by setting the threshold to zero

**What is wrong.** The +/-2% smallest effect of interest is defined specifically for GVA (`PREREG.md:39-43`), after which the document says secondary outcomes use the same rules (`PREREG.md:45`) without defining whether 2 means percentage points, outcome units, or a relative percentage. The code resolves this after the fact by passing `sesoi=0.0` for both secondary outcomes (`estimate.py:176-179`). Consequently, any secondary CI containing zero is forced to “inconclusive”; a secondary “no effect as large as 2%” verdict is impossible. The reimplementation itself acknowledges the missing employment threshold (`reimpl/REIMPL.md:35-36`).

**Evidence.** `RESULTS.md:44-47` labels the birth result “Pre-registered verdict: Inconclusive,” although no such secondary threshold was registered. Its CI is [-0.65, 0.68] births per 100 active enterprises: it would satisfy a +/-2-outcome-unit equivalence rule, but not necessarily a +/-2%-relative rule. Employment is positive under the sign rule because its CI excludes zero, so its sign verdict does not depend on the missing equivalence threshold.

**Could it change a verdict?** Yes for business formation, depending on the prospectively chosen scale; no for the primary verdict and no for the employment sign verdict.

**Fix.** Replace the business-formation “pre-registered verdict” with “no equivalence threshold pre-specified” and report its estimate and CI without an equivalence verdict. Pre-register outcome-specific thresholds and scales before any future secondary analysis.

### 6. The COVID check silently removes the entire 2024 cohort, so it is not merely the registered exclusion of 2020–21 observations

**What is wrong.** `prepare()` deletes 2020 and 2021 (`estimate.py:29-30`). For primary GVA, Amendment 3 makes 2021 the base for the 2024 cohort. `att_gt()` skips a cohort when its base is absent (`estimate.py:49-52`), so all 23 LADs in the 2024 cohort disappear from every group-time ATT in the COVID check. `RESULTS.md:16` describes only “excluding 2020–21” and does not disclose the cohort loss.

**Evidence.** A read-only cohort enumeration found post-treatment group-times for cohorts 2017, 2018, 2019, 2021, and 2024 in the primary run, but only 2017, 2018, 2019, and 2021 in the COVID run. The main estimator still reports `n_treated_lads` from the prepared dataframe (`estimate.py:153-155`), not from contributing group-times, so its metadata does not expose this loss.

**Could it change a verdict?** It can change the COVID robustness estimate and interval by changing both periods and treated composition. The reported COVID check remains inconclusive, so it does not flip the observed primary verdict here.

**Fix.** Report the contributing cohorts and LADs for every specification. Either define a prospective alternative uncontaminated base for the 2024 cohort, or explicitly redefine this check as excluding both 2020–21 and cohorts whose registered base is unavailable.

### 7. The prose understates what the asymmetric primary interval rules out and then calls an inconclusive primary result “null”

**What is wrong.** The primary CI is approximately [-3.7%, +0.1%]. It does not distinguish zero from a negative effect exceeding 2%, but it *does* rule out a +2% effect. `RESULTS.md:13` and `RESULTS.md:50` use the symmetric phrase “cannot distinguish zero from an effect of +/-2%,” which falsely suggests that +2% remains compatible with the interval. `RESULTS.md:54` then says the employment result cannot rescue “the null primary result,” although the registered primary verdict is inconclusive, not null. The registration's stock wording at `PREREG.md:43-44` created the first problem, but following registered wording does not make the resulting substantive statement accurate.

**Evidence.** Compare `RESULTS.md:13`, `RESULTS.md:49-54` with the decision categories at `PREREG.md:39-45`. The upper endpoint is about +0.1%, far below +2%; the lower endpoint passes -2%.

**Could it change a verdict?** It does not change the formal label “inconclusive,” but it materially changes interpretation: the analysis is inconclusive about a meaningful negative effect, while a meaningful positive effect of the registered size is excluded by the bootstrap interval.

**Fix.** Say: “The registered symmetric rule classifies the result as inconclusive because the interval includes zero and effects below -2%; the same interval rules out a +2% productivity gain.” Replace “null primary result” with “inconclusive primary result.”

## Minor

### 8. Treatment years and membership reproduce, but the claimed primary-source support is incomplete and the anticipation-date field mixes definitions

**What is wrong.** The treatment table calls its field `deal_signed_date`, while Amendment 3 defines treatment for the anticipation check as the first government announcement, including in-principle or “minded-to” announcements (`PREREG.md:83-84`). `SOURCES.md:59-65` documents publication dates, remembered signing dates, a Budget announcement, and later web checks under the same field. Those are not one event definition. Separately, the registration says exact dates come from establishment orders and election records (`PREREG.md:16`), but `SOURCES.md:55` says the SIs establish scheduled dates and the polls' occurrence was not independently checked against election results.

**Evidence.** Read-only checks found no duplicate treatment LADs, no treatment LAD absent from the panel, and no membership mismatch against the archived December 2023/May 2024 ONS CA lookups after the documented Barnsley/Sheffield recodes and first-treatment treatment of North of Tyne. The archived SIs reproduced the scheduled election years, including Sheffield's move to 2018. Thus no factual membership or treatment-year error was found; the error is the stronger source claim and the mixed anticipation-date semantics.

**Could it change a verdict?** Not on the checked year-level data unless one of the unsupported event years is wrong. It could change the anticipation check if a consistent announcement/agreement/signing definition moves a CA across a calendar year.

**Fix.** Rename the column to the actual event definition, archive one primary government source for each event, and archive official election-result evidence that each scheduled first poll occurred. Keep signing, announcement, publication, and legal-establishment dates in separate columns.

### 9. The “independent re-implementation” is partial, and `RESULTS.md` contains a stale contradiction about whether it exists

**What is wrong.** `RESULTS.md:66-68` says an independent reimplementation is not yet done, while `RESULTS.md:70-80` says it is done. The reimplementation uses B=499 rather than the registered B=999 and explicitly did not compute randomisation inference, the pre-trend test, other checks, or synthetic control (`reimpl/REIMPL.md:3-4`, `reimpl/REIMPL.md:27`). It independently reproduces the main point estimates and approximate bootstrap intervals, not the whole registered study.

**Evidence.** The scope and omissions are stated in `reimpl/REIMPL.md:3-4` and `reimpl/REIMPL.md:20-27`; compare the broader presentation at `RESULTS.md:70-80` and the unresolved 0.02 pp employment difference at `RESULTS.md:78-80`.

**Could it change a verdict?** The partial reimplementation reproduces the primary inconclusive verdict and employment sign verdict. It provides no independent check on the RI-based claims, the pre-trend warning, the registered robustness checks, or synthetic-control output.

**Fix.** Remove the stale “not yet done” section, label the existing work a partial independent reimplementation, use B=999, resolve the employment discrepancy, and independently implement the remaining registered components before claiming full reproduction.

## Overall judgement

The amended code largely follows its stated treatment, control, and base-period mechanics, and no treatment-membership error was found.
The formal primary result remains inconclusive in the original-base rerun, but the aggregation ambiguity can change that verdict.
The study is not auditable as genuinely pre-registered, and its reported RI p-values are not valid design-based randomisation inference.
Hold the directional conclusions until aggregation, smoothing provenance, and secondary decision rules are resolved.
