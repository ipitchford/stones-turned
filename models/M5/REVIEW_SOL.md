# Adversarial review of M5

`PREREG.md` has the same Git blob hash at the working tree and commit `4bed0e7` (`fced3f3130cf125e717b6bba9fe5253fc7ebd7a5`). I independently reconstructed the area and LAD panels from the hashed CSV with `python3 -I`; I did not open `models/M5/reimpl/`.

The source supports the seven names and the 1 August 2019 date (`corpus/text/S0066.txt:4,10-17`), and the later-wave dates match the exclusions (`corpus/text/S0066.txt:18-22`). The LAD23-to-CAUTH23 features give 6 Cambridgeshire and Peterborough, 10 Greater Manchester, 6 Liverpool City Region, 5 Tees Valley, 3 West of England and 7 West Midlands members; the code separately includes all 33 `E09...` London LADs. North of Tyne, South Yorkshire and West Yorkshire are excluded. The additional 2023 “North East” CA (`E47000010`) was not an AEB-devolved area in this period and correctly falls back to its 2021 UTLAs as controls. The [DfE dataset documentation](https://explore-education-statistics.service.gov.uk/data-catalogue/data-set/7526e6c8-87e1-4336-8cf2-50873310c117) says geography is based on learner home postcode, which matches the residence rule in `corpus/text/S0066.txt:23`, rather than provider location. The reported area TWFE coefficients and event-study coefficients reproduce exactly. The age construction also matches the file: “Education and training: Total” has only `Total`, `19-24` and `25+` rows, while the code correctly adds `19-24` and `25+` for community learning and apprenticeships. None of those checks produced a finding below.

## Critical

### C1. The primary outcome is not restricted to AEB-funded learning, so the central causal claim does not follow from the data

**Evidence.** The preregistration calls `Education and training: Total` “the AEB adult skills strand” (`models/M5/PREREG.md:56`) and the results call Y1 “AEB-funded education and training” (`models/M5/RESULTS.md:69`). But the implementation selects only `level_or_type == "Education and training: Total"` and age (`models/M5/estimate.py:47-65`); the CSV has no funding-source or AEB indicator. Its relevant data cells are `apprenticeships_or_further_education = Education and training` and `level_or_type = Education and training: Total`, not AEB. The local release catalogue separately lists `Annual headline - adult education budget` (`data/raw/m5_probe/dsf1.json`, `results[4]`) and `Education and training geography - local authority district` / the generic detailed-geography file (`results[15]` and `results[19]`). The official 2021/22 AEB table is national only and explicitly counts AEB-funded learners, whereas the supplied geography table describes generic 19+ Education and Training. DfE methodology also states that the pre-2024 Education and Training category was adult further education other than apprenticeships and community learning; it includes provision outside devolved AEB, notably advanced learner loans and nationally managed traineeships. See [DfE methodology](https://explore-education-statistics.service.gov.uk/methodology/further-education-and-skills-statistics-methodology) and the [2021/22 AEB dataset](https://explore-education-statistics.service.gov.uk/data-catalogue/data-set/21e7726b-899a-45a0-b44d-464715bdbd8c).

**Impact.** The reproduced `β = -0.067266` is a contrast for the broader Education and Training category, not an identified effect on AEB-funded participation. Y3 has the same problem. Non-AEB provision in Y1/Y3 is untreated contamination and may vary differently across areas and years. No recomputation from the supplied CSV can recover an AEB-only local outcome because funding source is absent. This invalidates `RESULTS.md:69-71` as claims about AEB-funded participation and achievements, even though the arithmetic for the broader category is correct.

**Fix.** Use local learner-residence data with source-of-funding/programme fields and restrict Y1/Y3 to devolved AEB, applying the same definition before and after 2019/20. If such data cannot be obtained, change the estimand and all claims to the broader Education and Training category, explicitly describe the untreated components, and do not present the estimate as an AEB participation effect.

## Major

### M1. The reported permutation p-values do not use the observed design's reference set

**Evidence.** The observed E1 coefficient compares 7 treated areas with all 71 controls (`models/M5/estimate.py:113-116`). Each permutation then deletes the seven actual treated areas, chooses 7 of the 71 controls, and compares them with the remaining 64 (`models/M5/estimate.py:117-124`). E4 does the analogous operation after deleting all treated LADs (`models/M5/estimate.py:146-150`). Thus the observed statistic and permutation statistics have different analysis populations and different comparison-group sizes. This is a placebo distribution among controls, not a permutation of treatment labels over the observed sample.

**Impact.** Relabelling 7 of all 78 E1 areas with the registered seed gives Y1 `p = 0.1608` rather than `0.1790`; Y2 `0.9154` rather than `0.9146`; Y3 `0.2462` rather than `0.2569`; and P1 `0.6203` rather than `0.6199`. The Y1 95th percentile of `|β_perm|` becomes `0.09253`, not `0.09993`. At LAD level, relabelling 7 of all 75 represented area clusters gives p-values Y1 `0.4721` (reported `0.5171`), Y2 `0.9708` (`0.9708`), Y3 `0.6205` (`0.6631`) and P1 `0.6671` (`0.6003`). The classifications happen not to change, but the reported quantities are not randomisation p-values for the fitted sample.

**Fix.** If permutation inference is retained, permute whole-area labels over the complete analysis sample while holding the number of treated areas fixed, and state the exchangeability assumption. If the intention is instead a controls-only placebo exercise, label it that way and do not use its tail area as the confirmatory p-value.

### M2. Treated and comparison “areas” are structurally different units, undermining the permutation exchangeability assumption and the meaning of the unweighted average

**Evidence.** Each treated unit is a whole combined authority or Greater London (`models/M5/PREREG.md:25-35`), while each control is an upper-tier authority (`models/M5/PREREG.md:41-45`). In the implemented mapping (`models/M5/estimate.py:18-41`), the seven treated units contain 6, 33, 10, 6, 5, 7 and 3 LADs (70 in total); among the 71 controls in 2021/22, the median unit contains one LAD and the upper quartile 5.5. E1 is unweighted (`models/M5/PREREG.md:66-70`). Permuting a seven-region treatment over mostly much smaller upper-tier authorities therefore has no credible assignment or exchangeability mechanism.

**Impact.** `β` is an equal-weight average over seven large, selected urban regions contrasted with an equal-weight average over 71 differently defined controls. Its permutation distribution treats those unlike units as interchangeable. The sensitivity to unit definition is visible in the registered analyses: Y1 is −6.5% at the seven-area level (`models/M5/results/E1.json:6-10`) but −3.8% at LAD level (`models/M5/results/E4_lad.json:4-9`). This difference is not proof of bias, but it shows that the estimand depends materially on the geographic unit.

**Fix.** Define comparable units on both sides (for example stable 2021 UTLAs or LADs), identify the set that could plausibly have received treatment, and re-estimate with whole-unit clustered inference. Alternatively use a transparent matched/synthetic comparison design. State whether the target is an average over devolved regions, residents, or local authorities; those are different estimands.

### M3. The permutation quantile is neither a minimum detectable effect nor a confidence interval

**Evidence.** The preregistration declares that the 95% band of the permutation distribution “gives the minimum effect the design can detect” (`models/M5/PREREG.md:68-71`). The code merely takes the 95th percentile of `|β_perm|` (`models/M5/estimate.py:122-128`). `RESULTS.md` then says the design “could only detect changes larger than about ±10%” and that a change of about 10% either way cannot be ruled out (`models/M5/RESULTS.md:70,75`). No power calculation or inversion of a test over hypothesised effects is performed.

**Impact.** For Y1, `0.09993` is a critical magnitude from the chosen null placebo distribution. It does not establish 80% (or any specified) power and does not give a confidence interval. Even its percentage conversion is asymmetric: a symmetric log band of `±0.09993` is `−9.51%` to `+10.51%`, not `±10.5%`. Merely centring that critical magnitude on the point estimate would give an illustrative, not formally inverted, range of about `−15.4%` to `+3.3%`, which demonstrates why `RESULTS.md:75` does not follow.

**Fix.** Call this quantity the 95th percentile of the placebo/null absolute-coefficient distribution. For an MDE, predefine alpha, power and an alternative-generating process and compute a power curve. For uncertainty about the effect, report a valid confidence set (for example by inverting the chosen test) and transform both log endpoints separately.

## Moderate

### O1. “No pre-trends” and “no sign of area-specific shocks” overstate non-rejection

**Evidence.** E2 has only two pre coefficients relative to 2018/19, `0.0054` and `0.0390`, and tests only their mean (`models/M5/results/E1.json:12-20`; `models/M5/estimate.py:116,121-124`). `RESULTS.md` nevertheless says “Pre-trends for Y1: none” (`models/M5/RESULTS.md:32`) and that the placebo and pre-period “show no sign of area-specific shocks” (`models/M5/RESULTS.md:72`). The P1 test is also the controls-only placebo test described in M1.

**Impact.** A p-value of `0.43` does not establish parallel trends, especially with only three pre years and seven treated regions; the test can miss trends, nonlinear divergence, and opposite-signed deviations that cancel in the mean. P1 can only detect shocks that also move adult apprenticeships. These diagnostics fail to reject their nulls but do not validate the identifying assumption.

**Fix.** Say “the preregistered mean-lead test did not reject” and “the apprenticeship placebo did not reject.” Report uncertainty for each lead and a joint lead test, and list short pre-history/low power and outcome-specific confounding as identification limits.

### O2. Suppressed and absent cells are silently converted to zero, and deviation D1 describes suppression as observed zero

**Evidence.** `num()` maps `low` to `None`, after which `or 0` converts it to zero (`models/M5/estimate.py:44,62-65`). The D1 comment and report say the Isles of Scilly has zero adult apprenticeship participation in every year (`models/M5/estimate.py:85-87`; `models/M5/RESULTS.md:6`). The CSV instead contains suppressed `low` cells: for example both adult age bands are `low` in 2021/22 (`fes_geog_detailed_2016-17_to_2021-22.csv:18221-18222`) and 2020/21 (`:102800-102801`), while the all-age total is 10 (`:18219` and `:102798`). In 2018/19 the total is itself `low` and adult-band rows are absent (`:272669-272670`). The same coercion affects 11 community-learning adult-band cells, including City of London in 2018/19 and 2020/21 (data cells `lad_code=E09000001`, `level_or_type=Community learning: Total`, `age_group=19-24`). DfE defines `low` as an underlying value below 5, not zero.

**Impact.** Dropping Scilly because its adult P1 value is not numerically available is defensible, but the stated factual reason is wrong and zero is not a valid reconstruction. Bounding every affected community-learning cell from 0 to 4 changes the E1 Y2 coefficient only from `0.008207` to `0.008298` (reported `0.008288`), so the substantive Y2 result is stable. P1 is unchanged because Scilly is dropped. The handling still violates transparent missing-data reporting.

**Fix.** Treat `low`, absent rows, `c` and `x` as missing/suppressed, not zero. Describe D1 as exclusion for an unrecoverable suppressed adult count, state the suppression rule, and report the simple 0–4 sensitivity bound. Fail explicitly if suppression could change a log outcome or classification.

### O3. The LAD robustness silently drops reorganised geographies rather than implementing stable successor LADs

**Evidence.** E4 keeps a LAD only if the same raw LAD code occurs with positive values in all six years (`models/M5/estimate.py:133-137`). That removes predecessor and successor codes for Buckinghamshire, Dorset/BCP, Northamptonshire, East/West Suffolk and Somerset West and Taunton. `RESULTS.md` says only that the sample keeps LADs with positive counts and population in every year (`models/M5/RESULTS.md:65`); it does not disclose that the exact-code rule removes three complete control-area clusters from E4. The registered area analysis, by contrast, explicitly maps predecessors to successors (`models/M5/PREREG.md:45`).

**Impact.** E4 has 288 LADs and 75 area clusters, not the 78 non-Scilly areas used in E1. Aggregating predecessor observations to corrected successor codes yields 296 stable LADs and all 78 clusters. The estimates barely change: Y1 `−3.817%` to `−3.845%`, Y2 `−0.334%` to `−0.415%`, Y3 `−2.912%` to `−2.974%`, and P1 `+3.179%` to `+3.139%`. The numerical conclusion is robust, but the reported E4 sample is not the stable-boundary LAD analysis readers are led to expect.

**Fix.** Aggregate predecessor LADs to successor units before enforcing balance, correct the Christchurch mapping noted below, and report LAD and cluster attrition by reason.

### O4. The LAD clustered SE uses an incomplete finite-sample correction, and three registered SEs are suppressed in the report

**Evidence.** The sandwich score is clustered by mapped area, but the code multiplies only by `G/(G−1)` (`models/M5/estimate.py:140-145`). It does not state a CR0/CR1 convention or account for the LAD and year fixed-effect degrees of freedom. Although all four SEs exist in `models/M5/results/E4_lad.json:8,17,26,35`, `RESULTS.md` prints only Y1 and replaces Y2, Y3 and P1 with dashes (`models/M5/RESULTS.md:58-63`).

**Impact.** With 1,728 observations, 288 LAD effects, six year effects and 75 represented clusters, the conventional full CR1 correction gives SEs Y1 `0.03683` rather than `0.03356`, Y2 `0.09679` rather than `0.08820`, Y3 `0.04173` rather than `0.03803`, and P1 `0.07568` rather than `0.06896`. This is about a 9.7% increase. The permutation classifications do not change, but the registered clustered-SE analysis is understated and incompletely reported.

**Fix.** Predefine the cluster covariance estimator and degrees-of-freedom correction, use a standard implementation or document the formula, report the number of clusters, and print all four SEs.

### O5. The binary post indicator omits partial and transitional exposure in 2019/20

**Evidence.** The source says that from 1 August 2019 the AEB was “apportioned between the ESFA” and the six MCAs/GLA (`corpus/text/S0066.txt:4`) and retains separate ESFA-funded AEB guidance (`corpus/text/S0066.txt:25-30`). The model nevertheless sets every treated resident-year to fully treated for all of 2019/20 (`models/M5/PREREG.md:47-49,66-70`; `models/M5/estimate.py:10-11,100`). The 2019/20 ESFA rules state that, for that year only, ESFA continued to fund residents of devolved areas who had begun in 2018/19 and had not completed by 31 July 2019; nationally funded specialist-provider exceptions also remained. See [ESFA AEB funding rules 2019 to 2020, paragraphs 270-274](https://dera.ioe.ac.uk/id/eprint/33738/1/AEB_2019-20_rules_2_July_Version_2.pdf) and [ESFA devolution guidance](https://www.gov.uk/government/news/helping-providers-understand-implications-of-aeb-devolutiondelegation-from-2019-to-2020).

**Impact.** The first post year mixes devolved and ESFA-managed provision, while C1 shows that Y1/Y3 also include provision outside devolved AEB. The coefficient is therefore an intention-to-treat contrast for residence in a devolved area, not the effect of complete exposure to devolved administration. Transitional central funding likely attenuates a first-year effect, but its direction and magnitude cannot be recovered from the supplied aggregate file. As a descriptive sensitivity only, omitting 2019/20 changes Y1 from `−6.51%` to `−6.08%`, Y3 from `−5.90%` to `−5.07%`, P1 from `−2.41%` to `−2.93%`, and Y2 from `+0.83%` to `+12.73%`; this also confirms that the three-year Y2 average is highly timing-dependent.

**Fix.** State the estimand as intention-to-treat and disclose the continuing-learner and national-provider exceptions. If source-of-funding learner data become available, code actual exposure. At minimum, report a preregistered or clearly labelled sensitivity excluding 2019/20 rather than describing all three post years as equally treated.

## Minor

### N1. Christchurch is assigned to the wrong immediate successor LAD

**Evidence.** `E07000048` (Christchurch; for example CSV line 362618) is mapped to `E06000059` in `models/M5/estimate.py:24-25`. The ONS lookup data cells identify `E06000058` as “Bournemouth, Christchurch and Poole” and `E06000059` as “Dorset” (`data/raw/ons_lookup_lad21_utla21/lookup.json`, features with those `LTLA21CD` values).

**Impact.** There is no effect on E1 because both successors are immediately collapsed to `DORSET+BCP` (`models/M5/estimate.py:31,39`). There is no effect on reported E4 because all reorganised raw LAD codes are dropped. It would, however, misallocate Christchurch in a corrected successor-LAD analysis.

**Fix.** Map `E07000048` to `E06000058` and add a unit test for every predecessor-successor pair before applying the larger Dorset/BCP merge.

### N2. The national-total positive control includes the “outside England or unknown” pseudo-LAD while calling the result a sum over LADs

**Evidence.** Every `geographic_level == "Local authority district"` row is accumulated before mapping (`models/M5/estimate.py:50-71`), including `lad_code=z`. Those Y1 cells are 19,640, 18,760, 14,990, 2,450, 2,230 and 2,180 across the six years (CSV lines 471168, 383117, 295504, 209400, 124501 and 40029). `RESULTS.md` calls the result a “LAD sum” (`models/M5/RESULTS.md:15`) even though `z` is later excluded as unmapped (`models/M5/results/checks.json:32-43`).

**Impact.** Including `z` makes the ratios nearly exactly 1.0001–1.0002. Excluding it gives 0.9819, 0.9836, 0.9863, 0.9974, 0.9976 and 0.9977, which still pass the preregistered 5% rule. The check outcome is unchanged, but its description and apparent precision are misleading.

**Fix.** Either exclude `lad_code=z` from a LAD-total check or relabel it as the sum of all LAD-level rows including outside/unknown, and report both values.

### N3. Population is reconstructed from rounded indicative rates without a rounding limitation

**Evidence.** The preregistration and code derive each LAD-year population as participation × 100,000 / rate (`models/M5/PREREG.md:61-63`; `models/M5/estimate.py:57-59`). The supplied counts are rounded to tens and rates to integers; the release labels the rates “indicative.”

**Impact.** Recomputing Y1 with the population implied by its own participation/rate cells changes `β` from `−0.067266` to `−0.067155`; using the sum of FES age-specific implied populations gives `−0.067449`. For Y3 the corresponding changes are `−0.060832` to `−0.060572` and `−0.061015`. These are negligible, so no result changes, but the population is an approximation rather than observed exact population.

**Fix.** State the rounding limitation and, if possible, use the underlying ONS population estimates directly. Retain the alternative-denominator sensitivity as a reproducibility check.

### N4. The community-learning narrative adds an unsupported mechanism

**Evidence.** `RESULTS.md:45` says the Y2 swing is “consistent with how differently community learning was disrupted in 2020” and declares its E1 average “not informative.” M5 contains no measure of disruption, delivery mode or mechanism; it only shows relative coefficients of `−0.184` and `+0.214` (`models/M5/results/E1.json:48-56`).

**Impact.** The sentence invites a causal explanation not tested by the model and informally overrides the preregistered E1 classification.

**Fix.** Report the heterogeneity descriptively: the year-specific contrasts change sign, so the three-year average masks substantial temporal variation. Do not attribute the pattern to differential disruption without separate evidence.
