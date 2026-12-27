# M9: England's large cities and the regional productivity gap (pre-registration)

Written 2026-12-23. Known beforehand: file layouts, which countries, cities and years have data. No productivity value for any city had been read from these files. The general finding that Britain's large cities outside London are less productive than their size would suggest is well known from other work, so this is a test on newer data and not a new idea.

## Questions
1. Does productivity rise with city size in the UK as it does in comparable countries?
2. How large is the shortfall of England's eight large cities outside London, and what would closing it be worth?
3. Has the shortfall changed since the mid 2000s?
4. How much of the gap is industry mix, and how much is lower output per job within the same industries?

## Data
- OECD functional urban areas (FUAs), `DSD_FUA_ECO@DF_ECONOMY`: GDP (USD PPP), GDP per person, labour productivity per worker, employment at workplace. Population is GDP divided by GDP per person.
- ONS regional GVA (balanced) by industry, current prices, ITL3. BRES employment by industry and local authority (NM_189_1).

## Part A: size and productivity
- **Peers:** France, Germany, Italy, Spain and the Netherlands, plus any other country of north-west Europe (Belgium, Austria, Denmark, Sweden, Finland, Norway, Switzerland, Ireland) with 5 or more FUAs with data. The USA is a separate comparison.
- **Period:** mean of 2017 to 2019. City minimum: 250,000 people.
- **Model:** log labour productivity on log population with country fixed effects. The largest city of each country is left out (London, Paris and so on), and is put back as a check. Standard errors robust, clustered by country for the peer pool, with a wild bootstrap because there are few countries.
- **Test 1:** UK slope against the peer slope.
- **The eight cities:** West Midlands, Manchester, Leeds, Liverpool, Sheffield, Bristol, Newcastle, Nottingham.
- **Shortfall, two anchors fixed now.** Anchor 1: the UK level is set by UK FUAs of 250,000 to 600,000 people, and the peer slope is applied above that. Anchor 2: the ratio of the productivity of a country's 2nd to 9th largest cities to that country's productivity in all its other FUAs excluding the largest city, UK ratio against the mean peer ratio.
- **Worth:** shortfall times employment, as a share of UK GDP, put in pounds using 2024 GDP. It is a measure of the size of the gap and not a forecast of what policy could achieve.
- **Trend:** the same for 2004 to 2006 and 2019 to 2021, UK against peers with data in both.

## Part B: industry mix
- Output per job by section, 2023, for each English ITL1 region and for the ITL3 areas making up the eight cities. Real estate (section L) is left out because most of it is imputed rent. Jobs are BRES employment.
- Symmetric (Kitagawa) decomposition of the gap with England excluding London, and with London, into industry mix and within-industry output per job.

## What counts as what
- **Supports the case for large-city policy:** the UK slope is below the peer slope, or the shortfall is positive on both anchors, with 95% intervals that exclude zero.
- **Counts against it:** both shortfalls have intervals that include zero, or industry mix explains more than half of the gap.
- **Otherwise:** mixed, reported as such.

## Notes for the rebuild
- `economy.csv`: each column holds "code: label". City codes start with the country (UK, FR, DE and so on; some countries use three letters). Labour productivity is LAB_PROD in USD PPP per worker; employment is EMPW. Average the years available in the period for each city.
- Peers: every listed country with 5 or more cities that pass the size minimum. Slope: pooled within-country slope, largest city of each country left out.
- Anchor 1: average log productivity of UK cities of 250,000 to 600,000 people (not among the eight), plus the peer slope times the difference in log population from those cities' mean. Shortfall is the percentage by which actual productivity would have to rise, weighted by city output (productivity times employment).
- Anchor 2: employment-weighted productivity of cities ranked 2 to 9 by population, over that of all lower-ranked cities; peer countries need at least 14 cities. Where a city's employment is missing, use 0.47 times population.
- Intervals: bootstrap over countries and over cities within country.
- Part B: Table 3c of the GVA workbook, `lookup.json` (local authority to ITL3), and the 2023 BRES file. Combine sections A with B and D with E. The eight city areas, by ITL3: Tyneside TLC43 TLC44; Greater Manchester TLD33 to TLD37; Merseyside TLD71 to TLD74; Sheffield TLE32 to TLE34; Leeds TLE41 TLE42 TLE44 TLE45; Nottingham TLF14 TLF16; Birmingham TLG31 TLG32 TLG36 to TLG39; Bristol TLK51 TLK52. London is TLI.
