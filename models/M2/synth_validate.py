"""Synthetic validation of the M2 RD estimator (Amendment 2, item 4). Plants a category-1 effect of 0.30 on Y-like
outcomes (noise sd 0.15, need slope 0.05) on the real rank/category structure, reruns estimate.py on a copy,
and records bias and coverage over 20 seeds (100..119). Writes models/M2/results/synth_validation.json."""
import json, pathlib, runpy, shutil, tempfile
import numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[2]
P0 = pd.read_csv(ROOT / "data/m2/panel.csv")
tmp = pathlib.Path(tempfile.mkdtemp()); (tmp / "data/m2").mkdir(parents=True); (tmp / "models/M2").mkdir(parents=True)
shutil.copy(ROOT / "models/M2/estimate.py", tmp / "models/M2/estimate.py"); shutil.copy(ROOT / "data/m2/attribution.csv", tmp / "data/m2/attribution.csv")
need = -P0["rank"] / 100; T = (P0["cat_published"] == 1).astype(float)
out = {"r1_sharp_ITT": [], "r2_LATE": [], "pooled_LATE": []}; cover = 0
for s in range(100, 120):
    P = P0.copy(); rng = np.random.default_rng(s)
    for c in ["y1", "y1p", "y1_single", "y2_per_head", "y2p_per_head", "y2_single_per_head"]:
        P[c] = 0.3 + 0.05 * need + 0.30 * T + rng.normal(0, 0.15, len(P))
    P.to_csv(tmp / "data/m2/panel.csv", index=False)
    runpy.run_path(str(tmp / "models/M2/estimate.py"))
    r = json.load(open(tmp / "models/M2/results/m2.json"))["H2_rd"]
    a = r["Y1 any award | boundary 1/2 | round 1 | bw 50"]["reduced_form_ITT"]; out["r1_sharp_ITT"].append(a["est"]); cover += a["ci95"][0] <= 0.3 <= a["ci95"][1]
    out["r2_LATE"].append(r["Y1 any award | boundary 1/2 | round 2 | bw 50"]["fuzzy_2SLS_LATE"]["est"])
    out["pooled_LATE"].append(r["Y1 any award | boundary 1/2 | pooled | bw 50"]["fuzzy_2SLS_LATE"]["est"])
rec = {"truth": 0.30, "seeds": "100-119", **{k: {"mean": float(np.mean(v)), "sd": float(np.std(v)), "draws": v} for k, v in out.items()},
       "r1_ci_coverage": f"{cover}/20"}
json.dump(rec, open(ROOT / "models/M2/results/synth_validation.json", "w"), indent=1)
print({k: (round(v["mean"], 3), round(v["sd"], 3)) for k, v in rec.items() if isinstance(v, dict)}, rec["r1_ci_coverage"])
