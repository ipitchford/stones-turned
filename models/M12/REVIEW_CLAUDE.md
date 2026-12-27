# M12: review by Claude, 23 December 2026, and response

The reviewer was a separate Claude instance that had not built the model and was asked to find faults. This is not a review by a second kind of model: that is still to be done, and will be filed as `REVIEW_SOL.md`. Figures in the review are those of the version it read.

## Response

1. Corrected, with mid figures used as well.
2. Reworded to "mixed", with the reason for giving no forecast.
3. Corrected: the two undiscounted programmes are left out and two entries take the figure in their notes.
4. Added to the card and the text.
5. Added to the card and the text.
6. Added to the card and the text.
7. Added to the card.
8. Recorded in PREREG.md. M13 no longer uses the infrastructure total.

---

# M12 review: change in published cost and end date of major projects

## Verdict: sound with corrections

The panel, file dating, linking and bootstrap work, and the headline survives (infrastructure total up about 14% over three years, typical project about 1%). But the cost parser silently drops 50 published costs from the September 2016 and September 2017 lists, and putting them back makes the preset cost forecast test pass, so the card's bold "Forecast test failed" is no longer true as written. The £9.9bn cost of delay treats undiscounted benefits as present values. The card also leaves out three results that weaken its message: the five-year result, on which the plan's test against Recommendation 11.3 is met; the size of general inflation over the same periods; and the median delay, which is about six weeks.

## Findings

**1. Critical. Costs whose pound sign was corrupted are read as missing.** `models/M12/panel.py:25-28`, `money()`.
- In four files the pound sign was saved as "œ" (once "ÿœ"), for example "œ11,751.97". `money()` strips only "£", so `float()` fails and the cost becomes missing without any count or warning. Affected: BEIS and MoJ in panel year 2016, DfE and MoD in 2017. In all, 21 usable costs are lost in 2016 and 29 in 2017 (costs read: 102 to 123, and 84 to 113). They include Dreadnought, Complex Weapons, Astute, Geological Disposal, Magnox, Smart Meters and Priority School Building 2. The rebuild handles the character (`reimpl/rebuild.py:150-154`); the main script does not.
- Effect, same code with the character treated as a pound sign:

| | Published | Corrected |
|---|---|---|
| Infrastructure, comparisons / projects | 141 / 56 | 146 / 56 |
| Infrastructure total | 14.5% [4.8, 22.1] | 14.0% [4.5, 21.2] |
| Infrastructure median | 1.1% [0.0, 7.3] | 1.1% [0.0, 7.3] |
| Up more than a tenth / within a tenth / more than doubled | 38 / 52 / 5% | 36 / 53 / 5% |
| Without HS2 | 12.4% [2.4, 23.2] | 11.8% [1.3, 21.6] |
| Linked within one department name | 17.2% [8.7, 25.3] | 16.8% [8.6, 24.7] |
| All projects, comparisons / projects | 440 / 183 | 467 / 187 |
| All projects total | 13.3% [7.5, 19.8] | 12.8% [7.2, 18.6] |
| All projects median | 6.1% [1.1, 11.4] | 5.1% [0.7, 10.8] |
| **Cost forecast test, 50% / 80% range coverage** | 59.3 / 90.7%, **fails** | 59.3 / 87.0%, **passes** |
| End-date forecast test | 62.9 / 80.6%, fails | unchanged, fails |

- Correction: in `money()`, replace "œ" with "£" and remove "ÿ"; rerun panel, estimate, linking, added, bins and headlines; note it under Corrections in PREREG.md. (Bootstrap ends will move by a few tenths with the seed.)
- Smaller, same function: 9 costs in 2025 and 1 in 2026 are given as "Low, Mid, High" and are dropped, as are 49 end dates in that form in 2025 and 2026. The rebuild uses Mid. Using Mid as well gives 13.8% [5.3, 21.0], median 1.1%, on 149 comparisons, and a mean delay of 1.6 years (unchanged). Four FCO costs in 2016 are printed with "$"; leaving them out or in changes nothing material.

**2. Critical, follows from 1. "Forecast test failed" is wrong for cost.** `CARD.md:12`; `cards.py` M12; `estimate.py:31` (`oos`).
- After the fix the cost test passes all three preset conditions: 32 of 54 projects inside the 50% range, 47 of 54 inside the 80% range, and pinball loss 0.093 against 0.119 for "no change". It is a pass by one project: 33 of 54 would fail the first condition. The rebuild fails it (53.7% and 90.7%). The end-date test fails in both, because the ranges were too wide, not too narrow.
- Correction: "**Forecast test: mixed.** For cost, ranges based on changes up to 2019 held 59% and 87% of the changes from 2019 to 2022, where 50% and 80% were expected. That passes the preset test, but by one project, and the independent rebuild failed it. For end dates the test failed (63% and 81%). No forecast is given." PREREG item 3 says a forecast is published only if the test passes; record that cost passed narrowly and why the cost forecast is still withheld, or publish it.

