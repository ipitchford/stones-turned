# Blind replication results

Rebuilt from `SPEC.md` and `data/` only. Random seed: 20261223. All internal self-tests passed.

Intervals are 95% intervals. Regression intervals use normal HC3 standard errors; simulation intervals are Wilson binomial intervals. Deterministic expected values and formula outputs have no sampling interval.

## A. Dose and response

| Window | Prior growth | Annual GDP per £1 award (95% CI) | HC3 SE | Smallest detectable effect | Dose coefficient (95% CI) |
|---|---:|---:|---:|---:|---:|
| 2014-2019 | 2004-2014 | 2.592 [-4.827, 10.012] | 3.785 | 10.599 | 0.705 [-1.312, 2.722] |
| 2014-2024 | 2004-2014 | 10.504 [-1.568, 22.575] | 6.159 | 17.245 | 2.848 [-0.425, 6.120] |
| 2004-2009 | 1999-2004 | -3.321 [-10.634, 3.992] | 3.731 | 10.448 | -1.025 [-3.282, 1.232] |
| 2009-2014 | 2004-2009 | -0.284 [-5.977, 5.408] | 2.904 | 8.132 | -0.082 [-1.731, 1.566] |

## B. Power in placebo windows

Each cell is detections/150 and power with its 95% Monte Carlo interval.

| Window | q=0 | q=0.2 | q=0.5 | q=1 | q=2 | q=3 | q=4 | q=5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1999-2004 | 4/150; 2.7% [1.0%, 6.7%] | 4/150; 2.7% [1.0%, 6.7%] | 4/150; 2.7% [1.0%, 6.7%] | 5/150; 3.3% [1.4%, 7.6%] | 7/150; 4.7% [2.3%, 9.3%] | 11/150; 7.3% [4.1%, 12.7%] | 16/150; 10.7% [6.7%, 16.6%] | 22/150; 14.7% [9.9%, 21.2%] |
| 2000-2005 | 3/150; 2.0% [0.7%, 5.7%] | 3/150; 2.0% [0.7%, 5.7%] | 3/150; 2.0% [0.7%, 5.7%] | 4/150; 2.7% [1.0%, 6.7%] | 6/150; 4.0% [1.8%, 8.5%] | 11/150; 7.3% [4.1%, 12.7%] | 18/150; 12.0% [7.7%, 18.2%] | 21/150; 14.0% [9.3%, 20.5%] |
| 2001-2006 | 1/150; 0.7% [0.1%, 3.7%] | 2/150; 1.3% [0.4%, 4.7%] | 3/150; 2.0% [0.7%, 5.7%] | 4/150; 2.7% [1.0%, 6.7%] | 4/150; 2.7% [1.0%, 6.7%] | 7/150; 4.7% [2.3%, 9.3%] | 13/150; 8.7% [5.1%, 14.3%] | 19/150; 12.7% [8.3%, 18.9%] |
| 2002-2007 | 3/150; 2.0% [0.7%, 5.7%] | 3/150; 2.0% [0.7%, 5.7%] | 3/150; 2.0% [0.7%, 5.7%] | 4/150; 2.7% [1.0%, 6.7%] | 8/150; 5.3% [2.7%, 10.2%] | 10/150; 6.7% [3.7%, 11.8%] | 14/150; 9.3% [5.6%, 15.1%] | 18/150; 12.0% [7.7%, 18.2%] |
| 2003-2008 | 4/150; 2.7% [1.0%, 6.7%] | 4/150; 2.7% [1.0%, 6.7%] | 4/150; 2.7% [1.0%, 6.7%] | 6/150; 4.0% [1.8%, 8.5%] | 7/150; 4.7% [2.3%, 9.3%] | 9/150; 6.0% [3.2%, 11.0%] | 18/150; 12.0% [7.7%, 18.2%] | 29/150; 19.3% [13.8%, 26.4%] |
| 2004-2009 | 3/150; 2.0% [0.7%, 5.7%] | 4/150; 2.7% [1.0%, 6.7%] | 4/150; 2.7% [1.0%, 6.7%] | 5/150; 3.3% [1.4%, 7.6%] | 8/150; 5.3% [2.7%, 10.2%] | 15/150; 10.0% [6.2%, 15.8%] | 23/150; 15.3% [10.4%, 22.0%] | 26/150; 17.3% [12.1%, 24.2%] |
| 2005-2010 | 3/150; 2.0% [0.7%, 5.7%] | 3/150; 2.0% [0.7%, 5.7%] | 4/150; 2.7% [1.0%, 6.7%] | 4/150; 2.7% [1.0%, 6.7%] | 6/150; 4.0% [1.8%, 8.5%] | 11/150; 7.3% [4.1%, 12.7%] | 17/150; 11.3% [7.2%, 17.4%] | 30/150; 20.0% [14.4%, 27.1%] |
| 2006-2011 | 2/150; 1.3% [0.4%, 4.7%] | 2/150; 1.3% [0.4%, 4.7%] | 2/150; 1.3% [0.4%, 4.7%] | 5/150; 3.3% [1.4%, 7.6%] | 10/150; 6.7% [3.7%, 11.8%] | 20/150; 13.3% [8.8%, 19.7%] | 26/150; 17.3% [12.1%, 24.2%] | 38/150; 25.3% [19.0%, 32.8%] |
| 2007-2012 | 1/150; 0.7% [0.1%, 3.7%] | 1/150; 0.7% [0.1%, 3.7%] | 3/150; 2.0% [0.7%, 5.7%] | 4/150; 2.7% [1.0%, 6.7%] | 8/150; 5.3% [2.7%, 10.2%] | 12/150; 8.0% [4.6%, 13.5%] | 17/150; 11.3% [7.2%, 17.4%] | 20/150; 13.3% [8.8%, 19.7%] |
| 2008-2013 | 5/150; 3.3% [1.4%, 7.6%] | 5/150; 3.3% [1.4%, 7.6%] | 6/150; 4.0% [1.8%, 8.5%] | 7/150; 4.7% [2.3%, 9.3%] | 14/150; 9.3% [5.6%, 15.1%] | 22/150; 14.7% [9.9%, 21.2%] | 29/150; 19.3% [13.8%, 26.4%] | 41/150; 27.3% [20.8%, 35.0%] |
| 2009-2014 | 4/150; 2.7% [1.0%, 6.7%] | 4/150; 2.7% [1.0%, 6.7%] | 5/150; 3.3% [1.4%, 7.6%] | 6/150; 4.0% [1.8%, 8.5%] | 10/150; 6.7% [3.7%, 11.8%] | 15/150; 10.0% [6.2%, 15.8%] | 23/150; 15.3% [10.4%, 22.0%] | 36/150; 24.0% [17.9%, 31.4%] |

