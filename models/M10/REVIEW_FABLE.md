# M10: second review and response

Reviewer: Fable 5.2 (Anthropic), 23 December 2026. It is a different model from the one that built the analysis, but it comes from the same company, so it does not replace a review by a model made elsewhere. The review below is its own text, unedited. The response comes first.

## Response

- **F1 and F2 (precision and timing of a trial): accepted.** Checked with separate code. A trial on a tenth of the money is much less precise, and jobs are counted after four years. Testing first is now worth GBP 0.31 to 0.51 for each GBP 1 of yearly budget and not GBP 1.40, and starting with a check is worth more unless a scheme is more likely to fail than to succeed.
- **F3 (small neighbourhoods): accepted.** Results for neighbourhoods with at least 2,000 jobs are given beside the first set.
- **F4 (ties): accepted.** After the correction there are no ties: 16 for a check, 5 for a trial, 4 for going ahead, 5 for doing nothing.
- **F5 (a programme that should not be funded): accepted.** The break-even point, about 12p a year for each GBP 1, is now stated.
- **F6 (every pound shows up as a local job): accepted** and stated on the card.
- **F7 to F9: accepted.** F7 is on the card. F8 strengthens the conclusion. F9 does not change it.

Corrected calculations: `after_second_review.py`, results in `results/second_review.json`. The planned analysis and its results were left as they were.

---

# M10 review: Local Growth Fund, what a trial could detect, and what a trial is worth

Reviewer model: **Fable 5.2 (model ID `claude-fable-5-2`)**. Second reviewer; I did not open `REVIEW_CLAUDE.md`, `reviews/` or `STATUS.md`. Working files: `WORK/fable/work_M10_M12/` (`a3.py`, `c1.py`, `f1.py`, `f2.py`, `f3.py`, `d1.py`).

## 1. Verdict

**Sound with corrections.** The arithmetic is right: I rebuilt Part A from the raw ONS workbook and the awards table and got every figure to the last digit, and my own simulations and closed-form calculations reproduce the council trials, the neighbourhood trials, Part F and all 30 cells of Part D. The main conclusion (a national before-and-after comparison could not have told a good fund from a useless one) is safe, and if anything understated. The faults are in what is built on top. (a) The sentence that a trial before roll-out is worth GBP 1.40 because "the neighbourhood design above would do that" joins a precision bought with half the whole fund to a trial costed at one tenth of a year's budget for three years; at that cost the same design is about ten times less precise. (b) The trial is read after four years but the decision model lets it report after three. (c) The neighbourhood percentages, and Part F most of all, rest on three unstated choices (which neighbourhoods are in the draw, exact jobs added to rounded published counts, and every pound of gain appearing as a job inside the area), and reasonable alternatives cut 94% to between 54% and 88%, and the 45% for a 10p programme to between 18% and 33%. (d) The count "check best in 16, test first in 7" awards five exact ties to one side by simulation noise. Part F itself has no coding error.

## 2. Findings

