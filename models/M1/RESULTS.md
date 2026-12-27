# M1 results: did mayoral devolution raise local growth?

Run 2026-12-20 15:05 GMT. Revised 2026-12-20 after Sol's adversarial review (`REVIEW_SOL.md`; disposition at the end). The first version is kept as `RESULTS.v1.md`.
- **Specification:** `PREREG.md` with Amendments 1–3.
- **Data:** `data/m1/` (provenance in `SOURCES.md`).
- **Code:** `estimate.py`, `synth_control.py`, `run_all.sh`. **Raw outputs:** `results/*.json`.
- **Sample:** 262 English non-London LADs. 72 are treated, in 12 combined authorities (cohorts 2017, 2018, 2019, 2021 and 2024). GVA per hour runs 2006–2024. B = 999.

**Status of the pre-registration.** The chronology rests on local SHA-256 files and file timestamps in a repository with no commits, so it is not externally auditable.
- **What can be checked:** each amendment hash reproduces a prefix of the current `PREREG.md`. `PREREG.amend3.sha256` (14:59) reproduces the text up to Amendment 3 item 5. `amend3b` (15:03) adds only item 6, the synthetic validation table.
- **Timing:** Amendment 3 was written after the data were assembled and before any estimation (15:05). It is a post-data-acquisition, pre-estimation amendment.
- **Effect on the result:** Sol reran the original base (g−1) and the verdict was unchanged (−1.5%, CI −3.4% to +0.2%).

## Primary result: GVA per hour (ONS, temporally smoothed)

**The aggregation is under-specified in the pre-registration.** "The simple average over all post-treatment group-times" admits three readings, and they do not agree:

