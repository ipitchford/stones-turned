# M2 pre-registration: does competitive funding follow need or bidding capacity?

Frozen by git commit on 2026-12-20, before any award data were joined to the need index or tabulated against it.

## Why M2 changed from plan v1
Plan v1 posed M2 as "does funding fragmentation cost output?", using a council-by-year index of pots and bids. That cannot be built from official data, for two reasons:
- **No counts by council.** No official source counts bids or funding pots by council. The NAO (HC 191, 2023) and the MHCLG fund register give national counts only; a search on 2026-12-20 is logged in `scratch/m2_sources.md`.
- **Outcomes too early.** Levelling Up Fund (LUF) awards were made between October 2021 and November 2023. The NAO reports slow spending, and local outcome data end in 2024. Output effects cannot yet be measured.

M2 therefore tests the premise of the competitive model directly: **did competitively allocated growth money go where need was greatest, and did a council's capacity to bid matter?** This bears on the 2012 review, which praised competition for raising project quality (S0001), and on the NAO's later findings on bidding costs (S0007, S0015).

## Disclosure of prior exposure
- **What was seen beforehand:** the source-finding agent printed the column headers and two sample rows of each LUF successful-bids list, which include council names and bid values. The coordinator saw the layout of the prioritisation model and the category cut-offs (below).
- **What was not done:** no award data have been joined to need scores or tabulated by category, rank, tier or size.
- **Prior knowledge:** published commentary (NAO HC 191; the LUF round 2 thematic analysis, S0021) describes the aggregate allocation by category. The coordinator has not read those passages for this purpose; they are being labelled in parallel by other agents.

## Data
| Item | Source (in `data/raw/m2_probe/`, hashes in `SHA256SUMS.txt`) |
|---|---|
| R1 need score, England rank and category | `luf_r1_prioritisation_model.xlsx`, sheet `England_index-categories` (317 LAs on 2020 codes; ranks 1–314) |
| R1 published category | `luf_r1_priority_category.xlsx` |
| R1 awards | `luf_r1_successful_bids.ods` (announced October 2021) |
| R2 need score, rank and category | `luf_r2_prioritisation_model_v02.xlsx`, sheet `England_index-categories_R2` (312 LAs on 2021 codes; ranks 1–309) |
| R2 published category | `luf_r2_priority_category.xlsx` |
| R2 awards | `luf_r2_successful_bids.ods` (announced January 2023) |
| Population | ONS mid-year estimates (Nomis NM_2002_1): 2020 for R1 and 2021 for R2, on the matching LA codes |

Category cut-offs (England ranks; rank 1 = greatest need):
- **R1:** category 1 = 1–93, category 2 = 94–201, category 3 = 202–314.
- **R2:** category 1 = 1–100, category 2 = 101–198, category 3 = 199–309.

Round 3 (November 2023) is excluded, because no list of its awards by council was found.

**Unit:** an English lower-tier or unitary local authority (including London) in each round. Wales and Scotland are excluded.

## Outcomes
- **Y1 (primary):** 1 if the council's area received at least one successful bid in that round.
- **Y2 (secondary):** £ awarded to the area in that round, per head of population.

**Attribution of bids to areas.** A bid goes to the council named in "Local Authority Name / Area" (R1) or identified by the lead applicant's legal name (R2).
- **Single council:** a bid naming one lower-tier or unitary council goes to that council.
- **Upper-tier or multi-council bids:** a bid naming a county council, a combined authority or several councils sets Y1 = 1 for every constituent lower-tier council, and its value is shared across them by population for Y2.
- **Non-council lead applicants:** these are mapped to the council area named in the bid. If none can be identified, the bid is listed and excluded, and the count is reported.

## Hypotheses and estimands
**H1, need gradient** (all councils, each round, plus pooled):
- **Model:** OLS of Y on the national need rank, rescaled so that +1 = 100 ranks *towards greater need*, with HC2 robust standard errors.
- **Also reported:** mean Y1 and Y2 by category.
- **Reading:** the allocation is *progressive* if the 95% CI for the slope lies above 0, *regressive* if below 0, and otherwise *no detectable gradient*.

**H2, discontinuity at the category 1/2 boundary.** Category 1 status brought, in R1, £125k of capacity funding to prepare bids, and in both rounds a place-based priority in assessment (S0019, S0020). H2 estimates the combined effect of category 1 status on Y1 and Y2.
- **Primary estimate:** pooled across R1 and R2, with rank centred on each round's boundary (93.5; 100.5).
  - Local linear regression with separate slopes on each side and a round fixed effect.
  - Triangular kernel, bandwidth 50 ranks; HC2 standard errors clustered by council.
