# M11: bidding or formula? (pre-registration)

Written 2026-12-23. Known beforehand: from M2, that Levelling Up Fund awards rose with the government's need index; allocations by area for the Local Growth Fund. No formula allocation had been computed.

## Questions
1. How much of the money awarded by competition would have gone elsewhere under a simple formula?
2. How much of the variation in awards is explained by the government's own measure of need, and how much is not?
3. What did bidding cost?
4. How should a formula be drawn: with a cut-off, or with a sliding scale?

## Data
Levelling Up Fund rounds 1 and 2, England (M2 panel, place-specific attribution); Local Growth Fund rounds 1 to 3 by LEP (as M10); ONS GDP per head and population by local authority; the December 2025 method for the new Local Growth Fund.

## Analysis
1. **Money that would move:** half the sum of absolute differences between actual and formula allocations, as a share of the total. Formulas: equal per head; population of councils in priority category 1; population times shortfall of GDP per head from the UK average (zero for areas above it).
2. **Explained share:** R-squared of award per head on ten equal groups of the need index. The Isles of Scilly are left out and reported separately. By chance alone, ten groups explain some variation, so a permutation benchmark is shown.
3. **Same need, different result:** within each fifth of need, the share of councils with nothing and the ratio of the 90th to the 50th percentile of award per head.
4. **Cost of bidding:** number of bids times published estimates of cost per bid, with the range of those estimates.
5. **Cut-off or sliding scale.** The new Local Growth Fund goes to mayoral areas with GDP per head below the UK average, in proportion to population. Using each year from 1998 to 2024 as the qualifying year: how often an area crosses the line, and the year-to-year change in its allocation. The same for a sliding scale (population times shortfall) and for a sliding scale on a five-year average. Measured by the average absolute annual change in allocation.

## What counts against Recommendation 9.1
If less than a tenth of the money would move, or if need explains more than three quarters of the variation in awards, competition did little harm to allocation and the case for a formula rests on the cost of bidding alone. If the sliding scale is no steadier than the cut-off, the report should not recommend one on grounds of stability.

---
# Notes after the results (2026-12-23)
- Preset rule: 52%, 43% or 48% of Levelling Up Fund money would have moved, depending on the formula, and need explains 29% of the variation in award per head (3% expected by chance). Neither condition against Recommendation 9.1 is met for that fund. For the Local Growth Fund, 16% would have moved under equal shares per head.
- **The sliding scale is less steady than the cut-off on average** (2.4% of the money moves each year against 0.3%; 1.0% with a five-year average). As the rule requires, the report should not recommend a sliding scale on grounds of stability. Its largest single-year change is smaller (1.1% with a five-year average against 4.5%).
- Bidding cost is small beside the fund: GBP 17m to GBP 25m on the lower published estimate, up to GBP 73m on the higher, against GBP 2,983m awarded.

## After review (2026-12-23)
- **Corrections.** (1) Seven Northamptonshire districts abolished in 2021 were counted beside their two successors; they are now merged (308 councils). (2) Councils abolished in 2023 now take their successor's GDP per head; 24 had been given nothing under the third formula. (3) The average yearly change under the cut-off covered the years from 2003, not 1998 as stated. From 1998 it is 0.6% in constant prices.
- **Added.** The same calculation in current prices, where no area ever crossed the line and the cut-off moved 0.1% a year. The sliding scale is less steady on every measure except the largest change in one area in constant prices. The planned Local Growth Fund figure for the third formula (38%). The Levelling Up Fund figure for the same 38 areas (26%), so that the two funds can be compared.
- Need explains 33% of the variation (23% to 44%). "Little" was too strong a word for that.


## Added 23 December 2026, after the second review (Fable 5.2)

The calculations in `after_second_review.py` were decided on after the results were known, in answer to the points in `REVIEW_FABLE.md`. They are corrections and extra checks, not planned tests.
