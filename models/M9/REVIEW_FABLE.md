# M9: second review and response

Reviewer: Fable 5.2 (Anthropic), 23 December 2026. It is a different model from the one that built the analysis, but it comes from the same company, so it does not replace a review by a model made elsewhere. The review below is its own text, unedited. The response comes first.

## Response

- **1 (one country against five): accepted.** The country-level test is on the card (p = 0.07, and 0.19 on the stricter comparison), and the report now leads with the range of about 6% to 16%.
- **2 (three towns): accepted** and on the card.
- **3 (county figures for small cities): accepted** as a weak spot.
- **4 (the Ruhr): accepted** as a weak spot.
- **5 (broad industries): accepted.**
- **6 (wording): accepted.** 173 cities are used in the comparison, and the sentence saying that the eight cannot be told apart from the rest of England has been replaced by the figures.

Corrected calculations: `after_second_review.py`, results in `results/second_review.json`. The planned analysis and its results were left as they were.

---

# M9 review: how far England's large cities fall short of what their size would lead one to expect

Reviewer model: **Claude Fable 5.2 (model ID `claude-fable-5-2`)**. Second reviewer; did not build the model. I did not open `REVIEW_CLAUDE.md`, `reviews/` or `STATUS.md`. Working files: `WORK/fable/work_M8_M9/` (`m9_a.py` to `m9_d.py`).

## 1. Verdict

**Sound with corrections.** I found no coding error that changes a number: slopes, both shortfalls, the by-city figures, the intervals (with my own bootstrap) and the industry split all reproduce. The card already reports the result that most weakens it (the comparison without towns near London). Three things remain. First, the intervals answer "how noisy are the cities" and not "is the UK unusual among countries": the UK is one country set against five, and at country level the second measure is p = 0.07 (0.19 on the stricter comparison), so "95% interval excludes zero" overstates the evidence. Second, the first measure's headline of 16.2% depends on three towns out of 27 in the comparison group (Reading, Guildford, Milton Keynes); without those three alone it is 9.8%. The honest headline is a range of roughly 6% to 16% and GBP 30bn to 86bn, not 16% and GBP 86bn with a stricter figure as an afterthought. Third, the OECD "city" productivity is in at least some cases a figure for the surrounding region, and "the same industries" means 16 broad groups; both should be said.

## 2. Findings

**1. Moderate. The intervals treat cities as the sample; the comparison is between one country and five.**
`part_a.py` lines 38-46 (bootstrap), CARD.md "Brackets are 95% intervals", PREREG "with 95% intervals that exclude zero".
- What is wrong: the bootstrap redraws cities within the UK and within peers (and peer countries). It measures how much the estimate would move with a different draw of cities. The claim, though, is that the UK differs from other countries, and countries differ from each other for reasons that are not city-sampling noise. On the second measure the five peer ratios are 1.045, 1.064, 1.075, 1.154, 1.167 (s.d. 0.055) and the UK's is 0.950. Treating the UK as a sixth draw from the same population gives t = -2.49 on 4 degrees of freedom, **p = 0.067**. On the stricter comparison (UK ratio 1.004) it is t = -1.59, **p = 0.19**. A placebo version of the first measure tells the same story: applying it to each peer's own cities ranked 2 to 9 gives France -1.1%, Germany -5.9%, Italy +4.7%, Spain +4.7%, Netherlands -8.1%, against the UK's 15.3%; the UK is the outlier, but among six.
- Effect: the point estimates stand. The statement that both shortfalls are distinguishable from zero at 95% holds only for city-sampling uncertainty. The PREREG "supports" criterion is met on that reading and narrowly missed on the country-level one.
- How checked: `m9_d.py`.
- Correction: add to the card: "The UK is one country compared with five. Judged against the spread between those countries, the UK's large cities are unusually weak (about 1 chance in 15 of a gap this size arising by chance), and about 1 in 5 on the stricter comparison."

