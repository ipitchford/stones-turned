# M2 results: did Levelling Up Fund money follow need, and did bidding capacity matter?

Pre-registration `9b8d199`; Amendment 1 `50f517f`; Amendment 2, with the frozen data build and estimator, `5ec1fd7`. The single frozen run is `2ae96fa`, reported in `RESULTS.v1.md` with outputs in `results/m2.v1.json`.

This version applies the **post-results corrections** listed at the end. They follow Sol's adversarial review (`REVIEW_SOL.md`, nine findings, none critical) and the independent re-implementation (`reimpl/`). **No pre-registered primary estimate changed its reading.**

| Item | Location |
|---|---|
| Code | `build.py`, `estimate.py`, `synth_validate.py` |
| Data | `data/m2/panel.csv`, `attribution.csv`, `build_log.txt` |
| Estimates | `results/m2.json`, including a `POST_HOC` block |
| Synthetic validation receipt | `results/synth_validation.json` |

## Data checks
- **Bids:**
  - Round 1: 76 English bids (70 single-council, 5 county, 1 combined authority); 29 non-English bids excluded (10 Welsh, 8 Scottish, 11 Northern Irish).
  - Round 2: 80 English bids (69 single-council, 6 county, 4 combined authority, 1 GLA); 31 non-English bids excluded.
  - No English bid was unmatched. Totals are conserved under both attribution rules: £1,351.4m in round 1 and £1,631.8m in round 2.
- **Categories:**
  - Round 1: the published category equals the rank rule for all 314 councils (sharp).
  - Round 2: 19 councils differ. For all 307 councils present in both rounds, published category = min(round 1 category, round 2 rank-rule category), so round 2 is a hold-harmless fuzzy RD.
- **Population:**
  - Round 1: ONS mid-year estimates for 289 councils; Census 2021 for 18; scaled Census 2011 for 7 abolished Northamptonshire districts.
  - Round 2: mid-year estimates for 292; Census 2021 for 17.
  - Population enters Y2, the pro-rata shares **and** H3's log-population control. A sensitivity restricted to mid-year-estimate councils is reported under H3.
- **Independent checks:**
  - The re-implementation, built from the pre-registration and raw data without seeing the code, reproduces every primary estimate to three decimals.
  - Sol reconstructed every panel value and every coefficient and standard error to numerical precision.

## H1: need gradient (descriptive; +1 = 100 ranks towards greater need; 95% CI)
| Outcome | Round 1 | Round 2 | Pooled (as registered, no round FE) |
|---|---|---|---|
| **Y1 any award (primary)** | **+0.185 [+0.136, +0.234]** | **+0.151 [+0.093, +0.209]** | **+0.170 [+0.139, +0.201]** |
| Y1p (place-specific attribution) | +0.174 [+0.127, +0.221] | +0.234 [+0.188, +0.280] | +0.204 [+0.176, +0.231] |
| Y2 £ per head | +150 [−107, +408] | +26.7 [+18.7, +34.6] | +89 [−40, +219] |
| Y2p £ per head | +150 [−108, +407] | +32.4 [+23.5, +41.3] | +92 [−38, +222] |

**Reading: progressive.**
- A place 100 ranks higher on the need index was 15–23 percentage points more likely to win at least one bid, depending on round and attribution rule. This describes the allocation; it does not identify a cause.
- **Round FE sensitivity:** with a round fixed effect, the pooled Y1 slope is +0.168 [+0.137, +0.200].

Mean outcomes by published category:

| | Round 1 cat 1 / 2 / 3 | Round 2 cat 1 / 2 / 3 |
|---|---|---|
| Y1 any award | 0.52 / 0.24 / 0.10 | 0.61 / 0.53 / 0.31 |
| Y1p (place-specific) | 0.46 / 0.19 / 0.07 | 0.54 / 0.28 / 0.02 |
| Y2 £ per head | 306 / 16.0 / 4.5 | 68.7 / 33.9 / 8.7 |

- **The round 1 Y2 interval is wide because of one council.** The Isles of Scilly (population 2,030, need rank 15) received £48.4m, which is £23,864 per head. The next highest area in either round received £555 per head.
- **Post-hoc check (archived):** excluding the Isles of Scilly, the round 1 Y2 gradient is +£18.7 per head [+12.7, +24.7], and the category 1 mean is £49.8.
- **Round 2 primary attribution:** this rule credits every district in a county with that county's bid. It lifts category 3's Y1 from 0.02 under place-specific attribution to 0.31.

