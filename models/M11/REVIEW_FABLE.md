# M11: second review and response

Reviewer: Fable 5.2 (Anthropic), 23 December 2026. It is a different model from the one that built the analysis, but it comes from the same company, so it does not replace a review by a model made elsewhere. The review below is its own text, unedited. The response comes first.

## Response

- **F1 (what "would have moved" measures): accepted.** Checked with separate code. The card gives the figures for awards handed out at random and for the best match possible.
- **F2 (Local Growth Fund): accepted.** Both sides of the comparison are given.
- **F3 (sliding scale): accepted.** A scale that tapers over the last five points is about as steady as the cut-off, and is reported.
- **F4 (third round): accepted.** The card says which way the exclusion cuts. The third round was not added.
- **F5 (GDP per head as a measure of need): accepted** as a limit of the 48% figure.
- **F6 (cost of bidding): accepted.** The figure is a floor.

Corrected calculations: `after_second_review.py`, results in `results/second_review.json`. The planned analysis and its results were left as they were.

---

# M11 review: Levelling Up Fund awards against simple formulas

Reviewer model: Claude Fable 5.2 (model ID `claude-fable-5-2`). Second reviewer; I did not open `REVIEW_CLAUDE.md`, `reviews/` or `STATUS.md`.
Working files: `WORK/fable/work_M7_M11/` (`m11a.py` to `m11d.py`).

## 1. Verdict

**Sound with corrections.** The arithmetic is right: I recomputed every figure in the card from `data/m2/panel.csv`, the ONS GDP workbook and the lookups, and all agree. The faults are in what the figures are taken to show. "Money that would have moved" mostly measures how lumpy the awards are and how far two rounds had reached, not what competition did: with the same award sizes the figure cannot fall below 34% (equal shares) or 19% (top priority group), so the pre-set test of "less than a tenth" could never have been met. The card gives the one like-for-like comparison in which the Levelling Up Fund looks worse than the Local Growth Fund (equal shares) and leaves out the one in which it looks better (need). And "the sliding scale is not steadier" is true only of the one sliding scale tested.

## 2. Findings

**F1. Major. "Money that would have moved" is not a measure of what bidding did, and the pre-set threshold could not be met.** `estimate.py` lines 5 and 17–18; `PREREG.md` "What counts against"; `CARD.md` first result.
- What is wrong: 140 of 308 councils won anything, with a median award of GBP 19.9m, while an equal share for the median council is GBP 7.4m. Any fund paid in grants of that size to half the councils is far from a per-head formula, whoever chooses the winners and however well.
- Numbers (`m11a.py`, `m11b.py`):
  - If the actual winners had each received equal money per head, 46.4% would still "move" against equal shares. So 46 of the 51 points are simply "168 councils have had nothing yet".
  - The same awards handed to councils at random: 59.6% (95% range 56.6–62.4) against equal shares; 73.7% (68.4–78.9) against the top-priority formula.
  - The same award sizes matched as well as possible to each formula: 33.6% and 18.6%.
  - So the actual 51% and 43% sit on scales that run from about 34 to 60 and from 19 to 74. Against the government's own priority group the competition got a little over half way from random to the best possible (57%).
- Effect: the pre-registered rule ("if less than a tenth of the money would move … competition did little harm") cannot be failed, so passing it tells the reader nothing. The card's bare "51%, 43%, 48%" will be read as "half the money went to the wrong places because of bidding".
- Correction: report each figure beside its random and best-possible values, and say in the card that most of the gap is the size and number of awards. State in `PREREG.md` notes that the one-tenth test was not attainable.

