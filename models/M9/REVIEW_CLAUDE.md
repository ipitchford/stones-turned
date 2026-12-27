# M9: review by Claude, 23 December 2026, and response

The reviewer was a separate Claude instance that had not built the model and was asked to find faults. This is not a review by a second kind of model: that is still to be done, and will be filed as `REVIEW_SOL.md`. Figures in the review are those of the version it read.

## Response

1. Both checks are on the card.
2. Stated on the card and in the text.
3. New script `part_a_change.py`; the old line has been removed.
4. Added to the card and the text.
5. Stated on the card.
6. Added to the card and the figure.
7. Left as it is: the card counts the cities in the data. The slope leaves out each country's largest.
8. The card says which cities the second measure compares.
9. Recorded in PREREG.md.

---

# M9 review: England's large cities

**Verdict: sound with corrections.** Every point estimate on the card was reproduced from the raw OECD, GVA and BRES files with separately written code, and no error was found in joins, units, years or weights. The faults are in what the card says and leaves out. The headline (16%, GBP 86bn) depends on which small UK cities set the benchmark. The card admits one version of this, but not two other checks the project had already run, both of which weaken the result. The interval quoted for the change over time was built the wrong way and is about twice as wide as it should be.

## Findings

1. **Major. Two checks already run weaken the result and are not on the card.** `models/M9/results/part_a.json` (`with_largest`, `min_350k`; called at `part_a.py:50`); `CARD.md:8-9, 14-17`.
   - *Largest city put back.* This check was planned ("is put back as a check"). With London and the other largest cities included, the elasticities are 0.065 for the comparison countries and 0.016 for the UK, and the difference is not distinguishable from zero: 0.049 [-0.023, 0.166]. Without them it is 0.099 [0.030, 0.184].
   - *Size cut.* With a minimum of 350,000 people, not 250,000, the shortfall is 8.6% [0.4, 18.2] and 12.0% [3.6, 21.7]. My run at 300,000 gives 11.3% [0.8, 23.1] and 14.0% [4.3, 24.9].
   - *Three towns.* Leaving out only Reading, Guildford and Milton Keynes takes the shortfall from 16.2% to 9.9% and from 15.9% to 12.2%.
   - *Test 1.* The card never gives the planned test of the UK slope against the comparison slope, only the two slopes.
   - **Correction.** Add to line 8: "The difference is 0.099 [0.030, 0.184]. With London and the other countries' largest cities put back it is 0.049 [-0.023, 0.166], not distinguishable from zero." Add to Weak spots: "Counting only cities of more than 350,000 people, the shortfall is 8.6% [0.4, 18.2] and 12.0% [3.6, 21.7]." Record the 350,000 check in PREREG.md, where it is not mentioned.

2. **Major. The UK "no relationship" result comes from the towns near London, and the card does not say so.** `CARD.md:8, 15`; `part_a_added.json`, `no_london_orbit`. Without those towns the UK elasticity is +0.032 [-0.007, 0.070], so a city 10% larger has output per worker 0.3% higher, not 0.4% lower. The gap with the comparison countries is then 0.025 [-0.033, 0.078], not distinguishable from zero. The card gives only the effect on the shortfall.
   - **Correction.** Add to line 15: "Without them output per worker in the UK rises with size (0.032 [-0.007, 0.070]), and the difference from the other countries is not distinguishable from zero."

3. **Major. The change over time: wrong interval, and half the point estimate is a change in the sample.** `CARD.md:16, 19`; `reimpl/RESULTS.md`, ambiguity 12. The quoted +8.4 points [-6.9, 24.8] redraws 2004-06 and 2019-21 independently, as if they were different cities. Redrawing the same countries and cities in both periods gives:

   | | First measure | Second measure |
   |---|---|---|
   | As reported | +8.4 [1.0, 16.4] | +6.2 [0.3, 13.0] |
   | Same cities in both periods | +4.2 [-0.4, 9.0] | +4.5 [-1.0, 10.7] |

   Guildford, Milton Keynes and Preston passed 250,000 people between the periods and joined the comparison group, which accounts for about half of the 8.4. The conclusion "not distinguishable from zero" holds only for a fixed set of cities, and only just. M9's own scripts calculate no interval for the change; the card relies on the rebuild's.
   - **Correction, line 16:** "The shortfall was 6% to 8% in 2004 to 2006. For the same cities it had risen by about 4 points by 2019 to 2021 (first measure +4.2 [-0.4, 9.0], second +4.5 [-1.0, 10.7]), which is just short of distinguishable from zero." Delete the last sentence of line 19, or say that its interval treats the two periods as unrelated. The paired calculation should be added to the project's own scripts first (mine is in `work_b/m9d.py` and `work_b/m9e.py`).

