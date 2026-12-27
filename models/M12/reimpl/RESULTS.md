# Blind replication results: major-project cost change and slippage

The rebuild completed from the supplied files only. All 95% intervals below are project-cluster percentile bootstrap intervals from 499 draws unless stated otherwise.

## Headline descriptive results

Cost entries are percent changes; slip entries are years. Brackets give 95% intervals.

| k | Group | Cost pairs | Median cost | Mean log cost | Cost-weighted cost | Share cost >10% | Time pairs | Median slip | Mean slip | Share later | Share >=1 year later |
|---:|:---|---:|:---|:---|:---|:---|---:|:---|:---|:---|:---|
| 1 | all | 1080 | 0.0% [0.0, 0.0] | 6.7% [4.5, 9.1] | 6.1% [3.4, 8.8] | 22.8% [20.0, 25.6] | 1394 | 0.0 [0.0, 0.0] | 0.3 [0.2, 0.4] | 29.8% [27.3, 32.3] | 14.8% [13.1, 16.4] |
| 1 | infrastructure | 276 | 0.0% [0.0, 0.0] | 5.6% [2.3, 9.6] | 7.4% [3.5, 11.4] | 14.9% [11.1, 18.7] | 353 | 0.0 [0.0, 0.0] | 0.7 [0.4, 1.0] | 27.2% [22.8, 32.0] | 16.4% [12.8, 19.6] |
| 3 | all | 412 | 6.4% [1.2, 12.7] | 19.1% [13.0, 25.7] | 14.0% [8.5, 20.4] | 45.4% [38.4, 52.3] | 597 | 0.2 [0.0, 0.8] | 0.8 [0.4, 1.2] | 55.3% [49.8, 60.4] | 39.4% [34.6, 44.2] |
| 3 | infrastructure | 122 | 0.3% [0.0, 7.3] | 11.6% [2.8, 20.8] | 14.5% [7.8, 22.5] | 35.2% [24.6, 45.8] | 164 | 0.3 [0.0, 1.0] | 1.8 [1.3, 2.3] | 55.5% [46.1, 65.3] | 39.6% [30.8, 48.5] |
| 5 | all | 169 | 14.8% [6.5, 33.1] | 26.3% [13.1, 39.8] | 23.8% [12.5, 37.3] | 53.8% [42.2, 64.3] | 267 | 1.6 [0.8, 2.3] | 2.0 [1.2, 2.7] | 64.4% [57.1, 72.7] | 54.7% [46.4, 64.3] |
| 5 | infrastructure | 46 | 2.0% [-0.0, 21.6] | 12.4% [-6.3, 34.1] | 26.9% [2.8, 45.5] | 41.3% [21.1, 61.9] | 71 | 1.7 [0.5, 3.9] | 2.9 [2.1, 3.9] | 66.2% [51.0, 80.2] | 57.7% [43.6, 71.1] |

## Full distributions by category

### k = 1: cost change

