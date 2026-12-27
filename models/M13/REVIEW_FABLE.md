# M13: second review and response

Reviewer: Fable 5.2 (Anthropic), 23 December 2026. It is a different model from the one that built the analysis, but it comes from the same company, so it does not replace a review by a model made elsewhere. The review below is its own text, unedited. The response comes first.

## Response

- **F1 (wrong estimate for a national total): accepted.** The estimate weighted by number of homes is used. The line falls from GBP 1.2bn to 0.4bn.
- **F2 (three-year slip): accepted.** The delay line now uses slippage for each year.
- **F3 (tax relief for each GBP 1bn): accepted.** The comparison is withdrawn from the report.
- **F4 (which councils): partly accepted.** The rule for choosing councils and the overlap with reforms already in force are stated. Under every reading tried the total runs from GBP 0.3bn to 4.2bn.
- **F5 (eleven councils): accepted.** They are included. A first attempt counted Barnsley and Sheffield twice under old and new codes; the total is now checked against the official count.
- **F6 (the case above the preset line): accepted.** The card gives that case. The GBP 18.6bn in the program could not be traced; the published list gives GBP 18.8bn, which is now used and changes nothing by more than GBP 0.1bn.
- **F7: accepted,** except that the date from which a guarantee would be in force was left as it was.

Corrected calculations: `after_second_review.py`, results in `results/second_review.json`. The planned analysis and its results were left as they were.

---

# M13 second review: what the report's recommendations might add to output

