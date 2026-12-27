M3 asks where in the firm productivity distribution the UK's productivity problem lies, and whether the low-productivity "tail" lengthened. It is a project model, built and run by the authors of this report, and is not a published source.

Data:
- **Source:** the ONS ABS firm-level datapack for 1997–2024, published 16 December 2026 (official statistics in development).
- **Measure:** approximate GVA per job in 2024 prices. Each firm's value is given to all of its jobs, and jobs are IDBR headcount, not hours.
- **Coverage:** the ABS-covered UK non-financial business sector. It excludes finance, most agriculture, public administration, publicly provided education and health, and the self-employed.
- **Trimming and rounding:** the lowest and highest 1% of observations are trimmed, and values are rounded to £500.
- **Survey change:** the series joins the ABI (up to 2008) to the ABS (2008 onwards), and continuity across the join is not tested.
- **Weighting:** employment-weighted (EW) unless stated otherwise.

Pre-registered analyses (frozen before any numbers were read):
- **H1, where the slowdown happened.** This compares trend growth of percentiles P1–P99 in 1997–2007 against 2010–2019. The change is measured as the pre-2007 trend minus the post-2010 trend, so a positive value means slower growth after 2010 and a negative value means faster growth. The aggregate change is £16 per job per year, with a 95% interval from −£505 to +£520. That is too imprecise to share out, so H1 is **not interpretable**.
- **H2, did the tail lengthen.** The test is the trend in log(P50/P10).
  - **2010–2019:** −1.4% a year, with a 95% interval from −2.8% to +0.1%. There is no statistically significant lengthening, but this is not proof of none.
  - **1997–2019, excluding 2008–09:** −1.9% a year (the gap narrowed), while log(P90/P50) rose 0.7% a year. Both intervals exclude zero.
  - **Rounding:** worst-case £500 rounding does not flip the signs.
- **H3, sector mix.** This fails its pre-registered reconstruction check and is not interpreted.
- **H4, size mix.** Almost all change is within size bands. Firms with 1–9 employees held about 20% of jobs throughout. Their mean aGVA per job was 99.7% of the published mean in 1997–99, 94.0% in 2005–07 and 82.2% in 2017–19. This is descriptive.

Post-hoc analyses, which are exploratory and carry no intervals, are in `RESULTS.md`. They are not used for confirmatory statements.

Checks on the model:
- **Re-implementation:** an independent re-implementation from the pre-registration alone reproduced every point estimate.
- **Review:** Sol's adversarial review found 5 major, 4 moderate and 2 minor issues, and no critical ones. All were accepted and corrected in `RESULTS.md` v2; v1 is kept.
- **What it is not:** M3 is descriptive. It is not a measure of whole-economy output per hour.
