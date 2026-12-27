# M8: second review and response

Reviewer: Fable 5.2 (Anthropic), 23 December 2026. It is a different model from the one that built the analysis, but it comes from the same company, so it does not replace a review by a model made elsewhere. The review below is its own text, unedited. The response comes first.

## Response

- **1 (share applied to the wrong lead): accepted.** Checked against ONS Table 5b. The share comes from a study of pay, so it is now applied to the lead in pay. The gain over the need formula falls from GBP 2.8bn to 1.6bn.
- **2 (preset rule): accepted.** The rule fails against the need formula, and the text says that the gain is small.
- **3 (central value and draws): accepted.** Report Figure and card give the central case with the range of draws; the two differ slightly.
- **4 (homes filled by movers): accepted** as an assumption to state in the text.

Corrected calculations: `after_second_review.py`, results in `results/second_review.json`. The planned analysis and its results were left as they were.

---

# M8 review: how much it matters where new homes are built

Reviewer model: **Claude Fable 5.2 (model ID `claude-fable-5-2`)**. Second reviewer; did not build the model. I did not open `REVIEW_CLAUDE.md`, `reviews/` or `STATUS.md`. Working files: `WORK/fable/work_M8_M9/` (`m8_a.py`, `m8_b.py`, `m8_c.py`).

## 1. Verdict

**Sound with corrections.** Every number on the card reproduces from the raw data, the data joins are clean (England totals for homes, net additions, need figure and population all match), and the card is candid about the failed first model, the after-the-fact choice of rule and the 15% limit. The qualitative conclusion, that location is worth a few billion pounds a year at most and well under 1% of output, survives everything I tried. The central figure does not. The share of an area's lead passed to movers (0.3) is taken from a study of *pay* and applied to *output per job*, whose spread across areas is about one and a half times as wide. As a result a mover between a 10th- and a 90th-percentile area gains 15% to 18% in the model, against the 6% in the study the card cites. On a consistent basis the best pattern adds about GBP 1.2bn to 2.3bn over the past pattern (0.05% to 0.11% of output), not GBP 3.7bn (0.17%), and the pre-set "too small to matter" rule is then failed or met only at the margin. Against the need formula already in force it is failed on either basis.

## 2. Findings

**1. Major. The pass-through share is applied to the wrong lead, so the central gain is about 1.6 to 3 times too large on the model's own evidence.**
`added.py` lines 9 and 13 (`W=(D.W/(D.Y.sum()/D.J.sum()))`, `(s*g*W**pi).sum()`), central `pi=.3` at line 16.
- What is wrong: `pi = 0.3` comes from "the pay gap between areas at the 90th and 10th percentiles falls from 21% to 6% for the same workers" (6/21). It is then applied as an exponent to relative **GVA per job**, not pay. Across the 97 areas the 90/10 ratio of GVA per job is 1.73 weighted by population (1.53 unweighted); for median workplace earnings (ONS Table 5b, 2024, same file the model already reads) it is 1.45. The standard deviation of the log is 0.200 for GVA per job and 0.131 for earnings. So the model gives a mover from a 10th- to a 90th-percentile area exp(0.3 x ln 1.73) - 1 = **17.9%** more output (15% unweighted), where the cited evidence is 6% more pay.
- Effect, two consistent alternatives, both at k = 0.9 and density -0.01:
  - keep 0.3 but apply it to the earnings lead (Table 5b, job-weighted to areas): most productive over past **GBP 2.34bn (0.108%)** instead of 3.74bn; least affordable 1.80 (2.56); need formula 0.71 (0.97); eight cities -1.33 (-2.06); most productive over the need formula **1.63bn (0.075%)** instead of 2.77bn.
  - keep GVA per job but set the share so that a 90/10 move yields 6% (pi = 0.106 population-weighted, 0.136 unweighted): most productive over past **GBP 1.15bn to 1.55bn (0.053% to 0.072%)**; over the need formula 0.86bn to 1.15bn.
- How checked: `m8_b.py`, `m8_c.py`; recomputed the model's own formula with the alternative lead and share. I took the 21% and 6% from PREREG.md; I did not check them against the IFS publication.
- Correction: use the earnings lead with 0.3, or state the share as about 0.1 to 0.15 of the output-per-job lead; redraw the range around that. Report the central as roughly GBP 1bn to 2.5bn. The card's existing line "if movers gained only 10% of an area's lead it would be GBP 0.8bn" is then close to the centre, not the bottom, of the range.

**2. Moderate. The pre-set rule is reported only for the comparison that passes most easily.**
`increment.py` line 8; CARD.md "Preset rule" paragraph.
- The card says the central figure passes the 0.1% rule and 29% of draws fall below it. That is for most-productive against the past pattern. The card itself calls the need formula "already in force", and against it the central gain is 0.128% with **43% of draws below 0.1%** (my 20,000 draws; 29.2% against past, matching the card). The need formula itself adds 0.045% over the past, below the threshold on the central figure.
- The pass depends on the share: at k = 0.9, density -0.01 the gain over the past falls below 0.1% when the share is under about 0.18, and over the need formula when under about 0.24. With finding 1 corrected the central is 0.05% to 0.11% (past) and 0.04% to 0.075% (formula).
- Correction: state the rule's outcome against both baselines and say that under the PREREG wording the report must describe location as a small matter for output, or at best borderline.

