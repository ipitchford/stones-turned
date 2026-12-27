# M13 blind-replication results

This report rebuilds the model from `SPEC.md` and the two files in `data/`. It uses 200,000 independent Monte Carlo draws with seed 20261223. Unless stated otherwise, amounts are GBP billion per year. The 5th–95th percentiles are model-distribution intervals; probability confidence intervals measure Monte Carlo error only.

## Input-derived quantities

UK GDP in 2024 is **GBP 2858.866bn**, reconstructed across 361 local authorities from population × GDP per head.

| Council group | Councils | Homes |
|---|---:|---:|
| No plan | 4 | 299,462 |
| Older plan (before 23 Dec 2021) | 196 | 16,417,073 |
| Current plan (on/after 23 Dec 2021) | 85 | — |
| No plan or older plan, combined | 200 | 16,716,535 |

## Primary model: independent uniform delivery shares

| Line | 5th percentile | Median | 95th percentile | Median as % of UK GDP |
|---|---:|---:|---:|---:|
| P1 | -1.062 | 1.245 | 3.548 | 0.044% |
| P2 | 0.992 | 3.701 | 6.410 | 0.129% |
| P3 | 0.193 | 1.969 | 4.585 | 0.069% |
| P4 | 0.080 | 0.794 | 1.507 | 0.028% |
| P5 | 0.336 | 3.361 | 6.364 | 0.118% |
| **Total P1–P5** | **5.910** | **11.184** | **16.533** | **0.391%** |
| **P1 + P2** | **1.401** | **4.939** | **8.493** | **0.173%** |

P3–P5 contribute **55.83%** of the mean P1–P5 total (95% Monte Carlo CI 55.76%–55.89%).

## Fixed-share sensitivity cases

| Scenario and line | 5th percentile | Median | 95th percentile | Median as % of UK GDP |
|---|---:|---:|---:|---:|
| Every P3–P5 share = 0.1: P3 | 0.258 | 0.420 | 0.582 | 0.015% |
| Every P3–P5 share = 0.1: P4 | 0.158 | 0.158 | 0.158 | 0.006% |
| Every P3–P5 share = 0.1: P5 | 0.670 | 0.670 | 0.670 | 0.023% |
| **Every P3–P5 share = 0.1: Total P1–P5** | **2.639** | **6.190** | **9.750** | **0.217%** |
| Every P3–P5 share = 0.5: P3 | 1.290 | 2.101 | 2.909 | 0.073% |
| Every P3–P5 share = 0.5: P4 | 0.792 | 0.792 | 0.792 | 0.028% |
| Every P3–P5 share = 0.5: P5 | 3.350 | 3.350 | 3.350 | 0.117% |
| **Every P3–P5 share = 0.5: Total P1–P5** | **7.529** | **11.189** | **14.843** | **0.391%** |

P1 and P2 do not depend on delivery shares, so their fixed-share rows would duplicate the primary table.

## A-lines, costs and exceedance

| Line | 5th percentile | Median | 95th percentile | Median as % of UK GDP | Chance line exceeds total P1–P5 |
|---|---:|---:|---:|---:|---:|
| A1 | 5.033 | 9.208 | 16.209 | 0.322% | 35.93% (95% MC CI 35.72%–36.14%) |
| A2 | 8.867 | 11.433 | 14.009 | 0.400% | 52.75% (95% MC CI 52.53%–52.97%) |
| A3 | 1.640 | 3.576 | 5.503 | 0.125% | 1.21% (95% MC CI 1.17%–1.26%) |

A2's public cost is GBP 20.000bn a year. Its modeled gain per GBP 1bn of public cost is **0.572** (5th–95th percentile **0.443–0.700**).

A3's public cost is GBP 10.935bn a year. Its modeled gain per GBP 1bn of public cost is **0.327** (5th–95th percentile **0.150–0.503**).

## Rank among all eight gross-gain lines

| Line | Ranks first | Ranks in top three |
|---|---:|---:|
| P1 | 0.00% (95% MC CI 0.00%–0.00%) | 1.83% (95% MC CI 1.78%–1.89%) |
| P2 | 0.01% (95% MC CI 0.00%–0.01%) | 33.75% (95% MC CI 33.54%–33.96%) |
| P3 | 0.00% (95% MC CI 0.00%–0.00%) | 6.22% (95% MC CI 6.12%–6.33%) |
| P4 | 0.00% (95% MC CI 0.00%–0.00%) | 0.00% (95% MC CI 0.00%–0.01%) |
| P5 | 0.00% (95% MC CI 0.00%–0.00%) | 32.48% (95% MC CI 32.27%–32.68%) |
| A1 | 29.79% (95% MC CI 29.59%–29.99%) | 98.31% (95% MC CI 98.25%–98.37%) |
| A2 | 70.20% (95% MC CI 70.00%–70.40%) | 100.00% (95% MC CI 100.00%–100.00%) |
| A3 | 0.00% (95% MC CI 0.00%–0.00%) | 27.40% (95% MC CI 27.21%–27.60%) |