**F2. Major. The comparison with the Local Growth Fund gives only the side that favours a formula.** `estimate.py` line 22 (`by_partnership` computes equal shares only) and lines 26–27; `CARD.md` "Local Growth Fund".
- What is wrong: the card gives the Local Growth Fund on both formulas (16% equal shares, 38% population times GDP shortfall) and the Levelling Up Fund for the same 38 areas on equal shares only (26%). The missing figure is the Levelling Up Fund on GDP shortfall for those 38 areas: **24.2%** (`m11c.py`). On the need-style formula the competitive fund is closer to the formula than the part-formula Local Growth Fund (24% against 38%). Award per head correlates with log GDP per head at −0.61 for the Levelling Up Fund and −0.21 for the Local Growth Fund across the same areas.
- Also: 26% against equal shares is what chance gives. With the same awards reassigned at random among councils and then added up to the 38 areas, the figure is 25.4% (20.0–31.1). The gap of 26% against 16% is lumpiness plus deliberate targeting of need, not evidence about competition.
- Correction: add to line 22 the GDP-shortfall figure by partnership and print it; in the card write "for the same 38 areas the Levelling Up Fund's figures are 26% and 24%". Do not present 26% against 16% as a cost of competition.

**F3. Moderate. "The sliding scale is not steadier" rests on one sliding scale.** `estimate.py` lines 34–39; `CARD.md` "Drawing a formula"; `PREREG.md` notes ("the report should not recommend a sliding scale on grounds of stability").
- What is wrong: the only scale tested pays in proportion to the whole shortfall, so an area at 92% of the UK average has its money change by an eighth when its ratio moves one point. That design is bound to be jumpy. A scale that pays the full per-head rate and tapers to zero only near the line is the obvious alternative and was not tried.
- Numbers (`m11d.py`), five-year average, taper over the last 5 points below the line: 0.19% a year in current prices and 0.29% in constant prices, with a largest single change of 0.6 and 1.4 points of the fund. The cut-off: 0.10% and 0.61% a year, largest single change 0.08 and 4.5. A 10-point taper gives 0.36% a year. So a tapered scale is about as steady as the cut-off on average, and in constant prices steadier on both measures, with no cliff.
- The band width is my choice after seeing the data; the point is that the conclusion does not generalise.
- Also: the card compares the cut-off "since 1998" with the sliding scale "from 2003". On the same years from 2003 the cut-off is 0.10% (current) and 0.31% (constant). The conclusion is unchanged but the windows should match.
- Also: the real rule is a single test on 2023 data fixed for four years (the method note in `data/raw/lgf_allocations/new_lgf_method_note.json`), not an annual one, and the series used is today's revised vintage, which is smoother than the figures a department would have had each year.
- Correction: say "a scale in proportion to the whole shortfall is less steady than the cut-off; a scale that tapers only near the line is about as steady and removes the cliff", and show both.

**F4. Moderate. Round 3 is left out, and that drives "got nothing".** `CARD.md` Data and "Same need, different result".
- Round 3 (about GBP 1bn, November 2023, figures from memory) went to strong bids that had failed in round 2, so largely to places without a round 2 award. The card's "15% of the neediest fifth got nothing, and 26% of the next fifth" and all three "moved" figures describe a programme two thirds of the way through. The exclusion is disclosed, but the card does not say which way it cuts. It cuts against the finding.
- I could not put a number on it: the round 3 list is not in the project folder.
- Correction: add round 3 from the published list of successful projects, or say "these shares fell after round 3".

**F5. Moderate. The GDP-per-head formula is a poor stand-in for need at council level, which inflates the 48%.** `estimate.py` lines 16–17.
- GDP per head is measured where people work. Under formula (c), 29% of councils with 29% of the population get nothing, among them Manchester, Newcastle, Nottingham, Leeds, Preston and Hackney, all in the government's top priority group. They received 11% of the money. The rank correlation between the government's index and GDP per head is only −0.57.
- Effect: part of the 48% is the formula sending nothing to poor cities with many commuters in. At the 38-area level, where commuting washes out, the figure is 24% (F2).
- Correction: say so in the card, or use the larger areas for this formula.

**F6. Minor.**
- The cost of bidding counts consultants' fees only (the GBP 88,000 behind the GBP 73m excludes council staff time) and leaves out the government's own capacity grants to priority councils (GBP 125,000 each, from memory) and its assessment costs. "Small beside the fund" survives, but "GBP 17m to 73m" is a floor. I did not check the two published unit costs against their sources.
- Need "accounts for 33%" of award per head, unweighted by population, with deciles. Weighted by population it is 30%. Need explains 40% of whether a council got anything and 12% of the amount per head among winners; that split says the index decided who won more than how much.
- The need score and category are averaged or minimised over two rounds whose indices differ slightly (correlation 0.99). No effect.

