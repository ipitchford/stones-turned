# M11 blind rebuild results

The reconstruction used only `SPEC.md` and `data/`. All hand-checked self-tests passed before the supplied data were analysed. Bootstrap intervals use 5,000 deterministic resamples with seed 20261223; exact finite-data quantities have degenerate intervals.

## 1. Money that would move

### Levelling Up Fund

- Equal per head: **51.63 (95% interval 46.77 to 57.10)%**.
- Population in councils that were category 1 in either round: **42.85 (95% interval 37.66 to 48.32)%**.
- Population times 2019 real-GDP-per-head shortfall: **47.15 (95% interval 41.96 to 52.82)%**. This estimate uses 291 GDP-complete councils; 24 historical district codes lacked a supplied GDP match.

### Local Growth Fund

- Equal per head: **16.02 (95% interval 8.56 to 25.52)%**.
- Population times 2014 real-GDP-per-head shortfall: **37.62 (95% interval 27.21 to 50.92)%**.

## 2. Explained share

The categorical ten-group model has **R² = 0.036 (95% interval 0.033 to 0.399)**. Across 999 random reassignments, mean R² is **0.029**; the central 95% null interval is **0.026 to 0.032**, and the Monte Carlo 95% interval for the null mean is **0.028 to 0.029**.

## 3. Same need, different result

Fifth 1 has the lowest mean need scores; fifth 5 has the highest.

| Need fifth | Councils | Share with nothing | Median award/head | 90th percentile award/head |
|---:|---:|---:|---:|---:|
| 1 | 64 | 95.3 (95% interval 89.1 to 100.0)% | £0.00 (95% interval 0.00 to 0.00) | £0.00 (95% interval 0.00 to 1.69) |
| 2 | 63 | 74.6 (95% interval 63.5 to 84.2)% | £0.00 (95% interval 0.00 to 0.00) | £84.79 (95% interval 41.46 to 105.09) |
| 3 | 63 | 61.9 (95% interval 49.2 to 73.0)% | £0.00 (95% interval 0.00 to 0.00) | £107.52 (95% interval 64.25 to 218.43) |
| 4 | 63 | 27.0 (95% interval 15.9 to 38.1)% | £87.94 (95% interval 49.70 to 133.69) | £245.86 (95% interval 208.91 to 368.60) |
| 5 | 63 | 17.5 (95% interval 7.9 to 27.0)% | £90.21 (95% interval 67.58 to 132.10) | £215.96 (95% interval 199.97 to 332.18) |

## 4. Bidding

For all 834 bids, the total is **£16,680,000** at £20,000 each and **£25,020,000** at £30,000 each (exact intervals equal the stated values). For the 618 rejected bids alone, the corresponding totals are **£12,360,000** and **£18,540,000**.

## 5. Cut-off or sliding scale

Changes cover the 22 transitions ending in 2003 through 2024.

| Allocation rule | Mean yearly money moved | Largest one-area one-year change | Where |
|---|---:|---:|---|
| Cut-off | 0.30 (95% interval 0.09 to 0.71)% | 4.54 (95% interval 4.54 to 4.54) percentage points | York and North Yorkshire, 2005–2006 |
| Sliding | 2.44 (95% interval 2.09 to 2.81)% | 2.78 (95% interval 2.78 to 2.78) percentage points | Greater Manchester, 2019–2020 |
| Sliding, trailing five-year average ratio | 1.02 (95% interval 0.88 to 1.16)% | 1.14 (95% interval 1.14 to 1.14) percentage points | West Midlands, 2005–2006 |

The complete 1998–2024 area-to-UK ratios and annual allocation shares for all three rules are retained in `RESULTS.json` under `supporting_annual_series`; they are exact for the supplied finite data.

### Crossings of the UK-average line, 1998–2024

Counts are exact; their intervals are the same value.

| Mayoral area | Crossings |
|---|---:|
| Cambridgeshire and Peterborough | 0 |
| East Midlands | 0 |
| Greater Lincolnshire | 0 |
| Greater Manchester | 0 |
| Hull and East Yorkshire | 0 |
| Liverpool City Region | 0 |
| North East | 0 |
| South Yorkshire | 0 |
| Tees Valley | 0 |
| West Midlands | 0 |
| West Yorkshire | 0 |
| West of England | 0 |
| York and North Yorkshire | 3 |

### Areas below the UK average in 2023