**2. Moderate. The first measure's headline rests on three comparison towns, and the card leads with the figure that includes them.**
`part_a.py` line 30 (`base=...between(minpop,600e3)`), line 32 (`b0.lp.mean()`).
- The 27 comparison towns include Reading (USD 165,064 per worker), Guildford (149,290) and Milton Keynes (148,069); London is 150,463 and the median of the 27 is 96,095. With those three removed and nothing else changed the shortfall is **9.8%** (16.2% with them). Using the median of the comparison group instead of the mean of logs gives 11.7%. With all three in, the eight are 5.2% below the comparison group before any allowance for size; without them the level gap is -0.3%, so the whole remaining shortfall is the peer slope applied to UK city sizes.
- The card does give the stricter comparison (5.6% and 9.6%, 14 towns removed), so this is disclosed, but as a secondary result "added after the results", while the size of the prize (GBP 86bn) and the by-city list use the 16.2% basis. The 14-town list was also chosen after seeing the data and includes arguable cases (Northampton, Colchester, Portsmouth).
- Correction: lead with the range, "between about 6% and 16% depending on whether prosperous towns near London are in the comparison; GBP 30bn to 86bn", and give the by-city figures on both bases side by side.

**3. Moderate. City productivity in the OECD file is not always a city figure, and the card does not say so.**
`data/raw/oecd_fua/economy.csv`; `part_a.py` line 9.
- Three pairs of Spanish cities have identical productivity to the last decimal (Malaga and Marbella 85,685.67; Alicante and Elche 89,986.67; Oviedo and Gijon 100,078.00). That can only happen if the OECD assigns a province-wide figure to each city in it. I could not confirm the mapping for the UK from the files here, but the three high UK towns sit in high-output ITL3 areas (Berkshire, West Surrey, Milton Keynes), and their OECD ratios to Manchester (1.60, 1.45, 1.43) are in line with or above the ONS ITL3 ratios (1.44, 1.33, 1.34 from the M8 data).
- Effect: for small cities the "city" value is partly a county value, and how much depends on how large each country's regions are (German districts are small, Spanish provinces and French departments large). The UK slope (-0.042) and the first measure's base level are the numbers most exposed. I cannot put a figure on it with the data in the project.
- Correction: add a weak spot: "The OECD estimates city output from regional accounts. For smaller cities the figure is partly that of the surrounding county."

**4. Minor. In Germany the "largest city" that is left out is the Ruhr, not Berlin.**
`part_a.py` line 27 (`p.rk>1`). The Ruhr (5.08m people, USD 102,684) is larger than Berlin in this file, so the German conurbation most like the English ones is removed from the benchmark while Berlin, Hamburg and Munich stay in. Keeping the Ruhr: peer slope 0.051, shortfalls 15.0% and 15.0%. Dropping Berlin instead: 0.055, 15.8% and 15.8%. Without Germany altogether: 0.045, 13.7% and 14.2%. On the first measure's own logic the Ruhr has a shortfall of 23% against smaller German cities. Small effect on the numbers, but worth a sentence: weak large conurbations are not peculiar to England.

**5. Minor. "The same industries" means 16 broad groups, and the 20% is one of several defensible splits.**
`part_b.py` lines 13-16; CARD.md "Industry mix" bullet. Within-group differences at this level include mix at finer level (investment banking against branch banking inside finance; head offices inside professional services). Finance and professional services alone are GBP 8,941 of the 25,891 within-industry gap. The mix share is 14% priced at the eight cities' output per job and 26% at London's; 20% is their average. Public administration, education and health, where output is measured by pay, contribute GBP 2,464 of the within gap. Correction: "at the level of 16 broad industry groups, mix accounts for about a fifth (14% to 26%); finer industries would raise this".

**6. Minor. Wording.**
- "181 in 8 European countries" counts each country's largest city, which the slope and both measures leave out; 173 are used.
- "The eight cities are not distinguishable from the rest of England outside London in output per job" has no test behind it in Part B. The figures are GBP 58,303 against 60,102 (3% lower) and against 60,821 for the rest excluding the eight (4% lower), and the eight have the *more* favourable industry mix (mix is -48% of that gap), so within the same broad industries they are about 4% to 6% lower. Say that instead.
- The requirement of at least 14 cities for a country to enter the second measure is in the rebuild specification but not in PREREG.md; it is forced by the definition (ranks above 9 must exist) and changes nothing.