Reviewer model: **Claude Fable 5.2, model ID `claude-fable-5-2`** (as stated in this session's system information). I did not open `REVIEW_CLAUDE.md`, `R/reviews/`, `R/STATUS.md` or any answer key. Working files are in `WORK/fable/work_M13/` (`cov.py`, `cov3.py`, `gdp.py`, `mc.py`). Nothing inside R was changed.

## 1. Verdict

**Sound with corrections.** The arithmetic is right: my own code, written from the inputs and not from `model.py`, reproduces every headline figure in the card to within Monte Carlo noise, including the council counts, the homes total and the 2024 GDP figure. Every published input matches the sentence it is taken from. The broad conclusion also survives everything I tried: the two recommendations are small beside public investment and the planning reforms already in force, which are larger in at least 93% of draws in every variant. What does not survive is the precision. The central figure of GBP 2.4bn, the statement that it is below the preset 0.1% of GDP, and the "51% rests on an assumption" all depend on three choices that the model's own inputs do not support: the M7 estimate chosen for homes (the unweighted one, multiplied by a total), the reading of M12's delay figure (a three-year slip treated as a whole-life slip), and which councils the guarantee is applied to. Corrected one at a time, the total moves between GBP 1.5bn and GBP 3.5bn, and the first preset warning switches off and on. Separately, the comparison of tax relief with public investment per GBP 1bn of cost (0.26 against 0.57) is not like for like and is probably reversed.

## 2. Findings

### F1. Major. Homes line uses the wrong M7 estimate for a national total
`model.py` line 25-26: `h=...['Y2']['head']`, then `rng.normal(h['est'],h['se'],N)*homes_m*1e3`.

M7's headline (0.40 per 1,000 homes, s.e. 0.46) is an unweighted average over councils, for the first adoption of a plan, over event years 0 to 5. M13 multiplies it by the total stock of homes and holds it for ten years. Three things in M7's own results say this is the favourable end:

| M7 estimate (`models/M7/results/robust.json`, `main.json`) | Effect (s.e.) | P1 median, GBP bn | Total median | % GDP |
|---|---|---|---|---|
| Headline, as used | 0.401 (0.457) | 1.19 | 2.40 | 0.084 |
| Weighted by dwelling stock (check 6), the right estimand when multiplying by total stock | 0.116 (0.444) | 0.35 | 1.55 | 0.054 |
| Replacement of an old plan (check 7); 196 of the 200 councils in the calculation already have a first plan | 0.145 (0.621) | 0.43 | 1.64 | 0.057 |
| Event years 3 to 7 (`long`); two thirds of P1 is ten years of accumulated homes | 0.168 (0.641) | 0.50 | 1.71 | 0.060 |
| No anticipation (check 4) | -0.313 (0.348) | -0.93 | 0.28 | 0.010 |
| Post-2012 plans (check 5) | 0.859 (0.735) | 2.55 | 3.76 | 0.132 |

M7's event-study effects for years 5, 6 and 7 are -0.19, -0.24 and -0.03, and the pre-period average is -0.37 (joint p 0.059), about the size of the effect itself with the opposite sign, which is what a pre-existing upward drift would produce. The card says the effect is "not distinguishable from zero", which is true, but its central 1.2 is presented as the middle of the evidence when it is near the top of M7's own range.

Checked by: reading `robust.json` and re-running my Monte Carlo with each estimate (400,000 draws).

Correction: use the stock-weighted estimate, `robust['6_stock_weighted|Y2']['head']`, as the main case (P1 0.35 [-1.8, 2.5], total 1.5 [-0.8, 3.9], 0.05% of GDP, 78% resting on assumption), and show the table above as the range. The report's sentence C8-138 ("about £1.2 billion") and the figure caption change with it.

### F2. Major. Delay line treats a three-year slip as a whole-life slip
`model.py` line 27: `X['P4']=d/10*D['slip']['mean']*s()`.

`D['slip']['mean']` = 1.585 years is the average movement of end dates **between lists three years apart** (`models/M12/estimate.py` line 14-15, pairs with k=3; M12's card says "1.6 years on average over three years"). M13 uses it as the total slip of a portfolio that turns over every ten years. Neither the ten years nor that reading is given a source. On M12's own definition, the portfolio slips at 1.585/3 = 0.53 years per year, and the yearly loss is 5.785 x 0.528 = GBP 3.06bn, not 5.785 x 1.585/10 = GBP 0.92bn.

Effect: P4 median 0.46 becomes 1.53; total 3.47 [0.70, 6.24], 0.121% of GDP; share resting on assumption 66%; the first preset warning (below 0.1%) is no longer triggered. With F1's stock-weighted estimate as well, the total is 2.62 (0.092%) and the warning is triggered again. So the warning cannot be stated firmly either way. The card's description of this line as "an upper figure" is wrong in this respect: it is upper only as to whether benefits are discounted.

Caveat on my alternative: the yearly-rate reading assumes projects that stay on the list three years are typical (those that slip stay longer), and the mean is driven by a few projects (median slip 0.13 years).

Correction: replace `/10*slip_mean` by `*slip_mean/3`, state the survivor caveat, or show both and say the preset 0.1% test is not decided.

### F3. Major. Tax relief against public investment per GBP 1bn is not like for like
`model.py` line 29 (`X['A3']=U(.0005,.0015)*GDP`), line 31 (`'A3':10.935`), line 45 (`per_1bn`). Card: "Public investment returns about GBP 0.57bn, and the tax relief GBP 0.26bn, for each GBP 1bn of yearly cost." Report: C8-133.

Two mismatches, both visible in the project's own raw files:
- **Gain.** The 0.1% is for the end of the 2023 forecast (2028-29). `data/raw/m13_params/as2023.txt` says it rises "to slightly below 0.2% in the long run". For "a year around 2035" the range is 0.1% to 0.2%, not 0.05% to 0.15%. The after-review change that narrowed the range to centre on 0.1% moved it the wrong way for the year modelled.
- **Cost.** GBP 10.9bn is the 2028-29 cost, which is mostly timing. `data/raw/m13_params/ifs_fe.txt` (IFS, 23 November 2023): "long-run cost much lower (OBR estimates £3bn)". I have not seen the OBR table itself; the figure is the IFS's report of it.

Effect: with 0.1% to 0.2%, A3 is 4.3 [3.0, 5.6] and exceeds the recommendations' total in 87% of draws, not 61%. Per GBP 1bn it is 0.39 at the 2028-29 cost and about 1.4 at the long-run cost (0.95 even with the model's own 2.86), against 0.57 for public investment. The ranking in the card and in C8-133 is probably reversed.

Correction: `X['A3']=U(.001,.002)*GDP`; report the per-GBP-1bn figure at both costs, or drop the comparison; change C8-133.

### F4. Moderate. Which councils the guarantee applies to is not derived from the recommendation
`model.py` lines 19-22 (`old=L['last'].isna()|(L['last']<cut)`).

Recommendation A11-01 gives permission to a scheme that follows the plan "once that plan has been adopted". That bites where a plan exists. The model applies the effect only where there is no plan or one more than five years old (16.7m homes). Under the December 2024 policy those are also the councils where the presumption in favour of development already applies, which is the mechanism behind alternative A1, so P1 is not clearly additional to A1 there. Other defensible coverage: councils with a current plan only (7.09m homes), P1 0.50; all councils with any adopted plan (23.5m), P1 1.67. The card says the effect is "assumed to apply ... to councils with old plans" but not that the choice of councils changes the line by a factor of three, nor that it may overlap A1.

Correction: state the coverage rule and its reason in the card, and give P1 for the three coverages.

### F5. Moderate. 2.0m homes are left out of the multiplication
`model.py` line 20: `CW.crosswalk()` keeps only authorities with ten or more years of planning returns.

Eleven councils created since 2019 are dropped: Buckinghamshire, Dorset, Bournemouth Christchurch and Poole, Somerset, North Yorkshire, Cumberland, Westmorland and Furness, North and West Northamptonshire, East and West Suffolk. They hold 2.03m of England's 25.83m homes (Live Table 125, 2025). That rule was right for M7's panel but not for a national total. From the Planning Inspectorate list, only West Suffolk and the former Hambleton, Copeland and Purbeck districts have a plan adopted since December 2021, so about 1.8m of these homes belong in the "no plan or old plan" group (the split of the three former districts is my approximation). Stock rises from 16.7m to about 18.6m, P1 from 1.19 to 1.33, the total to 2.53 (0.089%), and the share resting on assumption falls to 48%, below the "more than half" trigger.

Checked by: my own parse of `LT125.ods` and my own name match of `strategic_202612.xlsx` to all 296 districts. For the model's 285 councils I get the same 85 / 196 / 4 and 16.71m homes.

Correction: add the eleven councils, taking the latest adoption among predecessor districts.

### F6. Moderate. The card leaves out that its own alternative case crosses the preset line
`CARD.md` line 30. "If the infrastructure saving is taken as 10% to 25% of ... GBP 18.6bn, that line is GBP 1.5bn and the total GBP 3.3bn." That total is 0.11% of GDP, above the 0.1% fixed in advance, so in that case the first warning is not triggered. The card states the first warning without qualification four lines earlier. Even in the main case 38% of draws are above 0.1%. The GBP 18.6bn is typed into `model.py` line 27 with no file behind it; I could not trace it.

Correction: say that the first warning holds in the main case and not in this one, and put the source of 18.6 in the results.

### F7. Minor
- **"51%".** The exact figure from the model's own inputs is 50.4% (means 1.190, 0.750, 0.459); 51% is noise from 20,000 draws (s.d. 0.2 points). The preset "more than half" test turns on 0.4 of a point. Say "about half".
- **Range "from nothing".** The two infrastructure shares are drawn independently, though one recommendation delivers both. With a common share the range is [-0.1, 4.9]. The lower end is a small loss either way, since P1 can be negative.
- **Prices.** GBP 60,000 and GBP 11,800 a home are 2029-30 values set against 2024 GDP. Scaled to the 2024 economy P1 is 5% to 16% lower (1.00 to 1.13), depending on whether the OBR's table is in cash.
- **Planning reforms "without the cut".** The card gives GBP 11.0bn as the OBR's figure uncut. At the OBR's own central judgements 0.4% of GDP is GBP 11.4bn, and the source says "over 0.4%". The fall to 9.2 is 19%, not 15%.
- **Ten years of accumulation by 2035** needs the guarantee in force from 2025. With seven years P1 is 0.95.

### Not faults
The grid line is rightly outside the 2035 total (source: "if not delivered by 2030", S0095:p040:003). Taking the homes-location line out of the total is right: the report does not recommend it. The National Infrastructure Commission's GBP 1bn to GBP 2bn is quoted correctly and is for transport alone, as the card says.

## 3. Numbers traced

Own code, 400,000 draws, different seed. Card or `headline.json` value beside mine.

| Number | Theirs | Mine |
|---|---|---|
| UK GDP 2024, GBP bn (also equals the sum of ONS Table 5) | 2,858.87 | 2,858.87 |
| Councils: current / older / none | 85 / 196 / 4 | 85 / 196 / 4 |
| Homes with no plan or an old one, m | 16.717 | 16.71 (rounded table) |
| Extra homes a year implied | not shown | 6,700 |
| P1 guaranteed permission | 1.2 [-1.1, 3.4] | 1.19 [-1.04, 3.43] |
| P3 infrastructure saving | 0.7 [0.1, 1.6] | 0.72 [0.07, 1.57] |
| P4 less delay | 0.5 [0.0, 0.9] | 0.46 [0.05, 0.87] |
| Total | 2.4 [0.0, 4.8], 0.08% | 2.40 [0.01, 4.80], 0.084% |
| Share resting on assumption | 51% | 50.4% |
| Total at a tenth / all delivered | 1.4 / 3.6 | 1.43 / 3.61 |
| Wider saving: P3 / total | 1.5 / 3.3 | 1.52 / 3.24 |
| A2 public investment | 11.4 [8.9, 14.0] | 11.42 [8.86, 14.01] |
| A1 planning reforms; uncut | 9.2 [5.1, 16.2]; 11.0 | 9.22 [5.05, 16.21]; 11.02 |
| A3 tax relief | 2.8 [1.6, 4.1] | 2.86 [1.57, 4.15] |
| Homes location (P2) | 2.8 [0.4, 5.2] | 2.76 [0.39, 5.14] |
| Grid in 2030 (P5) | 3.3 [0.3, 6.4] | 3.35 [0.34, 6.36] |
| A2, A1, A3 larger than total | 100%, 99%, 61% | 100.0%, 99.4%, 60.7% |
| Same with homes line added | 99%, 88%, 15% | 99.3%, 88.5%, 14.8% |
| Ranked first: A2 / A1 / any proposal | 70% / 30% / 0 | 70.0% / 30.0% / 0 |
| Per GBP 1bn: A2, A3 | 0.57, 0.26 | 0.571, 0.262 |
| Monitor break-even, grid 2030 | 0.15% | 0.149% |

Inputs checked against source sentences, all matching: GBP 4bn from 67,000 homes and "roughly £60,000" a home (S0092:p001:024-025); housing services GBP 2bn on 170,000 cumulative homes, and the two-thirds split (S0092:p001:004, 026); land share and builder capture judged at half each (S0092:p001:015, 022); planning reforms "over 0.4% in 2034-35" (S0125:p001:023, 093); public investment "over 0.4% after 10 years if sustained", "more than £100 billion" (S0125:p001:080, 042); full expensing "around 0.1% in the medium term" and 10,935 (S0126:p001:033-034); Commission 10% to 25% of outturn cost and GBP 1bn to GBP 2bn a year on transport (S0093:p004:010, p011:002); grid GBP 6.7bn a year (S0095:p010:007, p040:003).

Inputs checked against other models' results, all matching: M7 homes 0.4007, s.e. 0.4573 (`main.json` Y2 head); M8 2.767, s.d. 1.445 (`increment.json`); M12 loss 5.785 = 171.08 x (1 - 1/1.035) and slip 1.585 (`added.json`). M9 is not used in the card.

Not checked: the GBP 18.6bn (no source found); the inner workings of M7, M8 and M12; the benefit figures behind M12's GBP 171bn; the planned and first versions beyond the rebuild's own figures; the city-shortfall value in `main.json`, which the card does not quote.

## 4. How to make it better

1. **What does a rule that removes discretion do to building, as opposed to adopting a plan?** M7 measures plans without a guarantee, so P1 is an analogy. Closer evidence exists. In England, the Housing Delivery Test switched on the presumption in favour of development for councils below 75% of their requirement: MHCLG "Housing Delivery Test: measurement" tables, 2018 to 2023, joined to PS2 decisions and Live Table 122. Compare councils just below and just above the threshold (regression discontinuity) for refusals, permissions and net additions over the next three years. I am not sure a measurement was published after 2023. Outside England, the Auckland upzoning of 2016 is the best-studied rule-based case (Greenaway-McGrevy and Phillips, Journal of Urban Economics, 2023, found consents roughly doubled); Hilber and Vermeulen (Economic Journal, 2016) give the English refusal-rate elasticities. If the threshold effect on net additions is near zero, P1 should be reported as unsized, and the report's two valued recommendations become one.

2. **What share of cost growth and delay goes with the funding regime?** The share delivered is the assumption carrying half the total. The major projects panel M12 already holds department, category and dates. Classify projects by whether their funding sat inside a multi-year settlement (Network Rail control periods, National Highways road periods, regulated water and energy) or annual budgets, and compare three-year cost growth and slip between the groups with project-clustered intervals; Office of Rail and Road annual efficiency and finance assessments give the regulated side. This is a comparison, not an experiment, and I am not sure the funding regime can be coded cleanly for every project. A difference near zero would say the share is at the bottom of the 0 to 1 range and P3 and P4 should be shown as upper bounds only; a large one would give the first evidence-based centre. The same panel should replace the "ten years" in P4 with a measured slip per year (F2), weighted by benefits.

3. **Are the alternatives ranked correctly per pound?** Put each alternative on one basis: gain in 2035 against cost in 2035, or present value of ten years of each. For full expensing use the OBR's November 2023 Economic and fiscal outlook and its policy measures database for the cost by year and the long-run cost, and the long-run GDP effect of just under 0.2%; for public investment the OBR's October 2024 outlook (0.4% at ten years, 1.4% in the long run) and the yearly path of the extra spending. Reference class forecasting on cost (Flyvbjerg; the Treasury Green Book's optimism-bias supplement) gives an external check on the 10% to 25% saving. If tax relief returns more per pound than public investment, the sentence in Chapter 8 that ranks them is reversed, and the report's remark that decisions already taken are worth most should name the relief as well.
