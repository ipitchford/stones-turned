M4 asks how long consent for nationally significant infrastructure takes in England and Wales and where the time goes, and how far approved end dates move on the Government Major Projects Portfolio. It is a project model, built and run by the authors of this report, and is not a published source.

Data:
- **Consent:** the Planning Inspectorate's register of Nationally Significant Infrastructure Project applications, downloaded 21 December 2026. It has 290 projects, 213 of them with an application date.
- **Stages:** each project's dates divide its consent into five stages:
  - S1, application to acceptance;
  - S2, acceptance to the start of examination;
  - S3, examination;
  - S4, close of examination to the Examining Authority's recommendation;
  - S5, recommendation to the final decision.
- **What the register leaves out:**
  - pre-application time;
  - extensions of the decision deadline;
  - the date of a first decision that was later quashed and redetermined. S5 for a redetermined case therefore runs to the final decision.
- **Major projects:** the published Government Major Projects Portfolio data, with releases labelled 2020–2024 plus NISTA's 2025 and 2026 annual-report data. The release labelled 2020 holds September 2019 data. A project is identified by its normalised GMPP ID.

Pre-registered analyses (frozen at commit 150da72, before any numbers were read):
- **A1, did consent lengthen.** The measure is Kaplan–Meier time from application to decision by application cohort.
  - **Medians:** 502 days for applications made in 2011–14 and 562 days for 2019–22. The 75th percentile rose from 533 days to 835.
  - **Test:** log-rank p = 1.5 × 10⁻⁶, so the result is **lengthened**. It survives excluding cases whose S5 exceeded 365 days.
- **A2, which stage grew.** This compares the change in mean stage length between stages ending in 2012–15 and those ending in 2020–23. A positive change means a longer stage in 2020–23.
  - **Changes:** S2 rose by 48.7 days (30.9 to 66.8) and S5 by 129.3 days (44.5 to 220.8).
  - **Main contributor:** the pre-registered rule names S5, but this is not robust. Excluding S5 values over 365 days, which mostly reflect redetermination after legal challenge, cuts the S5 change to 39.0 days, below S2.
  - **The +192-day sum** of the stage changes is not a change in total consent time.
- **A3, intervals over the statutory period,** by year of decision.
  - **Decisions:** the share issued more than 92 days after the recommendation was 2 of 45 (4.4%) in 2012–15, 22 of 49 (44.9%; 95% interval 31.9% to 58.7%) in 2020–23, and 25 of 59 (42.4%) in 2024–26.
  - **Not breaches:** these are not counts of legal deadline breaches, because section 107 of the Planning Act 2008 allows extensions and the register does not record them.
  - **Examinations over 184 days:** 5 of 49 in 2020–23, and none in the other periods.
- **A4, sectors, decisions 2016–2026.** Median S5 was 92 days for both energy (n=90) and transport (n=49). Median total time was 528.5 and 538 days.
- **B1, end-date movement, 2020–2024 releases.** The 2025 and 2026 releases fail the pre-registered rule that at least 80% of end dates be parseable as dates, and are dropped.
  - **Sample:** 248 of the 374 IDs seen in the kept releases have end dates in at least two releases.
  - **Movement**, from first to last appearance: 44.4% moved later, 44.4% were unchanged and 11.3% moved earlier; 29.0% moved later by a year or more.
  - **Median and sector:** the median movement is 0.0 years. Infrastructure and Construction projects do not differ from others.
  - **Scope:** these figures describe the 248 IDs, not the whole portfolio.
- **B2, early warning.** Of 213 IDs with a first traffic-light rating, the 59 first rated Red or Amber/Red slipped a median 0.49 years, against 0.0 for the other 154.
  - **Interval:** the 95% interval for the difference runs from 0.0 to 1.25.
  - **Classification:** **not predictive** under the pre-registered rule.

Post-hoc analyses, labelled as such, are in `RESULTS.md`:
- **Range end dates:** reading the 2025–26 range end dates at their mid value makes Red ratings predictive.
- **Long decision stages:** the median S5 stayed at 90–92 days, while the 75th percentile rose from 92 to 242 days.
- **Withheld end dates:** the share of end dates not published as dates rose from 4.2% (2020) to 26.2% (2026).

None of these is used for a confirmatory statement.

Checks on the model:
- **Re-implementation:** an independent re-implementation from the pre-registration alone reproduces every v2 point estimate.
- **Review:** Sol's adversarial review found 3 major, 6 moderate and 3 minor issues, and no critical ones. All were accepted and corrected in `RESULTS.md` v2; v1 is kept.
- **What it is not:** M4 is descriptive. It measures elapsed time and published end dates, and identifies no causes.