**F1. Major. The precision that makes "testing first" worth GBP 1.40 is not the precision of a trial at 10% scale.** `part_e.py` line 33; `CARD.md` "What testing first is worth"; `headline.json` `voi.neighbourhood_error`.
- What is wrong: Part D prices a trial at 10% of the yearly budget for three years (`f=.1`, `T=3`) and assumes it measures benefit to within 0.5. Part E then shows the neighbourhood design reaches 0.49, but computes that with `BUD/150`, where `BUD` is the full GBP 4.54bn (half the fund, about three years of the whole Local Growth Fund at roughly GBP 1.5bn a year). The card puts the two together: "worth GBP 1.40 ... if it measures the benefit to within about GBP 0.50. The neighbourhood design above would do that (0.49)".
- Effect: with one tenth of the money (three years at 10% scale of a fund this size), the same 150 projects give an error of 4.75 and a value of about GBP 0.24, the same as the council trial the card dismisses. Concentrating that smaller sum helps (15 projects of about GBP 30m in cash: error 1.47, value about GBP 0.75; 5 projects of about GBP 90m: 0.92, value GBP 1.06) but never reaches 0.5. The 0.49 is the precision of the fourth policy (start at full size with a comparison built in), not of testing first. So the comparison "at even odds it is worth the same as testing first" is between a check that spends ten times as much on the comparison and a test assumed to be equally precise. With consistent precision, starting with a check beats testing first in more cases than the card shows, not fewer.
- How checked: `d1.py` recomputes the standard error with the part E formula for any budget (reproduces 0.495 at the full budget) and feeds it to an exact version of the Part D formula (reproduces 1.40 at 0.5, and the `by_precision` row).
- Correction: either state that 0.49 needs the whole GBP 4.5bn and belongs to the "start with a check" policy, or compute the test-first value with the precision its own budget buys (0.9 to 1.5 for a fund of this size, value GBP 0.75 to GBP 1.06 at even odds, and a gain of GBP 0.06 at best, rather than GBP 0.38, when the scheme is expected to return GBP 1.20). Replace "16% of ten years' spending" accordingly (about 9% to 12%).

**F2. Moderate. The trial is read after four years; the decision model lets it report after three.** `part_cd.py` lines 34 and 42 (`T=3`) against lines 22 and 29 (jobs 2015 to 2019); card "What testing first is worth" and "Check, or wait?".
- Effect: the outcome is jobs four years on, and the small-area jobs record appears about a year after that. With a decision at year 5 instead of year 3 (exact formula, error 0.5): value of testing first at even odds 1.40 becomes 0.96; at an expected return of 1.20 testing first goes from +0.38 to -0.23 (worse than rolling out); starting with a check goes from +0.90 to +0.62; at an expected return of 0.80 the check goes from +0.32 to -0.32, so there it is no longer worth starting at all, and testing first falls from 0.84 to 0.52. Combined with F1 (error 1.5, decision at year 5) the even-odds value is GBP 0.51, not GBP 1.40.
- How checked: `d1.py`, rows "T 3 ... T 6".
- Correction: run Part D with `T=5` as the main case, or say that the three-year figure assumes an outcome that can be read a year earlier than the one used in Part C.

**F3. Moderate. The neighbourhood percentages (and Part F) depend heavily on small neighbourhoods and on adding exact jobs to rounded counts.** `part_cd.py` line 29, `part_f.py` lines 7 to 11; card "Choosing neighbourhoods by lot".
- What is wrong, first part: every funded area gets the same number of extra jobs (125 for a GBP 30m project) whatever its size, and the draw is from all 6,593 areas with more than 500 jobs. 125 jobs is 14% of an area with 500 to 1,000 jobs and 1.4% of one with over 5,000. I find that 70% of the average effect comes from the 43% of areas with under 2,000 jobs, and 35% from the 15% with under 1,000. A GBP 30m economic project in a residential area with 600 jobs is not a likely use of the money. If the draw is from areas with at least 2,000 jobs in 2015 (4,095 areas), the 150-project trial finds the 20p programme 54% of the time (not 94%), the 225-project trial 37% (not 80%) and the 300-project trial 27% (not 67%); for a 10p programme 18%, 13% and 10% (not 45%, 31%, 24%). If the extra jobs are in proportion to the area's size instead of equal, 150 projects give 41% at 20p and 14% at 10p.
- Second part: the published small-area job counts are rounded (to 100 below 1,000 jobs, 250 or 500 up to 5,000, and 1,000 above; 39% of areas show exactly no change from 2015 to 2019). The simulation adds unrounded jobs to these rounded figures. If the funded areas' counts are rounded the way the published record is, my simulation gives 88%, 54% and 16% for 150, 300 and 600 projects at 20p (card: 94%, 67%, 28%), and 33% and 11% for 150 and 300 projects at 10p (card: 45%, 24%). A real trial would use unrounded counts, which would also be somewhat less noisy, so this is a range, not a correction in one direction.
- How checked: `f1.py` (closed form, reproduces the card's 94.0, 80.2, 65.1 and Part F's 43.5, 21.9 before any change), `f3.py` (rounding; false-positive rate stays at 2%).
- Correction: give the result as a range and name the two choices; restrict the draw to areas that could host a project (for example at least 2,000 jobs, or the areas where actual fund projects were sited), and show the row for it. The card's 45% and 24% for a 10p programme should not be quoted without that range.

