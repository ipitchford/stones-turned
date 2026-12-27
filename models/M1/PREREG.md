# M1 pre-registration: did mayoral devolution raise local growth?

Frozen 2026-12-20 14:40 GMT, before any outcome data were downloaded or examined. Its SHA-256 is recorded in `models/M1/PREREG.sha256`. Any later change goes in a dated amendment at the end, with the reason, and the original text stays.

## Question
This is T1, the thesis at the centre of the 2012 review: "locally designed policy raises growth". Did areas that gained a directly elected combined-authority mayor, with the powers and funding of a devolution deal, grow faster than comparable areas that did not?

## Units and treatment
- **Unit:** the English lower-tier local authority district (LAD), on the boundaries of a single vintage, back-cast by the data publisher. London boroughs are excluded, because London has had a mayor since 2000.
- **Treatment:** a LAD is treated from the first financial year that begins after the first mayoral election of a combined authority it belongs to. Cohorts:
  - 2017–18: the May 2017 elections (Greater Manchester, Liverpool City Region, West Midlands, West of England, Cambridgeshire & Peterborough, Tees Valley);
  - 2018: Sheffield City Region;
  - 2019: North of Tyne;
  - 2021: West Yorkshire;
  - 2024: East Midlands, York & North Yorkshire, North East.
  Exact dates and membership are taken from the establishment orders and election records in `data/m1/treatment.csv`.
- **Outcomes are annual,** so the treatment year is the first calendar year with at least 6 months of mayoral tenure. For the May 2017 cohort that is 2017.
- **Controls:** never-treated LADs, plus not-yet-treated LADs (the 2024 cohort is not yet treated before 2024).

## Outcomes
- **Primary:** log nominal GVA per hour worked (ONS subregional productivity, LAD level). Year effects absorb the common price level.
- **Secondary:**
  - employment rate, ages 16–64 (Annual Population Survey);
  - enterprise birth rate, as births per 100 active enterprises (ONS Business Demography).

## Estimator
- **Main estimator:** Callaway–Sant'Anna group-time ATTs, using unconditional parallel trends, the never-treated plus not-yet-treated comparison, and a base period of the year before treatment.
- **Aggregation:** the simple average over all post-treatment group-times (primary), plus an event-time profile.
- **Inference:** a cluster bootstrap with 999 draws. Treated LADs are clustered by combined authority, and each control LAD is its own cluster.
- Because there are so few treated clusters (11 combined authorities), randomisation inference is also reported. It reassigns treatment, with its timing, to 11 groups of contiguous never-treated LADs of similar size, 999 times.

## Pre-specified checks
1. **Pre-trends:** event-time coefficients for t = −8 to −1. Under parallel trends they are jointly zero; a joint test with p < 0.05 is reported as a warning about the design.
2. **Anticipation:** re-estimate with treatment dated from the year the devolution deal was signed.
3. **COVID:** re-estimate excluding 2020 and 2021.
4. **Comparison group:** restrict the controls to LADs in the North, the Midlands, the South West and the East of England (excluding the South East), whose pre-2014 productivity is closer to the treated areas.
5. **Synthetic control,** one per combined authority, for the 2017 cohort, on the primary outcome. Its donor pool is the never-treated LADs aggregated to their upper-tier authority.

## Decision rules (fixed now)
- **Smallest effect of interest:** ±2% on GVA per hour.
- **Positive effect:** the 95% CI of the primary ATT lies wholly above 0.
- **Negative effect:** the 95% CI lies wholly below 0.
- **Null:** if the CI includes 0 and lies wholly within ±2%, report "no effect as large as 2%". If it includes 0 and extends beyond ±2%, report "inconclusive: the data cannot distinguish a zero effect from an effect of ±2%".
- The report's wording follows these rules exactly, whatever the result.
- Secondary outcomes are reported with the same rules. They cannot rescue a null primary result.

## Known weaknesses (stated in advance)
- **Selection.** Areas selected into deals, and the deals were negotiated, so unconditional parallel trends may fail. The pre-trend test and the restricted comparison group address this only in part.
- **Few clusters.** There are 11 treated combined authorities, so inference is fragile, and randomisation inference is the safer guide.
- **Bundled treatment.** "Mayor plus deal" arrives together, so the design cannot separate the mayor from the money.
- **Short horizon.** At most 6–7 post years for the 2017 cohort, and almost none for 2024.
- **Productivity measurement.** Hours worked at LAD level come from survey data and are noisy.

## Amendment 1 (2026-12-20, before any outcome data were examined): implementation details
- **"Contiguous groups of never-treated LADs" in the randomisation inference** is operationalised as upper-tier authority areas (counties and unitaries). These are contiguous by construction, and an adjacency file is not needed. Each permutation draws as many never-treated upper-tier areas as there are treated combined authorities, without replacement, and gives them the treated cohorts' timings at random. The draw is restricted to areas with at least 2 LADs where possible, to resemble combined authorities.
- **Bootstrap clusters** are resampled with replacement and stratified: ever-treated combined authorities in one stratum, never-treated LADs in the other.
- **Event time.** The pre-trend test is a Wald test of e = −8…−2. e = −1 is the base and is zero by construction. The covariance comes from the bootstrap.
- **Number of treated clusters.** The pre-registration said 11. The true number is however many combined authorities `data/m1/treatment.csv` lists after merges, such as North of Tyne into North East in 2024. Each LAD's first treatment year governs. The decision rules do not change.
- **LADs whose combined authority acquires a mayor after the last year of outcome data** count as never-treated for estimation.

