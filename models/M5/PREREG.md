# M5 pre-registration: did devolving the adult education budget change adult learning?

Frozen on 2026-12-21, before any participation, achievement or rate value was examined for any area or year. Up to the freeze, the only things examined were:
- column names;
- the geographic levels, years, funding streams, levels and age groups present;
- the count of rows in each combination;
- whether count and rate fields are filled at local authority district (LAD) level (over 99% are);
- the LAD codes present in each year.

Data hashes are in `data/raw/m5_probe/SHA256SUMS.txt`.

## Question
Recommendation 81 of the 2012 review proposed devolving the budget for adult vocational training (19+) to local areas. From 1 August 2019, the adult education budget (AEB) was devolved to six mayoral combined authorities and the Mayor of London. M5 asks whether adult participation in AEB-funded learning changed in those areas, relative to areas where the Department for Education kept the budget.

M5 estimates an average effect for the first wave over three years. It cannot separate the effect of devolution from anything else that changed in those seven areas from 2019/20 onwards.

**Deviation from plan v1.** Plan v1 named destination measures as an outcome. The published data have no destinations at local level, so M5 has none.

## Data
- **D1.** DfE, *Further education and skills*, release for academic year 2021/22: "Further education and skills geography – detailed summary", academic years 2016/17 to 2021/22.
  - **Fields used:** LAD-level participation, achievements and participation rate per 100,000 population, by funding stream ("Education and training", "Community Learning", "Apprenticeships") and age group.
  - **File:** `data/raw/m5_probe/fes2122_detailed/fes_geog_detailed_2016-17_to_2021-22.csv`.
- **Areas:** the ONS lookups for LAD 2023 to combined authority 2023 and LAD 2021 to UTLA 2021, already held in `data/raw/`.

## Treatment
**Treated areas (wave 1, 2019/20):** the source is GOV.UK guidance "Adult education budget (AEB) devolution", corpus S0066. The seven areas are:
- Cambridgeshire and Peterborough;
- Greater Manchester;
- Greater London;
- Liverpool City Region;
- Tees Valley;
- West of England;
- West Midlands.

Each treated area is the set of LADs that were constituent members of that combined authority, or the London boroughs and City of London for Greater London.

**Excluded from all comparisons:** later-wave LADs, which are neither treated nor comparison units:
- North of Tyne (from 2020/21): Newcastle, North Tyneside, Northumberland;
- South Yorkshire (Sheffield City Region) and West Yorkshire (from 2021/22).

**Comparison areas:** every other English upper-tier local authority at 2021 boundaries, with two merges:
- Bournemouth, Christchurch and Poole is merged with Dorset into one area;
- North and West Northamptonshire are merged into one area.

The merges make every area stable from 2016/17 to 2021/22. LADs that were abolished before 2021 are mapped to their successor's area.

**Period:**
- **Pre:** 2016/17, 2017/18, 2018/19.
- **Post:** 2019/20, 2020/21, 2021/22.

## Outcomes
All outcomes are for adults aged 19 and over (age group "Total" in the stream, which has no under-19 rows for "Education and training"; for the other streams it is 19-24 plus 25+).

| Code | Outcome | Role |
|---|---|---|
| Y1 | Participation in "Education and training: Total" (the AEB adult skills strand) | Primary |
| Y2 | Participation in "Community Learning: Total" (the AEB community learning strand) | Secondary |
| Y3 | Achievements in "Education and training: Total" | Secondary |
| P1 | Participation in "Apprenticeships: Total", ages 19-24 plus 25+ | Placebo (never devolved) |

**Measure:** the log of participation (or achievements) per 100,000 population.
- **Area population:** the sum over the area's LADs of participation × 100,000 / rate, using the "Further education and skills: Total" row for the same LAD and year.
- **Area rate:** the area total of the outcome × 100,000 / area population.

## Estimation
**E1 (primary, area level).**
- **Model:** log(rate) for area *a* in year *t* = area effect + year effect + β·D, where D = 1 for treated areas in post years. Estimated by OLS, unweighted.
- **Inference:** permutation.
  - Each draw picks 7 comparison areas as pseudo-treated, refits the model and records β; there are 5,000 draws, seed 20261221.
  - The two-sided p-value is (1 + count of |β_perm| ≥ |β|) / 5,001.
  - The 95% band of the permutation distribution gives the minimum effect the design can detect.

**E2 (event study).** The same model, with separate treated × year terms for every year except 2018/19.
- **Reported:** the two pre-period coefficients (2016/17 and 2017/18).
- **Pre-trend test:** the mean of those two, with its own permutation p-value from the same draws.

**E3 (London excluded).** E1 is repeated without Greater London, with 6 treated areas and 6 pseudo-treated per draw. London is a large share of the treated population, and its course through COVID-19 may have differed.

**E4 (LAD level).** E1 is repeated at LAD level, with LAD and year effects. Standard errors are clustered by area, and the permutation reassigns whole areas.

## Decision rules
**Data checks** (positive control), applied before any β is read:
- **Totals:** for every year, the sum over LADs of Y1 participation must be within 5% of the national row.
- **Matching:** at least 95% of LAD-year rows must map to an area.
- **Completeness:** every area must have all six years.

If a check fails, the failure is reported and the affected outcome is not interpreted.

**Classification:** for Y1, Y2 and Y3, the E1 result is:
- **"increase"** if β > 0 and p < 0.05;
- **"decrease"** if β < 0 and p < 0.05;
- **"not distinguishable from zero"** otherwise, with the minimum detectable effect stated.

**Caveats that change the reading:**
- **Placebo:** if P1 has p < 0.05, every result is reported as "possibly confounded by area-specific shocks".
- **Pre-trend:** if the E2 pre-trend p-value is below 0.10, the Y1 result is reported as "pre-trends present".

**Effect sizes:** stated as percentage changes, 100 × (exp(β) − 1).

## Not in M5
- **Later waves:** the 2020/21 and 2021/22 waves have too few areas and post years, so they are described only.
- **Later years:** years after 2021/22 come from releases with changed definitions, and the 2024/25 renaming to the adult skills fund breaks the series. They are not confirmatory.
- **Spending:** AEB spending by area is not used.

## Reporting
- **Deviations:** any departure from this plan is reported as a deviation.
- **Post-hoc analyses:** these are labelled post hoc.
- **Checks:** an independent re-implementation from this document alone, and an adversarial review by Sol, follow the run.
