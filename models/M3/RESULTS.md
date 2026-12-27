# M3 results: where in the firm productivity distribution was the post-2008 problem? (v2)

This is version 2, written on 2026-12-21 after Sol's adversarial review (`REVIEW_SOL.md`) and an independent re-implementation (`reimpl/`). Version 1 is kept as `RESULTS.v1.md`; its corrections are listed at the end.

The run follows the pre-registration frozen at commit 9959955. Code: `estimate.py` for the pre-registered analyses and `posthoc.py` for labelled post-hoc analyses. Outputs are in `results/`.

## Data
The source is the ONS ABS firm-level datapack for 1997–2024, published 16 December 2026, in its official statistics in development edition.

- **Measure:** approximate GVA (aGVA) per job in 2024 prices. Each firm's (reporting unit's) aGVA is divided by its IDBR employment, and every job in the firm is given that value. The measure counts headcount jobs, not hours.
- **Coverage:** the ABS-covered UK non-financial business sector, about two-thirds of GVA. It excludes:
  - finance;
  - most agriculture;
  - public administration;
  - publicly provided education and health;
  - self-employment.
- **Trimming and rounding:** the lowest and highest 1% of observations are trimmed within each table's grouping. Values are rounded to £500.
- **Survey change:** the series joins the Annual Business Inquiry (up to 2008) to the Annual Business Survey (2008 onwards). M3 does not test continuity across this change, and survey and classification changes cannot be separated from economic change in any comparison that spans it.

Unless stated otherwise, figures are employment-weighted (EW).

## Independent re-implementation
An analyst who saw only the pre-registration and the data rebuilt every analysis. It reproduced every point estimate exactly: the control, D, the band shares and ratios, every H2 slope and interval, and the H3 and H4 components. The only differences were in bootstrap intervals, from a different random-number generator. Its ambiguity log is in `reimpl/NOTES.md`.

## Positive control: passed
The mean of the published percentiles P1–P99, M(t), tracks the published employment-weighted mean:
- the correlation of year-on-year changes is 0.987 (threshold 0.95);
- the largest deviation of the ratio from its average is 3.1% (threshold 5%).

M(t) averages 94.5% of the published mean. The two are related but different quantities.

## H1 (primary): where the slowdown happened. Not interpretable in these data.
- **The total is too imprecise to share out.** The pre-registered aggregate slowdown in the trend of M is D = £16 per job per year: a trend of £484 a year over 1997–2007 against £468 over 2010–2019. Its 95% bootstrap interval runs from −£505 to +£520, so the data cannot distinguish no slowdown from a slowdown about as large as the whole pre-2007 trend.
- **The ratios have no stable meaning.** The band shares and disproportion ratios divide by D, and D's interval spans zero. Computed over all 2,000 bootstrap draws, the 95% interval for the tail ratio R_tail runs from −1,417 to +1,601.
- **A further complication in the tail.** The tail's level share is itself negative (−0.2%), because P1 to about P5 are loss-making.
- **H1 is therefore reported as not interpretable.** No band share, ratio or classification is used. The same holds for S1 (2010–2024): D = £104, with an interval of −£303 to +£529.
- **The published mean moves differently.** Its descriptive point trend was £505 a year in 1997–2007 and £633 in 2010–2019, the opposite direction of change to M. No inferential interval is computed for it, and the two series are not interchangeable.

## H2: did the tail lengthen?
| Statistic (EW), slope per year | 2010–2019 | 1997–2019 (excl. 2008–09) |
|---|---|---|
| log(P50/P10) | −0.0136 [−0.0280, +0.0008] | −0.0191 [−0.0234, −0.0148] |
| log(P90/P50) | +0.0032 [−0.0031, +0.0094] | +0.0068 [+0.0038, +0.0097] |
| Rounding bounds on the log(P50/P10) slope (P10 and P50 each ±£250, worst case) | [−0.0252, −0.0021] | [−0.0247, −0.0135] |
| Alternative tail point, log(P50 / mean of P5 and P15) | −0.0220 [−0.0379, −0.0060] | −0.0125 [−0.0178, −0.0072] |

The pre-registration called the alternative tail point a "rounding sensitivity". It is better described as an alternative tail definition; the rounding bounds row is the direct rounding check.

- **2010–2019 (primary):** the pre-registered test found **no statistically significant lengthening of the tail**. The point estimate is a narrowing of 1.4% a year, with a 95% interval of −2.8% to +0.1%. No equivalence margin was pre-registered, so this is a failure to find lengthening, not proof that there was none. It does rule out large sustained lengthening under the model's assumptions.
- **1997–2019:** the gap between the median and P10 narrowed by about 1.9% a year, and the interval excludes zero. The gap between P90 and the median widened by about 0.7% a year, and that interval also excludes zero.
- **Rounding does not flip the sign.** Worst-case £500 rounding leaves the point slopes negative in both periods. Rounding does not account for year-to-year noise, so the primary interval still includes zero.
- **The loss-making fringe:** the bottom one or two percentiles, which are loss-making, became more negative in £ terms. P1 went from −£10,500 (1997) to −£22,000 (2007), −£19,500 (2019) and −£33,000 (2024). The log-ratio tests cannot use negative values.

## H3: sector mix. Fails its reconstruction check, so not interpreted.
- **Dropped sections:** H (transport and storage) and L (real estate) are dropped from both comparisons. A is also dropped from the pre comparison. Dropped employment is:
  - 6.8% at 1997–99 and 7.6% at 2005–07 (pre comparison);
  - 7.4% at 2005–07 and 7.6% at 2017–19 (post comparison).