## 3. Numbers traced

| Number | Card | Mine |
|---|---|---|
| Councils; money used | 308; GBP 2.93bn | 308; GBP 2.935bn (Scilly GBP 48.4m apart; total 2,983.2m) |
| Moved: equal, top priority, GDP shortfall | 51%, 43%, 48% | 51.12, 42.55, 48.16 |
| Neediest two fifths: people, money | 44%, 78% | 44.2%, 78.2% |
| Need explains | 33% [23, 44], chance 3% | 32.6% (interval and chance value not redrawn) |
| Neediest fifth, next fifth: none; median per head | 15%, 26%; GBP 117, 86 | 14.5%, 26.2%; 116.5, 85.6 |
| Least needy fifth with nothing | 95% | 95.2% |
| Local Growth Fund moved: equal, GDP shortfall | 16%, 38% | 16.0, 37.6 |
| Levelling Up Fund, 38 areas, equal | 26% | 26.0 |
| UK GDP per head, 361 areas, 2019 and 2023 | – | 39,563 and 39,758; no double counting |
| Cut-off, current prices, from 1998 | 0.1%, no crossing | 0.101, none |
| Cut-off, constant prices, from 1998 | 0.6%, York and North Yorkshire | 0.607, three crossings by that area |
| Sliding scale, five-year, from 2003 | 1.0% | 1.02 (constant), 0.98 (current) |
| Areas below the line in 2023 | 11 | 11, matching the method note |
| Bids | 834; GBP 17m–25m; 73m | 834 × 20,000 and 30,000 = 16.7m and 25.0m; 834 × 88,000 = 73.4m |

Not checked: the Local Growth Fund award table itself (`models/M10/results/lgf.csv`, which belongs to M10); the attribution of the 17 county and combined-authority bids to places; the GBP 3.78bn UK total, which is typed into `cards.py`; the two published unit costs of a bid.

## 4. How to make it better

1. **Compare with a formula the government actually used.** Question: how far was the competitive fund from a real needs formula for the same councils at the same time? Data: the UK Shared Prosperity Fund allocations, already in the project (`data/raw/m2_probe/ukspf_allocation_model.xlsx` and `ukspf_place_level_annex_a.xlsx`). Method: compute "moved" between the Levelling Up Fund and the Shared Prosperity Fund shares for England, at council level and for the 38 areas, each beside its random and best-possible values (F1). Split the gap into money that went outside the priority group and unevenness within it (within the top group alone the figure is 32.8%). If the gap at area level is near the random value, competition added nothing to targeting; if it is near the best possible, the case for a formula rests on cost and delay alone.

2. **Add round 3 and separate "did not bid" from "bid and lost".** Question: among needy councils with nothing, how many never asked? Data: the published list of round 3 projects; lists of unsuccessful round 1 and 2 bidders. I am not sure the unsuccessful lists were published in full; some were released under freedom of information, and the National Audit Office report in the project folder (`nao_luf_local_govt_2023.pdf`) may give counts by priority group. Method: redo the "same need, different result" table after three rounds, and among bidders only. If most needy councils with nothing did not bid, the problem is capacity to bid, which a formula fixes; if they bid and lost, it is selection.

3. **Test the formula designs on the figures available at the time.** Question: would a cut-off, a proportional scale or a tapered scale have been steadier in practice? Data: earlier editions of the ONS regional GDP release for local authorities (published yearly since 2019; older vintages are on the ONS site, though I have not confirmed all are still there). Method: for each edition take the latest year then available, compute each design's allocation, and measure the change between editions, including revisions; add the taper of F3 with band widths fixed in advance (5 and 10 points). If revisions alone move an area across the line, that is the strongest argument for a taper; if the taper is no steadier in real time, the report should keep the cut-off.

Reading, from memory and not checked online: the National Audit Office's "Supporting local economic growth" (2022) and its 2023 report on levelling-up funding to local government; Hanretty (2021, *Political Quarterly*) on the political allocation of the Towns Fund, which is the natural test of what discretion adds; the Institute for Government and Centre for Cities notes on bidding costs that the report already cites.
