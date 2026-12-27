# M7: review by Claude, 23 December 2026, and response

The reviewer was a separate Claude instance that had not built the model and was asked to find faults. This is not a review by a second kind of model: that is still to be done, and will be filed as `REVIEW_SOL.md`. Figures in the review are those of the version it read.

## Response

1. Corrected. Results rerun.
2. Stated on the card and in the text; the no-Covid check is recorded as testing nothing.
3. Added: the fall against comparison councils three, four, five and six years later, on the card and in the text.
4. Added to the card.
5. Added to the card, from the rerun.
6. Added to the card.
7. Corrected: average before adoption.
8. Reworded to "no change was detected".
9. Added: ten or more homes, appeals not counted.
10. Recorded in PREREG.md.

---

# M7: review

**Verdict: sound with corrections.** The estimator does what the plan says. I rebuilt it separately from `panel.csv` and got the same four headline effects to three decimals (refusals -3.626, homes +0.418, permissions +0.001, placebo -0.054). The intervals hold up with a different bootstrap. One authority is wrongly dated, which moves the homes figure from +0.42 to +0.40. The larger faults are in the card. It implies that outcomes to 2025-26 were used, when none after 2019-20 enters any estimate. It gives the wrong base for the refusal fall. It leaves out three results that weaken the finding.

## Findings

1. **Moderate (changes a card number). Northumberland is given the national park's plan date.** `crosswalk.py:37`.
   - The prefix match ("name starts with the authority's name") assigns "Northumberland National Park" (25 March 2009) to Northumberland council. The council's own first plan was adopted on 31 March 2022.
   - So g is 2008 instead of 2021. The unit begins in 2009, so it never contributes as treated, and it is wrongly removed from the controls. The rebuild inherited the error because it was given `units.csv`.
   - Corrected, using the project's own `run()`, seed and 999 draws:

   | Outcome | Card | Corrected |
   |---|---|---|
   | Refusals | -3.63 [-6.72, -0.91] | -3.63 [-6.65, -0.92] |
   | Homes | +0.42 [-0.56, 1.27] | **+0.40 [-0.57, 1.25]** |
   | Upper limit for homes | 16% | **15%** (1.246 / 8.07 = 15.4%) |
   | Permissions | +0.001 [-0.030, 0.026] | -0.000 [-0.031, 0.026] |
   | Placebo | -0.05 [-1.16, 0.81] | -0.06 [-1.13, 0.82] |
   | Late adopters as controls | -0.83 [-4.93, 2.11] | -0.83 [-4.89, 2.08] |

   - Correction: drop plan rows containing "National Park" before matching. The same rule wrongly gives New Forest three park rows (2010, 2019 and one undated), which affects only check 7. Rerun `crosswalk`, `panel`, `estimate`, `robust`, `headlines` and `cards`. M13 line P1 uses 0.42 (standard error 0.47) and needs the new figure.

2. **Major (misleads). No outcome after 2019-20 is used.** `CARD.md:3`; cause at `estimate.py:15-17`.
   - The card says "financial years 2001-02 to 2025-26". From 2020-21 fewer than ten councils are far enough from adoption to serve as controls, so every later cell is dropped, at all horizons.
   - Of the 317 adopters, 284 enter the year-0 effect and 198 the year-5 effect. No council that adopted after 2019-20 contributes as an adopter.
   - This is why check 3 (excluding 2020-21 and 2021-22) equals the headline exactly. That check tests nothing, and `PREREG.md` does not say so.
   - Correction: "The data run to 2025-26, but the comparison needs at least ten councils still without a plan, so no outcome after 2019-20 is used, and nothing here tests plans adopted since then." Add a note on check 3 to `PREREG.md`.

3. **Major (understated). The fall in refusals depends on which councils are the controls, and it fades quickly as they change.** `CARD.md:13`.
   - Minimum years until the control councils adopt, and the estimate:

   | Controls adopt at least | Change in refusals |
   |---|---|
   | 3 years later (headline) | -3.63 [-6.65, -0.92] |
   | 4 years later | -2.79 [-5.68, -0.07] |
   | 5 years later | -1.33 [-4.46, 1.70] |
   | 6 years later (planned check) | -0.83 [-4.89, 2.08] |

   - (Rows use the date corrected in finding 1. The 7, 8 and 9 year versions, uncorrected, give -1.39, -2.16 and -3.44, so the pattern is not steady.)
   - The change of controls causes this, not the loss of cohorts: on exactly the cells left in the six-year check, the standard controls give -4.08.
   - So part of the headline may be refusals rising in councils three to five years before their own plan, not falling in councils that have one. The 4, 5, 7, 8 and 9 year versions are mine, added after the results.
   - Correction: after the late-adopter figure add "The difference comes from the choice of comparison councils. Part of the headline fall may therefore be refusals rising in councils that were about to adopt a plan."

