# M8: review by Claude, 23 December 2026, and response

The reviewer was a separate Claude instance that had not built the model and was asked to find faults. This is not a review by a second kind of model: that is still to be done, and will be filed as `REVIEW_SOL.md`. Figures in the review are those of the version it read.

## Response

1. Corrected, with a check against the England total.
2. Stated on the card and in the text, with the result without the limit.
3. Stated on the card, with results at other values.
4. Reported on the card.
5. Reworded on the card and in the text as an association.
6. Reported on the card.
7. Recorded in PREREG.md, with the reviewer's result on earnings.
8. Corrected.

---

# M8: review

**Verdict: sound with corrections.** One data error drops 6,156 homes from the past pattern that every result is compared with. It moves the figures only slightly: one printed percentage and several interval ends change. I recomputed the main results by a separate route from the ONS workbook, with my own allocation of the 15% limit, and got +3.741, +0.974 and +2.767 (GBP bn). The main faults are in the card. The "highest output per job" pattern puts only 52% of the homes in those places. The size of the gain rests on assumptions that the card does not state. The result of the test fixed in advance is not reported.

## Findings

1. **Moderate (changes card numbers). Three councils are missing from the past pattern.** `model.py:17`.
   - The name filter `[\d.,]+` does not match negative numbers. For South Bucks, Barrow-in-Furness and Carlisle, an early net-additions figure is negative and is read as the council's name. The three then fail to join their successor councils.
   - The ten-year total is 2,253,881 against a published 2,260,037. The gap of 6,156 is exactly these three (1,410 + 1,124 + 3,623). The national check in `model.py` covers the housing stock, not net additions.
   - Corrected, with the same draws (GBP bn):

   | Pattern | Card | Corrected |
   |---|---|---|
   | Highest output per job | +3.7 [0.40, 6.93], 0.17% | +3.7 [0.40, **6.95**], 0.17% |
   | Least affordable | +2.6 [0.23, 4.73] | +2.6 [0.23, **4.74**] |
   | Need formula | +1.0 [0.05, 1.80], 0.04% | +1.0 [0.05, **1.81**], **0.05%** |
   | Existing homes | -0.5 [-0.96, -0.05] | -0.5 [**-0.94**, -0.05] |
   | Eight cities | -2.1 [-3.89, -0.03] | -2.1 [**-3.88**, -0.03] |

   - The comparison with the need formula (+2.8 [0.4, 5.1]) does not use the past pattern and is unchanged. The corrected central figures match the rebuild (3.741, 0.974, -2.062).
   - Correction: change the pattern to `-?[\d.,]+`, add an assertion that `X.na10.sum()` equals the England row, and rerun `model`, `added`, `increment`, `headlines` and `cards`. Disclose it in `PREREG.md`.

2. **Major (misleads). Only 52% of the homes in the "highest output per job" pattern go to those areas.** `CARD.md:10,16`; `model.py:60-70`.
   - All eight areas hit the 15% limit. The other 48% of the homes are spread over the rest of England in proportion to existing homes. In the past pattern these areas already take 23%, and under the need formula 30%.
   - Likewise the eight-cities pattern puts 67% in the cities.
   - The limit therefore sets the size of the answer. Without it the same calculation gives about GBP +10.2bn, with housing stock up 29% in five years in those areas. The printed ranges do not reflect this choice.
   - Correction, replacing the last sentence of `CARD.md:16`: "No area's housing stock may grow by more than 15%. That limit binds: only 52% of the homes in the first pattern, and 67% in the eight-cities pattern, go to the areas named, and the rest are spread over England. The limit was chosen by the authors, and the result depends on it."

3. **Moderate (unstated assumptions). Crowding and density, and where the people come from.** `CARD.md:5`; `added.py:10-14`.
   - The card names two of the assumptions that are drawn. It does not mention the third, the net effect of density and crowding on output: centrally -0.01, drawn from about -0.11 to +0.06. Alone it moves the first result from +1.4 to +5.4.
   - It does not say that the national population is held fixed, so newcomers are drawn from every other area, or that they are assumed to work at the national rate.
   - The 30% share comes from a study of hourly pay across Great Britain, applied here to output per job. Alone it moves the result from +1.1 (10%) to +6.5 (50%).
   - Correction: add "The total population is held fixed, so homes in one area draw people from all the others, and newcomers work at the national rate. A small net loss from crowding is allowed for. The result is most sensitive to the share of an area's lead that newcomers gain: 10% gives +1.1 and 50% gives +6.5. That share comes from a study of pay, not output."

4. **Moderate (omission). The test fixed in advance is not reported.** `PREREG.md:44`.
   - The plan says that if the best pattern raises output by less than 0.1%, the report must say that location is a small matter for output. The central figure, 0.17%, passes, but 29% of the draws fall below 0.1%. The need formula's gain over the past pattern, 0.05%, is also below it.
   - Correction: add "The plan set 0.1% of output as the level below which location would be called a small matter. The best pattern is above it at 0.17%, but 29% of the random draws are below it."

5. **Moderate (overclaim). The link between homes and people is read as cause.** `CARD.md:5`.
   - Homes are also built where population is already growing. `PREREG.md:41` says that this kind of fit "does not prove causation"; the card does not. Also, "areas with 1% more homes" should refer to growth in homes.
   - Correction: "Between 2004 and 2024, areas where the number of homes grew by 1% more had population growth 0.92% higher (95% interval 0.62 to 1.22). Homes are also built where people already want to live, so this may overstate how far new homes draw people in."

6. **Minor (omission). A simpler rule predicted better.** `results/added.json`, `oos`.
   - Assuming that population grows one for one with homes gives an error of 1.9%, against 2.0% for the fitted rule on the card. The rule was also chosen after "population follows homes" had been seen to do well on the same years, so this is not a fresh test.
   - Correction: add "Assuming one for one did slightly better (1.9%). The rule was chosen after its performance in these years had been seen."

7. **Minor (undisclosed departure). The backtest of the fuller model used output per job, not wages.** `model.py:83`, against `PREREG.md:40`.
   - The conclusion stands. With median earnings instead, the model's error for 2004 to 2024 is 7.2%, against 5.3% for equal growth, and the rank correlation with price changes is -0.31.
   - Correction: disclose it in `PREREG.md`.

8. **Minor. A unit is missing.** `CARD.md:18`. "Would add 2.8 [0.4, 5.1]" needs "GBP ... billion a year, or 0.13%".

## Traced and found correct
- England output of GBP 2,162.8bn, from the ONS table of output per job (smoothed, current prices) times jobs.
- Homes in 2025 (25,826,351) and the need figure (370,408), both equal to the published England totals.
- Population response 0.92 [0.62, 1.22]. Without London it is 0.83 [0.58, 1.08]; unweighted, 0.96 [0.76, 1.15].
- Prediction errors of 2.0% and 2.6%, and the failure of the fuller model.
- 97 areas and the area groupings; London's shares of 39% and 24%.
- The source for the 30% share: the slides show the gap falling from 21% to 6%.

## Not checked
- The affordability and eight-cities results by a fully separate route. I only reran the corrected code and compared it with the rebuild.
- The ranges on density and crowding against their sources, beyond the 0.04 and 0.046 figures.
- The rebuild's code.