| Aggregation | ATT | 95% CI | Rule outcome |
|---|---|---|---|
| Each (g,t) weighted by cohort size (as run; Callaway–Sant'Anna "simple") | −1.9% | −3.7% to +0.1% | Inconclusive |
| Equal weight for every (g,t) | −0.9% | −3.0% to +0.6%† | Inconclusive |
| Cohort average, then weighted by cohort size | −2.0% | −3.7% to −0.1%† | Negative |

† Interval first reported by Sol. It was reproduced exactly here by `sens_unsmoothed.py primary` (999 draws, same seed).

No single verdict can be called *the* pre-registered one.
- **All three agree on two things:** every point estimate is negative, and every upper bound is below +1%. **The data rule out a productivity gain of 2% or more under every reading.**
- **What they cannot settle:** whether there is a small negative effect.

Cohort means (log points): 2017 −0.023; 2018 −0.024; 2019 −0.000; 2021 +0.039; 2024 −0.033. The 2024 cohort has a single post year (e = 0), and under any five-year smoother that year still carries mostly pre-treatment values.

**Specification checks** (cohort-size-weighted aggregation):

| Specification | ATT | 95% CI |
|---|---|---|
| Treatment from deal year | −1.9% | −3.4% to −0.3% |
| Excluding 2020–21* | −1.5% | −3.4% to +0.6% |
| Controls outside London and the South East | −1.6% | −3.6% to +0.2% |
| Treatment year g+1 | −1.8% | −4.0% to +0.5% |
| Assumed-centred-filter sensitivity, e ≥ 2 | −2.0% | −4.5% to +0.5% |

\* This check also drops the entire 2024 cohort, because its g−3 base (2021) is removed.

**Event profile** (log points, relative to e = −3): −.007, −.005, −.000, +.002, +.002 for e = −8…−4; −.005 and −.010 for e = −2 and −1 (smoothing-contaminated); and −.016, −.015, −.021, −.021, −.027, −.020, −.016, −.017 for e = 0…7. Pre-period estimates are within ±0.007.

**Placebo diagnostics, not p-values.**
- **The procedure:** the code assigns the observed treatment timings to never-treated upper-tier areas, with no size matching (`ri_p_two_sided`, `pretrend_ri_p` in the JSON).
- **Why it is not randomisation inference:** devolution deals were negotiated, not randomly assigned, so there is no assignment mechanism to randomise over.
- **What it shows:** the primary ATT sits at the 11th percentile of the placebo distribution, and the pre-period max-|estimate| at the 59th.

**Synthetic control (2017 cohort)** is descriptive only. Its pre-period fits are near-perfect (RMSPE ≤ 0.0012 on smoothed data with 64 donors), which suggests interpolation. Gaps by authority range from +0.074 (Cambridgeshire & Peterborough) to −0.060 (Tees Valley), with a pooled −0.008.

## Sensitivity: unsmoothed productivity (Amendment 4, post-results)

This analysis was prompted by Sol's finding 4. The design was hashed at 15:36, before the data were downloaded, and is not confirmatory. ONS publishes LAD productivity smoothed only, so two unsmoothed routes are used (`data/m1/scripts/build_unsmoothed.py`, `sens_unsmoothed.py`):
- **S1:** LAD balanced GVA at current prices ÷ (ONS weekly hours × 52), with 262 LADs.
- **S2:** ONS unsmoothed GVA per hour (Table A4) for 120 English ITL3 areas outside London. 43 are treated. Every area lies wholly inside or wholly outside a combined authority, so none was dropped.

Both use base g−1 and keep the same 12 treated clusters.

| Aggregation | Smoothed LAD (primary, g−3) | S1 unsmoothed LAD | S2 unsmoothed ITL3 |
|---|---|---|---|
| Cohort-size-weighted (g,t) | −1.9% [−3.7, +0.1] | **−2.6% [−5.0, −0.4]** | **−2.8% [−5.1, −0.3]** |
| Equal (g,t) | −0.9% [−3.0, +0.6] | −0.8% [−3.8, +0.7] | −1.0% [−3.9, +0.5] |
| Cohort mean, then size-weighted | **−2.0% [−3.7, −0.1]** | **−1.8% [−4.0, −0.1]** | −2.1% [−4.3, +0.1] |

Bold marks intervals wholly below zero. All nine intervals exclude a +2% gain.

**Event profiles (log points).**
- **S1:** e = −8…−2 are +.009, −.008, +.004, +.010, +.006, +.008 and −.006; e = 0…7 are −.015, −.022, −.037, −.022, −.051, −.022, −.017 and −.031.
- **S2:** e = −8…−2 are −.004, −.009, +.002, +.003, −.006, .000 and −.008; e = 0…7 are −.016, −.019, −.039, −.026, −.047, −.029, −.020 and −.037.
- **Pattern:** in both, the pre-periods are flat within ±0.01, and every post-period is negative.

**Reading.**
- **Direction:** the unsmoothed series agree on the direction and are, if anything, more negative than the smoothed one, as smoothing would predict.
- **Robustness:** 4 of the 6 unsmoothed estimates have intervals wholly below zero. The equal-(g,t) reading never does, because it weights the single-year 2024 cohort and the positive 2021 cohort as heavily as the eight-year 2017 cohort.
- **Status:** this is a post-results sensitivity. It strengthens confidence that **mayoral devolution did not raise productivity** in the period observed, and makes a small negative effect (about 1–3%) the most likely reading. It does not turn that into a confirmatory finding.

## Secondary outcomes (base g−1)

No equivalence threshold was pre-specified for the secondary outcomes. Only the sign rule applies.

| Outcome | ATT | 95% CI | Sign rule |
|---|---|---|---|
| Employment rate, 16–64 (pp) | +0.97 | +0.03 to +1.88 | Positive |
| Enterprise births per 100 active | −0.03 | −0.65 to +0.68 | CI includes zero |

## What can be said
1. **Productivity.** In the 1–7 years observed, mayoral devolution did not raise GVA per hour by 2% or more; every aggregation and specification excludes that. Whether there was a small negative effect depends on an aggregation choice the pre-registration did not fix. Two of the three readings are inconclusive, and one is negative.
2. **Smoothing.** The ONS publishes LAD productivity only as a five-year weighted average with unstated weights; its unsmoothed estimates are published at ITL3. Two unsmoothed sensitivities (above) give the same direction and a somewhat larger magnitude, so smoothing does not explain the result.
3. **Employment.** The employment rate rose about 1 percentage point relative to comparison areas, with a 95% CI excluding zero. This is a secondary outcome, so it is a finding to test further, not a confirmed effect.
4. **Business formation.** No detectable change.
5. **A hypothesis, not a finding.** More employment with flat or lower output per hour fits a composition effect, more people in lower-productivity work. It is untested here and needs M3's firm-level data.

## Limitations
- **Inference:** 12 treated clusters; inference relies on the cluster bootstrap, and the placebo exercise is a diagnostic only.
- **Design:** selection into deals; bundled treatment (a mayor and a deal together); short exposure.
- **Outcome measure:** smoothed, nominal outcome.
- **Data handling:** hand-coded boundary merges, which affect the secondary outcomes only; enterprise-birth revision breaks.
- **Dates:** deal dates mix announcement and signing definitions (see `SOURCES.md`).

## Independent re-implementation (partial)
A separate agent worked from PREREG.md and the data only, without this code or these results (`reimpl/`, B = 499).

| Estimate | This run | Re-implementation |
|---|---|---|
| Primary ATT (log) | −0.0190 [−0.0378, +0.0010] | −0.0190 [−0.0391, +0.0015] |
| Full exposure | −0.0205 | −0.0205 [−0.0461, +0.0063] |
| Event time e = 0…7 | — | identical to 3 decimals |
| Employment (pp) | +0.97 [+0.03, +1.88] | +0.99 [+0.10, +1.94] |

It reproduces the point estimates, the event profile and the employment sign. The 0.02 pp employment difference is unexplained. It did not cover the placebo diagnostics, the specification checks or the synthetic control.

## Disposition of Sol's review (gpt-5.6-sol via Codex, 2026-12-20)

| # | Finding | Checked | Disposition |
|---|---|---|---|
| 1 | Pre-registration chronology not auditable | Yes; the 3→3b diff is only the validation table | Accepted; status stated above |
| 2 | Aggregation under-specified; one reading is negative | Reproduced −0.00874 and −0.02060 | Accepted; all three reported, no unique verdict |
| 3 | The "RI" is not valid randomisation inference | Yes | Accepted; relabelled as a placebo diagnostic |
| 4 | Smoothing claims overstated; unsmoothed series unresolved | Yes; all four LAD workbook tables are smoothed | Accepted; claims softened; two unsmoothed sensitivities run (Amendment 4) |
| 5 | No secondary equivalence threshold | Yes | Accepted; sign rule only |
| 6 | COVID check drops the 2024 cohort | Reproduced | Accepted; disclosed |
| 7 | Asymmetric CI described symmetrically; result called "null" | Yes | Accepted; the +2% exclusion is now stated |
| 8 | Deal-date definitions mixed | Yes | Accepted; flagged; column rename pending |
| 9 | Re-implementation partial; stale "not done" section | Yes | Accepted; corrected |