4. **Moderate (omission). The longer-run effect is missing.** `CARD.md:7-11`; `results/main.json`, Y1 `long`.
   - The plan names an average over years 3 to 7. For refusals it is -2.76 [-7.41, 0.38], not distinguishable from zero. For homes it is +0.18 [-1.23, 1.29].
   - With finding 1 corrected: -2.80 [-7.31, 0.33] and +0.17 [-1.25, 1.26].
   - Correction: "Over years three to seven the fall is -2.80 [-7.31, 0.33], not distinguishable from zero."

5. **Moderate (omission). The replacement-plan check goes the other way.** `results/robust.json`, `7_replacement_plan|Y1`.
   - Councils that replaced a plan saw refusals change by +0.9 [-2.0, 4.2] points (113 councils). This was one of the seven fixed checks, the rebuild could not run it, and the card does not mention it.
   - Correction: add "Adopting a second, replacement plan did not reduce refusals: +0.9 [-2.0, 4.2] points."

6. **Moderate (omission). The homes estimate changes sign with the base year.** `robust.json`, `4_no_anticipation|Y2`.
   - The headline measures change from three years before adoption, which the card does not say. Measured from the year before, homes change by -0.31 [-1.06, 0.30].
   - In that version the pre-trend is -0.75 [-1.36, -0.29], joint p = 0.01, so by the plan's own rule it is "not interpretable". In the headline version the pre-trend is -0.37 [-0.92, 0.09], which passes the rule only because its interval just includes zero.
   - Correction: in Method, "Change is measured from three years before adoption, because a plan under examination already carries weight." In Weak spots, "Measured from the year before adoption, the change in homes is -0.3 [-1.1, 0.3], so even its direction is uncertain."

7. **Moderate (wrong base). "23% on average" is not the level the fall starts from.** `CARD.md:8`; `headlines.py:5` (`P.Y1.mean()`).
   - 23.4% averages all years, including those after adoption. The homes line uses the average before adoption. The matching refusal figure is 27.7% (28.5% in the five years ending three years before adoption).
   - Correction: use `P[P.fy<P.g].Y1.mean()` and write "28% on average before adoption".

8. **Minor (overclaim). "Did not change" for permissions and the placebo.** `CARD.md:10-11`.
   - The permissions interval runs from about -11% to +10% of the average before adoption (0.27 per 1,000 homes).
   - Correction: "No change was detected in the number of large schemes approved: ... against an average of 0.27, so a change of about a tenth either way is not ruled out." Use "no change was detected" for the placebo too.

9. **Minor (unstated). What the terms cover.** `CARD.md:3,5,8`.
   - "Large" here is the official "major" class, which for housing starts at ten homes. Many readers would think of far bigger schemes. (That threshold is from general knowledge, not from the files.)
   - Refusals are the council's own decisions; appeals are not counted.
   - The comparison councils are those at least three years from adopting, not all that "have not yet done so".
   - Correction: state all three in Data and Method.

10. **Minor (undisclosed departure). The rule on councils created in 2009 was not applied.** `PREREG.md:18`.
   - The plan drops such a council if a predecessor district had already adopted. No code does this, and the Planning Inspectorate file has no rows for the districts abolished in 2009, so it cannot be done from these data. At most eight units are affected.
   - Correction: disclose it in `PREREG.md`.

## Traced and found correct
- Refusals, homes, permissions and placebo point estimates: recomputed with separate code from `panel.csv`.
- Intervals: a bootstrap that holds the set of cells fixed gives refusals [-6.22, -0.67] and homes [-0.65, 1.43], close to the card.
- Late-adopter estimate -0.83, after the correction already recorded in `PREREG.md`.
- Mean homes rate before adoption, 8.07; 322 authorities and 317 adopters (321 of 326 adopted; four in the 2024 and 2025 cohorts are dropped because those cohorts are too small).
- "The same holds for plans adopted after March 2012": -2.49 [-7.71, 1.79].
- Quarter-to-year dating, duplicate rows, the Barnsley and Sheffield recodes, and all matched plan rows apart from finding 1.
- The refusal result survives dropping any one adoption year (-3.05 to -4.67), dropping London (-2.48, no interval computed), and removing differences linked to early refusal rates (-3.29).

## Not checked
- The Planning Inspectorate's dates against councils' own records.
- The raw supply tables cell by cell.
- The rebuild's code.