**3. Minor. The "central" values are not the centre of the draws.**
`added.py` line 14 draws density as U(0.02, 0.06) - U(0, 0.13), mean -0.025; the central case uses -0.01 (PREREG central crowding 0.05 is not the midpoint of its range, 0.065). Median of draws for most-productive over past is GBP 3.28bn and the mean 3.42bn, against the central 3.74bn; over the formula median 2.43bn against 2.77bn. Correction: report the median, or centre the range on the central value.

**4. Minor (assumption, partly stated). The population response is used as a cause for a five-year programme.**
The 0.92 is a 20-year cross-section association (card says so). It is 1.18 [0.59, 1.77] for 2004-14 and 0.78 [0.54, 1.01] for 2014-24, and 0.83 [0.58, 1.08] without London (my run). The scenarios need 646,000 more people to live in London than under the past pattern within five years, drawn from other English areas at the national employment rate; the model does not allow new homes to be absorbed by smaller households in the areas that receive them. All results scale in proportion to this response. No correction to a number; the card should say the gains assume the extra homes are filled by working movers from elsewhere in England.

Checks that found nothing: joins and totals (homes 2004 and 2025, net additions 2,260,037, need figure 370,408, population 58.6m, no missing cells apart from Isles of Scilly productivity); the 15% limit loop; scenario shares (London 16.9% past, 23.8% formula, 38.5% most productive; 51.8% and 67.3% in the chosen areas); the weighted regression (HC3; a t rather than normal interval changes 0.62-1.22 to 0.62-1.22); a "persistence" baseline for the backtest (own 2004-14 population growth repeated: error 3.9%, worse than equal growth 2.6%, so the homes rule is not merely picking up persistent growth; lagged population growth does not predict homes growth, coefficient 0.04, s.e. 0.06).

## 3. Numbers traced

| Item | Card | Mine |
|---|---|---|
| Areas | 97 | 97 |
| England output base, GBP bn | (2,163 in results) | 2,162.8 |
| Homes-to-population slope 2004-24 | 0.92 [0.62, 1.22] | 0.919 [0.621, 1.217] |
| Out-of-period error: rule / equal / one-for-one | 2.0 / 2.6 / 1.9 | 1.99 / 2.62 / 1.89 |
| Most productive over past, GBP bn | +3.7 [0.4, 6.9], 0.17% | 3.74 [0.43, 6.95], 0.173% |
| Least affordable | +2.6 [0.2, 4.7] | 2.56 [0.25, 4.76] |
| Need formula | +1.0 [0.1, 1.8], 0.05% | 0.97 [0.06, 1.82], 0.045% |
| In proportion to homes | -0.5 [-0.9, -0.1] | -0.51 [-0.94, -0.05] |
| Eight cities | -2.1 [-3.9, -0.0] | -2.06 [-3.88, -0.04] |
| Most productive over need formula | 2.8 [0.4, 5.1] | 2.77 [0.36, 5.13] |
| At share 0.1 / 0.5 (over formula) | 0.8 / 4.8 | 0.80 / 4.80 |
| Draws below 0.1% (over past) | 29% | 29.2% |
| Share of homes in chosen areas | 52% / 67% | 51.8% / 67.3% |
| London share: most productive / formula | 39% / 24% | 38.5% / 23.8% |

Intervals are from my own 20,000 draws with a different seed. Not recomputed: the no-limit figure (GBP 10bn, 74% in London), which I read from `increment.json` only; the failed first model's backtest figures (8.1%, 5.3%, 3.8%, -0.04), read from `main.json` only; the 7.2% earnings backtest, which is a reviewer's figure with no script in the folder.

## 4. How to make it better

1. **What does a mover actually gain?** Question: how much more does the same worker produce in a high-output area. Data: ASHE workplace earnings by local authority (ASHE Table 7; ONS Table 5b is already in the project) for the lead, and the area effects estimated by Overman and Xu for the IFS Deaton Review (2022); I am not sure the area effects are published as a downloadable table by travel-to-work area. Method: replace `W**pi` with the published area effect for each area (or 0.3 times the earnings lead), and draw the uncertainty from the published standard errors instead of a uniform range. Change of advice: if the best pattern is then worth under 0.1% of output, the report should argue for building in high-demand places on affordability grounds alone and drop the output claim.
2. **Do new homes bring new workers, or smaller households?** Question: the causal size of the population response. Data: Census 2011 and 2021 household and dwelling counts by local authority (2021 tables TS003, TS041, TS044; 2011 equivalents), MHCLG Live Tables 122 and 125, and the DLUHC/MHCLG planning decision statistics (Table P120 series) as a supply shifter. Method: split the change in population per home into household size and vacancy by area, and estimate the response using the planning refusal rate or green-belt share as an instrument for homes growth, in the manner of Hilber and Vermeulen. Change of advice: a response near 0.5 in the tightest areas would halve every figure; a response near 1 with unchanged household size would support the present numbers.
3. **Where would the new residents work?** Question: whether homes in the Home Counties capture London's output. Data: Census 2021 origin-destination workplace flows (ODWP01EW) and ONS output per job by local authority (Table B3, already used). Method: assign each area's newcomers to workplaces in proportion to existing commuting flows and credit them with the workplace area's lead, instead of the lead of the area they sleep in; rerun the six patterns. Change of advice: if commuter-belt building scores as well as building in London, the binding 15% limit on London matters much less and the "most productive" pattern becomes more achievable.