## C. Councils by lot

| Requested N | Funded share | True effect q | Detections/1,500 | Power (95% MC interval) | Actual N | Eligible range |
|---:|---:|---:|---:|---:|---:|---:|
| 50 | 0.50 | 0.2 | 117/1,500 | 7.8% [6.5%, 9.3%] | 50-50 | 179-179 |
| 50 | 0.25 | 0.2 | 252/1,500 | 16.8% [15.0%, 18.8%] | 50-50 | 179-179 |
| 100 | 0.50 | 0.2 | 85/1,500 | 5.7% [4.6%, 7.0%] | 100-100 | 179-179 |
| 100 | 0.25 | 0.2 | 136/1,500 | 9.1% [7.7%, 10.6%] | 100-100 | 179-179 |
| 150 | 0.50 | 0.2 | 85/1,500 | 5.7% [4.6%, 7.0%] | 150-150 | 179-179 |
| 150 | 0.25 | 0.2 | 108/1,500 | 7.2% [6.0%, 8.6%] | 150-150 | 179-179 |
| 150 | 0.50 | 0.5 | 196/1,500 | 13.1% [11.5%, 14.9%] | 150-150 | 179-179 |
| 150 | 0.50 | 1.0 | 593/1,500 | 39.5% [37.1%, 42.0%] | 150-150 | 179-179 |
| 150 | 0.50 | 2.0 | 1308/1,500 | 87.2% [85.4%, 88.8%] | 150-150 | 179-179 |
| 150 | 0.50 | 3.0 | 1490/1,500 | 99.3% [98.8%, 99.6%] | 150-150 | 179-179 |

## C2. Small areas by lot

| n | q | Extra jobs per treated area | Detections/1,500 | Power (95% MC interval) |
|---:|---:|---:|---:|---:|
| 300 | 1.0 | 25.73 | 109/1,500 | 7.3% [6.1%, 8.7%] |
| 300 | 5.0 | 128.64 | 1129/1,500 | 75.3% [73.0%, 77.4%] |
| 600 | 1.0 | 25.73 | 205/1,500 | 13.7% [12.0%, 15.5%] |
| 600 | 5.0 | 128.64 | 1447/1,500 | 96.5% [95.4%, 97.3%] |
| 1200 | 1.0 | 25.73 | 299/1,500 | 19.9% [18.0%, 22.0%] |
| 1200 | 5.0 | 128.64 | 1497/1,500 | 99.8% [99.4%, 99.9%] |

Eligible small areas: 6,593; sample SD of 2015-2019 log job growth: 0.200957.

