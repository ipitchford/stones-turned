# M8 blind replication results

The rebuild completed from `SPEC.md` and the supplied `data/` files only. All synthetic and hand-checked tests passed, and reconstructed housing totals match every required published England total.

## Step 1

The coefficient on log housing growth is **0.9189** (HC3 95% interval **0.6212 to 1.2166**; 97 areas).

For the 2014-2024 out-of-period comparison, the housing model's population-weighted RMSE is **1.985%**, versus **2.607%** for equal growth. The model-minus-equal difference is **-0.622 percentage points** (ratio **0.762**).

## Step 2: each scenario less past

The 2024 England output base used for conversion is **GBP 2162.788 billion**, obtained by summing output per job times jobs across the supplied English LAD observations.

| Scenario | Central (%) | 5th to 95th (%) | Central (GBP bn) | 5th to 95th (GBP bn) |
|---|---:|---:|---:|---:|
| Past | 0.0000 | 0.0000 to 0.0000 | 0.000 | 0.000 to 0.000 |
| Method | 0.0451 | 0.0019 to 0.0847 | 0.974 | 0.041 to 1.831 |
| Stock | -0.0237 | -0.0437 to -0.0021 | -0.513 | -0.945 to -0.044 |
| Unaffordable | 0.1192 | 0.0093 to 0.2220 | 2.577 | 0.201 to 4.801 |
| Productive | 0.1730 | 0.0163 to 0.3228 | 3.741 | 0.353 to 6.982 |
| Cities | -0.0953 | -0.1818 to -0.0005 | -2.062 | -3.933 to -0.010 |

The past row is zero by construction because every scenario is reported less the same past allocation, using paired uncertainty draws.

## Ambiguities and choices

1. **Meaning of H_new in log(H_new / H_now).** Used post-programme stock, H_now plus allocated new homes, divided by current stock.
2. **How to remove the constant from l.** Subtracted log(sum(s * exp(raw_l))) so the post-shift national population is exactly unchanged.
3. **How to aggregate output per job to multi-LAD areas.** Used total GVA divided by total jobs, equivalently a jobs-weighted mean.
4. **Meaning of average in W, output per job relative to the average of all areas.** Used England aggregate output per job (total GVA divided by total jobs), not the unweighted mean of area rates.
5. **How to aggregate LAD affordability ratios to areas.** Used a 2025-dwelling-stock-weighted mean of each LAD's 2021-2025 mean ratio.
6. **How to redistribute homes when the 15% cap binds.** Used proportional water-filling among uncapped positive-weight areas in the scenario; if their capacity was exhausted, used current housing stock weights among all uncapped areas.
7. **Whether negative past net additions can imply negative new-home allocations.** Floored scenario allocation weights at zero because the programme adds homes; no grouped area ultimately had a negative past weight.
8. **Which weights and error scale to use for the 2014-2024 prediction comparison.** Fit weighted log changes using 2004 population shares; evaluated 2024 percentage level errors using 2014 population shares after scaling predictions to the national 2024 total. Reported both model and equal-growth WRMSE.
9. **Whether the prediction fit's intercept should be retained before national scaling.** Retained the fitted intercept; national scaling then removed its common level effect while preserving relative predictions.
10. **Suppressed or absent Isles of Scilly inputs.** Included its population and housing in the Cornwall and Isles of Scilly ITL3 area. Area productivity, output, and affordability use observed Cornwall values because the Scilly entries are suppressed or absent; its absent local-housing-need entry contributes zero, consistent with the supplied England total. No suppressed authority value was imputed.
11. **Random seed and pairing for the 4,000 draws.** Used NumPy Generator seed 0 and the same k, q and e draw for every scenario before differencing against past.

## Validation and reconciliation

Synthetic or hand-checked tests passed: uncapped proportional allocation, binding-cap spillover allocation, recursive predecessor reconstruction, exact national-population normalization, paired self-comparison equals zero.

The 2004, 2014, 2024 and 2025 rebuilt dwelling-stock totals match the unrounded published England rows (within floating-point tolerance). The raw reconstructed 2004 district sum was 0.06 dwelling below the published total because of source-table decimal precision, so a common factor of 1.000000002767 was applied. Each annual net-additions total from 2015-16 through 2024-25 also matches its published England row. The rebuilt local-housing-need total is 370,408.197131, matching the supplied England row.
