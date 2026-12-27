# M2 independent re-implementation: notes and judgement calls

Built from `models/M2/PREREG.md` (with Amendments 1 and 2), `models/M2/ods.py` and the raw data only. The original
`build.py`, `estimate.py`, `RESULTS.md`, `results/`, `data/m2/` and `scratch/` were not read.

Files: `reimpl.py` (whole pipeline), `panel_reimpl.csv` (623 council-rounds), `attribution_reimpl.csv`
(every bid with its primary and place-specific attribution), `results_reimpl.json` (all estimates).

## Data construction
- Index: R1 314 rows, R2 309 rows (rows whose first column starts with "E"; the PREREG's "317"/"312" LAs are
  not what the sheets hold; ranks run 1–314 and 1–309).
- Published categories are matched to the index by normalised name, England rows only. All matched.
- Population (Amendment 2): R1 289 mid-year estimates, 18 Census 2021 (Cumbria 6, North Yorkshire 7, Somerset 4,
  Buckinghamshire unitary E06000060, which is absent from the 2020 Nomis file), 7 Northamptonshire via Census
  2011 share × successor Census 2021 total. R2 292 MYE, 17 Census 2021. This matches the counts in Amendment 2.
- County membership from the ONS LAD→UTLA lookups (2020 for R1, 2021 for R2). Combined-authority and GLA membership
  is hard-coded (not in the lookups): LCR = Halton, Knowsley, Liverpool, St Helens, Sefton, Wirral; CPCA = the 5
  Cambridgeshire districts + Peterborough; NECA (2021) = County Durham, Gateshead, South Tyneside, Sunderland;
  TVCA = 5 Tees Valley unitaries; WYCA = 5 West Yorkshire metropolitan districts; GLA = all 33 E09 (incl. City).

## Bids
- R1: 105 listed; 29 dropped as non-England (Wales 10, Scotland 8, NI 11, including the "Northern Ireland" ESB row
  and Rhondda Cynon Taf, which the category list spells differently). 76 England bids: 70 single-council,
  5 county (Derbyshire, East Sussex, Gloucestershire, Lincolnshire, Somerset), 1 CA (Liverpool City Region).
- R2: 111 listed; 31 non-England dropped; 80 England bids: 69 single-council, 6 county (Cumbria, Devon, Kent,
  Lancashire, Norfolk, Staffordshire), 4 CA (CPCA, NECA, TVCA, WYCA), 1 GLA. 8 England bids carry "*" and are
  counted as awards.
- No England bid has a non-council lead applicant; nothing excluded on that ground. No award-list council is absent
  from the index (City of London is in both indexes), so Amendment 1.3 drops nothing.