- **Reconstruction gap:** the reconstructed aggregate differs from the published mean by up to 18.9% in a single year, failing the 5% test (`reconstruction_pass: false`).
- **Cause:** at least part of the gap comes from how the data are built. Trimming is done within each section, and the sections kept cover only about 92–93% of employment. Not tested further.

## H4: size mix
**Reconstruction** passes: the largest single-year gap is 4.9% (`reconstruction_pass: true`). But the reconstructed change differs from the published change: +£3,768 against +£6,167 between 2005–07 and 2017–19, and +£2,621 against +£4,000 between 1997–99 and 2005–07. The shift-share therefore describes the size bands' own aggregate, not the published mean.

| Period | Change (reconstructed) | Within bands | Between bands | Cross |
|---|---|---|---|---|
| 1997–99 to 2005–07 | +£2,621 | +£2,606 | +£178 | −£164 |
| 2005–07 to 2017–19 | +£3,768 | +£3,845 | −£36 | −£41 |

**Micro firms (1–9 employees):**

| Endpoint | Share of employment | Mean aGVA per job | Relative to published mean | Relative to size-band aggregate |
|---|---|---|---|---|
| 1997–99 | 0.200 | £51,500 | 0.997 | 0.977 |
| 2005–07 | 0.192 | £52,333 | 0.940 | 0.946 |
| 2017–19 | 0.195 | £50,833 | 0.822 | 0.860 |

- **Composition barely moved:** almost all of the change happened within size bands.
- **Micro firms fell behind:** their productivity fell markedly relative to the average. It was about level with the published mean in 1997–99 and 18% below it by 2017–19, while their share of employment stayed at about a fifth.
- **Pre-registered output:** this relative measure was required by the pre-registration but was missing from v1.

## Post-hoc analyses (exploratory; not pre-registered; written after the results above were seen; no intervals)
**PH1: band trends (EW), £ per job per year, 1997–2007 against 2010–2019.**

| Band | P1–5 | P6–10 | P11–25 | P26–50 | P51–75 | P76–89 | P90–95 | P96–99 |
|---|---|---|---|---|---|---|---|---|
| Pre | −467 | 14 | 269 | 320 | 537 | 794 | 1,101 | 1,741 |
| Post | 371 | 175 | 218 | 224 | 289 | 664 | 711 | 3,479 |

In these bands, which were chosen after seeing the data, every band from P11 to P95 has a lower point trend after 2010, while P1–10 and P96–99 have higher ones.

**PH3: the 2007–2010 level change, band averages.** This change spans both the financial crisis and the switch from the ABI to the ABS, and cannot be attributed to either.

| Band | Change, 2007 to 2010 |
|---|---|
| P1–5 | +£1,300 |
| P6–10 | +£1,400 |
| P51–75 | −£3,640 |
| P76–89 | −£6,036 |
| P90–95 | −£5,250 |
| P96–99 | +£4,625 |

**PH2: the firm-weighted (FW) distribution, Table 16.**
- **P10 values:** £4,000 in 1997 and £500 in 2007. Between £1,500 and £4,000 during 2010–2019, then £1,000 in 2024.
- **P1:** fell from −£12,500 to −£27,000 between 1997 and 2007.
- **Trends:** the log(P50/P10) FW slope was −0.081 a year [−0.127, −0.034] in 2010–2019, with no trend over 1997–2019. With P10 this small, £500 rounding is 12–100% of the value, so this is fragile.
- **Reading:** counted by firms, the low end fell sharply between 1997 and 2007 and did not fall further afterwards. This is descriptive only.

## What M3 can and cannot say
- **The tail gap did not significantly widen.** Among jobs in retained firms in the ABS-covered non-financial business sector, the gap from the 10th-percentile job to the median job did not significantly widen after 2010. Over 1997–2019 it narrowed, while the top pulled away from the median. This is the pre-registered evidence, and it runs against a "long and lengthening tail" as measured here.
- **Micro firms fell behind** the published average between 1997–99 and 2017–19 (pre-registered H4, descriptive).
- **Where the post-2010 slowdown sat is unknown.** The pre-registered decomposition is too imprecise to answer it. The exploratory band trends point to the middle and upper-middle of the distribution, not the tail, but they carry no confirmatory weight.
- **M3 cannot rule out a post-2010 productivity problem.** It is not a measure of whole-economy output per hour.
- **The intervals reflect year-to-year noise only.** Survey and classification changes at 2008 are not separated out.
- **M3 is descriptive.** It cannot separate firms getting weaker from jobs moving between firms.

## Corrections from v1
1. **H1 intervals and classification.** v1 computed the ratio intervals only on bootstrap draws with D > 0, a deviation it did not disclose. That conditioning, not the pre-registered rule, produced v1's "mechanical tail-concentrated" verdict. Over all draws the mechanical rule gives "broad-based"; neither is used.
2. **"No slowdown" claims withdrawn.** v1's claims of "no post-2010 trend slowdown" are withdrawn: the estimate is too imprecise to say either way.
3. **H2 wording.** H2 is now worded as "no significant lengthening", not "no lengthening". The alternative tail point is relabelled, and real rounding bounds are added.
4. **2007–2010.** The 2007–2010 change is no longer called a crisis effect, because the ABI-to-ABS switch falls in the same window.
5. **Coverage and the per-job measure** are stated in full.
6. **H4 additions.** H4 now gives the pre-registered relative mean for micro firms, and states the gap between the reconstructed and published change.
7. **H3 dropped employment** is reported at both endpoints, and a pass/fail field is added for each reconstruction check.
8. **Exploratory label.** v1's statement about P51–P95 is now marked exploratory.
9. **FW P10 range.** v1's figure for the FW P10 range was wrong, and is corrected above.
