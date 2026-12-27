# M3 results: where in the firm productivity distribution was the post-2008 problem?

Run 2026-12-21 against the pre-registration frozen at commit 9959955. Code: `estimate.py` (pre-registered analyses) and `posthoc.py` (labelled post-hoc analyses). Outputs are in `results/`.

**Data:** ONS ABS firm-level datapack, 1997–2024 (published 16 December 2026). It covers the UK non-financial business economy and measures aGVA per job in 2024 prices.
- The lowest and highest 1% of observations are trimmed.
- Values are rounded to £500.
- Unless stated otherwise, figures are employment-weighted (EW).

## Positive control: passed
The mean of the published percentiles P1–P99, M(t), tracks the published employment-weighted mean:
- the correlation of year-on-year changes is 0.987 (threshold 0.95);
- the largest deviation of the ratio from its average is 3.1% (threshold 5%).

## H1 (primary): where the slowdown happened. The pre-registered test is uninformative.
- **No trend slowdown to locate.** The pre-registered aggregate slowdown is D = £16 per job per year, with a 95% interval of −£505 to +£520. In only 1,069 of 2,000 bootstrap draws was D positive at all. The slowdown statistic is about the size of its noise.
- **The published mean did not slow either.** Its trend was £505 per job per year over 1997–2007 and £633 over 2010–2019 (£488 over 2010–2024).
- **The crisis was a fall in level.** In this measure, the crisis shows up as a drop in level between 2007 and 2010, from £55,465 to £53,343 on M(t), not as slower growth afterwards.
- **Shares of a near-zero total cannot be read.** The band shares of D are large and opposite in sign (tail −3.1, middle +7.1, top −2.9).
- **The mechanical verdict is an artefact.** Applied mechanically, the pre-registered rule returns "tail-concentrated" (R_tail = 1,401). This is a sign artefact the pre-registration did not anticipate:
  - the bottom percentiles are loss-making (P1 to about P5 are negative), so the tail's level share L_tail is −0.2%;
  - the tail's share of the slowdown S_tail is also negative, because the tail improved after 2010;
  - the ratio of two negatives is a large positive number.
- **Reading:** this classification is **not** a finding and is not used. H1 as specified cannot answer its question in these data, because there is no post-2010 trend slowdown in this measure to distribute.
- **S1 (2010–2024):** D = £104 (95% interval −£303 to +£529). The classification is "broad-based", with intervals that span every outcome. Equally uninformative.

## H2: did the tail lengthen? Not after 2010, on either the employment- or the firm-weighted measure.
| Statistic (EW), slope per year | 2010–2019 | 1997–2019 (excl. 2008–09) |
|---|---|---|
| log(P50/P10) | −0.014 [−0.028, +0.001] | **−0.019 [−0.023, −0.015]** |
| log(P90/P50) | +0.003 [−0.003, +0.009] | **+0.007 [+0.004, +0.010]** |
| log(P50 / mean of P5 and P15), the rounding sensitivity | **−0.022 [−0.038, −0.006]** | **−0.013 [−0.018, −0.007]** |

- **Pre-registered verdicts:**
  - **Lengthening tail:** no, in both periods. Over 1997–2019 the gap between the median job and the 10th-percentile job **narrowed** by about 1.9% a year.
  - **Widening top:** yes over 1997–2019; not significant over 2010–2019.
- **The loss-making fringe deepened.** In £ terms, the bottom one or two percentiles, which are loss-making, became more negative: P1 went from −£10,500 (1997) to −£22,000 (2007), −£19,500 (2019) and −£33,000 (2024). The log-ratio tests cannot capture this, because the values are negative.

## H3: sector mix. Fails its reconstruction check, so not interpreted.
- **Dropped sections:** H (transport and storage), L (real estate) and, in the pre period, A have suppressed cells at an endpoint. They account for 7% of employment.
- **Reconstruction gap:** the reconstructed aggregate differs from the published mean by up to 18% (pre) and 14% (post), against a pre-registered threshold of 5%.
- **The components are shown in `results/h3.json` but not used in the report.** The decomposition depends too much on which sections are suppressed.

## H4: size mix
- **Reconstruction:** within 4.4% of the published mean in every endpoint year, so it passes the 5% check.
- **The change is almost all within size bands:**

| Period | Change in mean | Within bands | Between bands (composition) | Cross |
|---|---|---|---|---|
| 1997–99 to 2005–07 | +£2,621 | +£2,606 | +£178 | −£164 |
| 2005–07 to 2017–19 | +£3,768 | +£3,845 | −£36 | −£41 |

- **Micro firms (1–9 employees):**
  - their employment share was about 20% at each endpoint (0.200, 0.192, 0.195);
  - their mean aGVA per job rose from £51,500 to £52,333 in the pre period, then **fell** to £50,833 by 2017–19;
  - over the same span, firms with 50–249 employees rose from £59,833 to £64,667, and firms with 250+ from £55,667 to £62,000.
- **Composition:** the size mix of employment did not move enough to matter.

## Post-hoc analyses (not pre-registered; written after the results above were seen)
**PH1: band trends, EW, £ per job per year, 1997–2007 → 2010–2019**

| Band | P1–5 | P6–10 | P11–25 | P26–50 | P51–75 | P76–89 | P90–95 | P96–99 |
|---|---|---|---|---|---|---|---|---|
| Pre | −467 | 14 | 269 | 320 | 537 | 794 | 1,101 | 1,741 |
| Post | 371 | 175 | 218 | 224 | 289 | 664 | 711 | 3,479 |

- **Slower:** every band from P11 to P95 grew more slowly after 2010 than before 2007.
- **Faster:** the tail (P1–10) and the very top (P96–99) grew faster.
- **Caveat:** these trends are descriptive and have no intervals.

**PH3: the crisis as a level shift (EW, 2007 → 2010, band averages)**
- **Tail rose:** P1–5 +£1,300 and P6–10 +£1,400.
- **Upper-middle fell:** P51–75 −£3,640, P76–89 −£6,036 and P90–95 −£5,250.
- **Top 4% rose:** P96–99 +£4,625.

**PH2: firm-weighted (FW) tail (Table 16)**
- **2010–2019:** log(P50/P10) fell, at −0.081 a year [−0.127, −0.034]. But P10 is only £500–£4,000 a job, so £500 rounding dominates.
- **1997–2019:** no trend (+0.001 [−0.034, +0.035]).
- **FW levels:** P10 fell from £4,000 (1997) to £500 (2007), then stayed at £1,000–£3,000. P1 fell from −£12,500 to −£27,000 between 1997 and 2007.
- **Reading:** counted by firms, the tail did deepen before the crisis, but **not after it**.

## What M3 supports, and what it does not
- **The tail is not where the post-2010 problem lies.** In the non-financial business economy measured by the ABS, the bottom tenth of jobs did not fall further behind the median after 2010, and their trend improved. The jobs that lost the most in the crisis, and grew more slowly afterwards, were in the middle and upper-middle of the distribution (P51–P95).
- **The deepening came earlier and at the fringe.** Where the low end did deepen, it did so before 2007 (firm-weighted P10), or among the loss-making 1–2% of jobs.
- **Limits:**
  - The ABS excludes finance. It measures output per job, not per hour, and it trims the top and bottom 1%.
  - The absence of a post-2010 trend slowdown here does not contradict the whole-economy slowdown in output per hour. The two measures differ in coverage, deflation and labour input, and M3 does not reconcile them.
  - The intervals reflect year-to-year noise only.
  - M3 is descriptive. It cannot separate firms getting weaker from jobs moving between firms.
