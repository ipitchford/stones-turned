# M7: local plans, planning permission and housebuilding (pre-registration)

Written 2026-12-23, before any outcome value was read. Known beforehand: file layouts, the number of planning authorities a year, and the distribution of plan adoption dates.

## Question
Does adopting a strategic local plan under the Planning and Compulsory Purchase Act 2004 (a) make refusal of large housing schemes less likely, and (b) raise housebuilding?

## Data
- **Decisions:** MHCLG PS2 open data to September 2026, by district planning authority and quarter. Major dwellings: granted and refused.
- **Building:** MHCLG Live Table 122, net additional dwellings by district, 2001-02 to 2025-26. Dwelling stock: Live Table 125.
- **Plans:** Planning Inspectorate, plans containing strategic policies, December 2026.
- Financial years (April to March) throughout. Year t means the year starting in April t. Sample: 2001 to 2025.

## Units
District-level planning authorities in England that existed for at least 10 years of the sample. National parks and development corporations are excluded, as are the "(within National Park boundaries)" part-authorities. An authority abolished by reorganisation is kept until its last full year. A successor authority enters as a new unit only if it exists for 10 years (so those created from 2019 are dropped, and those created in 2009 are kept).

## Treatment
Year of first adoption of a plan containing strategic policies. A joint plan counts for each authority it names. An adoption counts for year t if the date falls in April t to March t+1. Authorities with no adoption by March 2026 are never treated in the sample. A successor created in 2009 is treated on its own first adoption, and is dropped if a predecessor district had adopted before the merger. The crosswalk from plan names to authorities is written by hand from names and dates only, before outcomes are merged.

## Outcomes
- **Y1 (primary): refusal share.** Major dwelling applications refused, divided by granted plus refused, in a year. Years with fewer than 3 decisions are missing.
- **Y2 (primary): net additional dwellings per 1,000 existing dwellings** (stock at the start of the year, or the nearest earlier year available).
- **Y3 (secondary): major dwelling permissions per 1,000 existing dwellings** (number of applications granted, not homes).
- **P1 (placebo): refusal share for householder developments** (extensions and similar), which strategic housing policies should hardly affect.

## Estimator
Callaway and Sant'Anna group-time effects with not-yet-treated (including never-treated) authorities as controls, no covariates, unweighted. A plan under examination already carries weight, so two years of anticipation are allowed: the base year is g-3. Cohorts with fewer than 3 authorities are dropped.

- **Headline effect:** the average over event years 0 to 5, where each event-year effect weights group-time effects by cohort size, and the six event years count equally.
- **Longer run:** the average over event years 3 to 7, because homes take years to build.
- **Inference:** 999 multiplier or cluster bootstrap draws by authority; 95% percentile intervals. The two primary outcomes are tested at 5% with a Holm correction.
- **Pre-trends:** event years -8 to -4 relative to g-3, reported with a joint test. If the average pre-trend is larger than half the headline effect and its interval leaves out zero, the outcome is reported as "not interpretable".

## What counts as what
- Smallest effects of interest: a fall of 3 percentage points in Y1, and a rise of 10% of the pre-adoption mean in Y2.
- **Supports 11.1:** Y1 falls or Y2 rises with an interval that excludes zero, and P1 shows no effect of similar size.
- **Counts against 11.1:** intervals for both exclude effects as large as the smallest effect of interest in the favourable direction, or either moves significantly the wrong way.
- **Otherwise:** inconclusive, with the smallest effect that the design could have detected.

## Fixed robustness checks
1. Never-treated plus authorities treated at least 6 years later as controls.
2. Within-region comparison: outcomes demeaned by region and year (London, South East and East together; the rest together).
3. Excluding 2020-21 and 2021-22.
4. No anticipation (base year g-1).
5. Adoptions after the National Planning Policy Framework of March 2012 only.
6. Weighted by dwelling stock.
7. Dose: replacement plans. A second event, the adoption of a later full plan at least 5 years after the first, estimated the same way with authorities whose first plan has not been replaced as controls.

## Limits known in advance
Authorities choose when to adopt. Those that adopt late are often short of land or politically divided, and fixed differences are removed but changing ones are not. Adoption of a plan is not the same as Recommendation 11.1, which would guarantee permission to schemes that follow the plan: this tests whether plans matter now, when they do not guarantee it.

## Amendment 1 (2026-12-23, after the crosswalk was built and before any outcome was read)
- 326 authorities have 10 or more years; 321 adopted a plan by March 2026; five never did (Medway, Basildon, Castle Point, Ashfield, St Albans).
- A group-time effect needs at least 10 control authorities, otherwise it is dropped. Event-year averages use whatever cohorts remain.
- For a group-time effect at year t, controls are authorities whose adoption year is later than max(t, g-3) + 2, or never.
- Stock for Y2 and Y3 is the Live Table 125 figure for 31 March at the start of the financial year.

## Correction (2026-12-23, after the results)
Robustness check 1 was coded so that controls adopted at least seven years later, not six. With six, as planned, the change in refusals is -0.83 points (-4.94 to 2.11), where -1.39 had been given. The independent rebuild has -0.82.

## After review (2026-12-23)
A Claude reviewer who had not built the model checked it line by line (`REVIEW_CLAUDE.md`).
- **Correction.** Plan rows for the national parks had been matched to Northumberland and New Forest councils. They are now dropped. Refusals -3.63 (-6.65 to -0.92), homes +0.40 (-0.57 to 1.25).
- **The check that leaves out the Covid years tests nothing.** No outcome after 2019-20 enters the estimates in any case, because fewer than 10 councils without a plan are left.
- **Added checks:** comparison councils that adopt at least four or five years later.
- **Departure not recorded before:** the rule for councils created in 2009 was not applied separately. They are followed from 2009 like any other council.
- The average refusal share is now the average before adoption (28%). The average over all years (23%) had been given.


## Added 23 December 2026, after the second review (Fable 5.2)

The calculations in `after_second_review.py` were decided on after the results were known, in answer to the points in `REVIEW_FABLE.md`. They are corrections and extra checks, not planned tests.