| Group | Pairs | P10 | P25 | Median | Mean log | P75 | P90 | Cost-weighted | Share >10% |
|:---|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| all | 1080 | -9.1% [-11.7, -6.5] | -0.0% [-0.3, 0.0] | 0.0% [0.0, 0.0] | 6.7% [4.5, 9.1] | 7.7% [5.1, 10.4] | 41.9% [34.2, 48.8] | 6.1% [3.4, 8.8] | 22.8% [20.0, 25.6] |
| infrastructure | 276 | -3.1% [-8.8, -0.6] | 0.0% [-0.0, 0.0] | 0.0% [0.0, 0.0] | 5.6% [2.3, 9.6] | 3.2% [1.0, 6.0] | 22.3% [11.4, 46.2] | 7.4% [3.5, 11.4] | 14.9% [11.1, 18.7] |
| military | 218 | -8.1% [-11.3, -4.3] | -1.1% [-3.0, -0.1] | 0.5% [0.1, 2.5] | 6.1% [2.4, 10.5] | 8.0% [4.0, 11.1] | 26.7% [14.5, 48.5] | 5.4% [0.7, 10.6] | 21.6% [14.6, 29.2] |
| transformation | 300 | -16.6% [-31.1, -10.5] | -0.8% [-3.4, 0.0] | 0.0% [0.0, 0.0] | 9.0% [4.9, 13.8] | 18.5% [11.0, 25.2] | 68.3% [47.9, 88.2] | 4.2% [1.1, 9.5] | 31.3% [25.7, 37.3] |
| ict | 126 | -3.5% [-18.2, -0.0] | 0.0% [-0.0, 0.0] | 0.0% [0.0, 1.8] | 6.8% [-0.1, 14.6] | 13.0% [1.8, 18.9] | 53.0% [25.5, 70.5] | 7.1% [-12.9, 28.0] | 27.0% [17.3, 36.0] |
| other | 160 | -9.2% [-24.7, -1.9] | -0.0% [-0.4, 0.0] | 0.0% [0.0, 0.0] | 4.8% [-2.3, 12.8] | 5.1% [1.6, 10.6] | 34.5% [13.6, 46.2] | 4.5% [-3.8, 14.8] | 18.8% [13.1, 25.3] |

### k = 1: end-date change

