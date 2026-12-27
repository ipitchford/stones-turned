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

## Correction (2026-12-23)
The value of closing the shortfall was first recorded as GBP 78.9bn. That was the independent rebuild's figure, based on gross value added because GDP had not been supplied to it. On 2024 GDP, as this plan specifies, it is GBP 86.2bn (95% interval 31.6 to 154.5).

## Corrections (2026-12-23, after the results)
- The intervals first reported came from a bootstrap over countries and then cities, not from the method planned for the slope. The planned one (standard error clustered by country, with a wild bootstrap over all sign patterns) has been added: peer slope 0.057, interval 0.017 to 0.123 with 8 clusters, against 0.018 to 0.096. The bootstrap is kept for the shortfalls, which are not a regression coefficient.
- The bootstrap for the second measure held each country's 2nd to 9th largest cities fixed, so its interval was too narrow. Both groups are now redrawn: 15.9% (6.0 to 26.1), where 8.2 to 24.0 had been given. The first measure changes only through the random draws: 16.2% (6.1 to 29.1).
- The range for the value of closing the gap follows the first measure's redrawn interval: GBP 86.2bn (32.7 to 155.1).

## After review (2026-12-23)
- **Added:** `part_a_change.py`, the change in the shortfall for the same cities and countries in both periods, with the same cities redrawn in each: +4.2 points (-0.6 to 8.9) and +4.5 (-1.1 to 10.3). The earlier comparison (+8.4) let three towns enter the UK comparison group and used eight countries in one period and six in the other.
- **Checks run before the results were written up but not reported until now:** with the largest city of each country put back, and with a minimum of 350,000 people. Both are on the card.
- The value of the gap is now also given on the stricter comparison.
- **Departures not recorded before:** the plan asked for a trend from 2004 to 2021 and for regional figures. Two periods were compared instead, and the regional figures were not made.


## Added 23 December 2026, after the second review (Fable 5.2)

The calculations in `after_second_review.py` were decided on after the results were known, in answer to the points in `REVIEW_FABLE.md`. They are corrections and extra checks, not planned tests.
