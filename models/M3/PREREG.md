# M3 pre-registration: is the productivity problem a "long tail" of weak firms?

Frozen by git commit on 2026-12-21. At that point no numeric cell of the data below had been printed, tabulated or plotted.

## The question
The 2012 review diagnosed weak "average" businesses (S0001). Later official and academic accounts sharpened this into the **long-tail thesis**: the UK's productivity problem lies mainly in a long and lengthening tail of low-productivity firms (Haldane 2018, S0051; BEIS Business Productivity Review 2019, S0043). A competing view is that the problem sits higher up the distribution and the tail is a symptom, not the cause (Centre for Cities 2018, S0052).

M3 asks: **where in the firm productivity distribution did the post-2008 productivity slowdown happen, and did the tail lengthen?**

## Why M3 differs from plan v1
Plan v1 proposed splitting the gap into within-firm, between-firm, sector-mix and place components using firm-level data. Two changes:
- **No firm-level split.** The within-firm and between-firm components need panel microdata (ONS ARDx, Secure Research Service only), so they are dropped. The public data give distributions in each year, not the same firms followed over time.
- **No place component.** The only public percentile data by place cover six city regions and exclude London (ONS ad hoc 2656). Place is covered in Chapter 3 (M1).

M3 keeps the distributional question, which is the core of the long-tail thesis, and the sector-mix and size-mix components.

## Disclosure of prior exposure
- **Data seen:** sheet names, column headers, row labels (years, size bands, SIC sections) and the Notes sheet. The structure-only script printed text cells and no numbers.
- **Prior knowledge:** search snippets summarising Haldane (2018) and Centre for Cities (2018), both quoted above. Their full texts are being labelled by other agents and have not been read for this purpose. The coordinator has general awareness that the UK's aggregate productivity growth slowed after 2008. Nothing is known of how that slowdown is distributed in these data.

## Data
`data/raw/m3_probe/datapack/abslabourproductivitydatapack19972024.xlsx`: ONS, *Firm-level labour productivity from the Annual Business Survey: summary statistics, 1997–2024*, published 16 December 2026. Official statistics in development. The SHA-256 hash is in `data/raw/m3_probe/SHA256SUMS.txt`.

- **Coverage:** the UK non-financial business economy, about two-thirds of GVA (Note 1).
- **Measure:** approximate GVA (aGVA) per job, in 2024 constant prices ("KP"). Employment weighting ("EW") uses sample weights times IDBR employment (Note 7).
- **Trimming:** the lowest and highest 1% of observations in each year are excluded (Notes 3 and 10). The very top and bottom of the distribution are therefore out of scope; this is stated wherever results are reported.
- **Rounding:** values are rounded to the nearest £500 and counts to the nearest 10 (Note 2).

Tables used:
- **Table 17:** employment-weighted, constant-price percentiles P1–P99, by year. Primary.
- **Table 1:** whole-sample mean and the p10, p50 and p90 points, KP EW. Used for the positive control.
- **Table 4:** by employment band, KP EW mean and number of employees. Used for H4.
- **Table 7:** by SIC section, KP EW mean and number of employees. Used for H3.

Reading an employment-weighted percentile: P10 is the aGVA per job below which 10% of jobs lie. **"The tail" means the jobs in the least productive firms, P1–P10.**

## Periods
| Period | Years | Notes |
|---|---|---|
| Pre | 1997–2007 | 11 years |
| Post (primary) | 2010–2019 | 10 years. Excludes the 2008–09 crisis and the pandemic. |
| Post (sensitivity S1) | 2010–2024 | Includes 2020–2024. |

Trend growth in each period is the OLS slope of the level on year (in £ per job per year). Because OLS is linear, the slope of an average of percentiles is the average of their slopes, so band contributions add up exactly.

## Positive control (run first)
- **Quantile mean:** define M(t) = (1/99) Σ_{q=1..99} Q_q(t), using Table 17. M(t) approximates the trimmed employment-weighted mean.
- **Check:** compare M(t) with Table 1's "mean KP EW".
- **Pass:** the correlation of year-on-year changes is at least 0.95, and the ratio M(t)/mean(t) stays within ±5% of its 1997–2024 average in every year.
- **If it fails:** H1 is still run, because M(t) is the mean of the published distribution by construction. The result is reported as about that quantity, not about the published mean, and the failure is reported.

