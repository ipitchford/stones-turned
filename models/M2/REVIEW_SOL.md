# Sol adversarial review of M2

Scope: commit `2ae96fa9c8775b11b8455287f26fc706d45d84a8`; preregistration `9b8d199`, Amendments 1 and 2, the frozen build and estimator, raw inputs, `m2.json`, and `RESULTS.md`. All recomputation used `python3 -I` and did not alter the frozen artifacts.

## Critical

None found.

## Major

1. **Two place-specific bid mappings are wrong, so all affected Y1p/Y2p results must be regenerated.**
   - `data/m2/attribution.csv:113` assigns the East Lancashire bid to Burnley, Hyndburn, Pendle, Rossendale **and Ribble Valley**. Lancashire's [full-business-case summary](https://www.lancashire.gov.uk/media/962448/levelling-up-east-lancashire-executive-summary-fbc.pdf#page=2) identifies only the first four districts. Remove `E07000124`.
   - `data/m2/attribution.csv:145` assigns the Mid-Staffordshire major-road bid only to Stafford. Staffordshire's [project account](https://www.staffordshire.gov.uk/sites/default/files/2025-12/BSIP-Final-Updated.pdf#page=47) identifies East Staffordshire, Cannock Chase and Stafford; the bid map also locates projects at Burton, Cannock and Stafford. Use `E07000193;E07000192;E07000197`.
   - In-memory correction changes round-2 Y1p's H1 slope from 0.2245 to 0.2337; the pooled H3 district coefficient from -0.1190 to -0.1105; the place-specific category-2/3 Y1 LATE from 0.2018 to 0.1193; and round-2 category-3's place-specific money share from 2.91% to 2.45%. Signs and significance readings do not change, but the frozen sensitivity results are not correct.
   - **Fix:** correct the two mappings, rebuild the panel, rerun every Y1p/Y2p specification and replace the affected JSON and prose.

2. **H4 does not compute the preregistered share of awards.** `estimate.py:94` labels `sum(y1)`/`sum(y1p)` as `awards`. These are counts of unique recipient councils: they sum to 85 and 151 under primary attribution (66 and 88 place-specific), while the source contains 76 and 80 English bids. `RESULTS.md:86-93` then omits award shares altogether. Money and population shares are computed correctly.
   - **Fix:** define how one multi-area bid contributes across categories and compute at bid level. For example, fractionally allocating each bid by the same population weights used for Y2 gives category-1 award shares of 65.7% (R1 primary) and 61.7% (R2 primary); label that post hoc unless a prior rule can be documented. Otherwise rename the present field `recipient_councils` and disclose that preregistered award shares were not identified.

## Moderate

3. **The pooled H1 model contains an undisclosed round fixed effect.** `PREREG.md:46-48` specifies OLS of Y on need rank; unlike H2 and H3, it does not specify a round effect. `estimate.py:36` adds one in pooled H1. The impact is small: literal no-FE pooled Y1 is 0.1700 [0.1386, 0.2014] with Amendment 2 CR1, versus stored 0.1684 [0.1370, 0.1998].
   - **Fix:** report the registered no-FE result as primary and the FE result as sensitivity, explicitly identifying the deviation.

4. **Amendment 2 understates where its population fallbacks matter.** `PREREG.md:97` says population affects only Y2 and pro-rata shares, but `estimate.py:10,84` uses log population in every H3 model. The 25 R1 and 17 R2 fallback observations therefore also affect both H3 coefficients.
   - **Fix:** correct the disclosure and add an H3 sensitivity for fallback observations or alternative contemporaneous population values.

5. **Several reader-facing claims are stronger or less precise than the estimates.** H1 is explicitly non-causal (`PREREG.md:70`), but `RESULTS.md:33` says moving up the rank “raises” win probability and calls every result “about 17” points; the four round-specific Y1 slopes span 15.1–22.4 points. `RESULTS.md:99` compares districts only with unitary councils, although the reference group also contains metropolitan councils and London boroughs. `RESULTS.md:60,98` calls about 0.4 a detection threshold, but no power calculation is stored; ±0.39 is the observed CI width, not a minimum detectable effect.
   - **Fix:** say “is associated with 15–22 percentage points”; name the comparator “non-E07 councils”; and report the observed CI without a power threshold unless power is calculated and archived.

