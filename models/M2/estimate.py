"""M2 estimates, as pre-registered (PREREG.md, Amendments 1-2). Writes models/M2/results/m2.json and prints a summary.
H1 need gradient; H2 RD at the category 1/2 (and 2/3) boundary; H3 capacity (district, size); H4 shares."""
import json, pathlib
import numpy as np, pandas as pd
import statsmodels.api as sm

ROOT = pathlib.Path(__file__).resolve().parents[2]
P = pd.read_csv(ROOT / "data/m2/panel.csv")
P["need"] = -P["rank"] / 100.0                      # +1 = 100 ranks towards greater need
P["logpop"] = np.log(P["population"])
CUT12 = {1: 93.5, 2: 100.5}; CUT23 = {1: 201.5, 2: 198.5}
OUTCOMES = {"Y1 any award": "y1", "Y2 £ per head": "y2_per_head",
            "Y1p (place-specific)": "y1p", "Y2p £ per head (place-specific)": "y2p_per_head"}
res = {}

def ols(y, X, w=None, groups=None):
    X = sm.add_constant(X, has_constant="add")
    m = sm.WLS(y, X, weights=w if w is not None else np.ones(len(y)))
    if groups is not None and pd.Series(groups).duplicated().any():
        return m.fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(groups)[0]}), "CR1"
    return m.fit(cov_type="HC2"), "HC2"

def ci(fit, name):
    b = fit.params[name]; se = fit.bse[name]
    return {"est": float(b), "se": float(se), "ci95": [float(b - 1.96 * se), float(b + 1.96 * se)],
            "rule": "positive" if b - 1.96 * se > 0 else ("negative" if b + 1.96 * se < 0 else "CI includes 0")}

def fe(d):
    return pd.get_dummies(d["round"], prefix="r", drop_first=True, dtype=float) if d["round"].nunique() > 1 else pd.DataFrame(index=d.index)

# ---------------- H1 -------------------------------------------------------------------------------
h1 = {}
for lab, y in OUTCOMES.items():
    for rnd in ("1", "2", "pooled"):
        d = P if rnd == "pooled" else P[P["round"] == int(rnd)]
        f, se = ols(d[y], d[["need"]], groups=d["code"]); h1[f"{lab} | round {rnd}"] = {**ci(f, "need"), "se_type": se, "n": int(len(d))}
        if rnd == "pooled":   # sensitivity: round fixed effect (the frozen run used this as primary; see RESULTS corrections)
            f, se = ols(d[y], pd.concat([d[["need"]], fe(d)], axis=1), groups=d["code"])
            h1[f"{lab} | round pooled + round FE (sensitivity)"] = {**ci(f, "need"), "se_type": se, "n": int(len(d))}
means = P.groupby(["round", "cat_published"])[["y1", "y2_per_head", "y1p", "y2p_per_head"]].mean().round(4)
res["H1_gradient_per_100_ranks_towards_need"] = h1
res["H1_means_by_category"] = {f"round {r} cat {int(c)}": v for (r, c), v in means.to_dict("index").items()}

# ---------------- H2 -------------------------------------------------------------------------------
def rd(d, cut, bw, y, upper_cat):
    d = d.copy()
    d["r"] = d["rank"] - d["round"].map(cut)
    d = d[d["r"].abs() <= bw]
    w = 1 - d["r"].abs() / bw
    d["Z"] = (d["r"] < 0).astype(float)                       # better (lower-rank) side of the boundary
    d["T"] = (d["cat_published"] <= upper_cat).astype(float)  # actually in the better category
    X = pd.concat([d[["Z", "r"]], (d["Z"] * d["r"]).rename("Zr"), fe(d)], axis=1)
    rf, _ = ols(d[y], X, w, d["code"]); fs, _ = ols(d["T"], X, w, d["code"])
    out = {"n": int(len(d)), "reduced_form_ITT": ci(rf, "Z"), "first_stage": ci(fs, "Z")}
    if abs(fs.params["Z"] - 1) > 1e-9 or fs.bse["Z"] > 1e-9:
        # 2SLS with the same controls; clustered (CR1) sandwich computed from the 2SLS residuals
        Xc = sm.add_constant(pd.concat([d[["r"]], (d["Z"] * d["r"]).rename("Zr"), fe(d)], axis=1), has_constant="add")
        Tf = fs.fittedvalues
        X2 = pd.concat([Tf.rename("T"), Xc], axis=1); W = np.diag(w.to_numpy())
        A = np.linalg.inv(X2.T.values @ W @ X2.values); b = A @ X2.T.values @ W @ d[y].values
        Xs = pd.concat([d["T"], Xc], axis=1).values; u = d[y].values - Xs @ b
        g = pd.factorize(d["code"])[0]; meat = np.zeros((len(b), len(b)))
        G, n, kx = len(np.unique(g)), len(d), len(b)
        if G == n:   # each council once: HC2 (as registered for single-round models)
            Xv, wv = X2.values, w.values
            h = np.einsum("ij,jk,ik->i", Xv, A, Xv) * wv
            meat = (Xv * (wv * u / np.sqrt(1 - h))[:, None]).T @ (Xv * (wv * u / np.sqrt(1 - h))[:, None])
            V = A @ meat @ A; out_se = "HC2"
        else:        # councils repeat: CR1
            for k in np.unique(g):
                s = X2.values[g == k].T @ (w.values[g == k] * u[g == k]); meat += np.outer(s, s)
            V = A @ meat @ A * G / (G - 1) * (n - 1) / (n - kx); out_se = "CR1"
        est, se = float(b[0]), float(np.sqrt(V[0, 0]))
        out["fuzzy_2SLS_LATE"] = {"est": est, "se": se, "ci95": [est - 1.96 * se, est + 1.96 * se],
                                  "rule": "positive" if est - 1.96 * se > 0 else ("negative" if est + 1.96 * se < 0 else "CI includes 0"), "se_type": out_se}
    return out

