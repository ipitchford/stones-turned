# M2 results: did Levelling Up Fund money follow need, and did bidding capacity matter?

Run once on 2026-12-20, after the pre-registration (commit `9b8d199`), Amendment 1 (`50f517f`) and Amendment 2 (`5ec1fd7`, which also froze the data build and the estimator).

| Item | Location |
|---|---|
| Code | `models/M2/build.py`, `models/M2/estimate.py` |
| Data | `data/m2/panel.csv`, `data/m2/attribution.csv`, `data/m2/build_log.txt` |
| Full estimates | `models/M2/results/m2.json` |

Status: **not yet independently re-implemented or reviewed by Sol** (analysis-order steps 4 and 5).

## Data checks
- **Bids.**
  - Round 1: 76 English bids attributed (70 single-council, 5 county, 1 combined authority).
  - Round 2: 80 English bids (69 single-council, 6 county, 4 combined authority, 1 GLA).
  - No English bid was unmatched. The only unmatched bids are the Welsh round 1 bids, which are out of scope.
- **Categories.**
  - Round 1: the published category equals the rank rule for all 314 councils (sharp RD).
  - Round 2: 19 councils differ from the rank rule. All 307 councils present in both rounds have published category = min(round 1 category, round 2 rank-rule category), so round 2 is a hold-harmless fuzzy RD (Amendment 2).
- **Population.**
  - Round 1: ONS mid-year estimates for 289 councils; Census 2021 for 18; scaled Census 2011 for 7 abolished Northamptonshire districts.
  - Round 2: mid-year estimates for 292 councils; Census 2021 for 17.

## H1: need gradient (+1 = 100 ranks towards greater need; 95% CI)
| Outcome | Round 1 | Round 2 | Pooled |
|---|---|---|---|
| **Y1 any award (primary)** | **+0.185 [+0.136, +0.234]** | **+0.151 [+0.093, +0.209]** | **+0.168 [+0.137, +0.200]** |
| Y1p (place-specific attribution) | +0.167 [+0.120, +0.214] | +0.224 [+0.177, +0.272] | +0.195 [+0.168, +0.222] |
| Y2 £ per head | +150 [−107, +408] | +26.7 [+18.7, +34.6] | +90 [−41, +221] |
| Y2p £ per head | +150 [−107, +408] | +31.0 [+22.0, +39.9] | +92 [−39, +223] |

**Reading: progressive.** Moving 100 places up the need ranking raises the probability of winning at least one bid by about 17 percentage points in each round and under both attribution rules.

Mean outcomes by published category:

| | Round 1 cat 1 / 2 / 3 | Round 2 cat 1 / 2 / 3 |
|---|---|---|
| Y1 any award | 0.52 / 0.24 / 0.10 | 0.61 / 0.53 / 0.31 |
| Y1p (place-specific) | 0.44 / 0.17 / 0.06 | 0.53 / 0.27 / 0.03 |
| Y2 £ per head | 306 / 16.0 / 4.5 | 68.7 / 33.9 / 8.7 |

- **The round 1 Y2 interval is wide because of one council.** The Isles of Scilly (population 2,030, need rank 15) received £48.4m, which is £23,864 per head; the next highest area in either round received £555 per head.
- **Post-hoc check (not pre-registered):** excluding the Isles of Scilly, the round 1 Y2 gradient is +£18.7 per head [+12.7, +24.7], and the category 1 mean falls to £49.8.
- **Round 2 primary attribution:** this rule credits every district in a county with a county bid. It lifts category 3's Y1 from 0.03 (place-specific) to 0.31, which is why Amendment 1's sensitivity matters.

## H2: regression discontinuity at the category 1/2 boundary
Local linear, triangular kernel. Z = being on the more-needy side of the rank cut-off. In round 1, ITT = effect of category 1 status. In round 2 and pooled, the 2SLS LATE instruments actual category 1 with Z.

| Specification | n | Y1 reduced form | First stage | Y1 LATE |
|---|---|---|---|---|
| **Pooled, bw 50 (primary)** | 200 | +0.038 [−0.281, +0.357] | 0.81 | **+0.047 [−0.347, +0.440]** |
| Pooled, bw 30 | 120 | −0.092 [−0.514, +0.331] | 0.75 | −0.123 [−0.698, +0.452] |
| Pooled, bw 75 | 300 | +0.062 [−0.196, +0.319] | 0.85 | +0.072 [−0.229, +0.374] |
| Round 1, bw 50 (sharp) | 100 | +0.099 [−0.320, +0.518] | 1.00 | — |
| Round 2, bw 50 | 100 | −0.023 [−0.460, +0.415] | 0.62 | −0.037 [−0.734, +0.660] |
| Category 2/3 boundary, pooled, bw 50 | 200 | +0.009 [−0.222, +0.240] | 0.66 | +0.014 [−0.335, +0.362] |