Ratios are exact for the supplied finite data; their intervals equal the stated ratio.

| Mayoral area | Ratio to UK average |
|---|---:|
| East Midlands | 0.759 |
| Greater Lincolnshire | 0.771 |
| Greater Manchester | 0.921 |
| Hull and East Yorkshire | 0.777 |
| Liverpool City Region | 0.787 |
| North East | 0.744 |
| South Yorkshire | 0.720 |
| Tees Valley | 0.673 |
| West Midlands | 0.795 |
| West Yorkshire | 0.863 |
| York and North Yorkshire | 0.925 |

## Ambiguities and choices

1. **Ambiguity:** The confidence level and interval construction were not specified. **Choice:** Used two-sided 95% percentile bootstrap intervals with 5,000 resamples for geography-based estimates; resampled year-to-year transitions for the mean stability statistic. Fixed arithmetic, maxima, ratios, lists and crossing counts receive exact degenerate intervals rather than invented uncertainty.
2. **Ambiguity:** LUF population varies between rounds for most councils. **Choice:** Used the arithmetic mean of each council's available round populations for combined-round per-head outcomes and formula weights.
3. **Ambiguity:** Twenty-four historical LUF district codes have no GDP row and no supplied crosswalk. **Choice:** Used all non-Scilly councils for population/category formulas, but complete cases only for the 2019 GDP-shortfall formula, renormalizing actual and formula shares within that labelled universe. No external successor mapping was invented.
4. **Ambiguity:** How to construct the UK GDP-per-head average from local-authority rows was not explicit beyond 'sum over all UK local authorities'. **Choice:** Used the population-weighted mean across all 361 UK local authorities: sum(population times real GDP per head) divided by sum(population).
5. **Ambiguity:** The Barnsley and Sheffield code-change direction could be applied to one file or all files. **Choice:** Canonicalized the old codes to the stated new codes in every input before joining.
6. **Ambiguity:** LGF GDP shortfall could be calculated council by council then summed, or after aggregating each partnership. **Choice:** Aggregated population and GDP proxy to partnership first, then applied the shortfall, because the requested unit is the partnership.
7. **Ambiguity:** 'R-squared ... on ten equal groups' could mean a numeric group trend or categorical indicators. **Choice:** Used an intercept plus categorical group indicators (a one-way grouped model).
8. **Ambiguity:** Equal groups and ties at group boundaries were not defined. **Choice:** Sorted by mean need score, broke ties by council code, and assigned near-equal counts; lower group numbers mean lower need score.
9. **Ambiguity:** The object randomly reassigned and random seed were unspecified. **Choice:** Permuted award per head across the fixed observed ten groups, preserving group sizes and outcomes, for exactly 999 reassignments with seed 20261223.
10. **Ambiguity:** The percentile interpolation rule and definition of 'nothing' were unspecified. **Choice:** Used NumPy's default linear quantile interpolation and defined nothing as an exactly zero combined-round attributed award.
11. **Ambiguity:** The bidding total could refer to all bids or rejected bids. **Choice:** Treated all 834 bids as the main total and also reported the 618-rejected-bid reading separately.
12. **Ambiguity:** Mayoral-area membership may not have existed in its supplied form throughout 1998-2024. **Choice:** Applied the supplied fixed 83-council, 13-area mapping to every year because no time-varying membership was supplied.
13. **Ambiguity:** A five-year average could pool GDP/population or average annual ratios, and could be trailing or centered. **Choice:** Used the trailing inclusive arithmetic mean of five annual area-to-UK ratios; the first available value is 2002.
14. **Ambiguity:** 'For 2003 onwards' could omit or include the 2002-to-2003 change. **Choice:** Included changes ending in each year 2003 through 2024, so the first comparison is 2002 to 2003 (22 transitions).
15. **Ambiguity:** Equality to the UK average and the meaning of a crossing were unspecified. **Choice:** Defined below as ratio strictly less than 1; counted each adjacent-year change in that Boolean state, with equality on the not-below side.
16. **Ambiguity:** The units of the largest one-year share change were not stated. **Choice:** Reported the largest absolute change for one area in percentage points, with area and years.

## Reproducibility

Run `python3 -I rebuild.py` in this directory. The script reruns its synthetic and hand-checked assertions before analysing the supplied files, and overwrites only `RESULTS.json` and `RESULTS.md`.
