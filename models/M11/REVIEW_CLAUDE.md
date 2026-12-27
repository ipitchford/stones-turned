# M11: review by Claude, 23 December 2026, and response

The reviewer was a separate Claude instance that had not built the model and was asked to find faults. This is not a review by a second kind of model: that is still to be done, and will be filed as `REVIEW_SOL.md`. Figures in the review are those of the version it read.

## Response

1. Corrected, from 1998.
2. Added in current prices; the claim about steadiness is dropped.
3. Added: both funds on the same 38 areas, and the missing formula.
4. Added.
5. Reworded; the shares of money and population are given.
6. Corrected: districts merged.
7. Stated on the card and in the text.
8. Corrected.
9. Corrected: 308 councils and GBP 2.93bn.

---

# M11 review: bidding or formula

**Verdict: sound with corrections.** The Levelling Up Fund arithmetic is right given its inputs, and the finding that about half the money would have moved holds up. The part on drawing a formula has a wrong number (0.3% "since 1998" covers only 2003 onwards; the figure from 1998 is 0.6%) and a claim that reverses when GDP per head is measured in current prices. The card also sets 52% beside 16% although the two are measured on areas of very different size, leaves out the higher published cost of bidding, and says "need explains little" where the results show money strongly tilted towards need.

## Findings

1. **Major. "0.3% of the money a year since 1998" is wrong.** `estimate.py:25`; `CARD.md:11`. The function keeps only years from 2003, so the average covers the 21 changes from 2003-04 to 2023-24. York and North Yorkshire crossed the line in 2000, 2002 and 2006, and the first two are dropped. Over 1998 to 2024 the cut-off moves **0.61%** a year. The rebuild was told to start in 2003, so its agreement is no check.
   - **Correction:** "would have moved 0.6% of the money a year from 1998 to 2024 (0.3% from 2003), against 1.0% from 2003 for a sliding scale on a five-year average". "Not steadier on average" still holds. The 0.3% in PREREG.md's notes needs the same change.

2. **Major. "The cut-off's largest single-year change was bigger, 4.5% against 1.1%" depends on the price basis and reverses in current prices.** `estimate.py:9, 23-25` (Table 11, constant prices); `CARD.md:11`. Table 11 adjusts each area's past output by its own price changes back from 2023. In current prices (Table 7) York and North Yorkshire was below the UK average in every year (0.952 in 1998), and no area ever crossed.

   | | Constant prices (card) | Current prices |
   |---|---|---|
   | Crossings, 1998 to 2024 | 3 | 0 |
   | Cut-off, money moved a year | 0.6% (0.3% from 2003) | 0.1% |
   | Cut-off, largest change for one area | 4.5% | 0.1% |
   | Five-year scale, money moved a year | 1.0% | 1.0% |
   | Five-year scale, largest change for one area | 1.1% | 0.9% |

   The one point the card gives in favour of a sliding scale therefore disappears. The fund's method note in the project says only "GDP per head", so the price basis is an unstated assumption. Also, 4.5% and 1.1% are changes in one area's share, while the sentence before is about all money moved. The most moved in any year under the five-year scale is 1.6%.
   - **Correction:** "In constant prices one area crossed the line three times, and its largest change was 4.5% of the money, against 1.1% for any area under the five-year scale. In current prices no area ever crossed, and the cut-off was steadier on every measure."

3. **Major. 52% and 16% are not comparable, and a planned Local Growth Fund result is missing.** `CARD.md:6, 9`; `results/main.json`, `lgf`. The first is measured across 315 councils and the second across 38 partnerships. Large areas average out differences, so the measure falls. With Levelling Up Fund awards added up to the same 38 partnerships, **27%** would have moved, not 52%. The planned GDP formula for the Local Growth Fund gave **38%**, more than twice the 16% shown, and is not on the card.
   - **Correction, line 9:** "Local Growth Fund, 38 areas: 16% would have moved under equal shares per head and 38% if shared by population and shortfall in GDP per head. On the same 38 areas the Levelling Up Fund figure for equal shares is 27%."
   - `prose/ch9_places_finance.md`, C9-085 ("closer to equal shares: 16%") rests on this comparison and needs the 27%.