4. **Moderate. The prize is not given on the stricter comparison.** `CARD.md:10, 15`. Without the towns near London, GBP 86bn [33, 155] becomes GBP 30bn [-9, 73] on the first measure and GBP 51bn [4, 97] on the second (shortfall x GBP 5.327bn a point).
   - **Correction.** Add to line 15: "The prize would then be GBP 30bn [-9, 73] or GBP 51bn [4, 97]."

5. **Moderate. The output-per-job figures leave out real estate, and the card does not say so.** `CARD.md:12`; `part_b.py:11`. With real estate in, they are GBP 65,274 and GBP 101,541, not 58,303 and 90,607, and industry mix accounts for 25%, not 20%. "The same industries" are 16 broad groups, so a bank branch and an investment bank count as the same industry. Finance is GBP 4,827 of the GBP 25,891 "within" part.
   - **Correction, line 12:** "Leaving out real estate, output per job was ... The mix of 16 broad industry groups accounts for 20% of that gap, and lower output per job within those groups for 80%."

6. **Minor. City figures.** `CARD.md:11`. They carry no intervals, and without the towns near London Manchester (-0.5%) and Bristol (-2.9%) have no shortfall. **Correction:** add this to line 11 or line 15.

7. **Minor. City count.** `CARD.md:3`. The 181 cities include the largest city of each of the 8 countries, which the slope leaves out. The slope uses 173. The 42 UK cities already exclude London, so the two counts are on different bases. **Correction:** "and 173 in 8 European countries (...), leaving out the largest city of each".

8. **Minor. The second measure is not about the eight.** `part_a.py`, `ratio()`. It takes UK cities ranked 2 to 9, which include Glasgow and leave out Nottingham. **Correction, line 5:** add "(UK cities ranked second to ninth, which include Glasgow and not Nottingham)".

9. **Minor. Departures not recorded in PREREG.md.**
   - The trend was planned for "peers with data in both" periods. `part_a.py:50` uses 6 countries for 2004-06 and 8 for 2019-21. The late figures in `headline.json` (`late1` 17.2, `late2` 16.1) are therefore not comparable with the early ones; on the same 6 countries they are 14.7 and 14.5. They are not on the card.
   - Part B was planned for each English region, and that was not done.

**Outside the card, same cause.** `prose/summary.md:26` (X-21) says "as much for each worker as cities of their size do in much of western Europe". M9 does not compare output with cities abroad. It takes the level of smaller UK cities and applies the foreign slope. Suggested: "as their size would lead one to expect, judging by smaller UK cities and by how output rises with city size in western Europe".

## Traced and found correct
Recomputed from raw data by separate code:
- elasticities 0.057 and -0.042; planned interval for the first [0.017, 0.123] (second implementation: [0.017, 0.124])
- shortfalls 16.2% and 15.9%; intervals [5.6, 28.7] and [6.2, 26.4] in my draws, against [6.1, 29.1] and [6.0, 26.1]
- 5.6% and 9.6% without the towns near London; intervals [-2.8, 14.2] and [0.4, 19.9], against [-1.7, 13.8] and [0.8, 18.2]
- 6% to 8% in 2004 to 2006
- GBP 58,303 and 90,607; 20% and 80%
- the eight against the rest of England outside London: a gap of GBP 2,517 when the eight are not counted in the rest, my interval [-1,318, 6,451], so the card's sentence stands

Traced through the code or results files: 18.6% of UK GDP, GBP 5.3bn a point, GBP 86bn [33, 155], and the eight city figures.

No single comparison country drives the result: leaving out each in turn gives 13.7% to 18.0% and 14.2% to 17.4%.

## Not checked
How the OECD estimates GDP for commuting areas (nothing in the project documents it), and the ONS GVA and BRES figures against their publishers.
