"""Pre-registered check 5: synthetic control per combined authority, 2017 cohort, primary outcome.

Units: each treated CA (LADs aggregated, hours-weighted) vs donors = never-treated LADs aggregated to their
upper-tier authority. Weights: non-negative, sum to 1, fitted on log GVA per hour for 2006..2014
(through g-3, Amendment 3, because the series is smoothed). Effect = mean post gap 2017..last year.
Inference: in-space placebos over donors; p = rank of the treated unit's post/pre RMSPE ratio.
"""
import json, pathlib
import numpy as np, pandas as pd
from scipy.optimize import minimize

ROOT = pathlib.Path(__file__).resolve().parents[2]
panel = pd.read_csv(ROOT / "data/m1/panel.csv")
treat = pd.read_csv(ROOT / "data/m1/treatment.csv")
panel = panel[panel["gva_per_hour_nominal"].notna() & panel["hours_worked"].notna()]
panel["gva_tot"] = panel["gva_per_hour_nominal"] * panel["hours_worked"]

g = treat.groupby("lad_code")["treatment_year"].min()
ca = treat.groupby("lad_code")["ca_name"].first()
panel["g"] = panel["lad_code"].map(g)
panel["ca"] = panel["lad_code"].map(ca)

def series(df, key):
    a = df.groupby([key, "year"])[["gva_tot", "hours_worked"]].sum()
    return np.log(a["gva_tot"] / a["hours_worked"]).unstack("year")

treated = series(panel[panel["g"] == 2017], "ca")
donors = series(panel[panel["g"].isna()], "utla_code")
years = sorted(set(treated.columns) & set(donors.columns))
treated, donors = treated[years].dropna(), donors[years].dropna()
pre = [y for y in years if y <= 2014]
post = [y for y in years if y >= 2017]

def fit(y, X):
    n = X.shape[0]
    obj = lambda w: np.sum((y[pre] - w @ X[pre].to_numpy()) ** 2)
    r = minimize(obj, np.full(n, 1 / n), bounds=[(0, 1)] * n,
                 constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}], method="SLSQP",
                 options={"maxiter": 500, "ftol": 1e-12})
    gap = y - r.x @ X.to_numpy()
    return r.x, gap

def ratio(gap):
    return np.sqrt(np.mean(gap[post] ** 2)) / np.sqrt(np.mean(gap[pre] ** 2))

placebo = []
for d in donors.index:
    _, gp = fit(donors.loc[d], donors.drop(d))
    placebo.append(ratio(gp))
placebo = np.array(placebo)

out = {"pre_years": pre, "post_years": post, "n_donors": len(donors), "cas": {}}
for c in treated.index:
    w, gap = fit(treated.loc[c], donors)
    top = sorted(zip(donors.index, w), key=lambda x: -x[1])[:5]
    rr = ratio(gap)
    out["cas"][c] = {"mean_post_gap_log": float(gap[post].mean()), "pre_rmspe": float(np.sqrt(np.mean(gap[pre] ** 2))),
                     "rmspe_ratio": float(rr), "placebo_p": float((np.sum(placebo >= rr) + 1) / (len(placebo) + 1)),
                     "gap_by_year": {int(y): float(gap[y]) for y in years}, "top_donors": [(d, float(x)) for d, x in top]}
out["pooled_mean_post_gap_log"] = float(np.mean([v["mean_post_gap_log"] for v in out["cas"].values()]))
json.dump(out, open(pathlib.Path(__file__).parent / "results/check5_synth.json", "w"), indent=1)
for c, v in out["cas"].items():
    print(f"{c}: post gap {v['mean_post_gap_log']:+.4f}  pre RMSPE {v['pre_rmspe']:.4f}  placebo p {v['placebo_p']:.3f}")
print("pooled", round(out["pooled_mean_post_gap_log"], 4), "donors", len(donors))