Observed tie draws: 0 of 200,000.

## Delivery share needed for specified targets

The 100%-delivery reference gains, using P3's midpoint factor, are: P3 GBP 4.1982bn, P4 GBP 1.584bn, P5 GBP 6.7bn.

| Target | P3 share | P4 share | P5 share |
|---|---:|---:|---:|
| GBP 1bn a year | 23.819% | 63.131% | 14.925% |
| Full A2 gain | 272.3% (211.2%–333.7%) | 721.8% (559.8%–884.4%) | 170.6% (132.3%–209.1%) |
| Full A3 gain | 85.2% (39.1%–131.1%) | 225.7% (103.6%–347.4%) | 53.4% (24.5%–82.1%) |
| GBP 10m a year | 0.238% | 0.631% | 0.149% |

Shares above 100% mean the target is larger than that P-line's full-delivery reference gain. Intervals for A2 and A3 reflect their modeled distributions.

## Ambiguities and choices

1. **Ambiguity:** The second P1 formula uses the word 'homes' after first defining extra homes. **Choice:** Both value terms are applied to the modeled extra homes per year, not to the entire eligible housing stock.

2. **Ambiguity:** The scale parameter in normal(mean, scale) is not named. **Choice:** The second parameter is treated as the standard deviation for P1 and P2.

3. **Ambiguity:** Normal distributions permit negative gains. **Choice:** Negative P1 and P2 draws are retained; no truncation or adjustment is made.

4. **Ambiguity:** 'Before 23 December 2021' does not explicitly classify a plan adopted on that date. **Choice:** Older means strictly before 2021-12-23; current means on or after that date. Blank dates alone mean no plan.

5. **Ambiguity:** UK GDP is not supplied as a single cell and population and GDP-per-head values are rounded. **Choice:** UK GDP 2024 is reconstructed by joining all 361 local-authority rows in Tables 6 and 7 by LA code, multiplying 2024 population by 2024 GDP per head, summing, and converting pounds to GBP billions.

6. **Ambiguity:** The sensitivity instruction 'repeat with every share fixed' could apply only to P3-P5 or to every downstream statistic. **Choice:** P3-P5 line summaries and the P1-P5 total are repeated at fixed shares of 0.1 and 0.5. Comparisons and ranks use the primary independent-uniform-share model.

7. **Ambiguity:** The word 'total' in exceedance comparisons could include the A-lines. **Choice:** Total means Total P1 to P5, matching the explicitly requested total immediately before the comparison request.

8. **Ambiguity:** A2 and A3 costs could be subtracted from their line values. **Choice:** The eight ranked lines are gross modeled annual gains; stated public costs are used only for gain-per-cost calculations and are not subtracted.

9. **Ambiguity:** 'Share of the mean total' could mean mean of draw-level ratios. **Choice:** It is calculated as mean(P3+P4+P5) divided by mean(P1+...+P5), with a delta-method Monte Carlo confidence interval.

10. **Ambiguity:** Ranking conventions and ties are unspecified. **Choice:** Ranks are descending by gross gain; rank is one plus the number of strictly larger lines. The continuous primary model produced no ties.

11. **Ambiguity:** 'At the middle of their ranges, 100% delivered' is not explicit for each P-line. **Choice:** Full-delivery reference gains use P3's midpoint factor 0.175 and delivery share 1, P4 share 1, and P5 share 1: GBP 4.19825bn, GBP 1.584bn, and GBP 6.7bn.

12. **Ambiguity:** The final required-share sentence can be read as asking for one or several targets. **Choice:** To avoid dropping a plausible requested quantity, required delivery shares are reported for four targets: GBP 1bn, the full stochastic A2 gain, the full stochastic A3 gain, and GBP 10m a year. Shares above 100% are retained.

13. **Ambiguity:** 'To repay GBP 10m a year' does not state financing mechanics. **Choice:** It is treated as an annual gain target of GBP 0.01bn, with no discounting, interest, or repayment horizon.

14. **Ambiguity:** The requested meaning of 'intervals' outside the explicitly requested line percentiles is unspecified. **Choice:** Amounts and ratios receive 5th/50th/95th model percentiles; simulated probabilities receive 95% Wilson Monte Carlo confidence intervals; fixed counts and deterministic targets have no sampling interval.

## Reproducibility

Run: `python3 -I rebuild.py`. The script runs its hand-checked self-tests before loading the real inputs. Seed: 20261223; draws: 200,000. Full-precision results and input hashes are in `RESULTS.json`.
