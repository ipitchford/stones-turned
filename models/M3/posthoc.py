"""POST-HOC analyses for M3 (NOT pre-registered; written 2026-12-21 after the pre-registered run).
PH1: band-by-band trend slopes pre vs post (employment weighted, Table 17), in GBP per job per year.
PH2: H2's ratio trends on the FIRM-weighted distribution (Table 16), since the long-tail claim is about firms.
PH3: the 2007->2010 level change by band (the crisis as a level shift).
"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from estimate import table, num, ols, T975, XL, OUT, PRE, POST, LEVEL_YEARS
import openpyxl
wb = openpyxl.load_workbook(XL, read_only=True, data_only=True)
t17 = {int(r["Year"]): [num(r[f"P{q}"]) for q in range(1, 100)] for r in table(wb["Table 17"])}
t16 = {int(r["Year"]): [num(r[f"P{q}"]) for q in range(1, 100)] for r in table(wb["Table 16"])}
t1 = {int(r["Year"]): r for r in table(wb["Table 1"])}
bands = [(1, 5), (6, 10), (11, 25), (26, 50), (51, 75), (76, 89), (90, 95), (96, 99)]
def band_slopes(T, yrs):
    return {f"P{a}-{b}": sum(ols(yrs, [T[y][q - 1] for y in yrs])[0] for q in range(a, b + 1)) / (b - a + 1) for a, b in bands}
def band_level(T, yrs):
    return {f"P{a}-{b}": sum(T[y][q - 1] for y in yrs for q in range(a, b + 1)) / (len(yrs) * (b - a + 1)) for a, b in bands}
ph1 = {"EW": dict(pre=band_slopes(t17, PRE), post=band_slopes(t17, POST), level_1997_2007=band_level(t17, PRE), level_2010_2019=band_level(t17, POST))}
pubm = {y: num(t1[y]["mean KP EW"]) for y in t1}
ph1["published_mean_slope"] = dict(pre=ols(PRE, [pubm[y] for y in PRE])[0], post=ols(POST, [pubm[y] for y in POST])[0],
                                   post_2010_2024=ols(list(range(2010, 2025)), [pubm[y] for y in range(2010, 2025)])[0])
ph1["published_mean_level"] = {y: pubm[y] for y in (1997, 2007, 2008, 2009, 2010, 2019, 2024)}
def rt(T, yrs, lo, hi):
    assert all(lo(T[y]) > 0 for y in yrs)
    ys = [math.log(hi(T[y]) / lo(T[y])) for y in yrs]; b, se = ols(yrs, ys); t = T975[len(yrs) - 2]
    return dict(slope=b, ci=[b - t * se, b + t * se], n=len(yrs))
p = lambda q: (lambda v: v[q - 1])
ph2 = {}
for name, yrs in (("2010_2019", POST), ("1997_2019_ex0809", LEVEL_YEARS)):
    ph2[name] = dict(p50_p10=rt(t16, yrs, p(10), p(50)), p90_p50=rt(t16, yrs, p(50), p(90)),
                     p50_p25=rt(t16, yrs, p(25), p(50)))
ph2["levels_FW"] = {y: {f"P{q}": t16[y][q - 1] for q in (1, 5, 10, 25, 50, 75, 90, 99)} for y in (1997, 2007, 2010, 2019, 2024)}
ph2["levels_EW"] = {y: {f"P{q}": t17[y][q - 1] for q in (1, 2, 5, 10, 25, 50, 75, 90, 99)} for y in (1997, 2007, 2010, 2019, 2024)}
ph3 = {k: v for k, v in zip(band_level(t17, [2007]), [b - a for a, b in zip(band_level(t17, [2007]).values(), band_level(t17, [2010]).values())])}
json.dump(dict(note="POST-HOC, not pre-registered", PH1=ph1, PH2=ph2, PH3_level_change_2007_2010=ph3), open(OUT / "posthoc.json", "w"), indent=1)
print(json.dumps(ph1["published_mean_slope"])); print("FW", {k: (round(v["p50_p10"]["slope"], 4), [round(x, 4) for x in v["p50_p10"]["ci"]], round(v["p90_p50"]["slope"], 4), [round(x, 4) for x in v["p90_p50"]["ci"]]) for k, v in ph2.items() if k.startswith(("2010", "1997"))})
print("FW levels", ph2["levels_FW"]); print("PH3", {k: round(v) for k, v in ph3.items()})
