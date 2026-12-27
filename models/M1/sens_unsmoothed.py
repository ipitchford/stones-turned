"""Amendment 4 sensitivity runs: all three aggregations with a stratified cluster bootstrap (no placebo 'RI').

Usage: sens_unsmoothed.py SPEC   where SPEC is one of
  s1      LAD panel, unsmoothed constructed GVA/hour, base g-1
  s2      ITL3 panel, ONS unsmoothed GVA/hour (Table A4), base g-1
  primary original smoothed LAD panel, base g-3 (gives our own intervals for the alternative aggregations)
"""
import sys, json, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, pandas as pd, estimate as E

SPECS = {"s1": ("panel_s1.csv", "treatment.csv", 1), "s2": ("panel_s2_itl3.csv", "treatment_s2_itl3.csv", 1),
         "primary": ("panel.csv", "treatment.csv", 3)}
B, SEED, SESOI = 999, 20261220, math.log(1.02)


def aggs(gt):
    post = {(g, t): (a, n) for (g, t), (a, n) in gt.items() if t >= g}
    if not post:
        return [np.nan] * 3
    w = sum(a * n for a, n in post.values()) / sum(n for _, n in post.values())
    eq = float(np.mean([a for a, _ in post.values()]))
    byc = {}
    for (g, t), (a, n) in post.items():
        byc.setdefault(g, []).append((a, n))
    cw = sum(np.mean([a for a, _ in v]) * v[0][1] for v in byc.values()) / sum(v[0][1] for v in byc.values())
    return [w, eq, cw]


def boot(df):
    rng = np.random.default_rng(SEED)
    cl = df.groupby("cluster")["g"].min()
    strata = [cl.index[cl < E.INF].to_numpy(), cl.index[cl == E.INF].to_numpy()]
    groups = {c: d for c, d in df.groupby("cluster")}
    sims = []
    for _ in range(B):
        parts = []
        for s in strata:
            for k, c in enumerate(rng.choice(s, size=len(s), replace=True)):
                d = groups[c].copy(); d["lad_code"] = d["lad_code"] + f"#{k}{c}"; parts.append(d)
        sims.append(aggs(E.att_gt(pd.concat(parts))))
    return np.array(sims)


if __name__ == "__main__":
    spec = sys.argv[1]; pf, tf, lag = SPECS[spec]
    root = pathlib.Path(__file__).resolve().parents[2] / "data/m1"
    df = E.prepare(pd.read_csv(root / pf), pd.read_csv(root / tf), "gva", "treatment_year")
    if "utla_code" in df:
        df = df.drop(columns="utla_code")
    E.BASE_LAG = lag
    gt = E.att_gt(df); est = aggs(gt); _, event = E.aggregate(gt)
    sims = boot(df)
    names = ["cohort_size_weighted_gt", "equal_gt", "cohort_mean_then_size"]
    out = {"spec": spec, "base_lag": lag, "B": B, "n_units": int(df.lad_code.nunique()),
           "n_treated_units": int(df.loc[df.g < E.INF, "lad_code"].nunique()),
           "n_treated_clusters": int(df.loc[df.g < E.INF, "cluster"].nunique()),
           "post_cohorts": sorted({int(g) for (g, t) in gt if t >= g}),
           "event": {int(e): float(v) for e, v in event.items()}, "aggregations": {}}
    for i, n in enumerate(names):
        lo, hi = np.nanpercentile(sims[:, i], [2.5, 97.5])
        out["aggregations"][n] = {"att": float(est[i]), "ci95": [float(lo), float(hi)],
                                  "rule": E.verdict(lo, hi, SESOI), "excludes_plus_2pct": bool(hi < SESOI)}
    p = pathlib.Path(__file__).parent / f"results/sens_{spec}.json"
    json.dump(out, open(p, "w"), indent=1)
    for n, v in out["aggregations"].items():
        print(f"{spec:8s} {n:24s} {100*(math.exp(v['att'])-1):+.2f}%  [{100*(math.exp(v['ci95'][0])-1):+.2f}%, {100*(math.exp(v['ci95'][1])-1):+.2f}%]  {v['rule'][:12]}  excl+2%={v['excludes_plus_2pct']}")