## H2: regression discontinuity at the category 1/2 boundary (causal, under the RD assumptions)
Local linear, triangular kernel, separate slopes on each side, round fixed effect in pooled fits.
- **Z** = being on the more-needy side of the rank cut-off.
- **Round 1:** the ITT is the effect of category 1 status.
- **Round 2 and pooled:** the 2SLS LATE instruments actual category 1 with Z.
- **Standard errors:** HC2 where each council appears once; council-clustered CR1 where councils repeat.

| Specification | n | Y1 reduced form | First stage | Y1 LATE |
|---|---|---|---|---|
| **Pooled, bw 50 (primary)** | 200 | +0.038 [−0.281, +0.357] | 0.81 | **+0.047 [−0.347, +0.440]** |
| Pooled, bw 30 | 120 | −0.092 [−0.514, +0.331] | 0.75 | −0.123 [−0.698, +0.452] |
| Pooled, bw 75 | 300 | +0.062 [−0.196, +0.319] | 0.85 | +0.072 [−0.229, +0.374] |
| Round 1, bw 50 (sharp) | 100 | +0.099 [−0.320, +0.518] | 1.00 | — |
| Round 2, bw 50 | 100 | −0.023 [−0.460, +0.415] | 0.62 | −0.037 [−0.747, +0.673] |
| Category 2/3 boundary, pooled, bw 50 | 200 | +0.009 [−0.222, +0.240] | 0.66 | +0.014 [−0.335, +0.362] |

- **Y2, Y1p and Y2p** also have intervals that include zero in every specification. The primary Y2 LATE is −£21.8 per head [−100.4, +56.8]; the primary Y1p LATE is +0.100 [−0.299, +0.498]. Full listings are in `m2.json`.
- **Reading: no detectable jump** at either boundary. The primary interval is wide: it is consistent with anything from a fall of 0.35 to a rise of 0.44 in the probability of an award. No power calculation was archived, so this is the observed precision, not a minimum detectable effect.
- **What it does not establish:** the RD cannot say whether the H1 gradient comes from the category labels themselves or from factors that rise smoothly with need.

## H3: capacity (descriptive; controls: need rank, log population, round fixed effects)
The reference group for the district (E07) indicator is all non-E07 councils: unitary authorities, metropolitan districts and London boroughs.

| Outcome (pooled) | District (E07) indicator | Log population |
|---|---|---|
| **Y1 any award (primary)** | **−0.062 [−0.130, +0.005]** | +0.022 [−0.028, +0.073] |
| **Y1, single-council bids only (pre-registered sensitivity)** | **−0.094 [−0.149, −0.040]** | +0.022 [−0.014, +0.059] |
| Y1p (place-specific) | −0.090 [−0.150, −0.029] | +0.034 [−0.007, +0.074] |
| Y2 £ per head | −673 [−1616, +269] | −782 [−1845, +281] |

District indicator by round:

| Outcome | Round 1 | Round 2 |
|---|---|---|
| Y1 | +0.007 [−0.141, +0.155] | −0.134 [−0.309, +0.041] |
| Y1, single-council bids only | −0.096 [−0.249, +0.058] | −0.093 [−0.235, +0.049] |
| Y1p | −0.084 [−0.233, +0.065] | −0.095 [−0.239, +0.049] |

- **Post-hoc population sensitivity (archived):** restricting to the 581 council-rounds with ONS mid-year estimates, the district coefficients are:
  - Y1: −0.060 [−0.128, +0.008];
  - single-council Y1: −0.083 [−0.139, −0.027];
  - Y1p: −0.076 [−0.137, −0.016].
- **Reading:**
  - **Primary outcome:** no detectable district difference. The CI includes zero by a narrow margin.
  - **Single-council bids and place-specific attribution:** under the pre-registered sensitivity, which sets county and combined-authority bids aside, district councils were about 8–9 percentage points less likely to win than non-district councils of the same need rank and population. Place-specific attribution gives a similar gap. Every by-round interval includes zero; the pooled estimates exclude it.
  - **Interpretation:** this is consistent with a capacity disadvantage for small two-tier districts. It is not proof, because district and non-district councils also differ in their functions and in what they may bid for.
  - **Size:** council size shows no detectable association with Y1.