| Group | Pairs | P10 | P25 | Median | Mean | P75 | P90 | Share later | Share >=1 year later |
|:---|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| all | 1394 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.31 [0.17, 0.44] | 0.25 [0.10, 0.46] | 1.75 [1.41, 2.00] | 29.8% [27.3, 32.3] | 14.8% [13.1, 16.4] |
| infrastructure | 353 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.69 [0.36, 0.99] | 0.24 [0.00, 0.59] | 2.15 [1.57, 3.00] | 27.2% [22.8, 32.0] | 16.4% [12.8, 19.6] |
| military | 329 | -0.08 [-0.61, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | -0.09 [-0.55, 0.30] | 0.01 [0.00, 0.30] | 2.64 [1.33, 4.00] | 25.8% [21.6, 30.9] | 15.5% [11.8, 19.1] |
| transformation | 364 | 0.00 [-0.23, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.27 [0.15, 0.39] | 0.27 [0.08, 0.56] | 1.09 [1.00, 1.50] | 30.8% [26.8, 35.3] | 12.4% [9.6, 15.3] |
| ict | 170 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.45 [0.32, 0.58] | 0.52 [0.25, 1.00] | 2.00 [1.41, 2.50] | 39.4% [30.6, 47.9] | 17.6% [12.4, 23.7] |
| other | 178 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.25 [-0.19, 0.66] | 0.28 [0.00, 0.66] | 1.07 [0.83, 1.67] | 31.5% [24.5, 38.9] | 12.9% [8.2, 17.9] |

### k = 3: cost change

| Group | Pairs | P10 | P25 | Median | Mean log | P75 | P90 | Cost-weighted | Share >10% |
|:---|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| all | 412 | -16.6% [-25.0, -9.6] | -0.4% [-3.6, 0.0] | 6.4% [1.2, 12.7] | 19.1% [13.0, 25.7] | 35.1% [26.0, 49.0] | 107.3% [75.8, 141.5] | 14.0% [8.5, 20.4] | 45.4% [38.4, 52.3] |
| infrastructure | 122 | -9.8% [-31.1, -2.4] | -0.2% [-3.8, 0.0] | 0.3% [0.0, 7.3] | 11.6% [2.8, 20.8] | 18.8% [8.4, 27.0] | 59.3% [26.5, 117.5] | 14.5% [7.8, 22.5] | 35.2% [24.6, 45.8] |
| military | 120 | -10.9% [-32.4, -7.3] | -2.3% [-7.2, 0.4] | 4.7% [0.6, 14.6] | 14.5% [3.9, 25.3] | 24.5% [11.4, 39.7] | 75.2% [31.2, 156.5] | 12.1% [2.5, 24.0] | 40.0% [26.4, 53.0] |
| transformation | 92 | -19.7% [-31.6, -11.2] | -0.4% [-15.4, 0.0] | 12.2% [0.0, 39.2] | 29.8% [14.0, 50.8] | 71.2% [39.2, 96.6] | 154.4% [88.4, 295.5] | 10.8% [1.7, 30.7] | 50.0% [39.0, 62.0] |
| ict | 56 | -15.3% [-30.6, 0.0] | 0.1% [-15.3, 13.9] | 27.1% [6.0, 55.7] | 28.2% [11.2, 44.8] | 60.4% [32.2, 86.0] | 111.3% [59.5, 135.9] | 39.6% [14.0, 58.9] | 67.9% [47.5, 82.0] |
| other | 22 | -20.8% [-71.5, 0.3] | -0.0% [-29.3, 17.9] | 17.9% [-0.0, 32.3] | 22.0% [-12.9, 73.2] | 30.7% [7.0, 233.4] | 203.3% [22.2, 307.8] | 34.1% [2.4, 109.9] | 54.5% [24.3, 81.0] |

### k = 3: end-date change

| Group | Pairs | P10 | P25 | Median | Mean | P75 | P90 | Share later | Share >=1 year later |
|:---|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| all | 597 | 0.00 [-0.27, 0.00] | 0.00 [0.00, 0.00] | 0.25 [0.00, 0.83] | 0.83 [0.38, 1.25] | 2.11 [1.82, 2.60] | 4.08 [3.75, 4.76] | 55.3% [49.8, 60.4] | 39.4% [34.6, 44.2] |
| infrastructure | 164 | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.29 [0.00, 1.00] | 1.75 [1.28, 2.31] | 2.80 [1.94, 4.00] | 5.00 [4.00, 7.27] | 55.5% [46.1, 65.3] | 39.6% [30.8, 48.5] |
| military | 195 | -1.70 [-11.75, 0.00] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.08] | -0.42 [-1.70, 0.76] | 1.04 [0.60, 1.96] | 4.05 [2.95, 5.16] | 43.6% [34.4, 52.4] | 25.6% [18.9, 32.5] |
| transformation | 124 | 0.00 [-2.42, 0.00] | 0.00 [0.00, 0.00] | 1.00 [0.25, 1.32] | 1.07 [0.51, 1.59] | 2.26 [1.75, 3.17] | 3.92 [3.00, 4.99] | 64.5% [53.2, 74.4] | 48.4% [38.5, 58.5] |
| ict | 90 | 0.00 [-0.08, 0.00] | 0.00 [0.00, 1.00] | 1.10 [0.43, 1.61] | 1.41 [0.98, 1.81] | 2.28 [1.50, 3.00] | 3.58 [2.58, 4.07] | 67.8% [51.8, 82.1] | 53.3% [38.7, 66.4] |
| other | 24 | -0.68 [-1.00, 0.08] | 0.00 [-0.24, 1.00] | 0.62 [0.00, 2.33] | 1.38 [0.39, 2.65] | 2.41 [0.25, 3.00] | 2.98 [1.91, 10.23] | 54.2% [28.0, 87.7] | 50.0% [25.0, 82.4] |

### k = 5: cost change

| Group | Pairs | P10 | P25 | Median | Mean log | P75 | P90 | Cost-weighted | Share >10% |
|:---|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| all | 169 | -12.5% [-34.9, -3.9] | 0.0% [-4.7, 3.0] | 14.8% [6.5, 33.1] | 26.3% [13.1, 39.8] | 61.5% [36.1, 74.6] | 123.6% [72.2, 207.5] | 23.8% [12.5, 37.3] | 53.8% [42.2, 64.3] |
| infrastructure | 46 | -22.3% [-36.2, -0.1] | -1.3% [-15.0, 0.6] | 2.0% [-0.0, 21.6] | 12.4% [-6.3, 34.1] | 27.4% [7.8, 77.4] | 72.3% [22.4, 134.8] | 26.9% [2.8, 45.5] | 41.3% [21.1, 61.9] |
| military | 68 | -10.6% [-21.4, -1.7] | -0.6% [-5.8, 5.5] | 9.2% [3.7, 28.6] | 21.5% [6.1, 41.1] | 42.9% [12.4, 64.2] | 93.3% [48.9, 196.8] | 23.6% [8.6, 47.5] | 47.1% [30.8, 65.1] |
| transformation | 31 | -6.3% [-73.2, 0.0] | 0.0% [-16.8, 29.5] | 35.1% [0.0, 69.3] | 23.0% [-5.5, 53.3] | 70.3% [36.1, 111.8] | 111.8% [49.9, 181.6] | 11.2% [-9.7, 29.2] | 58.1% [37.8, 79.1] |
| ict | 21 | 31.8% [28.2, 54.9] | 46.1% [30.2, 74.7] | 72.0% [54.0, 164.6] | 87.6% [55.1, 144.7] | 135.8% [72.0, 241.7] | 216.4% [74.8, 277.5] | 87.9% [58.1, 141.6] | 100.0% [100.0, 100.0] |
| other | 3 | -28.4% [-34.9, 217.2] | -17.3% [-34.9, 252.7] | 5.1% [-34.9, 361.1] | 46.7% [-23.6, 280.4] | 120.2% [-17.3, 361.1] | 243.1% [-4.5, 361.1] | 87.9% [-27.2, 315.3] | 33.3% [0.0, 85.0] |

### k = 5: end-date change

| Group | Pairs | P10 | P25 | Median | Mean | P75 | P90 | Share later | Share >=1 year later |
|:---|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| all | 267 | 0.00 [-0.33, 0.00] | 0.00 [0.00, 0.00] | 1.58 [0.82, 2.33] | 2.00 [1.23, 2.72] | 4.05 [3.37, 4.88] | 6.00 [5.12, 7.87] | 64.4% [57.1, 72.7] | 54.7% [46.4, 64.3] |
| infrastructure | 71 | 0.00 [0.00, 0.00] | 0.00 [0.00, 1.00] | 1.67 [0.51, 3.89] | 2.95 [2.07, 3.95] | 5.00 [3.37, 6.20] | 7.50 [5.73, 9.58] | 66.2% [51.0, 80.2] | 57.7% [43.6, 71.1] |
| military | 107 | -0.33 [-21.03, 0.00] | 0.00 [0.00, 0.00] | 0.08 [0.00, 1.00] | 0.65 [-1.19, 1.91] | 2.92 [1.00, 4.13] | 4.94 [3.48, 8.01] | 53.3% [40.4, 65.2] | 37.4% [25.3, 48.9] |
| transformation | 43 | 0.00 [-2.42, 0.25] | 0.62 [0.00, 1.75] | 2.33 [1.58, 3.37] | 2.64 [1.80, 3.43] | 4.12 [3.00, 5.01] | 5.40 [4.40, 10.92] | 79.1% [63.5, 91.4] | 72.1% [56.2, 85.4] |
| ict | 42 | 0.00 [-0.33, 2.00] | 1.48 [0.00, 3.00] | 3.29 [0.00, 4.08] | 2.97 [1.69, 3.80] | 4.50 [3.21, 5.01] | 5.68 [4.50, 6.03] | 76.2% [47.3, 95.2] | 76.2% [47.3, 95.2] |
| other | 4 | 0.00 [0.00, 5.76] | 0.00 [0.00, 8.19] | 2.88 [0.00, 10.92] | 4.17 [0.00, 8.34] | 7.05 [0.00, 10.92] | 9.37 [0.00, 10.92] | 50.0% [0.0, 100.0] | 50.0% [0.0, 100.0] |

## Out-of-sample test

### Cost

There were 147 training pairs and 54 evaluable projects from 120 projects in the 2019 cohort.

- 50% interval coverage: 53.7% [40.7, 66.7].
- 80% interval coverage: 90.7% [81.5, 98.1].
- Median actual-minus-forecast error: 2.2% [-0.0, 11.0].
- Mean five-quantile pinball loss, model: 0.0875 [0.0608, 0.1227].
- Mean five-quantile pinball loss, no change: 0.1190 [0.0797, 0.1686].
- Coverage pass: **no**. Pinball pass: **yes**. Outcome pass: **no**.

### Slip

There were 170 training pairs and 62 evaluable projects from 120 projects in the 2019 cohort.

- 50% interval coverage: 61.3% [48.4, 72.6].
- 80% interval coverage: 80.6% [71.0, 90.3].
- Median actual-minus-forecast error: 0.00 years [0.00, 0.04].
- Mean five-quantile pinball loss, model: 0.5761 [0.3470, 0.8483].
- Mean five-quantile pinball loss, no change: 0.6996 [0.4319, 1.0006].
- Coverage pass: **no**. Pinball pass: **yes**. Outcome pass: **no**.

Overall publication gate: **FAIL**.

## Five-year forecast for the 2026 portfolio

**Not usable.** The pre-registered out-of-sample pass rule did not pass for both cost and slip.

## Cost of one year of delay

Among 36 infrastructure projects in 2026 with numeric published monetised benefits, published benefits totalled £293,041.2 million. Delaying that benefit value by one year at 3.5% reduces present value by £9,909.6 million.

The fixed-roster totals are accounting identities. For a project-composition resampling check, their 95% project-bootstrap intervals are £165,660.6 million to £447,805.1 million for benefits and £5,801.7 million to £15,281.1 million for the one-year present-value fall.

The mean per project was £275.3 million, with a project bootstrap 95% interval of £156.9 million to £419.9 million.

Project-level values are in `RESULTS.json`.

## Recommendation 11.3 check

- k=1: both infrastructure intervals include zero — **no**.
- k=3: both infrastructure intervals include zero — **no**.
- k=5: both infrastructure intervals include zero — **no**.

The criterion was triggered at all three requested horizons: **no**.

## Data and sensitivity checks

The input contained 197 CSV files representing 195 byte-distinct sources. After exact duplicate observations were removed, there were 2492 snapshot observations linked into 843 projects. The main cost analysis excluded 45 pair(s) with a cost ratio above 10 or below 0.1.

The requested check that retains factor-of-10 changes is below; entries are percent changes with 95% project-bootstrap intervals.

| k | Group | Pairs | Median | Mean log | Cost-weighted | Share >10% |
|---:|:---|---:|:---|:---|:---|:---|
| 1 | all | 1096 | 0.0% [0.0, 0.0] | 14.0% [9.6, 19.0] | 12.8% [7.6, 19.6] | 23.9% [21.2, 26.8] |
| 1 | infrastructure | 282 | 0.0% [0.0, 0.0] | 19.2% [7.4, 34.5] | 20.5% [9.5, 36.8] | 16.7% [12.6, 20.8] |
| 3 | all | 419 | 6.6% [1.6, 13.7] | 23.4% [15.0, 33.7] | 15.4% [9.4, 22.8] | 46.1% [39.9, 53.2] |
| 3 | infrastructure | 122 | 0.3% [0.0, 7.2] | 11.6% [2.6, 21.1] | 14.5% [6.6, 22.0] | 35.2% [24.9, 46.3] |
| 5 | all | 174 | 17.3% [8.1, 35.2] | 37.5% [19.9, 58.4] | 25.3% [13.1, 37.6] | 55.2% [44.3, 66.5] |
| 5 | infrastructure | 47 | 2.7% [-0.0, 27.4] | 26.6% [-4.9, 77.8] | 28.9% [2.7, 50.2] | 42.6% [18.4, 64.5] |

## Ambiguities and choices

1. **Manifest year versus snapshot year.** Manifest years 2013-2020 were treated as the following publication year for September data, hence snapshots 2012-2019. March data use the stated year. Filenames identify the two NISTA files as 2025 and 2026.

2. **Duplicate files and rows.** Byte-identical source files were included once. Same-snapshot duplicate observations were included once only when the ID (or department/name without an ID) matched; conflicting duplicates were not averaged.

3. **CSV orientation.** Orientation was detected from whether Project Name and Department appeared in the first row or first column; manifest layout labels were not used for parsing.

4. **Name and ID normalisation.** Names were Unicode-normalised, lower-cased, ampersands expanded to 'and', punctuation removed and whitespace collapsed. IDs were lower-cased and stripped to letters and digits. No fuzzy matching or manual aliases were used.

5. **Project graph linkage.** Observations were transitively joined when either normalised ID matched or normalised name within the exactly normalised published department matched. A name was not matched across department renames unless an ID-bearing observation connected the records.

6. **Category across releases.** For each pair, the most recent category published at or before its endpoint was used, preventing later classifications from entering the historical out-of-sample test. If none was yet published, DfT/transport and DECC/BEIS/DESNZ/energy were assigned to infrastructure, MOD/defence to military, and all others to other. The 2026 cohort uses its 2026 category.

7. **Date conventions and ranges.** Each file's slash-date order was inferred from impossible month values, defaulting to UK day-month-year on a tie. For Low/Mid/High ranges the Mid date was used; an equal Low/High date was accepted, otherwise a range lacking Mid was missing.

8. **Which release pairs.** All pairs of observations for a linked project were used when their actual snapshot-time gap fell in [k-0.5,k+0.5), not only consecutive appearances.

9. **Price basis.** All cost pairs ending in 2026 were excluded because 2026 is explicitly on a 2024/25-price basis. Earlier supplied costs were treated as the published nominal series.

10. **Log summaries as percentages.** Log-change means, medians and quantiles were exponentiated and reported as 100*(exp(statistic)-1). Shares were computed on log changes.

11. **Cost-weighted change.** Defined as 100*sum(end cost - start cost)/sum(start cost), equivalently a starting-cost-weighted arithmetic percentage change.

12. **Bootstrap unit and interval.** The project was the cluster: all of a sampled project's eligible pairs were retained. The 95% interval is the percentile interval from 499 deterministic draws.

13. **Out-of-sample target attrition.** The 2019 cohort count includes every linked 2019 project, but a score requires a matched 2022 observation and the relevant numeric value. No value was imputed for leavers or withheld data.

14. **Out-of-sample score intervals.** Score intervals resample evaluable target projects while holding the historical empirical forecast quantiles fixed; they are conditional test-set intervals rather than a refit bootstrap.

15. **Forecast distribution and pinball score.** Group empirical 10th, 25th, 50th, 75th and 90th percentiles from eligible historical k=3 pairs were forecast. Pinball loss is the equal-weight mean over those five quantiles. No-change sets all five forecast quantiles to zero.

16. **Pass rule across outcomes.** Cost and slip were tested separately; numerical 2026 forecasts are usable only if both outcomes pass both coverage tolerances and beat no-change pinball loss.

17. **Common yearly shock.** If forecasting is allowed, historical k=1 changes are decomposed into a forecast-group mean, an end-snapshot common mean residual, and a project residual. Five independently resampled historical common shocks and group residuals are summed.

18. **Meaning of portfolio slippage forecast.** Reported as both the simulation distribution of the mean five-year slip across 2026 projects and the pooled project-level simulated distribution.

19. **Cost of delay cohort and formula.** Used numeric published benefits for infrastructure projects in the 2026 release. A one-year delay reduces present value by Benefits*(1-1/1.035). Numeric negative benefits remain signed; no appraisal timing profile was invented.

20. **Recommendation 11.3 horizon.** The pre-registered zero-interval rule was evaluated separately at each requested k=1,3,5 horizon and also reported as an all-horizons conjunction.

## Reproducibility

Run: `python3 -I rebuild.py`. The script first runs 18 hand/simulation checks and uses seed 20261223. No result-dependent adjustment is made.
