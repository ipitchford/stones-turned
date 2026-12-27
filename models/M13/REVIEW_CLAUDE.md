# M13: review by Claude, 23 December 2026, and response

The reviewer was a separate Claude instance that had not built the model and was asked to find faults. This is not a review by a second kind of model: that is still to be done, and will be filed as `REVIEW_SOL.md`. Figures in the review are those of the version it read.

## Response

1. Corrected: moved out of the total and shown among the alternatives.
2. Corrected: moved out of the total and given for 2030.
3. Corrected: the Commission's own figure, with the wider base as a check.
4. Reworded in the table.
5. Stated on the card, with the figure before the cut.
6. Stated on the card.
7. Corrected: range centred on 0.1%; cost dated 2028-29.
8. Described as an upper figure; rerun with M12 corrected.
9. Stated on the card.
10. Ranks added; the dropped table is recorded in PREREG.md.

---

# M13 review: value of the main proposals beside the alternatives

## Verdict: not sound as written

The arithmetic follows the plan and reproduces (total 10.3 [5.1, 15.4]). The inputs do not support how the card presents it. One of the "five proposals" is not a recommendation of the report. The largest line is a cost for 2030 applied to 2035. The infrastructure saving is applied to a base its source does not support. The line called "measured" is not a measurement of the proposal. Correcting the first three takes the total from £10.3bn to between £3.6bn and £7.0bn, and the planning reforms already in force then beat it in 72% to 96% of draws, so the preset warning about alternatives would apply to them as well as to public investment.

## Findings

**1. Critical. "Homes where output per job is highest" is not one of the report's proposals.** `PREREG.md:12`, `model.py:17`, `CARD.md:8,12,13,25`.
- None of the 31 recommendations (`drafts/ch8_what_to_do.md`, `drafts/ch11_infrastructure.md`) says that homes should go where output per job is highest, which in M8 means 39% of them in London. PREREG gives the line no recommendation number. Recommendation 11.1 says "no particular number of homes can be promised".
- It supplies £2.8bn of the £10.3bn and 69% of "the first two only", the part shown as resting on evidence.
- Without it: total **7.5 [3.0, 12.1], 0.26% of GDP**; the evidence-only part is the plans line alone, 1.2 [-1.0, 3.6], not distinguishable from zero; 83% rests on the assumption (not 61%); public investment is larger in 88% of draws (not 63%) and the planning reforms already in force in 68% (not 43%). At a tenth delivered the total is £2.5bn, 0.09% of GDP, below the plan's first threshold of 0.1%.
- Correction: move the line out of the table of proposals and show it separately as "not recommended in this report: what the best location could add". Otherwise the report must recommend it.

**2. Critical. The grid line uses a 2030 cost for a year around 2035.** `model.py:17` (`6.7*s()`), `PREREG.md:15`, `CARD.md:11,27`.
- Source text S0095 (NAO, HC 589): the seven projects "could add up to £6.7 billion a year in constraint costs **if not delivered by 2030**". The NAO also says NESO "has only modelled the likely constraint costs in 2030-31", and that NESO expects these costs to "fall significantly between 2030 and 2035 if the upgrade to the grid is successful". In March 2026, only 6 of the 50 late projects were forecast to be more than four years behind their best date, and 2 of those 6 more than five years. Of the seven, three were off track for 2030 and four on track but at significant risk.
- So £6.7bn is an upper figure ("could add up to") for 2030 if all seven are late. It is not a yearly cost in 2035. For the late delivery of the three critical projects the NAO gives around £4bn. The card says only "published cost of delay".
- Effect: at £4bn the line is 2.0 [0.2, 3.8], the total 8.9 [4.5, 13.4], public investment is larger in 78% of draws and the reforms in force in 55%. If the projects are finished by 2035 the line is nil: total 6.9 [2.9, 11.0], and 93% and 74%.
- Correction: give this line for 2030 and leave it out of the 2035 total, or state on the card that it holds only if the seven projects are still unfinished in 2035. The sentence about the monitor (0.15%) depends on the same figure.

