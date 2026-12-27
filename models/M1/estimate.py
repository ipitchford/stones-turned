"""M1 estimator, as pre-registered in PREREG.md (+ Amendment 1).

Callaway-Sant'Anna group-time ATTs with unconditional parallel trends, never-treated + not-yet-treated
controls, universal base period g-1; simple (group-size weighted) aggregation over post periods; event-time
profile; stratified cluster bootstrap (treated clusters = combined authority, control clusters = LAD);
randomisation inference over upper-tier areas of never-treated LADs.

Usage: estimate.py [--outcome gva|emp|births] [--treat-col treatment_year|deal_year] [--drop-covid]
                   [--restrict-controls] [--B 999] [--out results/NAME.json]
"""
import argparse, json, math, pathlib
import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
INF = 10**9
BASE_LAG = 1   # base period g - BASE_LAG (Amendment 3: 3 for the smoothed GVA series)


def prepare(panel, treat, outcome, treat_col, drop_covid=False, restrict=False):
    df = panel.copy()
    if outcome == "gva":
        df["y"] = np.log(df["gva_per_hour_nominal"])
    elif outcome == "emp":
        df["y"] = df["emp_rate_16_64"]
    elif outcome == "births":
        df["y"] = 100 * df["ent_births"] / df["ent_active"]
    df = df[np.isfinite(df["y"])]
    if drop_covid:
        df = df[~df["year"].isin([2020, 2021])]
    last = df["year"].max()
    g = treat.groupby("lad_code").agg(g=(treat_col, "min"), ca=("ca_name", "first"))
    g.loc[g["g"] > last, "g"] = INF                       # mayor arrives after the data end: never-treated
    df = df.merge(g, left_on="lad_code", right_index=True, how="left")
    df["g"] = df["g"].fillna(INF).astype(int)
    df["cluster"] = np.where(df["g"] < INF, "CA:" + df["ca"].astype(str), "LAD:" + df["lad_code"])
    if restrict:  # pre-registered check 4: controls outside London and the South East
        keep = (df["g"] < INF) | ~df["rgn_name"].isin(["London", "South East"])
        df = df[keep]
    return df[["lad_code", "year", "y", "g", "cluster"] + (["utla_code"] if "utla_code" in df else [])]


def att_gt(df):
    """Return dict (g, t) -> (att, n_treated). Base period g-1 for all t."""
    wide = df.pivot_table(index="lad_code", columns="year", values="y")
    gs = df.groupby("lad_code")["g"].first().reindex(wide.index)
    years = sorted(wide.columns)
    out = {}
    for g in sorted(set(gs) - {INF}):
        b = g - BASE_LAG
        if b not in wide.columns:
            continue
        for t in years:
            if t == b:
                continue
            treated = wide.index[(gs == g)]
            ctrl = wide.index[(gs > max(t, b)) & (gs != g)]
            dy = wide[t] - wide[b]
            dt, dc = dy.loc[treated].dropna(), dy.loc[ctrl].dropna()
            if len(dt) and len(dc):
                out[(g, t)] = (dt.mean() - dc.mean(), len(dt))
    return out


def full_exposure(gt, min_e=2):
    v = [(a, n) for (g, t), (a, n) in gt.items() if t - g >= min_e]
    return sum(a * n for a, n in v) / sum(n for _, n in v) if v else float("nan")


def aggregate(gt):
    post = [(a, n) for (g, t), (a, n) in gt.items() if t >= g]
    simple = sum(a * n for a, n in post) / sum(n for _, n in post) if post else float("nan")
    ev = {}
    for (g, t), (a, n) in gt.items():
        ev.setdefault(t - g, []).append((a, n))
    event = {e: sum(a * n for a, n in v) / sum(n for _, n in v) for e, v in sorted(ev.items())}
    return simple, event


def bootstrap(df, B, seed=20261220):
    rng = np.random.default_rng(seed)
    cl = df.groupby("cluster")["g"].min()
    strata = [cl.index[cl < INF].to_numpy(), cl.index[cl == INF].to_numpy()]
    groups = {c: d for c, d in df.groupby("cluster")}
    sims, evs, fes = [], [], []
    for b in range(B):
        parts = []
        for s in strata:
            for k, c in enumerate(rng.choice(s, size=len(s), replace=True)):
                d = groups[c].copy()
                d["lad_code"] = d["lad_code"] + f"#{k}"   # duplicates are distinct units
                if c.startswith("CA:"):
                    d["lad_code"] = d["lad_code"] + c
                parts.append(d)
        gt = att_gt(pd.concat(parts))
        simple, event = aggregate(gt)
        sims.append(simple); evs.append(event); fes.append(full_exposure(gt))
    bootstrap.full_exposure = np.array(fes)
    return np.array(sims), evs


