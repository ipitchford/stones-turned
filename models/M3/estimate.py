"""M3 estimation, per models/M3/PREREG.md (frozen at commit 9959955).

python -I models/M3/estimate.py   -> writes models/M3/results/*.json
"""
import json, math, pathlib, random
import openpyxl

ROOT = pathlib.Path(__file__).resolve().parents[2]
XL = ROOT / "data/raw/m3_probe/datapack/abslabourproductivitydatapack19972024.xlsx"
OUT = ROOT / "models/M3/results"
PRE = list(range(1997, 2008))
POST = list(range(2010, 2020))
POST_S1 = list(range(2010, 2025))
LEVEL_YEARS = [y for y in range(1997, 2020) if y not in (2008, 2009)]
SEED, B = 20261221, 2000


def table(ws):
    rows = list(ws.iter_rows(values_only=True))
    h = next(i for i, r in enumerate(rows) if r and r[0] == "Year")
    head = [str(c).strip() if c is not None else "" for c in rows[h]]
    out = []
    for r in rows[h + 2:]:
        if r is None or r[0] is None:
            continue
        out.append(dict(zip(head, r)))
    return out


def num(v):
    if isinstance(v, (int, float)):
        return float(v)
    return None


def ols(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    res = [y - a - b * x for x, y in zip(xs, ys)]
    se = math.sqrt(sum(e * e for e in res) / (n - 2) / sxx) if n > 2 else float("nan")
    return b, se


T975 = {8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131,
        16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086, 21: 2.080, 22: 2.074, 23: 2.069}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.load_workbook(XL, read_only=True, data_only=True)
    t17 = {int(r["Year"]): [num(r[f"P{q}"]) for q in range(1, 100)] for r in table(wb["Table 17"])}
    t1 = {int(r["Year"]): r for r in table(wb["Table 1"])}
    years = sorted(t17)
    assert all(all(v is not None for v in t17[y]) for y in years), "missing percentile"

    # ---- positive control
    M = {y: sum(t17[y]) / 99 for y in years}
    pub = {y: num(t1[y]["mean KP EW"]) for y in years}
    ratio = {y: M[y] / pub[y] for y in years}
    avg_ratio = sum(ratio.values()) / len(ratio)
    dM = [M[y] - M[y - 1] for y in years[1:]]; dP = [pub[y] - pub[y - 1] for y in years[1:]]
    def corr(a, b):
        ma, mb = sum(a) / len(a), sum(b) / len(b)
        return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    c = corr(dM, dP)
    maxdev = max(abs(r / avg_ratio - 1) for r in ratio.values())
    control = dict(corr_yoy=c, avg_ratio=avg_ratio, max_rel_dev=maxdev, passed=(c >= 0.95 and maxdev <= 0.05),
                   M={y: M[y] for y in years}, published_mean={y: pub[y] for y in years})
    json.dump(control, open(OUT / "control.json", "w"), indent=1)

    # ---- H1
    bands = {"tail": range(1, 11), "middle": range(11, 90), "top": range(90, 100)}
    Qbar = [sum(t17[y][q] for y in LEVEL_YEARS) / len(LEVEL_YEARS) for q in range(99)]
    L = {k: sum(Qbar[q - 1] for q in v) / sum(Qbar) for k, v in bands.items()}

    def h1(pre_years, post_years):
        slope = lambda yrs, q: ols(yrs, [t17[y][q] for y in yrs])[0]
        d = [slope(pre_years, q) - slope(post_years, q) for q in range(99)]
        D = sum(d) / 99
        S = {k: (sum(d[q - 1] for q in v) / 99) / D for k, v in bands.items()} if D != 0 else None
        R = {k: S[k] / L[k] for k in bands} if S else None
        return D, S, R, d

    def boot(post_years):
        rng = random.Random(SEED); draws = []
        for _ in range(B):
            pre = [rng.choice(PRE) for _ in PRE]; post = [rng.choice(post_years) for _ in post_years]
            if len(set(pre)) < 2 or len(set(post)) < 2:
                continue
            D, S, R, _ = h1(pre, post)
            draws.append((D, S, R))
        return draws

    def ci(v):
        v = sorted(v); n = len(v)
        return [v[int(0.025 * (n - 1))], v[int(0.975 * (n - 1))]]

    h1out = {}
    for name, post in (("primary_2010_2019", POST), ("S1_2010_2024", POST_S1)):
        D, S, R, d = h1(PRE, post)
        draws = boot(post)
        ok = [x for x in draws if x[1] is not None]  # all draws with D != 0 (correction v2: v1 kept only D > 0)
        res = dict(D=D, D_ci=ci([x[0] for x in draws]), n_boot=len(draws), n_boot_Dpos=len(ok), level_share=L,
                   slope_pre=[ols(PRE, [t17[y][q] for y in PRE])[0] for q in range(99)],
                   slope_post=[ols(post, [t17[y][q] for y in post])[0] for q in range(99)])
        if S and D > 0:
            res.update(S=S, R=R,
                       S_ci={k: ci([x[1][k] for x in ok]) for k in bands},
                       R_ci={k: ci([x[2][k] for x in ok]) for k in bands})
            tail = R["tail"] > 1 and res["R_ci"]["tail"][0] > 1 and R["tail"] > R["top"]
            top = R["top"] > 1 and res["R_ci"]["top"][0] > 1 and R["top"] > R["tail"]
            res["mechanical_classification"] = "tail-concentrated" if tail else "top-concentrated" if top else "broad-based"
            res["D_ci_includes_zero"] = res["D_ci"][0] <= 0 <= res["D_ci"][1]
            res["classification"] = ("not interpretable: D interval includes 0" if res["D_ci_includes_zero"] else res["mechanical_classification"])
        else:
            res["classification"] = "not applicable (D<=0)"
        h1out[name] = res
    json.dump(h1out, open(OUT / "h1.json", "w"), indent=1)

    # ---- H2
    def ratio_trend(yrs, lo, hi):
        assert all(lo(t17[y]) > 0 for y in yrs), 'non-positive tail point'
        ys = [math.log(hi(t17[y]) / lo(t17[y])) for y in yrs]
        b, se = ols(yrs, ys); t = T975[len(yrs) - 2]
        return dict(slope=b, ci=[b - t * se, b + t * se], n=len(yrs))
    p = lambda q: (lambda v: v[q - 1])
    tailpt = lambda v: (v[4] + v[14]) / 2
    h2 = {}
    for name, yrs in (("2010_2019", POST), ("1997_2019_ex0809", LEVEL_YEARS)):
        h2[name] = dict(
            p50_p10=ratio_trend(yrs, p(10), p(50)),
            p90_p50=ratio_trend(yrs, p(50), p(90)),
            p50_p5p15=ratio_trend(yrs, tailpt, p(50)))
    def rounding_bounds(yrs):
        # worst-case OLS slope of log(P50/P10) when each published P10 and P50 may be off by up to +/-250 (rounding to nearest 500)
        xb = sum(yrs) / len(yrs); lo_s = hi_s = 0.0; sxx = sum((x - xb) ** 2 for x in yrs)
        for y in yrs:
            v = t17[y]; ymax = math.log((v[49] + 250) / (v[9] - 250)); ymin = math.log((v[49] - 250) / (v[9] + 250))
            w = (y - xb) / sxx
            hi_s += w * (ymax if w > 0 else ymin); lo_s += w * (ymin if w > 0 else ymax)
        return [lo_s, hi_s]
    for name, yrs in (("2010_2019", POST), ("1997_2019_ex0809", LEVEL_YEARS)):
        h2[name]["p50_p10_rounding_bounds"] = rounding_bounds(yrs)
    for k, v in h2.items():
        v["lengthening_tail"] = v["p50_p10"]["slope"] > 0 and v["p50_p10"]["ci"][0] > 0
        v["widening_top"] = v["p90_p50"]["slope"] > 0 and v["p90_p50"]["ci"][0] > 0
    json.dump(h2, open(OUT / "h2.json", "w"), indent=1)

    # ---- H3 / H4 shift-share
    def shiftshare(rows, key, ends):
        g = {}
        for r in rows:
            y = int(r["Year"]); g.setdefault(r[key], {})[y] = (num(r["Number of Employees"]), num(r["mean KP EW"]))
        out = {}
        for label, (e0, e1) in ends.items():
            keep, dropped = [], {}
            for k, v in g.items():
                ok = all(y in v and v[y][0] is not None and v[y][1] is not None for y in e0 + e1)
                (keep.append(k) if ok else dropped.__setitem__(k, [v.get(y, (None,))[0] for y in e0 + e1]))
            def endpoint(ys):
                n = {k: sum(g[k][y][0] for y in ys) / len(ys) for k in keep}
                m = {k: sum(g[k][y][1] for y in ys) / len(ys) for k in keep}
                tot = sum(n.values()); s = {k: n[k] / tot for k in keep}
                return s, m, tot
            s0, m0, n0 = endpoint(e0); s1, m1, n1 = endpoint(e1)
            agg0 = sum(s0[k] * m0[k] for k in keep); agg1 = sum(s1[k] * m1[k] for k in keep)
            within = sum(s0[k] * (m1[k] - m0[k]) for k in keep)
            between = sum(m0[k] * (s1[k] - s0[k]) for k in keep)
            cross = sum((s1[k] - s0[k]) * (m1[k] - m0[k]) for k in keep)
            pub0 = sum(num(t1[y]["mean KP EW"]) for y in e0) / len(e0); pub1 = sum(num(t1[y]["mean KP EW"]) for y in e1) / len(e1)
            emp0 = sum(num(t1[y]["Number of Employees"]) for y in e0) / len(e0)
            emp1 = sum(num(t1[y]["Number of Employees"]) for y in e1) / len(e1)
            gaps = []
            for y in e0 + e1:
                tot = sum(g[k][y][0] for k in keep); rec = sum(g[k][y][0] * g[k][y][1] for k in keep) / tot
                gaps.append(rec / num(t1[y]["mean KP EW"]) - 1)
            rel = {}
            if "1 to 9" in keep:
                rel = dict(vs_published=[m0["1 to 9"] / pub0, m1["1 to 9"] / pub1], vs_reconstructed=[m0["1 to 9"] / agg0, m1["1 to 9"] / agg1])
            out[label] = dict(kept=keep, dropped=list(dropped), dropped_emp_share_e0=1 - n0 / emp0, dropped_emp_share_e1=1 - n1 / emp1,
                              max_abs_recon_gap_by_year=max(abs(x) for x in gaps), reconstruction_pass=max(abs(x) for x in gaps) <= 0.05,
                              micro_relative_mean=rel,
                              agg0=agg0, agg1=agg1, change=agg1 - agg0, within=within, between=between, cross=cross,
                              published0=pub0, published1=pub1, recon_gap0=agg0 / pub0 - 1, recon_gap1=agg1 / pub1 - 1,
                              shares=dict(s0=s0, s1=s1), means=dict(m0=m0, m1=m1))
        return out
    ends = {"pre_1997_99_to_2005_07": ([1997, 1998, 1999], [2005, 2006, 2007]),
            "post_2005_07_to_2017_19": ([2005, 2006, 2007], [2017, 2018, 2019])}
    json.dump(shiftshare(table(wb["Table 7"]), "Industry", ends), open(OUT / "h3.json", "w"), indent=1)
    h4 = shiftshare(table(wb["Table 4"]), "Employment Band", ends)
    json.dump(h4, open(OUT / "h4.json", "w"), indent=1)
    print("control", "PASS" if control["passed"] else "FAIL", round(c, 4), round(maxdev, 4))
    for k, v in h1out.items():
        print("H1", k, v["classification"], "D=%.1f" % v["D"], {b: round(x, 3) for b, x in (v.get("S") or {}).items()},
              {b: round(x, 2) for b, x in (v.get("R") or {}).items()}, v.get("R_ci"))
    for k, v in h2.items():
        print("H2", k, "tail", v["lengthening_tail"], v["p50_p10"], "top", v["widening_top"], v["p90_p50"])


if __name__ == "__main__":
    main()