**3. Major. The infrastructure saving is applied to the wrong base.** `model.py:17` (`239.9/10*U(.10,.25)`), `PREREG.md:13`, `CARD.md:9`.
- Source S0093 (NIC), page 11: 10% to 25% is a cut in **outturn** cost "compared to situations where projects are left to overspend", "not against budgeted costs", for "a portfolio of enhancement projects". The NIC values it at "between £1 billion and £2 billion per year" for transport. It also says planning reform, better clients and long-term funding are all needed for it; steady budgets are one of these.
- M13 applies it to **budgeted** whole-life cost, for all 43 "infrastructure" projects with a cost on the 2026 list. These include Smart Metering (£20.2bn, begun 2009), housing grants (£12.2bn), hydrogen subsidies, three programmes that end by March 2026, and the £18.1bn emergency services network, which that list classes as ICT.
- "Spread over ten years" is £24bn a year. The same list gives this year's forecast spending on infrastructure as **£18.6bn** (55 projects, HS2 included). Spreading each budget evenly between its start and end dates puts £84bn in the ten years from April 2026 (projects with a cost and both dates).
- Effect: on £18.6bn a year the line is 1.5 [0.2, 3.6] and the total 9.8 [4.9, 14.8]. On the NIC's own £1bn to £2bn it is 0.7 [0.1, 1.6], the total 8.9 [4.2, 13.6], and the reforms in force are larger in 55% of draws, not 43%, so the preset warning would cover them too.
- Correction: use the published yearly spending, or the NIC's own figure, and say on the card that the saving is against overspending projects and needs changes beyond those the report proposes.

**4. Major. "Measured effect of plans" describes something the proposal does not do.** `CARD.md:7`, `PREREG.md:11`, `model.py:16`.
- M7 measured the first adoption of a plan. Its own card says it does not show "whether guaranteeing permission to schemes that follow the plan, as Recommendation 11.1 proposes, would raise building". M13 gives that effect to 196 councils that already have a plan more than five years old (98% of the homes counted) and to 4 with none. That a guarantee does as much for them as a first plan did is a further assumption, and it lasts ten years where M7 followed councils for the year of adoption and five more.
- So the "61% rests on an assumption" warning covers P3 to P5 only and understates the point. After finding 1, no line has evidence of its own effect.
- Correction: "effect of adopting a first plan (M7), assumed to apply to a guarantee and to councils with old plans; not distinguishable from zero".

**5. Major. A markdown of the planning reforms, not stated on the card, keeps them under a preset warning.** `model.py:18` (`*U(.5,1.2)`), `CARD.md:17,25`.
- The OBR figure is "over 0.4%" of GDP by 2034-35, about £11.4bn. The model scales it by homes delivered, 50% to 120% of forecast, average 85%. The plan states this; the card does not, and its method line says the inputs are "published estimates". Neither other alternative is marked down.
- Without it the line is 11.0 [7.4, 16.8] and beats all five proposals in **60%** of draws, not 43%. The preset warning is for anything above half, so it would apply to the reforms as well as to public investment.
- Smaller: the split of two thirds from construction productivity is the OBR's for 2029-30. By 2034-35 the part from housing services grows as homes accumulate. Using one third gives 9.6 [5.8, 14.3]; the comparison does not change.
- Correction: say on the card "OBR forecast, cut by 15% on average in case fewer homes are built; without the cut it would be 11.0 and larger than all five in 60% of draws".

**6. Moderate. The public cost of the report's own proposals is set to zero and this is not said.** `model.py:24` (`cost={'P1':0,...}`), `CARD.md:5-13`.
- The plan promised cost and gain per £1 for every line. The proposals' table has no cost column, while the alternatives' costs are quoted against them. Chapter 8 says the total cost "is not known".
- Correction: add "The public cost of the report's own proposals has not been estimated."

**7. Moderate. The tax relief is valued above its source, and its cost is a peak year.** `model.py:18`, `CARD.md:19,27`.
- S0126 says "around 0.1%" of GDP. The range used, 0.05% to 0.2%, centres on 0.125%, so the gain is £3.6bn where the source implies £2.9bn, and £0.33bn per £1bn of cost where the source implies £0.26bn. This favours the relief; the next point goes the other way.
- £10.9bn is the 2028-29 cost, the last and highest year in the source table. The relief brings allowances forward, so its yearly cost should be lower by 2035. The source gives no figure after 2028-29 and I could not check one offline.
- Correction: state the 0.1% and that the cost is for 2028-29.