def randomisation(df, B, seed=20261221):
    """Reassign treated cohorts' timings to never-treated upper-tier areas (Amendment 1)."""
    rng = np.random.default_rng(seed)
    ctrl = df[df["g"] == INF].copy()
    cl = df[df["g"] < INF].groupby("cluster")["g"].min().to_numpy()
    sizes = ctrl.groupby("utla_code")["lad_code"].nunique()
    pool = sizes.index[sizes >= 2].to_numpy()
    if len(pool) < len(cl):
        pool = sizes.index.to_numpy()
    sims, pres = [], []
    for b in range(B):
        pick = rng.choice(pool, size=len(cl), replace=False)
        timing = dict(zip(pick, rng.permutation(cl)))
        d = ctrl.copy()
        d["g"] = d["utla_code"].map(timing).fillna(INF).astype(int)
        simple, event = aggregate(att_gt(d))
        sims.append(simple)
        pres.append(max(abs(v) for e, v in event.items() if -8 <= e <= -(BASE_LAG + 1)))
    return np.array(sims), np.array(pres)


def verdict(lo, hi, sesoi):
    if lo > 0:
        return "positive"
    if hi < 0:
        return "negative"
    if -sesoi <= lo and hi <= sesoi:
        return f"null: no effect as large as {sesoi:g}"
    return f"inconclusive: cannot distinguish zero from an effect of +/-{sesoi:g}"


def run(df, B, ri=True, sesoi=math.log(1.02), base_lag=1):
    global BASE_LAG
    BASE_LAG = base_lag
    gt = att_gt(df)
    simple, event = aggregate(gt)
    sims, evs = bootstrap(df, B)
    lo, hi = np.nanpercentile(sims, [2.5, 97.5])
    pre = [e for e in event if -8 <= e <= -(BASE_LAG + 1)]
    E = np.array([[ev.get(e, np.nan) for e in pre] for ev in evs])
    E = E[~np.isnan(E).any(axis=1)]
    est = np.array([event[e] for e in pre])
    wald = p_pre = None
    if len(pre) and len(E) > len(pre):
        V = np.cov(E, rowvar=False).reshape(len(pre), len(pre))
        wald = float(est @ np.linalg.pinv(V) @ est)
        from scipy.stats import chi2
        p_pre = float(chi2.sf(wald, len(pre)))
    out = {"att_simple": simple, "ci95": [lo, hi], "verdict": verdict(lo, hi, sesoi), "sesoi": sesoi,
           "event": {int(e): v for e, v in event.items()},
           "pretrend_wald_UNRELIABLE": wald, "pretrend_wald_p_UNRELIABLE": p_pre,
           "n_gt": len(gt), "n_lads": int(df["lad_code"].nunique()),
           "n_treated_lads": int(df.loc[df["g"] < INF, "lad_code"].nunique()),
           "n_treated_clusters": int(df.loc[df["g"] < INF, "cluster"].nunique()), "B": B}
    fe = full_exposure(gt); flo, fhi = np.nanpercentile(bootstrap.full_exposure, [2.5, 97.5])
    out["full_exposure_att_e_ge_2"] = fe; out["full_exposure_ci95"] = [flo, fhi]
    out["full_exposure_verdict"] = verdict(flo, fhi, sesoi); out["base_lag"] = BASE_LAG
    if ri and "utla_code" in df:
        r, rp = randomisation(df, B)
        out["ri_p_two_sided"] = float((np.sum(np.abs(r) >= abs(simple)) + 1) / (len(r) + 1))
        stat = max(abs(event[e]) for e in pre) if pre else float("nan")
        out["pretrend_ri_maxabs"] = stat
        out["pretrend_ri_p"] = float((np.sum(rp >= stat) + 1) / (len(rp) + 1))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--outcome", default="gva"); ap.add_argument("--treat-col", default="treatment_year")
    ap.add_argument("--drop-covid", action="store_true"); ap.add_argument("--restrict-controls", action="store_true")
    ap.add_argument("--B", type=int, default=999); ap.add_argument("--shift", type=int, default=0); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    panel = pd.read_csv(ROOT / "data/m1/panel.csv"); treat = pd.read_csv(ROOT / "data/m1/treatment.csv")
    df = prepare(panel, treat, a.outcome, a.treat_col, a.drop_covid, a.restrict_controls)
    sesoi = math.log(1.02) if a.outcome == "gva" else float("nan")
    if a.shift:
        df.loc[df["g"] < INF, "g"] += a.shift
    res = run(df, a.B, sesoi=sesoi if a.outcome == "gva" else 0.0, base_lag=3 if a.outcome == "gva" else 1)
    res["spec"] = vars(a)
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1, default=float)
    print(json.dumps({k: res.get(k) for k in ("att_simple", "ci95", "verdict", "ri_p_two_sided", "pretrend_ri_p", "n_treated_clusters")}, default=float))