4. **Major. The cost of bidding leaves out the higher published estimate.** `CARD.md:10`; `estimate.py:14`. The plan promised "the range of those estimates", and its own note says "up to GBP 73m on the higher". The project's evidence (`claims/ch9_places_finance.jsonl:22`, `claims/ch14_centre.jsonl:46`) gives nearly GBP 88,000 for each first-round bid and as much as GBP 73m for both rounds, not counting staff time. Also, the 834 bids were worth GBP 3.78bn when successful, which is the whole-UK total, while the card's fund is England's GBP 2.98bn.
   - **Correction:** "Cost of bidding: GBP 17m to GBP 25m at the lower published cost per bid and up to GBP 73m at the higher, for 834 bids across the UK, against GBP 3.78bn awarded there." At 2% or less, "small beside the fund" stands.
   - C9-087 ("probably cost councils between £17 million and £25 million") has the same omission and conflicts with the report's own evidence.

5. **Major. "Need explains little" claims too much.** `CARD.md:7`. The neediest two fifths of councils hold 44% of the population and received **78%** of the money. Priority group 1 holds 38% and received 71%. The rank correlation between need and award per head is 0.61. The R-squared of 29% has a bootstrap interval of 22% to 42%, which the card does not give. It also depends on leaving out the Isles of Scilly (4% with them in), which the card says only in its last paragraph. The preset rule asked only whether need explains more than three quarters.
   - **Correction:** "**Need explains part of it.** The neediest two fifths of councils, with 44% of the population, got 78% of the money. But the government's index accounts for only 29% [22, 42] of the variation in award per head between councils (3% by chance), leaving out the Isles of Scilly."

6. **Moderate. Northamptonshire is counted twice.** `estimate.py:7`. The seven districts abolished in April 2021 appear in round 1 and their two successor councils in round 2. Grouping by code keeps all nine, so 0.79m people count twice and nine rows with no award go into the shares. With the districts merged into their successors:

   | | Card | Merged |
   |---|---|---|
   | Councils, without Scilly | 315 | 308 |
   | Equal shares / top priority group / GDP shortfall | 52 / 43 / 48% | 51 / 43 / 48% |
   | Neediest fifth with nothing | 17% | 15% (14.5) |
   | Next fifth with nothing | 27% | 26% |
   | Middle council, neediest and next fifth | GBP 90, 86 | GBP 117, 86 |
   | Variation explained by need | 29% | 33% |

   - **Correction:** merge before grouping and update the card, C9-083, C9-084 and X-25.

7. **Moderate. "Got nothing" is not the same as losing.** `CARD.md:8`. The data do not show which councils bid, so councils that never applied are counted. A third round in November 2023 gave GBP 974m to 55 more projects from unsuccessful round 2 bids (`data/raw/m2_probe/eval_luf_process_p1.pdf`, Table 1). It is outside the data and the card does not mention it.
   - **Correction.** Add to line 13: "It covers the first two rounds only: a third gave GBP 974m to 55 projects that had failed in the second. The data do not show which councils chose not to bid."

8. **Minor. The third formula gives nothing to 24 abolished councils.** `estimate.py:10-11`, `.fillna(0)`. They include Barrow, Copeland and Scarborough, and received 3.8% of the money. Using their successors' GDP per head gives 48.5%, not 48.0% (48.2% with finding 6 also fixed), so the rounded figure stands. The card mentions the 24 only as a feature of the rebuild. **Correction:** map them to their successors, or say that they were given no share.

9. **Minor. Scope of the first line.** `CARD.md:3`. The 316 councils and GBP 2.98bn include the Isles of Scilly (GBP 48m), but every result leaves them out: 315 councils and GBP 2.93bn. With Scilly in, equal shares would move 51.8% and the priority group formula 43.4%.

**Outside the card.** The description of the chart in `prose/ch9_places_finance.md` says 75% of the second least needy fifth got nothing. The model and chart give 76%.

## Traced and found correct
Recomputed by separate code:
- 51.6%, 42.8% and 48.0%, given the code's inputs
- 29.4% explained by need
- 17%, 27% and 95% with nothing; medians of GBP 90 and 86
- 16.0% and 37.6% for the Local Growth Fund
- 0.31%, 1.02%, 4.54% and 1.14% for the years and prices the code uses; 11 areas below the line in 2023
- GBP 16.7m and 25.0m

Traced in the results file only: 3% by chance.

## Not checked
How bids by counties and combined authorities were split between councils (built in M2), the Local Growth Fund award table (built in M10), and the published cost estimates against their sources.