- **Robustness:** bandwidths of 30 and 75; each round separately; the category 2/3 boundary (201.5; 198.5) as a secondary cut-off.
- **Validation:** the design is valid only if the published category equals the category implied by rank. Mismatches are reported, and if there are any the estimate becomes fuzzy RD, with the rank cut-off as the instrument.
- **Power caveat, stated in advance:** about 100 councils fall within the primary bandwidth each round, so only large jumps (≥ 0.2 in award probability) are detectable.
- **Reading:** sign rule on the 95% CI.

**H3, capacity** (all councils, each round, plus pooled):
- **Model:** OLS of Y1 and Y2 on (a) a district-council indicator (E07, the lower tier in two-tier areas) and (b) log population. Controls: need rank (linear) and round fixed effects. HC2 standard errors clustered by council.
- **Sensitivity:** H3 is repeated excluding all upper-tier or multi-council bids. County bids can reach district areas without district capacity, so this sensitivity is required.
- **Reading:** sign rule on each 95% CI. District councils winning less than unitaries of equal need, or larger councils winning more per head, would be consistent with capacity mattering. Neither proves it: tier and size also differ in what they may bid for.

**H4, descriptive:** the share of LUF money and of awards going to category 1, against category 1's share of population, for each round.

## Inference and reporting
- **Inference:** HC2 standard errors with normal 95% CIs; no equivalence thresholds; Y1 is primary.
- **Specification-curve listing:** all estimates for each hypothesis are listed, not only the primary one.
- **Not causal:** H1, H3 and H4 are descriptions of an allocation, not causal effects.
- **The causal estimate:** H2 is causal for the effect of category status on award, provided the RD assumptions hold. The density of councils is a fixed ranking, so manipulation of the running variable is implausible, and it is not tested.

## Analysis order
1. Build the data: attribution rules and the category validation.
2. Run all hypotheses once.
3. Report in `models/M2/RESULTS.md`.
4. Get an independent re-implementation from this document and the data.
5. Get Sol's adversarial review.

Any change after step 1 is a dated amendment, committed before any estimate is computed.

## Amendment 1 (2026-12-20, during data assembly; no estimate has been computed and no award has been tabulated against need)
1. **Upper-tier bids.** Reading the award lists showed that most upper-tier bids name a single place: for example, Kent County Council's "Dover Access Improvements" and Gloucestershire's "Gloucester Docks". The pre-registered rule credits every district in the county, which misstates where the money goes.
   - **The primary rule stays as registered.**
   - **A sensitivity outcome is added (Y1p, Y2p):** a bid whose name identifies a place is credited to the council(s) containing that place; bids with no identifiable place keep the primary rule.
   - **The mapping is listed in `data/m2/attribution.csv`**, written before any estimate is run.
2. **Round 2 large bids** marked "*" (provisionally selected, subject to business case review) count as awards, as the official list presents them.
3. **City of London** has no separate need score if the index merges it. Any council present in the award list but absent from the index is listed and dropped.

## Amendment 2 (2026-12-20, after data assembly and before any estimate on real outcomes)
1. **Round 2 assignment is hold-harmless.** The published round 2 category equals min(round 1 category, round 2 rank-rule category) for all 307 councils matched across rounds. Round 2 is therefore a fuzzy RD at its rank cut-off, handled as pre-registered: the rank-rule indicator instruments the actual category. Round 1 is sharp: the published category matches the rank rule for all 314 councils.
2. **Standard errors.** In single-round models each council appears once, so HC2 is used as registered. In pooled models councils repeat, and statsmodels offers no cluster-robust HC2, so CR1 (cluster-robust with the small-sample correction) is used. The fuzzy 2SLS uses a hand-coded CR1 sandwich on the 2SLS residuals.
3. **Population.** ONS mid-year estimates on matching boundaries, as registered, where Nomis still serves them. Nomis now returns blanks for districts abolished since 2020, so the fallbacks are:
   - Census 2021 usual residents on 2022 districts: 18 councils in round 1 and 17 in round 2;
   - for the 7 round 1 Northamptonshire districts, Census 2011 scaled to the successor unitary's Census 2021 total.

   Sources are recorded in `pop_source`. Population affects only Y2 and the pro-rata shares.
4. **Synthetic validation** (planted effect 0.30, noise sd 0.15, 20 seeds, bandwidth 50):

   | Estimate | Mean | SD | Notes |
   |---|---|---|---|
   | Round 1 sharp RD | 0.299 | 0.059 | 95% CI covered the truth in 20/20 runs |
   | Round 2 fuzzy LATE | 0.257 | 0.105 | |
   | Pooled fuzzy LATE | 0.283 | 0.056 | |

   The H1 slope measures the total gradient, category steps included, which is how it is reported.
