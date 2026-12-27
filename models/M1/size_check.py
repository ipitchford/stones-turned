"""Size and power of the M1 inference on synthetic panels (run before touching real data)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, estimate as E
exec(open(pathlib.Path(__file__).parent / "test_estimate.py").read().split("for name, eff")[0])
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
for label, eff, pt in [("null", 0.0, 0.0), ("effect +5%", 0.05, 0.0), ("pre-trend drift 1%/yr", 0.0, 0.01)]:
    cov = rip = prp = 0
    for s in range(N):
        p, t = synth(eff, 500 + s, pretrend=pt)
        r = E.run(E.prepare(p, t, "gva", "treatment_year"), B=99)
        cov += r["ci95"][0] <= eff <= r["ci95"][1]; rip += r["ri_p_two_sided"] < 0.05; prp += r["pretrend_ri_p"] < 0.05
    print(f"{label}: bootstrap CI covers truth {cov}/{N}; RI ATT p<.05 {rip}/{N}; RI pre-trend p<.05 {prp}/{N}")
