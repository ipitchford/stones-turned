# The data and their terms

The analyses use official figures that anyone can download. Copies are in `data/`, so that the
results can be checked against the same figures. They belong to their publishers, not to this report, and none of the
publishers has endorsed it.

Most of the 242 files are exactly as published. 135 are not, although no figure in them was changed:

- ten spreadsheets were saved again without formulas and printer settings, and five of these were also cut down to the tables used;
- two large CSV files were cut down to the rows and columns used;
- 121 lists of major projects had their text encoding changed to UTF-8, and a note on one project was left out of two of them because the
  check made on this package before publication mistook its words for something else;
- the list of checksums for one folder was brought into line with these copies.

`data/FILES.tsv` says what was done to each file, and gives its size and SHA-256 both here and as published. The analyses give the same
results from the original files and from these copies.

**UK public bodies.** Contains public sector information licensed under the
[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
Source: Office for National Statistics licensed under the Open Government Licence v3.0.

**OECD.** `data/raw/oecd_fua/economy.csv` comes from the OECD's figures for functional urban areas. Its reuse is governed
by the [OECD terms and conditions](https://www.oecd.org/en/about/terms-conditions.html), which ask for attribution:
OECD, *Functional urban areas: economy*, downloaded from the OECD data API in December 2026.

| Files | What they are | Publisher and address |
|---|---|---|
| `data/m1/` | Panel of English districts: output per hour, employment, new firms, dates of deals | Made from ONS and Nomis files; every source and choice is in `data/m1/SOURCES.md` |
| `data/m2/` | Levelling Up Fund awards and measures of need, by council | Made from the files in `data/raw/m2_probe/` |
| `data/raw/m2_probe/` | Levelling Up Fund: index of need, list of priority areas, awards | MHCLG, <https://www.gov.uk/government/publications/levelling-up-fund-additional-documents> and <https://www.gov.uk/government/publications/levelling-up-fund-first-round-successful-bidders> |
| `data/raw/m3_probe/` | Output per job by firm: summary statistics from the Annual Business Survey | ONS, <https://www.ons.gov.uk/economy/economicoutputandproductivity/productivitymeasures/datasets/firmlevellabourproductivityestimatesfromtheannualbusinesssurveyabssummarystatistics> |
| `data/raw/m4_probe/` | Register of nationally significant infrastructure applications; yearly lists of the Government Major Projects Portfolio | Planning Inspectorate, <https://national-infrastructure-consenting.planninginspectorate.gov.uk/>; Infrastructure and Projects Authority and its successor, <https://www.gov.uk/government/collections/major-projects-data> |
| `data/raw/m5_probe/` | Further education and skills, by area, 2016/17 to 2021/22 | Department for Education, <https://explore-education-statistics.service.gov.uk/find-statistics/further-education-and-skills/2022-23> |
| `data/raw/mhclg_lhn/` | Outcome of the formula for local housing need | MHCLG, <https://assets.publishing.service.gov.uk/media/675aaeca9f669f2e28ce2b91/lhn-outcome-of-the-new-method.ods> |
| `data/raw/mhclg_planning/` | Planning decisions by council and quarter (table PS2) | MHCLG, <https://www.gov.uk/government/statistical-data-sets/live-tables-on-planning-application-statistics> |
| `data/raw/mhclg_supply/` | New homes and housing stock by council (tables 122 and 125) | MHCLG, <https://www.gov.uk/government/statistical-data-sets/live-tables-on-net-supply-of-housing> and <https://www.gov.uk/government/statistical-data-sets/live-tables-on-dwelling-stock-including-vacants> |
| `data/raw/nomis_bres/`, `data/raw/nomis_bres_msoa/` | Jobs by industry and by small area (Business Register and Employment Survey, open access) | ONS through Nomis, <https://www.nomisweb.co.uk/datasets/newbres6pub> |
| `data/raw/nomis_pop/`, `data/raw/nomis_popest_m2/` | Estimates of population by council | ONS through Nomis, <https://www.nomisweb.co.uk/datasets/pestsyoala> |
| `data/raw/ons_gdp_lad/` | Regional gross domestic product: local authorities | ONS, <https://www.ons.gov.uk/economy/grossdomesticproductgdp/datasets/regionalgrossdomesticproductlocalauthorities> |
| `data/raw/ons_gva_industry/` | Regional gross value added by industry | ONS, <https://www.ons.gov.uk/economy/grossvalueaddedgva/datasets/nominalandrealregionalgrossvalueaddedbalancedbyindustry> |
| `data/raw/ons_hp_earnings/` | Ratio of house prices to earnings | ONS, <https://www.ons.gov.uk/peoplepopulationandcommunity/housing/datasets/ratioofhousepricetoworkplacebasedearningslowerquartileandmedian> |
| `data/raw/ons_productivity_lad/` | Output per hour and per job by local authority | ONS, <https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/labourproductivity/datasets/subregionalproductivitylabourproductivityindicesbylocalauthoritydistrict> |
| `data/raw/ons_lookup*` | Tables that match areas to one another | ONS Geography, <https://geoportal.statistics.gov.uk/> |
| `data/raw/pins_localplans/` | Progress of local plans | Planning Inspectorate and MHCLG, <https://www.gov.uk/government/publications/local-plan-monitoring-progress> and <https://www.gov.uk/guidance/local-plans> |

The small files in `models/*/reimpl/data/` were made from the files above, to give the independent rebuilds the same inputs.

**Not included.** The table of Local Growth Fund awards (`models/M10/results/lgf.csv`) was read from 38 factsheets that the
government published in 2014, one for each area (<https://www.gov.uk/government/collections/local-growth-deals>). They are PDFs, and `data/NOT_INCLUDED.tsv` gives the size and SHA-256 of
each. The program that read them is `models/M10/lgf_table.py`.