**3. Major. The £9.9bn applies the 3.4% to benefits that are not present values.** `added.py:9`; `CARD.md:11`; used by M13 line P4.
- The published "Benefits" are whole-life totals in 2024/25 prices. The two largest entries say in their own notes that they are undiscounted: New Hospital Programme £59.4bn ("in nominal terms over 60 years post construction", inflated at 2% a year) and Smart Metering £34.1bn ("undiscounted nominal terms"). Together they are 32% of the £294bn. One other (Transpennine Route Upgrade) says "Present Value 2010". The basis is mixed.
- 3.4% is right as a share of the present value. £9.9bn is 3.4% of a mostly undiscounted total, so it is too high by an amount that the data do not give. For scale: a level benefit over 60 years has a present value at 3.5% of about 42% of its undiscounted sum.
- Two more entries conflict with their own notes: DRIVE35 is listed at £20,338m but its note says £2,397.4m, and the Automotive Transformation Fund at £12,558m against £1,427.4m. If the notes are right the total is £29bn (10%) too high.
- PREREG.md does say "taking benefits as published", but the card does not pass the warning on.
- Correction: "A year's delay lowers the present value of benefits by 3.4% at the Treasury's 3.5% discount rate. The 35 projects report GBP 294bn of benefits, but several of the largest figures are not discounted, so the loss would be less than GBP 9.9bn for each year of delay to them all."

**4. Major. The five-year result is left out, and on it the plan's test against Recommendation 11.3 is met.** `CARD.md:8`; `results/main.json` `infrastructure|5`.
- The plan promised gaps of 1 to 5 years and says the claim that costs are set too low is not supported if the median and the weighted change are both indistinguishable from zero. At five years, the length of budget the recommendation proposes, both intervals include zero: weighted 20.9% [-8.5, 45.6], median 6.2% [-0.01, 27.9], 63 comparisons of 22 projects (after the fix: 20.5% [-4.2, 41.8], median 6.6% [-0.01, 21.6]). At one, two, three and four years the weighted change is above zero. The rebuild's weighted change at five years is above zero (26.9% [2.8, 45.5]), and so is the version linked within departments (31.0% [13.9, 53.2]), so the result depends on linking.
- Neither the card nor the Corrections section mentions this.
- Correction: add "Five years apart, on 22 projects, the total rose 21% but the interval [-9, 46] includes no change, and so does the interval for the typical project. By the test set in advance, the five-year figures alone do not support the claim that costs are set too low; the three-year figures do."

**5. Major. About half of the 14.5% is what general prices rose by.** `CARD.md:3`, `CARD.md:8`.
- The card says that changes "include inflation" but gives no size. Using the GDP deflator in `data/raw/ons_gdp_lad` (Table 5 over Table 10; 2024 to 2025 taken as 3.5%), the same comparisons would have risen 7.4% if costs had followed general prices. Net of that the total rose 6.7% [-2.7, 14.1], which cannot be told apart from zero, and the median fell by 4.7%.
- This is a rough guide, since budgets in cash already allow for expected inflation and some projects quote fixed prices.
- Correction: add "General prices rose by about 7% over the same periods, so about half of the rise may be inflation. After allowing for it, the interval includes no change."

**6. Moderate. The delay line gives the mean only.** `CARD.md:10`.
- Mean 1.6 years [1.1, 2.1]; **median 0.1 years** [0.0, 0.9]; 43% of end dates did not move at all and 4% moved earlier. For cost the card gives both the total and the typical project. For delay it gives only the larger figure and no interval.
- Correction: "Infrastructure end dates moved back by 1.6 years [1.1, 2.1] on average over three years, but the typical (median) project's moved by about six weeks. 53% moved later and 43% did not move."

**7. Moderate. Two very large rises were left out, one of them HS2's, and later HS2 costs are not in the data.** `estimate.py:16-17`; `CARD.md:8`.
- The factor-of-10 rule drops two infrastructure comparisons: HS2 from £1.1bn (2012) to £42.6bn (2015), and the emergency services network from £17m to £4.9bn. With them the total is +20.2% (19.5% after the fix), not 14.5%. The plan promised a check that keeps them in; the results report it only for the median and the card not at all.
- "Without High Speed 2" suggests that the whole of HS2's overrun is in the total. Only one step is: £42.6bn in 2015 to £55.7bn in 2016. The figure then stood still to 2019, where the four HS2 comparisons end. After that HS2 is listed by phase, with costs mostly withheld. In 18 infrastructure comparisons an earlier cost exists but the later one is withheld (HS2 Phase 1, prison building, the A66 and the A303 among them).
- Correction: add "Two comparisons in which cost rose more than tenfold were left out as probable errors, one of them HS2 between 2012 and 2015; with them the total rose 20%. HS2 is counted only up to 2019. Its later costs, and those of several other large projects, are withheld."

**8. Minor. Projects keep the first category they were ever given.** `panel.py:50`.
- The emergency services network counts as infrastructure throughout, though the 2025 and 2026 lists class it as ICT. Without it the three-year total is 12.8% [2.2, 20.5]. It also puts £18.1bn into the £239.9bn "infrastructure" cost that M13 uses (£223.2bn on the 2026 list's own categories, 44 projects with a cost). Benefits barely move (£293.0bn on 36 projects). Projects seen only before 2018 are assigned by department, which PREREG Amendment 1 states and the card does not; only 2 of the 141 comparisons rest on it.

## Traced and found correct (as the code stands)
- File dating: all 196 listed files checked against their pages. Page year Y maps to September Y-1 up to 2020 and to March Y after. Three month-first files are handled.
- No project has two rows in one release.
- 14.468% weighted, 1.103% median, 37.6% up more than a tenth, 52.5% within a tenth, 5.0% doubled, 12.37% without HS2, 17.2% strict linking, 13.3% and 6.1% for all projects, 1.59 years, 52.7% later: all recomputed from the panel. Bootstrap ends reproduced to within about 1 point with another seed.
- 35 projects, £293.7bn and £9.93bn recomputed from the raw 2026 file.
- The rebuild figures quoted in the card match `reimpl/RESULTS.md`.

## Not checked
- The names behind all 85 cross-department matches (I read the merged names for infrastructure and found no false merge).
- The military and "other" groups beyond the pooled totals.
