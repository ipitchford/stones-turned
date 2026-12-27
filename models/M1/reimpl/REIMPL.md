# Independent re-implementation of M1 (from PREREG.md + Amendments 1-3 and data/m1 only)

Code: `reimpl.py` (run: `OMP_NUM_THREADS=1 python -I reimpl.py`); output `run.log`, `primary.csv`, `employment.csv`.
Sample: 262 LADs (Scilly dropped); 72 treated in 12 clusters (CA names in treatment.csv); cohorts 2017:37, 2018:4, 2019:3, 2021:5, 2024:23 LADs; 190 never-treated. Bootstrap B=499, seed 20261220.

## Primary: log GVA per hour (2006-2024, base g-3)
- Simple ATT (group-size weighted, all t>=g): -0.0190, 95% CI [-0.0391, 0.0015] (boot SE 0.0101)
- Full-exposure ATT (e>=2): -0.0205, 95% CI [-0.0461, 0.0063] (SE 0.0128)
- Event time (coef; 95% pct CI):
  e=-8 -0.0068 [-0.0225,0.0052]; -7 -0.0045 [-0.0142,0.0064]; -6 -0.0003 [-0.0081,0.0092]; -5 0.0022 [-0.0030,0.0070]; -4 0.0023 [-0.0018,0.0051]; -3 base (0);
  -2 -0.0053 [-0.0125,0.0016]; -1 -0.0098 [-0.0221,0.0035];
  0 -0.0162 [-0.0296,-0.0010]; 1 -0.0146 [-0.0314,0.0021]; 2 -0.0209 [-0.0427,0.0026]; 3 -0.0212 [-0.0483,0.0059]; 4 -0.0273 [-0.0531,0.0006]; 5 -0.0199 [-0.0473,0.0084]; 6 -0.0157 [-0.0455,0.0132]; 7 -0.0171 [-0.0492,0.0150]
- Decision rule: CI includes 0 and extends beyond -2% (lower end -3.9%), so "inconclusive". (Primary is attenuated towards zero by smoothing, per Amendment 3.)

## Secondary: employment rate 16-64, percentage points (2004-2025, base g-1)
- Simple ATT: +0.992 pp, 95% CI [0.101, 1.944] (SE 0.463). Full exposure (e>=2): +1.232 [0.055, 2.432].
- Event time pre-trend coefficients e=-8..-2 all within +-0.26 except e=-8 (+0.20), -3 (+0.18); all CIs include 0.
- No ±2% rule is applicable (units are pp, not log points); the CI excludes 0, so "positive" under the rule as worded.

## Choices made
1. Control set for (g,t): units with G > max(t, base) excluding cohort g (never-treated plus not-yet-treated); same base-year rule used for pre-periods (universal base, so all e use the single base g-3 / g-1).
2. "Simple": CS definition, weights = cohort size over all (g,t) with t>=g; the number of post periods therefore differs by cohort, giving cohort 2017 (37 LADs, up to 8 post years) dominant weight. Event-time aggregates weight cohorts by size among those observed at that e (the composition changes with e).
3. Bootstrap: 12 treated clusters (ca_name; North of Tyne and North East separate because LADs are listed once under first treatment; East Midlands, York & N Yorks, North East are separate 2024 clusters) resampled with replacement, plus 190 never-treated LADs each resampled as own cluster; resampled units enter as integer weights, cohort sizes re-computed in each draw; percentile 95% interval (not normal-approx).
4. Last data year: GVA 2024, employment 2025. No LAD has treatment year after those, so no reclassification; the 2024 cohort contributes only e=0 (primary) or e=0,1 (employment).
5. Log of nominal GVA/hr, no deflation (year effects absorb). Employment in levels (pp).
6. Treatment year taken as `treatment_year` column (election in May => that calendar year).
7. Randomisation inference, pre-trend test and other checks not computed (not requested).

## Ambiguities / possible issues in the spec
- "Simple average over all post-treatment group-times" is not stated to be group-size-weighted (CS default is); I used CS weights as the task said.
- Base g-3 for pre-period e=-2,-1 coefficients: reported as spec says, but e=-1 of -0.0098 and e=-2 -0.0053 show a pre-drift consistent with smoothing leakage (as Amendment 3 predicts); the full pre-window e=-8..-4 is flat.
- Bootstrap handling of a cohort absent from a draw (e.g. 2018 with 1 cluster, or whole 2024 cohort) is unspecified; I drop it and renormalise weights. With 12 treated clusters, the percentile CI is coarse and the 2018/2019 cohorts (1 cluster each) are often missing in about 37% of draws.
- The 2024 cohort (23 LADs, 32% of treated) enters only with e=0 under primary, and its e=0 is mechanically based on a 5-year smoothed value; it also uses only not-yet-/never-treated controls with the base at 2021.
- Controls for the 2024 cohort include 2017-2021 LADs? No: those are already treated at 2024 (G<=2024), so excluded; only never-treated serve. Spec text "not-yet-treated (the 2024 cohort...)" is consistent.
- Amendment 3 item 1 says employment keeps base g-1 but gives no smoothing caveat; fine.
- Employment ATT is in pp, so the +-2% decision rule does not transfer; the spec says "same rules" without giving a pp threshold.
