# M13: what might the main proposals add, at what cost, beside the alternatives? (pre-registration)

Written 2026-12-23, before any total, ranking or comparison was calculated. The inputs below were all known: published estimates and the results of M7 to M12.

## Unit
Extra UK output in a year around 2035, in GBP billion at the size of the 2024 economy, and as a share of GDP. Public cost a year on the same basis. 20,000 draws, seed 13, inputs independent unless stated. Medians and 90% ranges.

## The report's own proposals
| | Proposal | Calculation | Source of the size |
|---|---|---|---|
| P1 | 11.1 Guaranteed permission where a building scheme follows the plan | Extra homes a year = effect of a plan (0.42 per 1,000 homes, standard error 0.47) x homes in councils with no adopted plan or one more than five years old. Output: GBP 60,000 for each home built that year plus GBP 11,800 a year for each home added over ten years | M7; OBR (S0092): GBP 4bn / 67,000 homes; GBP 2bn / 170,000 homes |
| P2 | Location of new homes: best of the patterns tested against the past pattern | GBP 3.7bn, standard error 1.65 | M8 |
| P3 | 11.3 Steady budgets, stage payments, strict checks | Infrastructure in the major projects portfolio (GBP 239.9bn, spread over ten years) x possible saving, uniform 10% to 25%, x share delivered | M12; National Infrastructure Commission (C11-028) |
| P4 | 11.3 Less delay | GBP 9.9bn lost for each year of delay to the whole portfolio, spread over ten years, x mean slip of 1.6 years x share avoided | M12 |
| P5 | 11.5 One person in charge of the grid | GBP 6.7bn a year of avoidable constraint cost if the seven critical projects are late x share avoided | NESO, in NAO (C11-049) |

**Share delivered or avoided is not known for P3, P4 and P5.** No study measures it. It is drawn uniformly from 0 to 1, which expresses ignorance and is not evidence. Results are also given at 10% and at 50%, and the total is shown with and without these three.

P3 and P4 are savings and benefits brought forward, P5 a lower cost of electricity. They are treated as equivalent to output. This is generous to the proposals.

## Alternatives
| | Alternative | Effect | Cost |
|---|---|---|---|
| A1 | The 2024 planning reforms, already in force | 0.4% of GDP by 2034-35 (OBR, in Spring Statement 2025). Two thirds from construction productivity, scaled by land's share (uniform 0.3 to 0.7, centre 0.5) and the share captured by builders (uniform 0.25 to 0.75, centre 0.5); all scaled by homes delivered against forecast (uniform 0.5 to 1.2) | none |
| A2 | More public investment | 0.4% of GDP after ten years (OBR, in Autumn Budget 2024), uniform 0.3 to 0.5 | GBP 20bn a year (over GBP 100bn in five years) |
| A3 | Permanent full expensing | about 0.1% of GDP in the medium term (OBR, in HMRC's policy paper), uniform 0.05 to 0.2 | GBP 10.9bn in 2028-29 |

## Return for each GBP 1 of programme money (separate table, not added up)
Published ratios as reported, with each one's weakness stated: Start Up Loans 4.3 to 5.6; Smart Grants 1.27 to date; relief for small firms' research 0.75 to 1.28 of research per GBP 1; Shared Prosperity Fund 2.1 to 6.9 (forecast). Beside them: the value of testing a GBP 100m-a-year scheme first, from M10, at a precision a real trial could reach.

## Size of the problem (not an effect of any proposal)
City shortfall 16% (M9), and what each percentage point is worth.

## Outputs
1. Gain, cost and gain per GBP 1 of public money for each line.
2. How often each line ranks first and in the top three.
3. Total of P1 to P5, with and without P3 to P5.
4. **Break-even:** the share of P3, P4 and P5 that must be delivered to match A2 and A3 for each GBP 1bn of public cost, and to repay an assumed GBP 10m a year for an independent monitor (Recommendation 14.1).

## What counts against the report
- If the median total of P1 to P5 is below 0.1% of GDP, or below that total without P3 to P5, the report must say that its proposals, as far as evidence can size them, would not raise growth much.
- If more than half of the total comes from P3 to P5, the report must say that most of its estimated gain rests on an assumption.
- If A1 or A2 gives a larger gain than all the report's own proposals together in more than half of draws, the report must say so in the summary.

---
# Departures and additions (2026-12-23, after the results)
1. **Baseline for P2.** The plan compared the best pattern of new homes with where homes were built in the past. The government's need formula of December 2024 is already in force, and M8 credits it with GBP 1.0bn of that gain. Against the formula the gain is GBP 2.8bn (90% range 0.4 to 5.1), not GBP 3.7bn. The report uses this lower figure. The planned version is kept in `results/main.json` under `main` and quoted in the card.
2. **Value of the city shortfall.** `model.py` first held a figure typed in by hand, GBP 78.9bn, which came from the independent rebuild and rested on gross value added. It is now computed from the results of M9 on GDP, as the plan for M9 says: GBP 86.2bn.
3. **Ranks and beating.** All three preset warnings were checked. The first (total below 0.1% of GDP) is not triggered; the second and third are, in both versions.

## After review (2026-12-23)
The review found that the card's total could not stand. `corrected()` in `model.py` replaces it, and the earlier versions are kept in `results/main.json`.
1. **P2 leaves the total.** The report does not propose building where output per job is highest. Recommendation 11.6 asks the government to examine it. It is shown among the alternatives.
2. **P5 leaves the total.** The published cost of late grid projects is for 2030, and it should fall by 2035 if they are finished.
3. **P3 uses the Commission's own figure,** GBP 1bn to GBP 2bn a year for transport. Its 10% to 25% is a saving on what projects end up costing "not against budgeted costs", and the model had applied it to budgeted cost.
4. P4 uses the corrected cost of delay from M12, P1 the corrected effect from M7, and A3 a range centred on the 0.1% in its source.
5. **The first preset warning is now triggered:** the median total, GBP 2.4bn, is 0.08% of GDP, below 0.1%. So are the second (51% rests on an assumption) and the third (A1 and A2 are larger in nearly every draw).
6. **Not produced:** the planned table of returns for each GBP 1 of programme money. The ratios come from studies that count different things, and most are forecasts or reports by those who received the money.


## Added 23 December 2026, after the second review (Fable 5.2)

The calculations in `after_second_review.py` were decided on after the results were known, in answer to the points in `REVIEW_FABLE.md`. They are corrections and extra checks, not planned tests.
