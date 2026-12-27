# M13 rebuild specification
Write `rebuild.py`, run it, and write `RESULTS.json` and `RESULTS.md`. Use only this file and `data/`. State every ambiguity and the choice made. Python: python3 -I. At least 20,000 draws, any seed, inputs independent.
**Data.** `councils.csv`: planning authorities, date the latest strategic plan was adopted (blank = none), homes. `gdp_local_authority.xlsx`: Table 6 population, Table 7 GDP per head current prices (header on the second row). UK GDP 2024 = sum over all UK local authorities.
**Lines, GBP bn a year.** Report 5th, 50th, 95th percentile, and the median as % of UK GDP 2024.
- P1: extra homes a year = normal(0.42, 0.47) per 1,000 homes x homes in councils with no plan or one adopted before 23 December 2021. Value = homes x 60,000 + homes x 10 x (2bn / 170,000).
- P2: normal(3.7, 1.65).
- P3: 239.9 / 10 x uniform(0.10, 0.25) x share. P4: 9.9 / 10 x 1.6 x share. P5: 6.7 x share. Each share is a separate uniform(0, 1); repeat with every share fixed at 0.1 and at 0.5.
- A1: 0.4% of GDP x (1/3 + 2/3 x (uniform(0.3, 0.7) / 0.5) x (uniform(0.25, 0.75) / 0.5)) x uniform(0.5, 1.2). A2: uniform(0.3%, 0.5%) of GDP, cost 20 a year. A3: uniform(0.05%, 0.2%) of GDP, cost 10.935 a year.
**Also report.** Total P1 to P5; P1 + P2; share of the mean total that comes from P3 to P5; how often A1, A2 and A3 each exceed the total; how often each line ranks first and in the top three of the eight; number of councils with no plan, an older plan and a current one, and homes in the first two groups; gain per GBP 1bn of public cost for A2 and A3 (medians); the share of P3, P4 and P5 (at the middle of their ranges, 100% delivered) needed to match GBP 1bn of A2, of A3, and to repay GBP 10m a year.
