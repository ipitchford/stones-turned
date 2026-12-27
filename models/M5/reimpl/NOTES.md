# M5 independent re-implementation: interpretive choices

Written from `models/M5/PREREG.md` only. `estimate.py`, `results/`, `RESULTS.md` and `REVIEW_SOL.md` were not opened.
Code: `reimpl.py` (numpy, `-I`, OMP_NUM_THREADS=1). Output: `results_reimpl.json`.

## Instructed deviation
1. Isles of Scilly (E06000053) dropped from the comparison set for all outcomes.

## Areas and treatment
2. Wave-1 MCA membership is taken from the ONS LAD23→CAUTH23 lookup (Greater Manchester, Liverpool City Region incl. Halton, West Midlands 7 mets, Tees Valley 5, West of England 3 without North Somerset, Cambridgeshire and Peterborough 6 LADs). Membership of these six did not change 2019-2023, so the 2023 lookup is used as the 2019 membership.
3. Greater London = all E09 codes (32 boroughs + City of London).
4. Later-wave exclusions use the same lookup: North of Tyne (Newcastle, North Tyneside, Northumberland), South Yorkshire (= Sheffield City Region: Barnsley, Doncaster, Rotherham, Sheffield), West Yorkshire (5). The North East CA LADs (Durham, Gateshead, South Tyneside, Sunderland) had no devolved AEB in the period and are comparison units.
5. Comparison units = UTLA21 from the LAD21→UTLA21 lookup, with Dorset+BCP and North+West Northamptonshire merged. Result: 71 comparison areas (152 English UTLAs − 33 London − 33 wave-1 UTLAs − 12 later-wave − Scilly − 2 merges).
6. Abolished LADs mapped by hand: Bournemouth, Poole, Christchurch → BCP; East/North/West Dorset, Purbeck, Weymouth & Portland → Dorset (same merged area either way); Aylesbury Vale, Chiltern, South Bucks, Wycombe → Buckinghamshire; Corby, East Northants, Kettering, Wellingborough → North Northants and Daventry, Northampton, South Northants → West Northants (same merged area); Taunton Deane, West Somerset → Somerset county; Forest Heath, St Edmundsbury, Suffolk Coastal, Waveney → Suffolk county.

## Outcomes and measures
7. Y1 = "Education and training: Total", age "Total"; Y3 = achievements of the same row.
8. Y2 = "Community learning: Total", sum of 19-24 and 25+ rows (the stream has Under 19 rows, so "Total" was not used). P1 = "Apprenticeships: Total", 19-24 + 25+.
9. Population = Σ over the area's LADs of participation × 100,000 / rate from "Further education and skills: Total", age "Total" (this row equals 19-24 + 25+). The same population is used for all four outcomes, including achievements (Y3).
10. Suppressed values coded "low" are set to 0. They affect only a few small 19-24 cells (Community learning 11 rows, Apprenticeships a handful, E&T 19-24 6 rows not used); no "low" appears in any population row used or in Y1 totals.
11. The "z" (Outside of England and unknown) LAD row is not mapped to any area.

## Estimation
12. E1 β computed by OLS with area and year dummies (lstsq); on this balanced panel it equals the 2×2 difference of means, which is used for speed in permutations. Equality is asserted in the code for the observed fit and one permutation fit (|diff| < 1e-10).
13. Permutation pool: the real treated areas are removed; each draw selects 7 of the 71 comparison areas as pseudo-treated, and the model is refit on the 71 comparison areas only. (PREREG says "picks 7 comparison areas ... refits", silent on whether the real treated areas stay in as controls.)
14. Draws: numpy `default_rng(20261221)`, 5,000 draws of `choice(71, 7, replace=False)`; draws not expected to match the original's.
15. p = (1 + #{|β_perm| ≥ |β|}) / 5,001. 95% band = 2.5th and 97.5th percentiles of β_perm. "Minimum detectable effect" reported as max(|2.5th|, |97.5th|) in β and in percent; this is my operationalisation.
16. E2: event study with treated×year dummies for 2016/17, 2017/18, 2019/20, 2020/21, 2021/22 (reference 2018/19), estimated by OLS (asserted equal to the closed form). Pre-trend statistic = mean of the 2016/17 and 2017/18 coefficients; its permutation p uses the same 5,000 draws with the same two-sided formula.
17. E3: Greater London dropped; 6 treated; each permutation draw uses the first 6 of the corresponding 7-area E1 draw (so 6 pseudo-treated from the same 71 comparison areas).
18. E4 (LAD level, clustered SEs) was not requested for this re-implementation and was not run.

## Data checks
19. Totals: primary comparison is Σ over English LAD codes vs the national "Education and training: Total" row; ratios 0.982-0.998 (all within 5%). Including the "z" row gives 1.0001-1.0002.
20. Matching: share of LAD-year rows (all LAD codes incl. "z", E&T Total row) mapping to any area (treated, comparison, excluded or dropped) = 1901/1907 = 99.7%. 1,823 map to treated or comparison areas.
21. Completeness: all 78 analysis areas (7 treated + 71 comparison) have all six years.

## Follow-up checks (`reimpl_extra.py`; run after `reimpl.py`, adds keys to `results_reimpl.json`)
22. E1_fullperm / E3_fullperm: pseudo-treatment drawn over all units in the fitted sample (7 of 78; 6 of 77 with London removed), real treated areas included in the pool. Each block uses a fresh `default_rng(20261221)` and the same 5,000 draws for all four outcomes. β is the closed-form TWFE DiD (equal to OLS on the balanced panel). p = (1 + #{|β_perm| ≥ |β|}) / 5,001. "p95_abs_beta_perm" = 95th percentile of |β_perm|.
23. Y1 leads (2016/17, 2017/18, reference 2018/19): each lead gets its own two-sided permutation p from the same 7-of-78 draws.
24. E4_successor: LAD × year panel. Abolished LADs are summed (counts and implied population) into their 2021 successor LAD: Bournemouth, Poole, Christchurch → BCP E06000058; the five Dorset districts → Dorset E06000059; four Bucks districts → E06000060; Corby, East Northants, Kettering, Wellingborough → North Northants E06000061; Daventry, Northampton, South Northants → West Northants E06000062; Taunton Deane + West Somerset → Somerset West and Taunton E07000246; Forest Heath + St Edmundsbury → West Suffolk E07000245; Suffolk Coastal + Waveney → East Suffolk E07000244.
25. E4 sample filter (positive count and population in all six years) is applied separately for each outcome. In practice no LAD was dropped for any outcome (296 LADs = 309 English LAD21 − 12 later-wave − Scilly). "low" cells remain coded 0, as in E1.
26. E4 clusters = the 78 analysis areas used in E1 (7 treated, 71 comparison UTLA-based areas with the Dorset+BCP and Northants merges). Unweighted OLS with LAD and year FE, computed by two-way demeaning (asserted equal to the full dummy OLS). CR1 variance: meat/bread² × G/(G−1) × (N−1)/(N−K), with N = LAD-years, K = 1 + n_LAD + 5 year dummies.
27. E4 permutation relabels 7 whole areas from all 78 clusters (real treated included), 5,000 draws. A single `default_rng(20261221)` is advanced across Y1, Y2, Y3, P1 in that order, so each outcome gets different draws.
