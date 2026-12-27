"""Independent re-implementation of M3 (PREREG.md) from the specification only.

Run: python3 -I models/M3/reimpl/reimpl.py
(from the project root, or pass the root as argv[1]).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import openpyxl
from scipy import stats

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
XLSX = ROOT / "data/raw/m3_probe/datapack/abslabourproductivitydatapack19972024.xlsx"
OUT = ROOT / "models/M3/reimpl/results_reimpl.json"

SEED = 20261221
NBOOT = 2000
PRE = list(range(1997, 2008))
POST = list(range(2010, 2020))
POST_S1 = list(range(2010, 2025))
LEVEL_YEARS = [y for y in range(1997, 2020) if y not in (2008, 2009)]
BANDS = {"T": range(1, 11), "M": range(11, 90), "U": range(90, 100)}


def num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def load():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)

    def table(name):
        rows = list(wb[name].iter_rows(values_only=True))
        hdr = list(rows[3])
        return hdr, [r for r in rows[5:] if isinstance(r[0], int)]

    # Table 17: P1..P99
    hdr, rows = table("Table 17")
    assert hdr[1] == "P1" and hdr[99] == "P99"
    q17 = {r[0]: [float(r[i]) for i in range(1, 100)] for r in rows}

    # Table 1
    hdr, rows = table("Table 1")
    ci = {h: i for i, h in enumerate(hdr) if h}
    t1 = {r[0]: {"mean": float(r[ci["mean KP EW"]]), "emp": float(r[ci["Number of Employees"]])} for r in rows}

    def grouped(name, keycol):
        hdr, rows = table(name)
        ci = {h: i for i, h in enumerate(hdr) if h}
        out = {}
        for r in rows:
            out.setdefault(r[ci[keycol]], {})[r[0]] = (
                num(r[ci["Number of Employees"]]), num(r[ci["mean KP EW"]]))
        return out

    return q17, t1, grouped("Table 4", "Employment Band"), grouped("Table 7", "Industry")


def ols_slope(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    xc = x - x.mean()
    return float((xc * (y - y.mean())).sum() / (xc ** 2).sum())


def slopes_matrix(years, Q):
    """Q: array (n_years, 99). returns slope per percentile."""
    x = np.asarray(years, float)
    xc = x - x.mean()
    return (xc[:, None] * (Q - Q.mean(axis=0))).sum(axis=0) / (xc ** 2).sum()


def h1_stats(bpre, bpost, L):
    d = bpre - bpost
    D = d.sum() / 99.0
    out = {"D": float(D)}
    for b, qs in BANDS.items():
        idx = [q - 1 for q in qs]
        S = (d[idx].sum() / 99.0) / D
        out[f"S_{b}"] = float(S)
        out[f"L_{b}"] = float(L[b])
        out[f"R_{b}"] = float(S / L[b])
    return out


def level_shares(years, q17):
    Qbar = np.array([q17[y] for y in years]).mean(axis=0)
    tot = Qbar.sum()
    return {b: float(Qbar[[q - 1 for q in qs]].sum() / tot) for b, qs in BANDS.items()}


def h1(q17, post_years, rng):
    L = level_shares(LEVEL_YEARS, q17)
    Qpre = np.array([q17[y] for y in PRE])
    Qpost = np.array([q17[y] for y in post_years])
    bpre = slopes_matrix(PRE, Qpre)
    bpost = slopes_matrix(post_years, Qpost)
    point = h1_stats(bpre, bpost, L)
    point["b_M_pre"] = float(bpre.mean()); point["b_M_post"] = float(bpost.mean())

    keys = ["D"] + [f"{s}_{b}" for b in BANDS for s in ("S", "R")]
    boot = {k: [] for k in keys}
    boot_Lvar = {f"R_{b}": [] for b in BANDS}  # variant: L recomputed from drawn years
    pre_a = np.array(PRE); post_a = np.array(post_years)
    redraws = 0
    while len(boot["D"]) < NBOOT:
        ip = rng.integers(0, len(PRE), len(PRE))
        io = rng.integers(0, len(post_years), len(post_years))
        if len(set(ip)) < 2 or len(set(io)) < 2:
            redraws += 1
            continue
        bp = slopes_matrix(pre_a[ip], Qpre[ip])
        bo = slopes_matrix(post_a[io], Qpost[io])
        s = h1_stats(bp, bo, L)
        for k in keys:
            boot[k].append(s[k])
        # variant L: mean levels over the drawn years restricted to 1997-2019 ex 2008-09
        drawn = np.vstack([Qpre[ip], Qpost[io][post_a[io] <= 2019]])
        Qb = drawn.mean(axis=0); tot = Qb.sum()
        Lv = {b: Qb[[q - 1 for q in qs]].sum() / tot for b, qs in BANDS.items()}
        for b in BANDS:
            boot_Lvar[f"R_{b}"].append(s[f"S_{b}"] / Lv[b])

    ci = {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in boot.items()}
    ci_Lvar = {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in boot_Lvar.items()}

    def excl1(iv):
        return iv[0] > 1 or iv[1] < 1

    if point["D"] <= 0:
        cls = "not applicable (D <= 0)"
    elif point["R_T"] > 1 and excl1(ci["R_T"]) and point["R_T"] > point["R_U"]:
        cls = "tail-concentrated"
    elif point["R_U"] > 1 and excl1(ci["R_U"]) and point["R_U"] > point["R_T"]:
        cls = "top-concentrated"
    else:
        cls = "broad-based"
    return {"post_years": [post_years[0], post_years[-1]], "point": point, "ci95": ci,
            "ci95_R_variant_L_resampled": ci_Lvar, "classification": cls,
            "bootstrap": {"n": NBOOT, "seed": SEED, "rng": "numpy.default_rng(PCG64)",
                          "degenerate_redraws": redraws},
            "d_q": [float(v) for v in (bpre - bpost)]}


def tslope(years, y):
    x = np.asarray(years, float); y = np.asarray(y, float)
    res = stats.linregress(x, y)
    df = len(x) - 2
    tc = stats.t.ppf(0.975, df)
    return {"slope": float(res.slope), "se": float(res.stderr), "df": df,
            "ci95": [float(res.slope - tc * res.stderr), float(res.slope + tc * res.stderr)],
            "n": len(x)}


def h2(q17):
    P = lambda y, q: q17[y][q - 1]
    out = {}
    for label, yrs in (("primary_2010_2019", POST), ("1997_2019_ex_2008_09", LEVEL_YEARS)):
        r = {}
        r["log_P50_P10"] = tslope(yrs, [math.log(P(y, 50) / P(y, 10)) for y in yrs])
        r["log_P90_P50"] = tslope(yrs, [math.log(P(y, 90) / P(y, 50)) for y in yrs])
        tail = [(P(y, 5) + P(y, 15)) / 2 for y in yrs]
        assert min(tail) > 0
        r["sens_log_P50_over_meanP5P15"] = tslope(yrs, [math.log(P(y, 50) / t) for y, t in zip(yrs, tail)])
        for k in ("log_P50_P10", "log_P90_P50", "sens_log_P50_over_meanP5P15"):
            ci = r[k]["ci95"]
            r[k]["positive_and_excludes_0"] = bool(r[k]["slope"] > 0 and ci[0] > 0)
        r["lengthening_tail"] = r["log_P50_P10"]["positive_and_excludes_0"]
        r["widening_top"] = r["log_P90_P50"]["positive_and_excludes_0"]
        out[label] = r
    return out


def shift_share(groups, t1, y0, y1, label, available=False):
    """groups: {name: {year: (emp, mean)}}. Endpoint averages over the year lists y0, y1."""
    allyears = y0 + y1
    included, excluded = [], []
    ok = lambda d, y: d.get(y, (None, None))[0] is not None and d.get(y, (None, None))[1] is not None
    for g, d in groups.items():
        if available and any(ok(d, y) for y in y0) and any(ok(d, y) for y in y1):
            included.append(g)
        elif all(d.get(y, (None, None))[0] is not None and d.get(y, (None, None))[1] is not None for y in allyears):
            included.append(g)
        else:
            excluded.append(g)

    def endpoint(yrs):
        n = {g: np.mean([groups[g][y][0] for y in yrs if ok(groups[g], y)]) for g in included}
        m = {g: np.mean([groups[g][y][1] for y in yrs if ok(groups[g], y)]) for g in included}
        tot = sum(n.values())
        s = {g: n[g] / tot for g in included}
        return n, m, s

    n0, m0, s0 = endpoint(y0)
    n1, m1, s1 = endpoint(y1)
    within = sum(s0[g] * (m1[g] - m0[g]) for g in included)
    between = sum(m0[g] * (s1[g] - s0[g]) for g in included)
    cross = sum((s1[g] - s0[g]) * (m1[g] - m0[g]) for g in included)
    agg0 = sum(s0[g] * m0[g] for g in included)
    agg1 = sum(s1[g] * m1[g] for g in included)
    total = agg1 - agg0

    # excluded groups: employment share of total (Table 1 employees) in endpoint years where reported
    excl_info = {}
    for g in excluded:
        d = groups[g]
        missing = [y for y in allyears if d.get(y, (None, None))[0] is None or d.get(y, (None, None))[1] is None]
        shares = {y: d[y][0] / t1[y]["emp"] for y in allyears if d.get(y, (None, None))[0] is not None}
        excl_info[g] = {"missing_endpoint_years": missing,
                        "emp_share_of_Table1_total_by_year": shares,
                        "mean_emp_share_where_reported": float(np.mean(list(shares.values()))) if shares else None}

    # reconstruction check, per endpoint year and per endpoint average
    recon = {}
    for y in allyears:
        if not all(ok(groups[g], y) for g in included):
            continue
        n = {g: groups[g][y][0] for g in included}
        tot = sum(n.values())
        rec = sum(n[g] * groups[g][y][1] for g in included) / tot
        recon[y] = {"reconstructed": float(rec), "table1_mean": t1[y]["mean"],
                    "gap_pct": float(100 * (rec / t1[y]["mean"] - 1)),
                    "included_emp_over_table1_emp": float(tot / t1[y]["emp"])}
    t1_0 = np.mean([t1[y]["mean"] for y in y0]); t1_1 = np.mean([t1[y]["mean"] for y in y1])
    max_gap = max(abs(v["gap_pct"]) for v in recon.values())
    return {
        "label": label, "endpoint0": [y0[0], y0[-1]], "endpoint1": [y1[0], y1[-1]],
        "included": included, "excluded": excl_info,
        "within": float(within), "between": float(between), "cross": float(cross),
        "total_change_reconstructed": float(total),
        "shares_of_total": {"within": float(within / total), "between": float(between / total),
                            "cross": float(cross / total)},
        "aggregate_endpoint0": float(agg0), "aggregate_endpoint1": float(agg1),
        "table1_endpoint0": float(t1_0), "table1_endpoint1": float(t1_1),
        "table1_change": float(t1_1 - t1_0),
        "endpoint_avg_gap_pct": [float(100 * (agg0 / t1_0 - 1)), float(100 * (agg1 / t1_1 - 1))],
        "reconstruction_by_year": recon,
        "max_abs_year_gap_pct": float(max_gap),
        "reconstruction_flag_gt5pct": bool(max_gap > 5),
        "_s0": s0, "_m0": m0, "_s1": s1, "_m1": m1, "_agg0": agg0, "_agg1": agg1,
    }


def strip(d):
    return {k: v for k, v in d.items() if not k.startswith("_")}


def main():
    q17, t1, t4, t7 = load()
    years = sorted(q17)
    assert years == list(range(1997, 2025))
    res = {"spec": "models/M3/PREREG.md", "data": str(XLSX.relative_to(ROOT))}

    # Positive control
    M = {y: sum(q17[y]) / 99.0 for y in years}
    dM = np.diff([M[y] for y in years]); dmean = np.diff([t1[y]["mean"] for y in years])
    corr = float(np.corrcoef(dM, dmean)[0, 1])
    ratio = {y: M[y] / t1[y]["mean"] for y in years}
    rbar = float(np.mean(list(ratio.values())))
    dev = {y: ratio[y] / rbar - 1 for y in years}
    maxdev_y = max(dev, key=lambda y: abs(dev[y]))
    res["positive_control"] = {
        "corr_yoy_changes": corr, "ratio_mean_1997_2024": rbar,
        "max_abs_dev_pct": float(100 * abs(dev[maxdev_y])), "max_dev_year": maxdev_y,
        "ratio_by_year": {y: float(r) for y, r in ratio.items()},
        "M_by_year": {y: float(M[y]) for y in years},
        "pass": bool(corr >= 0.95 and all(abs(v) <= 0.05 for v in dev.values())),
    }

    rng = np.random.default_rng(SEED)
    res["H1_primary"] = h1(q17, POST, rng)
    res["H1_S1"] = h1(q17, POST_S1, rng)
    res["H2"] = h2(q17)

    pre0, pre1, post1 = [1997, 1998, 1999], [2005, 2006, 2007], [2017, 2018, 2019]
    h3 = {"pre_1997_99_to_2005_07": shift_share(t7, t1, pre0, pre1, "H3 pre"),
          "post_2005_07_to_2017_19": shift_share(t7, t1, pre1, post1, "H3 post"),
          "NONSPEC_sens_post_keep_H_L_available_years": shift_share(t7, t1, pre1, post1, "H3 post sens", available=True),
          "NONSPEC_sens_pre_keep_H_L_available_years": shift_share(t7, t1, pre0, pre1, "H3 pre sens", available=True)}
    h4 = {"pre_1997_99_to_2005_07": shift_share(t4, t1, pre0, pre1, "H4 pre"),
          "post_2005_07_to_2017_19": shift_share(t4, t1, pre1, post1, "H4 post")}
    # 1-9 band descriptive
    small = {}
    for k, r in h4.items():
        for which, yrs in (("endpoint0", r["endpoint0"]), ("endpoint1", r["endpoint1"])):
            s = r["_s0"] if which == "endpoint0" else r["_s1"]
            m = r["_m0"] if which == "endpoint0" else r["_m1"]
            agg = r["_agg0"] if which == "endpoint0" else r["_agg1"]
            t1m = r["table1_endpoint0"] if which == "endpoint0" else r["table1_endpoint1"]
            small[f"{yrs[0]}-{yrs[1]}"] = {"emp_share": float(s["1 to 9"]), "mean": float(m["1 to 9"]),
                                          "rel_to_band_weighted_mean": float(m["1 to 9"] / agg),
                                          "rel_to_table1_mean": float(m["1 to 9"] / t1m)}
    res["H3"] = {k: strip(v) for k, v in h3.items()}
    res["H4"] = {k: strip(v) for k, v in h4.items()}
    res["H4"]["band_1_to_9"] = small

    OUT.write_text(json.dumps(res, indent=1, default=lambda o: float(o)))

    # console summary
    pc = res["positive_control"]
    print(f"Control: corr={pc['corr_yoy_changes']:.4f} maxdev={pc['max_abs_dev_pct']:.2f}% ({pc['max_dev_year']}) pass={pc['pass']}")
    for k in ("H1_primary", "H1_S1"):
        h = res[k]; p = h["point"]; c = h["ci95"]
        print(f"{k}: D={p['D']:.1f} [{c['D'][0]:.1f},{c['D'][1]:.1f}]  class={h['classification']}")
        for b in BANDS:
            print(f"   {b}: S={p['S_'+b]:.4f} [{c['S_'+b][0]:.3f},{c['S_'+b][1]:.3f}] L={p['L_'+b]:.4f} "
                  f"R={p['R_'+b]:.3f} [{c['R_'+b][0]:.3f},{c['R_'+b][1]:.3f}]  Lvar R CI={h['ci95_R_variant_L_resampled']['R_'+b]}")
    for k, r in res["H2"].items():
        for s in ("log_P50_P10", "log_P90_P50", "sens_log_P50_over_meanP5P15"):
            x = r[s]; print(f"H2 {k} {s}: {x['slope']:.5f} [{x['ci95'][0]:.5f},{x['ci95'][1]:.5f}]")
    for H in ("H3", "H4"):
        for k, r in res[H].items():
            if k == "band_1_to_9":
                print(H, k, json.dumps(r)); continue
            print(f"{H} {k}: within={r['within']:.1f} between={r['between']:.1f} cross={r['cross']:.1f} "
                  f"total={r['total_change_reconstructed']:.1f} (T1 change {r['table1_change']:.1f}) "
                  f"excluded={list(r['excluded'])} maxgap={r['max_abs_year_gap_pct']:.2f}% "
                  f"endpoint gaps={[round(g,2) for g in r['endpoint_avg_gap_pct']]}")
            for g, e in r["excluded"].items():
                print("    excl", g, e["missing_endpoint_years"], round(e["mean_emp_share_where_reported"] or 0, 5))


if __name__ == "__main__":
    main()
