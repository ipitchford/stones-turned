"""Synthetic check of the Amendment 3 design on a centred-smoothed outcome (weights 1,2,3,2,1)/9."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, pandas as pd, estimate as E
exec(open(pathlib.Path(__file__).parent / "test_estimate.py").read().split("for name, eff")[0])
W = np.array([1, 2, 3, 2, 1]) / 9
def smooth(p):
    p = p.sort_values(["lad_code", "year"]).copy(); ly = np.log(p["gva_per_hour_nominal"])
    out = ly.groupby(p["lad_code"]).transform(lambda s: pd.Series(np.convolve(np.pad(s.to_numpy(), 2, mode="edge"), W[::-1], "valid"), index=s.index))
    p["gva_per_hour_nominal"] = np.exp(out); return p
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
for label, eff in [("null", 0.0), ("effect +5%", 0.05)]:
    for lag in (1, 3):
        rows = []
        for s in range(N):
            p, t = synth(eff, 700 + s); r = E.run(E.prepare(smooth(p), t, "gva", "treatment_year"), B=99, base_lag=lag)
            rows.append((r["att_simple"], r["full_exposure_att_e_ge_2"], r["ci95"][0] <= eff <= r["ci95"][1], r["pretrend_ri_p"] < .05, r["ri_p_two_sided"] < .05))
        a = np.array(rows, dtype=float)
        print(f"{label}, base g-{lag}: mean ATT {a[:,0].mean():.4f}, mean full-exposure {a[:,1].mean():.4f}, CI covers {int(a[:,2].sum())}/{N}, pre-trend flags {int(a[:,3].sum())}/{N}, RI p<.05 {int(a[:,4].sum())}/{N}")