**F4. Moderate. "Starting with a check was best in 16, testing first in 7" counts five exact ties as wins for the check.** `part_cd.py` line 44; `headline.json` `voi.best_policy`; card "Check, or wait?".
- What is wrong: when the expected return is exactly GBP 1, the two policies have the same value by construction (the only difference between them is the scale of the first three years, multiplied by zero). In the json they differ by 0.0001 to 0.0007 because the simulated mean of 200,000 normal draws is not exactly zero, and `max` gives all five cells to "check".
- Effect: exact count is check 11, test first 7, tie 5, roll out 4, never 3. The card itself says the two are "worth the same" at even odds, so 16 against 7 overstates the case for the check.
- Also: "The check never cost more than its own price, GBP 0.02" is true analytically, but `check_minus_roll_min` in the json is -0.0238, again simulation noise. Use the exact normal formula (it is two lines) and both problems go.
- How checked: `d1.py` (closed-form expectation; reproduces all 30 `test` values to 0.005 and the count of 14 negative cells).

**F5. Moderate. Part F asks whether a weaker programme is "found", but by the model's own accounting a 10p programme should not be funded.** `part_f.py`; `part_e.py` line 34 (`*pv`); card "A weaker programme is harder to recognise".
- What is wrong: Part E converts yearly gain to benefit per GBP 1 by multiplying by 8.61 (ten years at 3.5%). On that scale the 20p yardstick returns GBP 1.72, 15p returns GBP 1.29, break-even is 11.6p, and 10p returns GBP 0.86, which loses money. The card's example of a "weaker programme" that the trial misses 55% of the time is therefore one the trial ought not to endorse. "Found" (different from zero at the 2.5% level) is not the Part D rule (roll out if the estimate, weighed with prior belief, is above GBP 1).
- Effect on the reader: the useful statement is how well the trial separates programmes on either side of break-even. The 150-project trial has an error of 5.8p a year. It would roll out a true 10p programme about 39% of the time and reject a true 15p programme about 28% of the time (my calculation from the card's 0.49). At break-even (11.6p) the significance test fires 55% of the time with 150 projects and 28% with 300.
- Unstated assumption underneath: the factor 8.61 assumes that the jobs effect seen in year 4 is present from year 1 and lasts unchanged for ten years. Nothing in the trial measures that.
- Correction: report Part F against break-even (11.6p) and 15p, give the two error rates above, and state the ten-year persistence assumption on the card.

**F6. Moderate (unstated assumption). Every pound of extra output is assumed to appear as a job inside the funded neighbourhood, at GBP 58,303 a job.** `part_cd.py` line 18 (`GPJ=58303.`), `part_f.py` line 6.
- 58,303 is the 2023 output per job in the eight large cities, taken from M9 (`models/M9/results/headline.json`, `eight_output_per_job`). It is an average, and the card does not mention it. Fund projects were largely transport and site works whose gains fall outside the small area, and gains that come as higher output per job produce no extra jobs at all. If half the gain shows up as jobs in the area, the 20p programme has the detection rates printed for 10p. The card warns that jobs moving from next door would count as gains (bias upward) but not about this (bias downward).
- Correction: state the conversion on the card and present the 10p row as also covering "20p, half of it visible as local jobs".

**F7. Minor. The 2014 to 2024 result is not robust to London.** `part_ab.py` line 33. Without London (the lowest award per head and the richest area) the 2014 to 2024 coefficient is 3.7% per GBP 100 with a standard error of 1.5 (p about 0.01); with London it is 2.8% [-0.4, 6.1] as printed. The card is right to say this is not an estimate of what the fund did, but "also not distinguishable from zero" depends on one area. The main 2014 to 2019 figure does not move (0.79, standard error 1.15). Intervals use normal, not t, quantiles with 38 areas and 4 coefficients; with t the main interval is [-1.4, 2.8], no change of substance.

**F8. Minor. Awards are counted in full against growth to 2019, though they were paid until 2020-21.** `part_ab.py` line 25. The smallest detectable effect per pound actually spent by 2019 is therefore larger than GBP 8.8. This strengthens the card's conclusion; it should be said.

**F9. Minor. "The council designs fail" partly reflects where the grid stops.** `part_cd.py` line 12 tries 1 in 2 and 1 in 4 only. Funding 6 of 150 eligible councils (the same degree of concentration as 150 of 1,200 neighbourhoods) finds the yardstick 50% of the time in my simulation (10 of 150: 28%; false-positive rate 3.5%). Still short of 80%, and it means about GBP 900m a council, so the verdict stands, but the contrast between councils and neighbourhoods is one of concentration, as the card's last sentence on firms says.

**Part F, as asked.** I rebuilt it twice (simulation with my own random assignment, and closed form). Results agree with `part_f.json` within simulation error (150 projects: 93.1 and 44.7 against 93.3 and 45.3; 300 projects: 66.2 and 22.1 against 66.7 and 23.7). The budget, deflator, eligibility rule and test are the same as in `msoa2`. `part_f_check.py` is not an independent check in substance (same data, same formula, same assumptions), but its arithmetic is right. The faults are F3, F5 and F6, which are about what the numbers mean, not how they were computed.

## 3. Numbers traced

| Number on the card | Theirs | Mine | Note |
|---|---|---|---|
| Areas; award per head min, median, max | 38; 51, 177, 306 | 38; 50.9, 177.4, 306.2 | rebuilt from workbook, lookup and `lgf.csv` |
| Total awards | GBP 9,081m | GBP 9,081m | three factsheets checked by eye (South East Midlands 261.34 including Northamptonshire 76.3; London 435.28; Humber 141.5) |
| Price level 2015 to 2020 | 0.8295 | 0.8295 | from Tables 5 and 10 directly |
| 2014 to 2019, % per GBP 100 | 0.70 [-1.31, 2.72] | 0.705 [-1.31, 2.72] | HC3 |
| GDP per GBP 1 | 2.15 [-4.0, 8.3] | 2.15 [-4.00, 8.30] | |
| Smallest detectable effect | 8.79 | 8.79 | 44 times the yardstick |
| 2014 to 2024 | 2.85 [-0.42, 6.12] | 2.848 [-0.42, 6.12] | 3.73 (se 1.52) without London |
| Placebos | -1.03, -0.08 | -1.025, -0.082 | |
| Eligible councils, 2014 | 147 | 147 | |
| Councils by lot, six designs | 10.6, 21.0, 6.6, 11.2, 5.2, 9.7 | 8.5, 21.3, 5.8, 10.5, 6.0, 8.3 | own simulation, 1,500 draws |
| Best council design at five times the effect | 99% | 98.7% | |
| Neighbourhoods eligible; all | 6,593; 6,791 | 6,593; 6,791 | |
| Spread of job growth | 0.201 | 0.201 | kurtosis 15; 39% of areas exactly zero |
| 600, 300, 225, 150 projects at 20p | 28, 67, 80, 94 | 27.6, 65.1, 80.2, 94.0 (closed form); 93.1 and 66.2 (simulation) | |
| Part F at 10p: 150, 300 | 45.3, 23.7 | 43.5, 21.9 (closed form); 44.7, 22.1 (simulation) | |
| Part F at 5p, 15p, 150 projects | 14.0, 76.7 | 14.6, 76.1 | |
| Value of testing first, even odds | 1.40; 16% of ten years | 1.401; 16.3% | exact formula |
| Ten years discounted | 8.61 | 8.608 | |
| Range over prior spread | 0.24 to 3.21 | 0.23 to 3.22 | |
| Expected 1.20: check, test | +0.90, +0.38 | +0.903, +0.381 | |
| Expected 1.50: check, test | +0.40, -0.90 | +0.407, -0.898 | |
| Expected 0.80: test, check | 0.84, 0.32 | 0.845, 0.323 | |
| Cells where testing first loses | 14 of 30 | 14 of 30 | |
| Best policy counts | 16, 7, 4, 3 | 11, 7, 4, 3 and 5 ties | F4 |
| Neighbourhood error | 0.49 | 0.495 | at the full GBP 4.54bn only (F1) |
| Council error and worth | 5.1; 0.22 | by precision 5.0: 0.233 | |
| Firms: 400; 6,400; 40,000; 144m | 398; 6,374; 39,836; 144.3m | 398; 6,374; 39,836; 144.3m | formula only |

Not checked: the placebo-window power simulation of Part B (I checked only that 2.5% at zero and 25% at GBP 5 are consistent with a standard error of about 3.1); the Growth Vouchers inputs (standard errors 0.014 and 0.022, sample sizes, GBP 1,714, turnover GBP 773,000) and the grant figure (GBP 531m over 1,688 firms) against their sources; 35 of the 38 factsheets; the assignment of councils to partnerships beyond confirming that all 296 English councils are placed once and the four hand corrections are applied.

## 4. How to make it better

1. **Can the outcome be made quieter, so that smaller and cheaper trials work?** Data: Business Register and Employment Survey, open access, small areas, every year 2015 to 2023 (Nomis); and the ONS "UK small area gross value added estimates" (output for small areas, which I believe run from 1998; I have not confirmed the latest year or that they exist at this exact geography). Method: use several earlier years of each area's own jobs as covariates and several later years as outcomes (McKenzie 2012, "Beyond baseline and follow-up: the case for more T in experiments", Journal of Development Economics), and repeat the power calculation; with output as the outcome the jobs-per-pound conversion (F6) is no longer needed. What would change the advice: if the error of a GBP 450m trial fell below about 0.75, testing first at 10% scale would be a real option for a fund of this size, and F1 would be answered in the report's favour; if not, Recommendation 10.1 should say that only a comparison built into a full start can reach the precision needed.

2. **Do neighbourhood gains come from next door?** Data: the same small-area job counts for rings of adjoining areas. Method: add to the simulated trial a share of jobs displaced from neighbours and see how the estimate and its power change when neighbours are in the comparison group or excluded; calibrate the share from Einiö and Overman (2020), "The effects of supporting local business: evidence from the UK" (Regional Science and Urban Economics), who found gains inside small funded areas matched by losses just outside, and from Criscuolo, Martin, Overman and Van Reenen (2019, American Economic Review) on Regional Selective Assistance. What would change the advice: if displacement of the size those studies report halves the net effect, the 150-project trial has the power printed for 10p, and the recommendation should require the trial to be judged on the funded area plus its neighbours.

3. **What separates schemes just above and just below break-even?** No new data. Replace the significance test in Parts C and F with the Part D decision rule and report, for each design, the chance of rolling out a scheme worth GBP 0.86 and of stopping one worth GBP 1.29 (Claxton 1999, "The irrelevance of inference", Journal of Health Economics, is the standard argument for judging a trial this way). Use the exact formula so that ties and simulation noise disappear (F4). What would change the advice: if no affordable design gets both error rates under, say, 20%, the report should say that a trial can screen out failures and confirm clear successes but cannot rank middling schemes.

Other reading that bears on Part A: Abadie, Athey, Imbens and Wooldridge (2020, Econometrica) on standard errors when the 38 areas are the whole population rather than a sample, and Neumark and Simpson (2015), "Place-based policies", Handbook of Regional and Urban Economics, for effect sizes against which the 20p yardstick can be judged.
