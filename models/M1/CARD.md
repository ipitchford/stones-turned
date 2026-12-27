M1 asks whether mayoral devolution raised local productivity in England. It is a project model, built and run by the authors of this report, and is not a published source.

Design:
- **Method:** staggered difference-in-differences (Callaway–Sant'Anna), pre-registered.
- **Units:** 262 English local authority districts (LADs) outside London.
- **Treated:** 72 LADs in 12 mayoral combined authorities, which took effect in 2017, 2018, 2019, 2021 and 2024.
- **Comparison:** never-treated LADs.
- **Inference:** a cluster bootstrap with 999 draws, clustered by upper-tier area. There are only 12 treated clusters, so the intervals are approximate.

Primary outcome:
- **Measure:** ONS GVA per hour worked, from 2006 to 2024. ONS publishes this at LAD level only as a smoothed, five-year weighted series.
- **Base year:** effects are measured against the year three years before treatment, because smoothing contaminates the two years immediately before it.
- **Units:** effects are stored in log points. The text reports them as percentages, using 100 × (exp(x) − 1).
- **Pre-registered reading:** an effect counts as a gain only if its 95% interval lies above zero. The pre-registration also fixed +2% as the smallest gain of interest.

Aggregation: the pre-registration did not fix how group-time effects are averaged, so all three readings are reported. None of them is "the" pre-registered result.

| Reading | Effect | 95% interval | Verdict |
|---|---|---|---|
| cohort_size_weighted_gt (as run) | −1.9% | −3.7% to +0.1% | inconclusive |
| equal_gt | −0.9% | −3.0% to +0.6% | inconclusive |
| cohort_mean_then_size | −2.0% | −3.7% to −0.1% | negative |

All three intervals exclude a gain of +2% or more.

Unsmoothed sensitivities: these were added after the results and are not confirmatory. Both use the year before treatment as the base.
- **S1:** LAD GVA divided by hours, for 262 LADs.
- **S2:** ONS unsmoothed GVA per hour, for 120 ITL3 areas.

In both, the cohort-size-weighted reading is about −2.6% to −2.8%, with intervals wholly below zero. All nine intervals across the three specifications exclude +2%.

Secondary outcomes: no threshold was pre-registered for these, so only the sign rule applies. Both are measured against the year before treatment.
- **Employment rate, ages 16–64:** +0.97 percentage points (95% interval +0.03 to +1.88).
- **Enterprise births per 100 active firms:** −0.03 (interval −0.65 to +0.68). This is no detectable change.

Checks on the model:
- **Re-implementation:** an independent re-implementation reproduced the point estimates.
- **Review:** Sol's adversarial review found 9 issues. All were accepted and are disclosed in `RESULTS.md`.
- **Pre-registration:** its chronology rests on local hashes from before the repository was committed, so it is not externally auditable.

What M1 does not show:
- **Inference:** M1 does not establish causation beyond what the difference-in-differences assumptions allow. Areas chose to sign deals, so treatment was not random.
- **Mechanism:** a mayor and a deal arrived together, so their effects cannot be separated.
- **Time span:** exposure is short, from 1 to 7 years.
- **Outcome definition:** the outcome is nominal GVA per hour, and nothing about wellbeing or distribution is measured.
- **Wording:** a claim may say M1 "estimates" or "finds no evidence of a gain of 2% or more". It may not say devolution "reduced" productivity without stating the aggregation and the interval.