- **Y2 shows the same pattern.** Every interval includes zero: the primary LATE is −£21.8 per head [−100.4, +56.8]. Full listings, including Y1p and Y2p, are in `m2.json`.
- **Reading: no detectable jump** at either boundary. As stated in advance, the design detects only large jumps: the primary interval is ±0.39 wide. It cannot rule out an effect of category 1 status as large as +0.44, but it does rule out a jump bigger than that. The H1 gradient is therefore not shown to come from the category labels themselves. It is consistent with need-related factors that rise smoothly with rank, but the RD has too little power to separate the two.

## H3: capacity (controls: need rank, round fixed effects)
| Outcome | District (E07) indicator, pooled | Log population, pooled |
|---|---|---|
| **Y1 any award** | **−0.062 [−0.130, +0.005]** | +0.022 [−0.028, +0.073] |
| Y1p (place-specific) | −0.119 [−0.178, −0.060] | +0.022 [−0.019, +0.064] |
| **Y1, single-council bids only (pre-registered sensitivity)** | **−0.094 [−0.149, −0.040]** | +0.022 [−0.014, +0.059] |
| Y2 £ per head | −673 [−1616, +269] | −782 [−1845, +281] |

- **By round** (district indicator on Y1):

  | Outcome | Round 1 | Round 2 |
  |---|---|---|
  | Y1 | +0.007 [−0.141, +0.155] | −0.134 [−0.309, +0.041] |
  | Y1, single-council bids only | −0.096 [−0.249, +0.058] | −0.093 [−0.235, +0.049] |
  | Y1p | −0.124 [−0.266, +0.017] | −0.112 [−0.259, +0.035] |

  Every by-round interval includes zero. The pooled single-council and place-specific estimates exclude it.
- **Reading:**
  - Under the primary outcome, no detectable district effect: the CI includes zero by a narrow margin.
  - Under the pre-registered sensitivity that drops county and combined-authority bids, district councils were about 9 percentage points less likely to win than unitary or metropolitan councils of the same need rank and population. Under place-specific attribution the gap is about 12 points.
  - This is consistent with a capacity disadvantage for small two-tier districts. It is not proof, because districts and unitaries also differ in what they are responsible for and may bid for.
  - Council size (log population) shows no detectable effect on Y1.
- **Y2 is dominated by the Isles of Scilly** (a unitary with a tiny population). Post-hoc, excluding it, pooled Y2: district −£6.0 [−25.9, +13.8]; log population −£22.2 [−41.7, −2.7] per head.

## H4: shares by published category
| | Population share 1 / 2 / 3 | Money share 1 / 2 / 3 | £ per head 1 / 2 / 3 |
|---|---|---|---|
| Round 1 (primary) | 0.33 / 0.34 / 0.33 | 0.71 / 0.22 / 0.07 | 51.9 / 15.6 / 4.8 |
| Round 2 (primary) | 0.38 / 0.33 / 0.29 | 0.60 / 0.33 / 0.08 | 45.0 / 28.4 / 7.6 |
| Round 2 (place-specific) | 0.38 / 0.33 / 0.29 | 0.66 / 0.31 / 0.03 | 49.9 / 26.8 / 2.9 |

Category 1 places, with about a third of the population, received 60–73% of the money. Category 3 places received 3–8%.

## What M2 says, in one paragraph (for chapter use after review)
The Levelling Up Fund's money went disproportionately to the places its own index rated most in need.
- **Strength of the gradient:** it is strong and robust to attribution rules.
- **The category boundary:** crossing it produced no detectable jump in success, but the test can only detect jumps above about 0.4, so this does not show the category label had no effect.
- **District councils:** small two-tier districts were less likely to win than unitary councils of equal need once county bids are set aside, which is consistent with the NAO's concern about bidding capacity.
- **What M2 does not test:** whether the projects add output; outcome data are too early.

## Deviations and caveats
- **Isles of Scilly sensitivity:** post-hoc, labelled as such above. The pre-registered numbers are reported unchanged.
- **The 2/3 boundary in round 2** is also affected by hold-harmless (first stage 0.66). It is reported as registered.
- **Round 3 is excluded,** as registered.