## Place-specific attribution (Amendment 1; Y1p/Y2p) — my mapping
| Round | Applicant | Bid | Credited to |
|---|---|---|---|
| R1 | Derbyshire | South Derby Growth Zone & Infinity Garden Village | Derby + South Derbyshire (IGV straddles the boundary) |
| R1 | East Sussex | Exceat Bridge, Seaford | Lewes + Wealden (bridge in Wealden's Cuckmere Valley, named for Seaford in Lewes) |
| R1 | Gloucestershire | Gloucester Docks | Gloucester |
| R1 | Somerset | Bridgwater Northern Corridor | Sedgemoor |
| R1 | Lincolnshire | A16 Corridor Improvements | no named place → primary (all 7 districts) |
| R1 | Liverpool City Region | Levelling Up for Recovery (transport) | no named place → primary (6 councils) |
| R2 | CPCA* | Peterborough Station | Peterborough |
| R2 | Cumbria CC | Energy Coast Resilient Routes | Allerdale + Copeland ("Energy Coast" = West Cumbria) |
| R2 | Devon CC | Destination Exmouth | East Devon |
| R2 | GLA* | Transforming Colindale and Leyton | Barnet + Waltham Forest |
| R2 | Kent CC* | Dover Access Improvements | Dover |
| R2 | Lancashire CC* | Levelling Up East Lancashire | Burnley, Hyndburn, Pendle, Rossendale, Ribble Valley |
| R2 | Norfolk CC* | King's Lynn STARS | King's Lynn and West Norfolk |
| R2 | Rutland CC | ... Rutland and Melton | Rutland + Melton (primary: Rutland only, as lead applicant) |
| R2 | NECA | Transport Decarbonisation in the North East | region → primary |
| R2 | Staffordshire CC | Mid-Staffordshire's Major Road Network | "Mid-Staffordshire" is not a council → primary |
| R2 | TVCA | Tees Valley active travel | region → primary |
| R2 | WYCA* | West Yorkshire bus package | region → primary |
Multi-council money is always split by population (that round's population vector).

## Estimation choices
- Need variable: `need = -rank/100` (+1 = 100 ranks towards greater need) in H1 and as H3's control.
- H1 pooled: the spec names no round FE for H1; I report both without (literal) and with round FE. CR1 by council
  code in pooled models (Amendment 2); HC2 in single-round models. Council identity across rounds = LA code, so the
  Northamptonshire/abolished-code councils form their own clusters.
- H2: running variable r = rank − cutoff; Z = 1{r<0}; local linear with separate slopes each side (r, r·Z), one
  common slope pair in pooled models plus a round dummy; triangular weights 1−|r|/h for |r|<h.
  Treatment D = 1{published category = 1} (boundary 1/2) or 1{published category ≤ 2} (boundary 2/3). R1 is sharp
  (D = Z for all 314). Fuzzy 2SLS: D instrumented by Z, exogenous r, r·Z (+ round). Reduced form and first stage
  are WLS with HC2 (single round) or CR1 (pooled). The 2SLS SE is a hand-coded CR1 sandwich clustered by code; in a
  single round each cluster is a singleton, so it is HC1, not HC2 (the spec does not say which applies to a
  single-round fuzzy estimate). Consequently the R1 "LATE" CI differs marginally from its reduced-form CI.
- H3: Y on district (E07), log population, need, + round FE in pooled. Single-council sensitivity rebuilds Y1/Y2
  from single-council bids only (Rutland counted as single). Run for Y1, Y2, Y1p, Y2p and the single-council Y1, Y2.
- H4: shares by published category (primary) and by rank-rule category; money share uses attributed £; "award
  share" counts each bid fractionally by its population shares; "winner share" is the share of Y1=1 councils.

## Category validation
- R1: published = rank rule = sheet category for 314/314 → sharp.
- R2: sheet category = rank rule 309/309; published = rank rule 290/309 (19 differ: 7 rule-2→published-1,
  12 rule-3→published-2). Among the 307 councils matched by code across rounds, published = min(R1 rule category,
  R2 rule category) for 307/307 (hold-harmless confirmed).

## Ambiguities in the spec
1. 317/312 LAs stated vs 314/309 rows on the named sheets.
2. Whether pooled H1 has a round FE (not stated; both reported).
3. Pooled RD: common slopes across rounds vs round-specific slopes ("separate slopes on each side and a round FE");
   I used common slopes.
4. Fuzzy-RD SE in a single round: "HC2 in single-round models" vs "hand-coded CR1" for 2SLS; I used CR1 (=HC1).
5. Treatment at the 2/3 boundary under hold-harmless: I used published category ≤ 2.
6. Which category defines H4 groups in R2 (published vs rank rule): both reported; published is headline.
7. "Awards" share in H4 for multi-council bids: fractional by population.
8. Primary R2 rule for a single applicant whose bid names two councils (Rutland and Melton): primary = applicant.
9. Whether NECA's "North East" bid covers NECA's 4 constituents or the 7-council North East; I used the 4.
10. Exceat Bridge (Lewes vs Wealden) and "East Lancashire" membership are place judgements.
11. Council identity for clustering across code changes (used LA code).
