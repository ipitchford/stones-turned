# M7: second review and response

Reviewer: Fable 5.2 (Anthropic), 23 December 2026. It is a different model from the one that built the analysis, but it comes from the same company, so it does not replace a review by a model made elsewhere. The review below is its own text, unedited. The response comes first.

## Response

- **F1 (London): accepted.** Checked with separate code. The card and the text now give the figure without London, -2.49 [-5.34, 0.28], and the nine-region comparison.
- **F2 (comparison groups): accepted.** The gap on the same councils and years is on the card. The text no longer explains it, because the cause was not tested.
- **F3 (fewer refusals, not more approvals): accepted** and stated on the card.
- **F4 ("without a plan"): accepted.** Those councils had older plans.
- **F5 (building already rising): accepted** and stated beside the 15% limit.
- **F6 (what the rebuild was given): accepted.** The rebuild took the list of councils and adoption years as given.
- **F7 (small points): noted.** None changes the result against the report. The two missed review rows touch one check only.

Corrected calculations: `after_second_review.py`, results in `results/second_review.json`. The planned analysis and its results were left as they were.

---

# M7 review: local plans, refusals and house building

Reviewer model: Claude Fable 5.2 (model ID `claude-fable-5-2`). Second reviewer; I did not open `REVIEW_CLAUDE.md`, `reviews/` or `STATUS.md`.
Working files: `WORK/fable/work_M7_M11/` (`panel_mine.py`, `est_mine.py`, `var1.py` to `var4.py`).

## 1. Verdict

**Sound with corrections.** The code does what the plan says. I rebuilt the panel from the raw files and wrote my own estimator; every headline number reproduces to the last digit. I found no join, unit, base-year or weighting error that changes a number in the card. The fault is in what the headline can bear. The fall in refusals of 3.6 points is not robust to two choices that are as defensible as the ones made: leaving out London (2.5 points, interval includes zero) and comparing within the nine regions (2.3 points, interval includes zero). The 32 London boroughs alone show a fall of 11 points against a comparison group that is almost wholly outside London. The card also leaves out its own result that the number of refusals fell while the number of approvals did not rise, which changes what the fall in the refusal share means. The house-building result (no detectable change) stands.

## 2. Findings

**F1. Major. The headline fall in refusals depends on London.** `estimate.py` line 15 (control set), `robust.py` line 10 (the only regional check), `CARD.md` "Refusals".
- What is wrong: 25 of the 33 London boroughs adopted in 2010–2012, and London boroughs make up 0–11% of the comparison councils in any year (0–2% from 2010). So the London boroughs are compared with late adopters elsewhere in England. The pre-set regional check pools London with the South East and East, so it cannot separate a London trend from a plan effect. London boroughs were also never "without a strategic plan": the London Plan is part of each borough's development plan throughout.
- Effect: all councils −3.63; London boroughs as the treated group against all controls **−10.97**; the other councils **−2.55**. Leaving London out altogether: **−2.49 [−5.26, 0.43]** (289 councils, 299 draws). Outcomes demeaned by the nine regions and year: **−2.28 [−5.04, 0.14]**. Neither interval excludes zero. London boroughs against the few London controls (median 4) give +2.5, which is too thin to read. Homes without London: +0.17 [−0.74, 1.08].
- How checked: `var3.py b`, `var4.py`. These are my post-hoc checks, not pre-registered ones, and should be labelled so.
- Correction: add both checks to `robust.py` and to the card. Replace the bare headline with: "a fall of 3.6 points [0.9, 6.6]; outside London 2.5 points [−0.4, 5.3], which is not distinguishable from zero". The pre-registered verdict "supports 11.1" should not be drawn from Y1.

**F2. Major. The gap between the 3-year and 6-year comparison groups is real, not noise, so the design cannot tell a fall of 4 points from none.** `robust.py` lines 13–14; `CARD.md` first weak spot.
- What is wrong: the card says the 6-year figure "is not distinguishable from zero" and offers one explanation (refusals rising in councils about to adopt). Two things are missing. First, the stricter rule also drops group-time cells, so the four figures (3.6, 2.8, 1.3, 0.8) mix a change of comparison group with a change of sample. On the same cells the contrast is sharper: **−4.03** with the 3-year group against **−0.83** with the 6-year group. Second, that difference is itself significant: **−3.20 [−5.30, −0.18]**. Councils that adopt 3–5 years later and councils that adopt 6 or more years later are on different paths, so parallel trends fails for at least one of them, and the data do not say which.
- The card's explanation is not supported by its own event study: treated councils 4 and 5 years before adoption show no rise relative to later adopters (+0.66 and −0.05 against the base year).
- Effect on the conclusion: the honest range for the fall is about 1 to 4 points, with zero inside it.
- How checked: `var1.py`, `var3.py c`.
- Correction: report the same-cell figures and the test of the difference; drop "Part of the main result may be refusals rising in councils that were about to adopt" or mark it as untested.