Checks that found nothing: no duplicate keys in the OECD file; population derived correctly from GDP and GDP per head; implied GDP = productivity x employment for every city; removing French overseas cities and Spanish island cities (16.0% and 15.8%; 15.9% and 14.8%); leaving out each peer country in turn (first measure 13.7% to 18.0%, second 14.2% to 17.4%); BRES jobs as a share of ONS productivity jobs is similar in the eight (0.92), London (0.91) and the rest (0.90), so missing self-employed jobs do not distort the London comparison; ONS GVA per filled job for 2023 (59,187 eight, 90,994 London) agrees with Part B's figures; Table 3c is current-price ITL3 GVA; the ITL3 membership of the eight city areas matches the names.

## 3. Numbers traced

| Item | Card | Mine |
|---|---|---|
| UK cities outside London / peer cities | 42 / 181 | 42 / 181 (173 after dropping largest) |
| Peer slope | 0.057 | 0.0571 |
| UK slope | -0.042 | -0.0416 |
| Shortfall, first measure | 16.2% [6.1, 29.1] | 16.18% [5.7, 28.4] |
| Shortfall, second measure | 15.9% [6.0, 26.1] | 15.94% [6.4, 27.0] |
| UK ratio / peer mean (second measure) | (0.950 / 1.101 in results) | 0.950 / 1.101 |
| Stricter comparison, first measure | 5.6% | 5.6% (base towns removed, UK slope not needed) |
| Stricter comparison, second measure | 9.6% | 9.64% |
| 10% larger city: peers / UK | +0.5% / -0.4% | +0.55% / -0.40% |
| Value per point; total | GBP 5.3bn; 86bn | 5.33bn implies GDP of GBP 2,859bn x 18.63%; 16.18 x 5.327 = 86.2 |
| Output per job, eight / London | 58,303 / 90,607 | 58,303 / 90,607 |
| Mix / within share of London gap | 20% / 80% | 19.8% / 80.2% |

Intervals are from my own bootstrap (4,000 draws, different seed, own code). Not recomputed: the wild-bootstrap interval for the peer slope (0.017 to 0.123) and the slope-difference interval (read from `part_a.json`; code read, not rerun); the change over time (4.2 and 4.5 points) and its intervals; the 350,000 minimum and the largest-city-included checks; the 18.6% share of UK GDP (read from the OECD percentage-of-national series as summed in `part_a_added.py`) and the 2024 GDP figure, which comes from M13.

## 4. How to make it better

1. **Is the UK unusual among countries, not just among cities?** Question: how far the UK's large-city ratio sits from the spread across countries. Data: the same OECD file, which already holds the USA (162 cities), Poland (20), Korea (17) and others; add Japan, Canada and Mexico from the same OECD dataflow (`DSD_FUA_ECO@DF_ECONOMY`) if present. Method: compute the second measure (cities ranked 2 to 9 over the rest) for every country with 14 or more cities, and place the UK in that distribution with a permutation test over countries. Change of advice: if the UK is no more than a mild outlier among 10 to 12 countries, the report should present large-city underperformance as a common feature of old industrial conurbations (the Ruhr shows it too) and not as a British failure of policy.
2. **Measured, not modelled, city output on consistent boundaries.** Question: whether the shortfall survives when productivity is measured for the city itself and per hour. Data: ONS subregional productivity (GVA per hour worked by ITL3 and by city region, the `ons_productivity_itl3` workbook already in the project) for the UK; Eurostat metropolitan-region accounts (`met_10r_3gdp`, `met_10r_3emp`) for peers and for the UK up to 2019. I am not sure the Eurostat UK series runs past 2019. Method: rebuild both measures on Eurostat metropolitan regions, where each city is a set of whole NUTS3 areas, and repeat the UK side per hour worked. Change of advice: if the shortfall falls to the 5% to 10% of the stricter comparison, the size-of-the-prize figure in the report should be about GBP 30bn to 50bn.
3. **How much of the within-industry gap is finer industry mix and workforce?** Question: whether the 80% "within industries" is a productivity gap or a composition gap. Data: BRES employment by 2-digit SIC division and local authority (Nomis NM_189_1, the source already used, at division level), ONS regional GVA Table 3c at its finest published level (about 80 industries for ITL3), and Annual Population Survey qualifications and occupation by local authority (Nomis). Method: repeat the Kitagawa split at the finest matched level, then regress the remaining within-industry gap across ITL3 areas on the share of graduates and of managerial and professional occupations. Change of advice: if mix plus workforce explain more than half, the PREREG's "counts against" condition is met and the report should put skills and sector policy ahead of city-size policy (transport, density).