**8. Moderate. The less-delay line inherits M12's undiscounted benefits.** `model.py:17` (`9.9/10*1.6`), `CARD.md:10`.
- See M12 finding 3. £9.9bn is too high, so 0.8 [0.1, 1.5] is an upper version of this line; at half the benefits it is 0.4 and the total 9.8. Much of the benefit counted is carbon, air quality and learning, which is not output. The 1.6 years is slippage over three years, not over a project's life, which works the other way.
- Correction: describe the line as an upper figure and rerun it after M12 is corrected.

**9. Minor. "Of 285 planning authorities" leaves out the 11 created since 2019.** `models/M7/crosswalk.py:29` (`ny>=10`), `model.py:19-22`, `CARD.md:27`.
- Buckinghamshire, Dorset, Bournemouth Christchurch and Poole, North and West Northamptonshire, Cumberland, Westmorland and Furness, North Yorkshire, Somerset, East Suffolk and West Suffolk have 2.03 million homes. At least one (West Suffolk, July 2025) has a current plan. Adding up to 1.9 million homes to the 16.7 million raises P1 by at most 12% (1.2 to 1.4).
- Correction: "Of the 285 planning authorities at least ten years old, ..., and 11 newer ones are left out."

**10. Minor. Preset outputs that are missing without a note.** `PREREG.md` "Outputs" and the programme-money table.
- Ranks were computed and are not on the card. No single proposal comes first in any draw; public investment does in 70% and the planning reforms in 30%.
- The table of returns for each £1 of programme money is in neither the results nor the card.
- Correction: add the ranks in one sentence, and record the dropped table under Departures.

## Combined effect (400,000 draws, my rebuild)

| Case | Total | Share of GDP | Rests on assumption | Investment larger | Reforms in force larger |
|---|---|---|---|---|---|
| As published | 10.3 [5.1, 15.4] | 0.36% | 61% | 63% | 43% |
| Findings 1 and 3 (£18.6bn base) | 7.0 [2.7, 11.4] | 0.25% | 82% | 92% | 72% |
| and grid at £4bn | 5.6 [2.2, 9.2] | 0.20% | 78% | 98% | 85% |
| and no grid cost in 2035 | 3.6 [0.8, 6.7] | 0.13% | 66% | 100% | 96% |

## Parameters traced to source text

| Input | Source | Result |
|---|---|---|
| £60,000 and £11,800 per home | S0092 Table 1 | Correct (4bn/67,000; 2bn/170,000). Stated as "2029-30 increase, £ terms"; if that means 2029-30 cash, P1 is about 16% too high at 2024 size. Not resolvable from the text |
| 0.42, 0.47 | M7 card | Value and unit correct; use wrong (finding 4) |
| 2.77, 1.45 | `models/M8/results/increment.json` | Correct |
| £239.9bn, 1.6 years, £9.9bn | M12 | Copied correctly; see findings 3 and 8 |
| 10% to 25% | S0093 pp. 4, 11 | Value correct, base wrong (finding 3) |
| £6.7bn | S0095 (summary paragraph 16 and paragraph 2.8) | Value correct, year wrong (finding 2). NESO's 2030 estimates are in 2024 prices |
| Over 0.4% by 2034-35 | S0125 | Correct before the markdown |
| 0.4% after ten years; over £100bn | S0125 | Correct, "if sustained"; the source also gives 1.4% in the long run, which the card omits |
| 0.1%; £10,935m | S0126 | Values correct; see finding 7 |

## Traced and found correct
- GDP £2,859bn (361 local authorities; equal to ONS Table 5).
- 285, 85, 196 and 4 councils, and 16.7 million homes, on the model's own definition.
- Every line, total and percentage on the card, reproduced within Monte Carlo error by separate code.
- 0.57, 0.33 and 0.15%. The planned version (11.2, 56%, 53%).

## Not checked
- M8's own model.
- The city shortfall figure (£86.2bn), which is not on the card.
- OBR and NESO originals beyond the text held in the library.