**F3. Moderate. The card omits that refusals fell in number while approvals did not rise.** `results/robust.json` keys `added_refusals_per_1000|ref1k` and `added_decisions_per_1000|dec1k`; `CARD.md` "Refusals" and "Permissions".
- The results file holds: refusals per 1,000 homes −0.027 [−0.048, −0.008] (pre-adoption mean 0.114, so about a quarter fewer); decisions per 1,000 −0.027 [−0.070, 0.012]; approvals −0.000 [−0.031, 0.026]. The whole fall in the refusal share is fewer refused applications. No more schemes were approved and no more homes were built.
- Effect: a reader of the card will take "refusal share fell" to mean that schemes found it easier to get permission. The results fit better with fewer off-plan applications being made or decided after adoption. That bears directly on Recommendation 11.1.
- Correction: add one sentence: "The number of large schemes refused fell by about 0.03 per 1,000 homes [0.01, 0.05]; the number approved did not change. The lower refusal share reflects fewer refusals, not more approvals."

**F4. Moderate. "Without a plan" misdescribes the comparison.** `CARD.md` Method ("too few councils were still without a plan") and title question.
- Councils that had not adopted a 2004-Act plan still had a development plan: saved policies of pre-2004 local plans and unitary development plans, and in London the London Plan. The contrast measured is a new-style strategic plan against an ageing old-style one. Many early core strategies (2006–2012) also allocated no sites, so they could not do what Recommendation 11.1 relies on.
- Correction: "councils that had not yet adopted a plan under the 2004 Act (they still had older saved plans)".

**F5. Moderate. The homes result leaves out a pre-trend of the same size as the estimate.** `results/main.json` Y2: `pre` −0.37 [−0.92, 0.09], `pretrend_joint_p` 0.059; check 4: pre −0.74 [−1.36, −0.29], joint p 0.011.
- Building was already rising in adopting councils relative to the comparison before the base year. The pre-registered rule is not triggered (the interval includes zero), but the upper bound "a rise of up to 15% is not ruled out" assumes parallel trends. The estimate changes sign with the base year: +0.40 from g−3, +0.47 from g−2, −0.21 from g−1 with the same controls (my `var1.py`).
- Correction: add "building was already rising before adoption (joint test p = 0.06), so the upper bound is generous".

**F6. Minor. The rebuild did not test the step where the known error was.** `reimpl/SPEC.md` hands over `units.csv` with the adoption years. The national-park error was in the crosswalk, which the rebuild took as given. The card's "from the written specification alone" should add "using the same list of councils and adoption years". I checked the adoption years of all 80 councils with g ≥ 2017 or never against the Planning Inspectorate file and against what I know of those plans, and found none wrong.

**F7. Minor. Smaller points, none of which moves the headline against the card.**
- Four councils in the two-council cohorts of 2024 and 2025 are dropped entirely (`estimate.py` line 26), though they are valid not-yet-treated controls up to 2019. Keeping them as controls gives −4.48 [−6.82, −1.93] and lets 2020 enter. This is disclosed in the plan; it costs precision in the thinnest cells.
- `crosswalk.py` line 38–39: a review row is dropped when two authority names both prefix it. "Wyre Forest … Local plan Review" (2022) matches Wyre and Wyre Forest and is lost; "Folkestone & Hythe … Core Strategy Review" (2022) fails on "&" against "and". Only check 7 is touched (two of about 206 comparison councils wrongly counted as not replaced after 2022).
- Northumberland is treated as adopting in 2021–22, though three of its predecessor districts adopted core strategies in 2007. Disclosed as a departure; one council.
- Joint plans (Central Lincolnshire, Gloucester–Cheltenham–Tewkesbury, North and West Northamptonshire and others) adopt together but the bootstrap resamples councils singly, so intervals are a little narrow.
- The bootstrap re-applies the 10-control rule to distinct resampled councils, so cells with 13–19 controls drop out of many draws. The rebuild held cells fixed and got nearly the same interval, so this does not matter here.
- The card mixes the comparison window ("at least three years later") without saying that later means later than the year being compared, not later than the adopter. Worth one clause.