## D. Value of testing

Negative-gain cells: **14 of 30**.

These are exact expected net values per £1 of annual budget under the stated normal model, so sampling intervals are not applicable.

| m | s | Roll out now | Never | Test then decide | Gain |
|---:|---:|---:|---:|---:|---:|
| 0.60 | 0.25 | -3.443 | 0.000 | -0.136 | -0.136 |
| 0.60 | 0.50 | -3.443 | 0.000 | -0.006 | -0.006 |
| 0.60 | 0.75 | -3.443 | 0.000 | 0.426 | 0.426 |
| 0.60 | 1.00 | -3.443 | 0.000 | 0.960 | 0.960 |
| 0.60 | 1.50 | -3.443 | 0.000 | 2.090 | 2.090 |
| 0.80 | 0.25 | -1.722 | 0.000 | -0.069 | -0.069 |
| 0.80 | 0.50 | -1.722 | 0.000 | 0.282 | 0.282 |
| 0.80 | 0.75 | -1.722 | 0.000 | 0.845 | 0.845 |
| 0.80 | 1.00 | -1.722 | 0.000 | 1.439 | 1.439 |
| 0.80 | 1.50 | -1.722 | 0.000 | 2.624 | 2.624 |
| 1.00 | 0.25 | 0.000 | 0.000 | 0.235 | 0.235 |
| 1.00 | 0.50 | 0.000 | 0.000 | 0.785 | 0.785 |
| 1.00 | 0.75 | 0.000 | 0.000 | 1.401 | 1.401 |
| 1.00 | 1.00 | 0.000 | 0.000 | 2.017 | 2.017 |
| 1.00 | 1.50 | 0.000 | 0.000 | 3.220 | 3.220 |
| 1.20 | 0.25 | 1.722 | 0.000 | 1.189 | -0.533 |
| 1.20 | 0.50 | 1.722 | 0.000 | 1.539 | -0.182 |
| 1.20 | 0.75 | 1.722 | 0.000 | 2.102 | 0.381 |
| 1.20 | 1.00 | 1.722 | 0.000 | 2.696 | 0.975 |
| 1.20 | 1.50 | 1.722 | 0.000 | 3.881 | 2.160 |
| 1.50 | 0.25 | 4.304 | 0.000 | 2.979 | -1.325 |
| 1.50 | 0.50 | 4.304 | 0.000 | 3.051 | -1.253 |
| 1.50 | 0.75 | 4.304 | 0.000 | 3.406 | -0.898 |
| 1.50 | 1.00 | 4.304 | 0.000 | 3.899 | -0.405 |
| 1.50 | 1.50 | 4.304 | 0.000 | 4.990 | 0.687 |
| 2.00 | 0.25 | 8.608 | 0.000 | 5.978 | -2.630 |
| 2.00 | 0.50 | 8.608 | 0.000 | 5.979 | -2.628 |
| 2.00 | 0.75 | 8.608 | 0.000 | 6.060 | -2.547 |
| 2.00 | 1.00 | 8.608 | 0.000 | 6.316 | -2.292 |
| 2.00 | 1.50 | 8.608 | 0.000 | 7.133 | -1.475 |

For m=1 and s=0.75 with alternative estimate errors:

| Error SD | Roll out now | Never | Test then decide | Gain |
|---:|---:|---:|---:|---:|
| 0.25 | 0.000 | 0.000 | 1.600 | 1.600 |
| 1.00 | 0.000 | 0.000 | 1.005 | 1.005 |
| 2.00 | 0.000 | 0.000 | 0.580 | 0.580 |
| 5.00 | 0.000 | 0.000 | 0.233 | 0.233 |

## E. What can be tested

Formula outputs are deterministic; sampling intervals are not applicable. Units are per arm, rounded up; support is for one supported arm.

| Case | Raw n | Units per arm | Support per unit | Total support |
|---|---:|---:|---:|---:|
| whole_councils | 8,998.63 | 8,999 | £50,726,256.98 | £456,485,586,592.18 |
| small_area_projects | 14,239.82 | 14,240 | £7,500,000.00 | £106,800,000,000.00 |
| vouchers | 72,154,433.73 | 72,154,434 | £565.62 | £40,811,990,959.08 |
| grants_Y_250000 | 199.18 | 200 | £314,573.46 | £62,914,691.94 |
| grants_Y_1000000 | 3,186.94 | 3,187 | £314,573.46 | £1,002,545,616.11 |
| grants_Y_2500000 | 19,918.35 | 19,919 | £314,573.46 | £6,265,988,744.08 |

## Ambiguities and choices