## Amendment 2 (2026-12-20, before any outcome data were examined): pre-trend test
The bootstrap Wald test from Amendment 1 failed its synthetic size check. On null panels with 6 treated clusters it rejected 8 times in 8, with a mean statistic of about 40 against an expected 7. The bootstrap covariance of the seven pre-period estimates is nearly singular, with an eigenvalue ratio of about 0.002–0.02, because they share a base year. A max-|t| bootstrap version also over-rejected, 3 times in 6.

**Replacement.** The pre-trend test is now randomisation inference on max over e = −8…−2 of |event-time estimate|, using the same placebo assignments as the main RI (Amendment 1).

**Synthetic check (`size_check.py`, 12 panels per row, B = 99):**

| Panel | Bootstrap CI covers truth | RI ATT p < .05 | RI pre-trend p < .05 |
|---|---|---|---|
| Null | 11/12 | 0/12 | 0/12 |
| True effect +5% | 11/12 | 12/12 | 0/12 |
| Treated pre-trend drift of 1%/yr | 0/12 | 12/12 | 12/12 |

The Wald statistic is still computed, but it is labelled unreliable and not used. The decision rules are unchanged.

## Amendment 3 (2026-12-20, before any outcome data were examined): data realities
1. **Smoothed productivity.** At LAD level the ONS publishes GVA per hour only as a temporally smoothed 5-year weighted moving average. The weights are not stated in the workbook. A centred window would carry post-treatment values into years g−2 and g−1. For the primary outcome, therefore:
   - the base period is g−3;
   - e = −2 and −1 are reported but excluded from the pre-trend test, whose window becomes e = −8…−4;
   - a secondary aggregate, the full-exposure ATT, averages e ≥ 2 only.
   - The secondary outcomes (employment, enterprise births) are unsmoothed and keep base g−1.
   - Smoothing biases the primary ATT towards zero. This is stated with every primary result.
2. **Treatment year.** The calendar-year rule (the first calendar year with at least 6 months of tenure) governs. "First financial year after the election" in the Units section is superseded. A robustness run uses g+1.
3. **Deal year** (anticipation check) is the year of the first government announcement of an agreement, including in-principle or minded-to deals. North of Tyne is corrected to 2017.
4. **Enterprise births** are available from 2009 only, with release breaks at 2013/14 and 2019/20. The birth rate is computed within each year's release, so the breaks partly cancel. This is a stated limitation of a secondary outcome.
5. **The Isles of Scilly** are dropped, because there are no productivity or APS data for them.
6. **Synthetic validation of item 1** (`smooth_check.py`, a centred (1,2,3,2,1)/9 smoother, 6 panels per row, B = 99):

   | Panel | Base | Mean ATT | Full exposure | Pre-trend false flags | RI p < .05 |
   |---|---|---|---|---|---|
   | Null | g−1 | 0.001 | | 0/6 | 0/6 |
   | Null | g−3 | −0.002 | | 0/6 | 0/6 |
   | True +5% | g−1 | 0.031 | | 5/6 (false) | |
   | True +5% | g−3 | 0.045 | 0.049 | 0/6 | 6/6 |

   The g−3 base removes the false pre-trend and most of the attenuation. The bootstrap CI for the simple ATT still under-covers a true effect (2/6), because the early post years are attenuated. The full-exposure ATT is therefore reported alongside it.

## Amendment 4 (2026-12-20, after Sol's review and the published M1 results; before any unsmoothed data were downloaded)
This is a **post-results sensitivity analysis**, prompted by Sol's finding 4. It is not confirmatory. The LAD productivity release is published smoothed only. The ONS states that unsmoothed current-price estimates exist only at ITL3 and above.

**S1. Unsmoothed LAD productivity**, built by us.
- **Outcome:** log(LAD balanced GVA, current prices, £m, from the ONS "Regional gross value added (balanced) by industry: local authorities by ITL1 region", all-industry total) − log(annual hours = weekly hours from the productivity workbook × 52).
- **Panel:** the same panel, LADs and treatment as the primary analysis. Where the GVA release uses older LAD codes, the same aggregation as `SOURCES.md` is applied.
- **Base:** g−1, because the series is not smoothed.
- **Caveat:** the hours series is itself survey-based and volatile, and whether ONS smooths it is unknown.

**S2. ITL3 unsmoothed GVA per hour**, from Table A2 of the ONS ITL2/ITL3 workbook.
- **Units:** English ITL3 areas outside London. An ITL3 area is treated in year g if at least 50% of its 2023 LAD population lies in a combined authority whose treatment year is g. Mixed areas below 50% are dropped.
- **Clusters:** treated ITL3 areas cluster by combined authority.
- **Base:** g−1.

**Rules for both.**
- **Estimator, controls and bootstrap:** the same as the primary analysis.
- **Aggregations:** report all three (finding 2): cohort-size-weighted (g,t), equal (g,t), and cohort mean then size-weighted.
- **Inference:** report the CI and the sign rule only. There is no placebo "RI" (finding 3).
- **If the data are unavailable:** if a dataset cannot be obtained or does not cover 2009–2023, say so and do not substitute.