## Minor

6. **Amendment 2 is internally ambiguous about single-round fuzzy 2SLS inference.** It says single-round models use HC2, then says fuzzy 2SLS uses CR1. The code uses CR1 even for the 100-observation R2-only LATE (`estimate.py:60-65`). HC2 gives Y1 SE 0.3621 and CI [-0.7465, 0.6729], versus stored CR1 SE 0.3556 and CI [-0.7337, 0.6601]; the reading is unchanged.
   - **Fix:** state the intended exception explicitly or use HC2 for single-round 2SLS and CR1 only when councils repeat.

7. **The unmatched-bid statement is false.** `RESULTS.md:17` says the only unmatched R1 bids were Welsh. The build silently excludes 29 non-English bids: 10 Welsh, 8 Scottish and 11 Northern Irish. No English bid was unmatched.
   - **Fix:** report those counts and replace “Welsh” with “non-English”.

8. **The two post-hoc sensitivities are absent from the file described as the full estimates.** Neither `RESULTS.md:44` nor `RESULTS.md:84` is in `m2.json` or generated by `estimate.py`. I independently reproduced both: R1 Y2 excluding Isles of Scilly is +18.684 [12.678, 24.690], category-1 mean £49.837; excluding that council from both pooled rows gives H3 district -6.036 [-25.892, 13.821] and log population -22.171 [-41.666, -2.676].
   - **Fix:** archive labelled post-hoc estimates and code in the JSON, or stop describing the JSON as complete.

9. **The synthetic-validation table is not reproducible from the repository.** Amendment 2 records 20-seed summaries, but no validation code, seeds or receipt is committed.
   - **Fix:** add the exact generator, seeds and machine-readable output; do not treat the table as independently verified meanwhile.

## Checked and found correct

- All listed raw-input SHA-256 checks pass. The ODS reader recovers 105 R1 UK bids and 80 R2 English bids; the frozen attribution table contains the correct 76 R1 and 80 R2 English bids and conserves £1,351,429,923 and £1,631,780,377.45 under both attribution rules.
- I reconstructed every Y1/Y2/Y1p/Y2p and single-bid panel value from `attribution.csv` and population weights: zero discrepancies. I independently reconstructed all population values and `pop_source` labels from the Nomis files, including the seven scaled Northamptonshire districts: zero discrepancies.
- Published-category parsing has no normalized-name collisions or missing English councils. Rank rules, district indicators and model categories match every panel row. R1 is sharp for all 314 councils; R2 has the reported 19 mismatches; the hold-harmless identity holds for all 307 common codes.
- I independently implemented the linear algebra for H1, H3, weighted local-linear RD and fuzzy 2SLS. All stored coefficients and standard errors reproduce to numerical precision. The RD uses the registered half-rank cut-offs, 30/50/75 bandwidths, triangular weights, separate side slopes, round effect, and council-clustered CR1 for pooled fits. Money and population components of H4 also reproduce.
- I checked all 17 non-single attribution rows. Their primary county/combined-authority/GLA memberships are correct. Fifteen place-specific mappings are supported by the bid names; the two exceptions are findings 1a and 1b. I also spot-checked single rows 2, 12, 23, 35, 46, 56, 67, 77, 87, 99, 112, 122, 134, 144 and 157; applicant, named place and assigned council agree.
- Apart from the two unarchived post-hoc checks and the wording issues above, the numerical tables in `RESULTS.md` agree with `m2.json` after rounding.
- Git chronology is consistent with prospective amendment: preregistration at 16:11:24Z, Amendment 1 at 16:13:07Z, Amendment 2 plus panel and estimator at 16:16:53Z, and results at 16:18:12Z. No result artifact exists in the earlier trees and the amendments were not changed in the results commit. Git proves commit order, not that uncommitted code was never executed; the same-commit panel/estimator and missing synthetic receipt prevent stronger verification of execution order.