1. **Ambiguity:** Confidence-interval convention was not stated. **Choice:** Use two-sided normal 95% intervals for HC3 regression estimates and 95% Wilson binomial intervals for simulated detection proportions.

2. **Ambiguity:** The two changed council codes could be treated as old or new identifiers. **Choice:** Normalize E08000016 to E08000038 and E08000019 to E08000039 in both the workbook data and mapping before joining.

3. **Ambiguity:** The scale of the prior-growth control was not explicit. **Choice:** Use 100 times the log change, matching the response scale; rescaling this control does not change the dose coefficient or fit.

4. **Ambiguity:** The conversion from a log-growth coefficient to GBP could be exact or a marginal approximation, and the mean could be weighted. **Choice:** Use the specified mean of areas as the unweighted partnership mean and the marginal conversion q = beta times mean end-year GDP per head divided by 10,000.

5. **Ambiguity:** The placebo residual-shuffle construction did not say whether to retain fitted values or how to translate q into growth. **Choice:** Retain fitted growth from the starting-level-only regression, permute its residuals, and add each area's exact induced growth, 100*log(1 + q*award_per_head/end-year_GDP_per_head), using the fixed 2014 award dose.

6. **Ambiguity:** Whether placebo simulations should use independent shuffles for each q was unstated. **Choice:** Use the same 150 residual permutations for all q values within a window, reducing Monte Carlo noise in comparisons.

7. **Ambiguity:** No random seed was given. **Choice:** Use NumPy generator seed 20261223, with separate spawned streams for B, C, and C2.

8. **Ambiguity:** The council eligibility phrase 'always had more than 20,000 people' did not identify the year span. **Choice:** Interpret always as every supplied year, 1998-2024. For each simulated start year, form the median among those always-large councils, then require candidate population above 20,000 in that start year and GDP per head at or below the median.

9. **Ambiguity:** C and E did not say whether 'councils' meant only councils in the partnership mapping or every local authority in the workbook. **Choice:** Use all 361 local authorities in the workbook for C and E. Use the 296 mapped councils only when constructing the 38 partnership aggregates for A and B.

10. **Ambiguity:** Sharing council funds 'equally per head' could refer to equal council awards or equal resident awards. **Choice:** Allocate the GBP 4.54bn in proportion to funded councils' start-year populations, yielding one common per-resident award among funded councils.

11. **Ambiguity:** How the true council effect enters log GDP growth was unstated. **Choice:** Add q times award per resident to end-year annual GDP per head, so the added log growth is log(1 + q*award_per_head/end-year_GDP_per_head). Population for allocating support is measured at the window start.

12. **Ambiguity:** Random-year sampling and non-divisible funded counts were not specified. **Choice:** Sample integer start years 1999-2019 uniformly; sample councils without replacement; fund exactly floor(N/2) or floor(N/4), with at least one funded council.

13. **Ambiguity:** The phrase '50, 100, 150 or all if fewer' could mean a separate all-council scenario. **Choice:** Treat 50, 100, and 150 as the requested N scenarios and cap each at all eligible councils if fewer; do not add a fourth all-council scenario.

14. **Ambiguity:** C2 did not state a simulation count, sampling scheme, or cutoff reference distribution. **Choice:** Use 1,500 draws as in C, sample n eligible areas without replacement and exactly floor(n/2) treated, add extra jobs to 2019 before taking logs, use the Welch unequal-variance statistic, and apply the specified one-sided t > 1.96 rule as a fixed normal cutoff.

15. **Ambiguity:** In D, 'error 0.5' could be a variance or standard deviation, and cost timing was not explicit. **Choice:** Treat error as the estimate's standard deviation. Compute exact normal-model expected values; charge the one-off 0.02 test cost undiscounted in year 1; apply 10% net scale in years 1-3 and full rollout, if selected, in years 4-10.

16. **Ambiguity:** The meaning of 'spread' and 'sd from C2' in E was not defined. **Choice:** Use the sample standard deviation (ddof=1) of five-year log growth. For councils, fix the eligibility set using 2014 as instructed and average the 21 window-specific SDs. For small areas, use the sample SD of log job growth among areas above 500 jobs in both years.

17. **Ambiguity:** E's formula produces non-integer n and did not say how to report total support. **Choice:** Report the raw n and round up to a whole unit for the headline units per arm; compute total support for one supported arm as ceiling(n) times g.

## Reproducibility checks

- Self-tests: 5 passed.
- Partnerships: 38.
- Councils in the full workbook panel: 361.
- Councils mapped to partnerships for A/B: 296.
- Matched small areas: 6,791.
- The script fails on duplicate mappings, mismatched partnerships, absent mapped councils, or missing council-year population/GDP values.