## 3. Numbers traced

Recomputed from raw PS2, Live Tables 122 and 125 and `units.csv`, with my own panel build and estimator.

| Number | Card | Mine |
|---|---|---|
| Councils / adopters | 322 / 317 | 322 / 317 |
| Panel values (Y1, Y2, Y3, P1, 7,881 rows) | – | identical to 1e-14 |
| Refusal share before adoption | 28% | 27.7% |
| Refusals, event years 0–5 | −3.63 [−6.65, −0.92] | −3.630 [−6.56, −1.15] (299 draws) |
| Refusals, years 3–7 | −2.80 | −2.797 |
| Homes | +0.40 [−0.57, 1.25] | +0.401 |
| Homes mean before adoption; upper bound | 8.1; 15% | 8.07; 15.4% |
| Homes from the year before adoption | −0.31 | −0.313 |
| Permissions | −0.000 | −0.0001 |
| Placebo | −0.06 | −0.056 |
| Fall by wait of 3, 4, 5, 6 years | 3.6, 2.8, 1.3, 0.8 | 3.63, 2.79, 1.33, 0.83 |
| Nothing after 2019–20 enters | stated | confirmed (last cell 2019) |

Also checked: base year g−2, g−4, g−5 and three- and five-year average bases give −3.3 to −4.4, so the base year is not the problem. By cohort: 2006–11 −4.2 [−7.6, −1.0]; 2012–14 −0.2 [−5.3, 4.9]; 2015–19 −7.1 [−14.4, −1.3].

Not checked: intervals for the post-2012 and replacement-plan checks (point estimates read from `robust.json` only); the Holm step; the placebo under the alternative controls; the full crosswalk for cohorts before 2017 beyond spot checks.

## 4. How to make it better

1. **Date the plan that allocates sites, not the first strategy.** Question: does a plan that names sites change refusals and building? Recommendation 11.1 works through allocated sites, and many early core strategies had none. Data: `data/raw/pins_localplans/other_202612.xlsx` (already in the project; plan name and adoption date for site-allocation and local plan part 2 documents), joined to the strategic list; single-document local plans count on their own date. Method: the same estimator with "first adopted plan containing housing allocations" as the event, within region, London reported apart. A clear fall in refusals and a rise in approvals at this event, with none at strategy-only adoption, would support 11.1; nothing at either would count against it.

2. **Use the plan going out of date as a second event.** Question: do refusals and building change when a plan passes five years old and loses weight in decisions? This tests the same mechanism from the other end, with many events after 2012 and many comparison councils, where the present design runs out of controls in 2019. Data: adoption and review dates already in `plan_events.csv`; MHCLG Housing Delivery Test results by council, 2018 to 2023 (published tables; I am not certain every year is still online). Method: event study around the fifth anniversary against councils with plans two to four years old; add the delivery-test "presumption" flag as a further event. If refusals fall and appeals rise when a plan ages out, the refusal share is the wrong outcome and the report should say so.

3. **Count appeals and homes, not only council decisions.** Question: did adoption change what finally got permission? Data: the Planning Inspectorate's Casework Database (public CSV, appeal-level, with planning authority, decision and date; I believe it flags major housing appeals but am not sure of the field). Method: add appeals allowed to approvals and re-estimate the final refusal share and final approvals per 1,000 homes; run a Rambachan–Roth sensitivity analysis on the homes pre-trend. If plan-less councils lose more appeals, the 3.6-point gap in council decisions overstates the difference in outcomes.

Reading, from memory and not checked online: Callaway and Sant'Anna (2021, *Journal of Econometrics*) for the estimator; Rambachan and Roth (2023, *Review of Economic Studies*) and Roth (2022, *AER: Insights*) on pre-trends; Hilber and Vermeulen (2016, *Economic Journal*), who treat council refusal rates as endogenous to demand and instrument them; Lichfields' "Planned up and be counted" and "Start to Finish" reports on plan coverage and build-out times.
