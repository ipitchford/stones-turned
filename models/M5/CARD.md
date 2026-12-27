M5 asks whether adult participation in further education changed in the first areas to take over the adult education budget (AEB), relative to the rest of England. It is a project model, built and run by the authors of this report, and is not a published source.

Data:
- **Learners:** DfE, *Further education and skills: geography – detailed summary*, 2016/17 to 2021/22 (2021/22 release; sha256 in `data/raw/m5_probe/SHA256SUMS.txt`). Counts are by learner residence at local authority district level.
- **Areas:** ONS 2021 LAD-to-UTLA and 2023 LAD-to-combined-authority lookups.
- **Treated:** the seven areas that administered the AEB from 1 August 2019 (S0066): Cambridgeshire and Peterborough, Greater Manchester, Liverpool City Region, Tees Valley, West Midlands, West of England, and Greater London.
- **Excluded:** later-wave areas (North of Tyne, South Yorkshire, West Yorkshire) and the Isles of Scilly, whose adult apprenticeship counts are suppressed.
- **Comparison:** the 71 remaining English upper-tier areas.
- **Outcomes:**
  - Y1: 19+ education and training participation (primary).
  - Y2: 19+ community learning participation.
  - Y3: 19+ education and training achievements.
  - P1: 19+ apprenticeship participation, which was never devolved (placebo).

  All are log rates per 100,000 population.
- **Scope of the outcome:** DfE's "Education and training" category also covers provision outside the devolved budget, such as advanced-learner-loan courses and national traineeships. The local data carry no funding-source field. M5 therefore measures adult participation in the devolved areas, not the use of the devolved budget as such.

Pre-registered analyses (frozen at commit 4bed0e7, before any outcome was read). E1, the primary analysis, is a two-way fixed-effects difference-in-differences at area level, comparing 2016/17–2018/19 with 2019/20–2021/22, with permutation inference:
- **Y1:** −6.5%.
- **Y2:** +0.8%.
- **Y3:** −5.9%.
- **P1:** −2.4%.

None is distinguishable from zero. The Y1 permutation p, relabelling 7 of the 78 areas, is 0.16 at the registered seed and 0.16–0.18 across seeds. The placebo and the mean pre-period lead did not reject. Further analyses:
- **E2:** event study for Y1. The leads are +0.005 and +0.039; the post-period years are −0.061, −0.058 and −0.038.
- **E3:** London excluded. Y1 is −8.0% (permutation p 0.11); Y2 −0.6%, Y3 −7.7% and P1 −4.7%. None is distinguishable from zero.
- **E4:** 296 successor LADs in 78 clusters. Y1 is −3.8% (CR1 SE 0.037, area permutation p 0.46); Y2 −0.4%, Y3 −3.0% and P1 +3.1%. None is distinguishable from zero.

Checks on the model:
- **Re-implementation:** an independent re-implementation, written from the pre-registration alone, reproduces every E1, E2, E3 and E4 point estimate and the E4 standard errors. Its permutation p-values differ only by Monte Carlo noise.
- **Sol's adversarial review** found:
  - **Critical, 1:** the outcome is not AEB-only.
  - **Major, 3:** the permutation reference set, the treated and comparison units being unlike, and an "MDE" that was not one.
  - **Moderate, 5.**
  - **Minor, 4.**

  v2 (`estimate_v2.py`, `RESULTS.md`) re-describes the outcome, re-does the inference, reports the unit dependence (review M2) and the community-learning pattern descriptively (review N4), and keeps v1 for the record. Moderate finding O5, on the transitional first year, had no response in v2; it was added to the limits below on 2026-12-22. Sol has not reviewed v2.
- **What it cannot show:**
  - M5 cannot rule out an effect in either direction. It has seven treated units and three pre-period years, the post-period contains the COVID-19 pandemic, and it has no destination or quality measures.
  - **Unlike units.** The seven treated units are whole combined authorities and Greater London, and the 71 comparison units are single upper-tier authorities. The permutation test treats them as interchangeable, which cannot be checked, and the estimate depends on the unit: −6.5% when each area counts equally, −3.8% when each district counts equally.
  - **Transitional first year.** From 1 August 2019 the budget was apportioned between the ESFA and the devolved areas (S0066), and Sol's review reports that ESFA's 2019/20 funding rules kept central funding for some learners resident in those areas that year, so the first post-period year may mix devolved and centrally funded provision. M5 is therefore an intention-to-treat comparison of residents of devolved areas, not a measure of full exposure to devolved administration. The year-by-year contrasts are −0.061, −0.058 and −0.038.
  - **Wording:** a claim may say M5 "compared" or "estimates" and must not call the result an effect of the devolved budget.
