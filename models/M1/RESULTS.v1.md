# M1 results: did mayoral devolution raise local growth?

Run 2026-12-20 15:05 GMT, as pre-registered: `PREREG.md`, frozen at 14:40 before any data, with Amendments 1–3, each hashed before any outcome was examined.
- **Data:** `data/m1/` (sources and hashes in `SOURCES.md`).
- **Code:** `estimate.py`, `synth_control.py`, `run_all.sh`.
- **Raw outputs:** `results/*.json`.
- **Sample:** 262 English non-London LADs. 72 are treated, in 12 combined authorities (cohorts 2017, 2018, 2019, 2021 and 2024). GVA per hour runs 2006–2024. B = 999 for the bootstrap and for the randomisation inference (RI).

## Primary result: GVA per hour (ONS, smoothed; base g−3)

| Specification | ATT | 95% CI | Pre-registered verdict | RI p | Pre-trend RI p |
|---|---|---|---|---|---|
| **Primary** | **−1.9%** | −3.7% to +0.1% | **Inconclusive:** cannot distinguish zero from an effect of ±2% | 0.11 | 0.59 |
| Primary, full exposure (e ≥ 2) | −2.0% | −4.5% to +0.5% | Inconclusive | | |
| Check 2: treatment from deal year | −1.9% | −3.4% to −0.3% | Negative (CI below 0) | 0.08 | 0.27 |
| Check 3: excluding 2020–21 | −1.5% | −3.4% to +0.6% | Inconclusive | 0.21 | 0.34 |
| Check 4: controls outside London and the South East | −1.6% | −3.6% to +0.2% | Inconclusive | 0.06 | 0.59 |
| Robustness: treatment year g+1 | −1.8% | −4.0% to +0.5% | Inconclusive | 0.13 | 0.55 |

**Event profile** (log points, relative to e = −3):

| e | −8 | −7 | −6 | −5 | −4 | −2* | −1* | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Estimate | −.007 | −.005 | −.000 | +.002 | +.002 | −.005 | −.010 | −.016 | −.015 | −.021 | −.021 | −.027 | −.020 | −.016 | −.017 |

\* e = −2 and −1 are contaminated by the smoothing (Amendment 3) and are not part of the pre-trend test.

**Check 5, synthetic control** (2017 cohort, 64 donor upper-tier areas, mean post gap in log points):

| Combined authority | Post gap | Placebo p |
|---|---|---|
| Cambridgeshire & Peterborough | +0.074 | 0.12 |
| West Midlands | +0.027 | 0.08 |
| Greater Manchester | +0.006 | 0.05 |
| West of England | −0.048 | 0.17 |
| Liverpool City Region | −0.049 | 0.11 |
| Tees Valley | −0.060 | 0.19 |
| **Pooled** | **−0.008** | |

The pre-period fits are near-perfect (pre RMSPE ≤ 0.0012), which with 64 donors and 9 smoothed pre-years points to interpolation and overfitting. Treat these as descriptive.

## Secondary outcomes (base g−1)

| Outcome | ATT | 95% CI | Pre-registered verdict | RI p | Pre-trend RI p |
|---|---|---|---|---|---|
| Employment rate, 16–64 (percentage points) | +0.97 | +0.03 to +1.88 | Positive | 0.04 | 0.99 |
| Enterprise births per 100 active | −0.03 | −0.65 to +0.68 | Inconclusive | 0.96 | 0.12 |

## What the pre-registered rules allow us to say
1. **Productivity.** There is no evidence that mayoral devolution raised GVA per hour in the 1–7 years observed. The primary estimate is inconclusive under the rules: the interval runs from −3.7% to +0.1%, so the data cannot rule out zero or an effect of 2%.
   - Every specification has a negative point estimate (−1.5% to −2.0%). Only the deal-year dating gives an interval wholly below zero, and its randomisation p is 0.08.
   - The data are more consistent with no effect, or a small negative one, than with the gains the 2012 review and the 2024 white paper expected.
   - Smoothing biases these estimates towards zero (the synthetic validation recovered about 90% of a true effect), so it cannot explain the absence of a positive effect.
2. **Employment.** The employment rate rose by about 1 percentage point relative to comparison areas, with an interval of +0.03 to +1.88 and RI p = 0.04. This is one of two secondary outcomes and is close to the significance threshold. Under the pre-registration it cannot rescue the null primary result. It is reported as a finding to test further, not as a confirmed effect.
3. **Business formation.** There is no detectable change.
4. **A hypothesis, not a finding.** Higher employment alongside flat or slightly lower output per hour would fit a composition effect, in which more people work in lower-productivity jobs. This was not tested here. It would need M3's firm-level data.

## Limitations (as pre-registered, plus what the data revealed)
- **Few treated clusters:** 12 combined authorities, with randomisation inference as the guide.
- **Selection into deals.** It is not addressed beyond the pre-trend test, which shows no evidence of differential pre-trends (p = 0.59).
- **Bundled treatment.** A mayor and a deal arrive together.
- **Smoothed outcome series,** at nominal prices with year effects.
- **Short exposure.** At most 7 post years for the 2017 cohort, and 1 for the 2024 cohort.
- **Hand-coded boundary merges** affect the secondary outcomes only. The productivity series was back-cast by the ONS.

## Not yet done
- **An independent re-implementation** from the written specification alone, which plan v2 requires. Planned: a Claude agent given only PREREG.md and the data.
- **Sol's adversarial review** of the design and results.

## Independent re-implementation (2026-12-20)
A separate agent wrote `models/M1/reimpl/`, working only from PREREG.md and the data and without seeing this code or these results.

| Estimate | This run | Re-implementation |
|---|---|---|
| Primary ATT (log) | −0.0190 [−0.0378, +0.0010] | −0.0190 [−0.0391, +0.0015] |
| Full exposure | −0.0205 | −0.0205 [−0.0461, +0.0063] |
| Event time e = 0…7 | — | identical to 3 decimals |
| Employment (pp) | +0.97 [+0.03, +1.88] | +0.99 [+0.10, +1.94] |

**Verdicts:** the primary verdict reproduces: inconclusive. The employment point estimates differ by 0.02 pp, which is not yet explained. The likely cause is the handling of missing APS years or of the ±2% rule's percentage-point scale. It does not change any verdict.

**Ambiguities the re-implementation found in the specification:**
- whether the "simple" ATT is weighted by cohort size (both runs weight it);
- how to treat a cohort missing from a bootstrap draw (dropped and renormalised; the single-cluster 2018 and 2019 cohorts are absent in about 35% of draws);
- the equivalence threshold for employment, which has no ±2% analogue.

All three will be clarified in Amendment 4, which will change nothing in the results above.