## Hypotheses and statistics

### H1 (primary): where the slowdown happened
- **Slope change:** for each percentile q, b_q^pre and b_q^post are the trend slopes. The slowdown of percentile q is d_q = b_q^pre − b_q^post.
- **Total slowdown:** D = (1/99) Σ d_q. This is the slowdown in the trend of M.
- **Bands:** tail T = P1–P10; middle = P11–P89; top U = P90–P99.
- **Band share of the slowdown:** S_band = (1/99) Σ_{q∈band} d_q / D.
- **Band level share:** L_band = Σ_{q∈band} Q̄_q / Σ_q Q̄_q, where Q̄_q is the mean level of Q_q over 1997–2019 (excluding 2008–09).
- **Disproportion ratio:** R_band = S_band / L_band. If every percentile had slowed in proportion to its level, every R would be about 1.
- **Uncertainty:** a pairs bootstrap over years, resampling the years within each period with replacement and using the same draw for every percentile. 2,000 replications, seed 20261221, percentile 95% intervals. This captures year-to-year noise only, not survey sampling error, which is not published.
- **Classification (primary, post = 2010–2019):**
  - **Tail-concentrated:** R_T > 1 and its 95% interval excludes 1, and R_T > R_U.
  - **Top-concentrated:** R_U > 1 and its 95% interval excludes 1, and R_U > R_T.
  - **Broad-based:** neither of the above.
- **Also reported:** S_T, the absolute share of the aggregate slowdown that sits in the tail. This share decides whether the tail could be the binding constraint on the aggregate, whatever R_T is.
- **If D ≤ 0** (no slowdown in these data), H1 is reported as not applicable and the shares are not interpreted.

### H2: did the tail lengthen?
- **Statistics:** the OLS slope on year of log(P50/P10) and of log(P90/P50), from Table 17, with 95% t-intervals:
  - primary: over 2010–2019;
  - also: over 1997–2019, excluding 2008–09.
- **Lengthening tail:** the log(P50/P10) slope is positive and its interval excludes 0.
- **Widening top:** the same test for log(P90/P50).
- **Rounding:** P10 values are rounded to £500. This is noted, and a sensitivity check uses P5 and P15 averaged as the tail point.

### H3: sector mix
- **Data:** Table 7, KP EW mean m_i and employees n_i for each SIC section i.
- **Shift-share** of the change in the employment-weighted mean between endpoint averages. The endpoints are 2005–2007 against 2017–2019, and, for the pre period, 1997–1999 against 2005–2007:
  - within = Σ s_i⁰ Δm_i;
  - between = Σ m_i⁰ Δs_i;
  - cross = Σ Δs_i Δm_i;
  - where s_i are employment shares among the sections included.
- **Exclusions:** any section with a suppressed or missing value in an endpoint year is dropped, and its employment share is reported.
- **Reconstruction check:** the reconstructed aggregate is compared with Table 1. If they differ by more than 5% in any endpoint year, the difference is reported next to the shares.
- H3 is descriptive and has no directional hypothesis.

### H4: size mix
- The same shift-share as H3, across the employment bands of Table 4.
- **Also reported:** the employment share and relative mean productivity of the 1–9 band at each endpoint. This is descriptive.

## What would change the reading
- **Rounding and trimming:** the tail statistics (P1–P10) are most exposed to £500 rounding and to the 1% trim. S1 and the H2 sensitivity are the guards.
- **Time-series uncertainty only:** the intervals reflect year-to-year noise, not sampling error.
- **Not a causal model.** M3 locates the slowdown in the distribution. It cannot say why firms at any point slowed, and it cannot separate weak firms getting weaker from jobs moving into weak firms.

## Outputs
`models/M3/results/*.json`, plus `RESULTS.md` written after the run. Any change to this file after the freezing commit is an amendment: it is dated and committed, and its reason is stated before the results it affects are read.