- **Y2 and the Isles of Scilly:** Y2 is dominated by the Isles of Scilly. Post-hoc, excluding it, pooled Y2 gives district −£6.0 [−25.9, +13.8] and log population −£22.2 [−41.7, −2.7] per head.

## H4: shares by published category
| | Population share 1 / 2 / 3 | Money share 1 / 2 / 3 | £ per head 1 / 2 / 3 | Bid share 1 / 2 / 3 (post hoc) |
|---|---|---|---|---|
| Round 1 (primary) | 0.33 / 0.34 / 0.33 | 0.71 / 0.22 / 0.07 | 51.9 / 15.6 / 4.8 | 0.66 / 0.25 / 0.09 |
| Round 2 (primary) | 0.38 / 0.33 / 0.29 | 0.60 / 0.33 / 0.08 | 45.0 / 28.4 / 7.6 | 0.62 / 0.33 / 0.06 |
| Round 2 (place-specific) | 0.38 / 0.33 / 0.29 | 0.67 / 0.30 / 0.03 | — | 0.66 / 0.32 / 0.03 |

- **Bid shares were not identified at pre-registration.** The registered "share of awards" did not say how a multi-council bid counts. The post-hoc bid share counts each bid once, split across its councils by the population weights used for Y2.
- **Summary:** category 1 places, with about a third of England's population, received 60–73% of the money and about two-thirds of the bids. Category 3 places received 3–8% of the money.

## What M2 says, for chapter use
In the first two rounds of the Levelling Up Fund in England, money and successful bids went disproportionately to the places the government's own index rated most in need.
- **Need gradient:** strong, and robust to the attribution rule.
- **Category boundary:** crossing it produced no detectable jump in success, but the test is imprecise and does not show that the label had no effect.
- **District councils:** once county and combined-authority bids are set aside, district councils in two-tier areas were less likely to win than other councils of the same need. This is consistent with the NAO's concern about bidding capacity, though not proof of it.
- **Out of scope:** M2 does not test whether the projects add output; outcome data are too early.

## Post-results corrections (2026-12-20, after Sol's review and the re-implementation)
| # | Finding | Action |
|---|---|---|
| 1 | Place-specific mappings were wrong:<br>• East Lancashire is 4 districts, not 5 (Lancashire FBC).<br>• Mid-Staffordshire is East Staffordshire, Cannock Chase and Stafford (Staffordshire BSIP).<br>The re-implementation also showed that the Lincolnshire "A16 Corridor" bid names a road, not a place. | Corrected all three, and added Wealden to Exceat Bridge, which the bid names jointly with Seaford. All Y1p/Y2p results above are regenerated. The pooled Y1p district coefficient moved from −0.119 to −0.090. No reading changed. |
| 2 | H4 "awards" counted recipient councils, not bids. | Renamed it `recipient_councils`. Added bid shares, labelled post hoc. |
| 3 | The pooled H1 model carried a round FE that was not registered. | The registered no-FE model is now primary and the FE model a sensitivity (0.170 against 0.168). |
| 4 | Amendment 2 understated where population matters: H3 uses log population. | Disclosure corrected here. Added the archived mid-year-estimates-only H3 sensitivity; the reading is unchanged. |
| 5 | The wording overstated H1 ("raises", "about 17"), named the wrong comparator ("unitaries") and called the CI width a detection threshold. | Reworded throughout. |
| 6 | Single-round fuzzy 2SLS used CR1 where Amendment 2 says HC2. | Now HC2 for single-round fits: round 2 LATE CI is [−0.747, +0.673]. The result reproduces Sol's independent HC2 exactly. |
| 7 | "Only Welsh bids unmatched" was wrong: 29 non-English bids were excluded in round 1. | Counts are reported, and the build now logs them. |
| 8 | Post-hoc estimates were not archived. | Now generated by `estimate.py` into `m2.json` under `POST_HOC`. |
| 9 | The synthetic validation was not reproducible. | Added `synth_validate.py` (seeds 100–119) and its receipt. It reproduces Amendment 2's table exactly: means 0.299, 0.257, 0.283; round 1 coverage 20/20. |

The frozen v1 results remain in `RESULTS.v1.md` and `results/m2.v1.json` for comparison.