h2 = {}
for lab, y in OUTCOMES.items():
    for bw in (50, 30, 75):
        h2[f"{lab} | boundary 1/2 | pooled | bw {bw}"] = rd(P, CUT12, bw, y, 1)
    for rnd in (1, 2):
        h2[f"{lab} | boundary 1/2 | round {rnd} | bw 50"] = rd(P[P["round"] == rnd], CUT12, 50, y, 1)
    h2[f"{lab} | boundary 2/3 | pooled | bw 50"] = rd(P, CUT23, 50, y, 2)
res["H2_rd"] = h2

# ---------------- H3 -------------------------------------------------------------------------------
h3 = {}
for lab, y in {**OUTCOMES, "Y1 single-council bids only": "y1_single", "Y2 £ per head, single-council bids only": "y2_single_per_head"}.items():
    for rnd in ("1", "2", "pooled"):
        d = P if rnd == "pooled" else P[P["round"] == int(rnd)]
        X = pd.concat([d[["district", "logpop", "need"]], fe(d)], axis=1)
        f, se = ols(d[y], X, groups=d["code"])
        h3[f"{lab} | round {rnd}"] = {"district": ci(f, "district"), "log_population": ci(f, "logpop"), "se_type": se, "n": int(len(d))}
res["H3_capacity"] = h3

# ---------------- H4 -------------------------------------------------------------------------------
h4 = {}
for rnd in (1, 2):
    d = P[P["round"] == rnd]
    for col, lab in (("y2_gbp", "primary"), ("y2p_gbp", "place-specific")):
        g = d.groupby("cat_published").agg(pop=("population", "sum"), money=(col, "sum"), recipient_councils=("y1" if col == "y2_gbp" else "y1p", "sum"), las=("code", "size"))
        g["pop_share"] = g["pop"] / g["pop"].sum(); g["money_share"] = g["money"] / g["money"].sum()
        g["money_per_head"] = g["money"] / g["pop"]
        h4[f"round {rnd} | {lab}"] = {int(k): {kk: float(vv) for kk, vv in v.items()} for k, v in g.to_dict("index").items()}
A = pd.read_csv(ROOT / "data/m2/attribution.csv")
for rnd in (1, 2):   # POST HOC (Sol review): each bid counts 1, split across its councils by population, as for Y2
    d = P[P["round"] == rnd].set_index("code")
    for col, lab in (("primary", "primary"), ("place_specific", "place-specific")):
        share = {}
        for cs in A[A["round"] == rnd][col].dropna():
            cs = [c for c in cs.split(";") if c in d.index]; tot = d.loc[cs, "population"].sum()
            for c in cs:
                k = int(d.loc[c, "cat_published"]); share[k] = share.get(k, 0) + d.loc[c, "population"] / tot
        t = sum(share.values())
        h4[f"round {rnd} | {lab}"]["bid_share_post_hoc"] = {k: v / t for k, v in sorted(share.items())}
res["H4_shares"] = h4

# ---------------- POST-HOC sensitivities (not pre-registered; added after the frozen run) -------------------
ph = {}
Q = P[P["name"] != "Isles of Scilly"]
for rnd in ("1", "pooled"):
    d = Q if rnd == "pooled" else Q[Q["round"] == 1]
    f, se = ols(d["y2_per_head"], d[["need"]], groups=d["code"]); ph[f"H1 Y2 excl. Isles of Scilly | round {rnd}"] = ci(f, "need")
    f, se = ols(d["y2_per_head"], pd.concat([d[["district", "logpop", "need"]], fe(d)], axis=1), groups=d["code"])
    ph[f"H3 Y2 excl. Isles of Scilly | round {rnd}"] = {"district": ci(f, "district"), "log_population": ci(f, "logpop")}
ph["H1 means Y2 excl. Isles of Scilly, round 1"] = Q[Q["round"] == 1].groupby("cat_published")["y2_per_head"].mean().round(3).to_dict()
d = P[P["pop_source"] == "mye"]
for lab, y in (("Y1", "y1"), ("Y1, single-council bids only", "y1_single"), ("Y1p", "y1p")):
    f, se = ols(d[y], pd.concat([d[["district", "logpop", "need"]], fe(d)], axis=1), groups=d["code"])
    ph[f"H3 {lab} | pooled | mid-year-estimate population only"] = {"district": ci(f, "district"), "log_population": ci(f, "logpop"), "n": int(len(d))}
res["POST_HOC"] = ph

out = ROOT / "models/M2/results"; out.mkdir(exist_ok=True)
json.dump(res, open(out / "m2.json", "w"), indent=1)
pd.Series({k: f"{v['est']:+.4f} [{v['ci95'][0]:+.4f}, {v['ci95'][1]:+.4f}] {v['rule']}" for k, v in h1.items()}).to_csv(out / "h1.tsv", sep="\t", header=False)
