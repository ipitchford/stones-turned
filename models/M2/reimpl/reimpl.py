"""Independent re-implementation of M2 (PREREG.md incl. Amendments 1-2).

Written from PREREG.md and the raw data only. Run:
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 -I reimpl.py
"""
import json, os, re, sys
import numpy as np, pandas as pd
import statsmodels.api as sm

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, os.path.join(ROOT, "models", "M2"))
import ods  # noqa: E402

PROBE = os.path.join(RAW, "m2_probe")
NOMIS = os.path.join(RAW, "nomis_popest_m2")
CUT1 = {1: 93.5, 2: 100.5}
CUT2 = {1: 201.5, 2: 198.5}


def rule_cat(rank, rnd):
    if rnd == 1:
        return 1 if rank <= 93 else (2 if rank <= 201 else 3)
    return 1 if rank <= 100 else (2 if rank <= 198 else 3)


def norm(s):
    s = str(s).lower().replace("&", "and").replace("’", "'")
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# ---------------------------------------------------------------- index
def load_index(rnd):
    f, sh = (("luf_r1_prioritisation_model.xlsx", "England_index-categories") if rnd == 1
             else ("luf_r2_prioritisation_model_v02.xlsx", "England_index-categories_R2"))
    d = pd.read_excel(os.path.join(PROBE, f), sheet_name=sh, header=None)
    d = d[d[0].astype(str).str.startswith("E")].iloc[:, :5]
    d.columns = ["code", "name", "score", "rank", "sheet_cat"]
    d["name"] = d["name"].astype(str).str.strip()
    d["rank"] = d["rank"].astype(int)
    d["sheet_cat"] = d["sheet_cat"].astype(int)
    d["round"] = rnd
    d["rule_cat"] = [rule_cat(r, rnd) for r in d["rank"]]
    pub = pd.read_excel(os.path.join(PROBE, f"luf_r{rnd}_priority_category.xlsx"), header=None).iloc[1:]
    pub.columns = ["country", "name", "pub_cat"]
    pub = pub[pub.country == "England"]
    pmap = {norm(n): int(c) for n, c in zip(pub.name, pub.pub_cat)}
    d["pub_cat"] = [pmap.get(norm(n), np.nan) for n in d["name"]]
    return d.reset_index(drop=True)


# ---------------------------------------------------------------- population
def load_pop(idx, rnd):
    mye = pd.read_csv(os.path.join(NOMIS, "pop_TYPE434_2020.csv" if rnd == 1 else "pop_TYPE432_2021.csv"))
    mye = dict(zip(mye.GEOGRAPHY_CODE, mye.OBS_VALUE))
    c21 = pd.read_csv(os.path.join(NOMIS, "census2021_TYPE154.csv"))
    c21 = c21[c21.C2021_RESTYPE_3_NAME.str.startswith("Total")]
    c21 = dict(zip(c21.GEOGRAPHY_CODE, c21.OBS_VALUE))
    c11 = pd.read_csv(os.path.join(NOMIS, "census2011_TYPE464.csv"))
    c11 = dict(zip(c11.GEOGRAPHY_CODE, c11.OBS_VALUE))
    north = ["E07000150", "E07000152", "E07000153", "E07000156"]
    west = ["E07000151", "E07000154", "E07000155"]
    pops, srcs = [], []
    for code in idx.code:
        v = mye.get(code, np.nan)
        if pd.notna(v):
            pops.append(float(v)); srcs.append("mye"); continue
        if code in c21:
            pops.append(float(c21[code])); srcs.append("census2021"); continue
        grp, succ = ((north, "E06000061") if code in north else (west, "E06000062") if code in west else (None, None))
        if grp:
            pops.append(c11[code] / sum(c11[g] for g in grp) * c21[succ]); srcs.append("census2011_share_x_c2021")
            continue
        pops.append(np.nan); srcs.append("missing")
    idx["pop"] = pops; idx["pop_source"] = srcs
    return idx


# ---------------------------------------------------------------- county membership
def county_members(rnd):
    y = "20" if rnd == 1 else "21"
    j = json.load(open(os.path.join(RAW, f"ons_lookup_lad{y}_utla{y}", "lookup.json")))
    df = pd.DataFrame([f["attributes"] for f in j["features"]])
    df.columns = ["lad", "ladnm", "utla", "utlanm", "fid"]
    return {k: list(v.lad) for k, v in df.groupby("utlanm")}


CA = {  # constituent councils (by index name)
    "Liverpool City Region": ["Halton", "Knowsley", "Liverpool", "St. Helens", "Sefton", "Wirral"],
    "Cambridgeshire and Peterborough Combined Authority": ["Cambridge", "East Cambridgeshire", "Fenland",
                                                           "Huntingdonshire", "South Cambridgeshire", "Peterborough"],
    "North East Combined Authority": ["County Durham", "Gateshead", "South Tyneside", "Sunderland"],
    "Tees Valley Combined Authority": ["Darlington", "Hartlepool", "Middlesbrough", "Redcar and Cleveland",
                                       "Stockton-on-Tees"],
    "West Yorkshire Combined Authority": ["Bradford", "Calderdale", "Kirklees", "Leeds", "Wakefield"],
}

# Place-specific (Amendment 1) attribution for upper-tier / CA / GLA bids: bid key -> index names.
# None = no identifiable place; keep primary rule.
PLACE = {
    (1, "Derbyshire"): ["Derby", "South Derbyshire"],          # South Derby Growth Zone & Infinity Garden Village
    (1, "East Sussex"): ["Lewes", "Wealden"],                   # Exceat Bridge (Wealden) serving Seaford (Lewes)
    (1, "Gloucestershire"): ["Gloucester"],                     # Gloucester Docks
    (1, "Lincolnshire"): None,                                  # A16 corridor - no named place
    (1, "Somerset"): ["Sedgemoor"],                             # Bridgwater Northern Corridor
    (1, "Liverpool City Region"): None,                         # region-wide transport
    (2, "Cambridgeshire and Peterborough Combined Authority"): ["Peterborough"],
    (2, "Cumbria County Council"): ["Allerdale", "Copeland"],   # "Energy Coast" = West Cumbria
    (2, "Devon County Council"): ["East Devon"],                # Exmouth
    (2, "Greater London Authority"): ["Barnet", "Waltham Forest"],  # Colindale, Leyton
    (2, "Kent County Council"): ["Dover"],
    (2, "Lancashire County Council"): ["Burnley", "Hyndburn", "Pendle", "Rossendale", "Ribble Valley"],  # East Lancs
    (2, "Norfolk County Council"): ["King's Lynn and West Norfolk"],
    (2, "North East Combined Authority"): None,                 # "the North East"
    (2, "Staffordshire County Council"): None,                  # "Mid-Staffordshire" - not a council area
    (2, "Tees Valley Combined Authority"): None,                # whole Tees Valley
    (2, "West Yorkshire Combined Authority"): None,             # whole West Yorkshire
    (2, "Rutland County Council"): ["Rutland", "Melton"],       # "Rutland and Melton" (single applicant)
}

R2_STRIP = [r"^london borough of ", r"^the borough council of ", r"^the district council of ", r"^borough of ",
            r"^city of ", r"^city and county of "]
R2_SUFFIX = [" metropolitan borough council", " borough council", " district council", " city council",
             " county council", " council"]
R2_MANUAL = {"bcp council": "Bournemouth, Christchurch and Poole", "borough of broxbourne council": "Broxbourne",
             "bristol city council": "Bristol, City of", "city of lincoln council": "Lincoln",
             "borough of telford and wrekin": "Telford and Wrekin", "st helens borough council": "St. Helens",
             "north lincolnshire borough council": "North Lincolnshire", "herefordshire council": "Herefordshire, County of",
             "cornwall council": "Cornwall", "northumberland county council": "Northumberland",
             "rutland county council": "Rutland", "shropshire council": "Shropshire", "dorset council": "Dorset",
             "trafford borough council": "Trafford", "kirklees council": "Kirklees", "wigan council": "Wigan"}


def build_bids(idx1, idx2):
    names = {1: {norm(n): n for n in idx1.name}, 2: {norm(n): n for n in idx2.name}}
    rows = []
    # Round 1
    r1 = ods.read(os.path.join(PROBE, "luf_r1_successful_bids.ods"))
    cat1 = pd.read_excel(os.path.join(PROBE, "luf_r1_priority_category.xlsx"), header=None).iloc[1:]
    country = {norm(n): c for c, n in zip(cat1[0], cat1[1])}
    for r in r1[1:]:
        la, rec, bid, val = r[1].strip(), r[2].strip(), r[3].strip(), float(r[4])
        # England = an English index/category-list name, or an English county / combined authority
        ctry = country.get(norm(la))
        if ctry is None:
            ctry = "England" if ((1, la) in PLACE or la in CA) else "non-England (NI or Wales)"  # remaining: NI councils, Rhondda Cynon Taf
        rows.append(dict(round=1, applicant=la, recipient=rec, bid=bid, value=val, country=ctry))
    # Round 2
    r2 = ods.read(os.path.join(PROBE, "luf_r2_successful_bids.ods"))
    for r in r2[1:]:
        if len(r) < 5:
            continue
        rows.append(dict(round=2, applicant=r[1].strip(), recipient="", bid=r[2].strip(), value=float(r[4]),
                         country=r[3].strip()))
    b = pd.DataFrame(rows)
    b["large_star"] = b.applicant.str.endswith("*")
    b["applicant_clean"] = b.applicant.str.rstrip("*").str.strip()

    cm = {1: county_members(1), 2: county_members(2)}
    out = []
    for _, x in b.iterrows():
        rnd = x["round"]; a = x.applicant_clean
        rec = dict(x)
        if x.country != "England":
            rec.update(kind="dropped_non_england", primary="", place=""); out.append(rec); continue
        # resolve to index names
        nm = names[rnd]
        if rnd == 1:
            key = a
        else:
            key = a
        ckey = a.replace(" County Council", "").replace(" Combined Authority", " Combined Authority")
        members, kind = None, None
        if (rnd, a) in PLACE or a in CA or a == "Greater London Authority":
            if a in CA:
                members, kind = CA[a], "combined_authority"
            elif a == "Greater London Authority":
                members = [n for n, c in zip((idx1 if rnd == 1 else idx2).name, (idx1 if rnd == 1 else idx2).code)
                           if c.startswith("E09")]
                kind = "gla"
            elif a == "Rutland County Council":
                members, kind = ["Rutland"], "single"
            else:
                cty = a.replace(" County Council", "")
                codes = cm[rnd][cty]
                ix = idx1 if rnd == 1 else idx2
                members = list(ix.set_index("code").loc[codes, "name"])
                kind = "county"
        else:
            if rnd == 1:
                n = nm.get(norm(a))
            else:
                n = R2_MANUAL.get(norm(a))
                if n is None:
                    s = norm(a)
                    for p in R2_STRIP:
                        s = re.sub(p, "", s)
                    for suf in R2_SUFFIX:
                        if s.endswith(suf):
                            s = s[: -len(suf)]; break
                    n = nm.get(s)
            if n is None:
                rec.update(kind="unmatched", primary="", place=""); out.append(rec); continue
            members, kind = [n], "single"
        for m in members:
            assert m in nm.values(), (rnd, a, m)
        pl = PLACE.get((rnd, a), "absent")
        place = members if (pl is None or pl == "absent") else pl
        for m in place:
            assert m in nm.values(), (rnd, a, m)
        rec.update(kind=kind, primary="|".join(members), place="|".join(place),
                   place_rule=("place_specific" if pl not in (None, "absent") else "primary_rule"))
        out.append(rec)
    return pd.DataFrame(out)


def attribute(idx, bids, rnd, col, single_only=False):
    """Return Y1 (0/1) and £ attributed per council."""
    pop = dict(zip(idx.name, idx["pop"]))
    money = {n: 0.0 for n in idx.name}; won = {n: 0 for n in idx.name}; nb = {n: 0.0 for n in idx.name}
    for _, x in bids[(bids["round"] == rnd) & bids[col].astype(bool)].iterrows():
        if single_only and x.kind != "single":
            continue
        mem = x[col].split("|")
        tot = sum(pop[m] for m in mem)
        for m in mem:
            money[m] += x.value * pop[m] / tot; won[m] = 1; nb[m] += pop[m] / tot
    return won, money, nb


def build_panel():
    idx1 = load_pop(load_index(1), 1); idx2 = load_pop(load_index(2), 2)
    bids = build_bids(idx1, idx2)
    panels = []
    for rnd, idx in ((1, idx1), (2, idx2)):
        w, m, nb = attribute(idx, bids, rnd, "primary")
        wp, mp, nbp = attribute(idx, bids, rnd, "place")
        ws, ms, _ = attribute(idx, bids, rnd, "primary", single_only=True)
        idx = idx.copy()
        idx["Y1"] = idx.name.map(w); idx["award_gbp"] = idx.name.map(m); idx["n_awards_frac"] = idx.name.map(nb)
        idx["Y1p"] = idx.name.map(wp); idx["award_gbp_p"] = idx.name.map(mp); idx["n_awards_frac_p"] = idx.name.map(nbp)
        idx["Y1s"] = idx.name.map(ws); idx["award_gbp_s"] = idx.name.map(ms)
        idx["Y2"] = idx.award_gbp / idx["pop"]; idx["Y2p"] = idx.award_gbp_p / idx["pop"]
        idx["Y2s"] = idx.award_gbp_s / idx["pop"]
        panels.append(idx)
    p = pd.concat(panels, ignore_index=True)
    p["district"] = p.code.str.startswith("E07").astype(int)
    p["logpop"] = np.log(p["pop"])
    p["need"] = -p["rank"] / 100.0  # +1 = 100 ranks towards greater need
    p["cat1_actual"] = (p.pub_cat == 1).astype(int)
    p["cat12_actual"] = (p.pub_cat <= 2).astype(int)
    return p, bids, idx1, idx2


# ---------------------------------------------------------------- estimation helpers
def ci(b, se):
    return [b - 1.959963984540054 * se, b + 1.959963984540054 * se]


def ols(y, X, w=None, cluster=None):
    mod = sm.WLS(y, X, weights=w) if w is not None else sm.OLS(y, X)
    if cluster is None:
        return mod.fit(cov_type="HC2")
    return mod.fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(cluster)[0]})


def tsls(y, D, Xexog, Z, w, cluster):
    """2SLS with one endogenous D and one excluded instrument Z; weighted; CR1 sandwich (singleton clusters -> HC1)."""
    y = np.asarray(y, float); w = np.asarray(w, float)
    X = np.column_stack([np.asarray(D, float), np.asarray(Xexog, float)])
    Zm = np.column_stack([np.asarray(Z, float), np.asarray(Xexog, float)])
    sw = np.sqrt(w)
    Xw, Zw, yw = X * sw[:, None], Zm * sw[:, None], y * sw
    PZ = Zw @ np.linalg.pinv(Zw.T @ Zw) @ Zw.T
    Xh = PZ @ Xw
    A = np.linalg.inv(Xh.T @ Xw)
    beta = A @ (Xh.T @ yw)
    u = yw - Xw @ beta
    g = pd.factorize(np.asarray(cluster))[0]
    G = g.max() + 1; n, k = X.shape
    meat = np.zeros((k, k))
    for c in range(G):
        s = (Xh[g == c] * u[g == c, None]).sum(0)
        meat += np.outer(s, s)
    V = A @ meat @ A.T * (G / (G - 1)) * ((n - 1) / (n - k))
    return beta[0], float(np.sqrt(V[0, 0])), int(n)


def res(fit, name):
    b = float(fit.params[name]); se = float(fit.bse[name])
    return dict(est=b, se=se, ci=ci(b, se), n=int(fit.nobs))


OUT = ["Y1", "Y2", "Y1p", "Y2p"]


def h1(p):
    R = {}
    for y in OUT:
        for lab, d in (("R1", p[p["round"] == 1]), ("R2", p[p["round"] == 2]), ("pooled", p)):
            X = sm.add_constant(d[["need"]])
            if lab == "pooled":
                R[f"{y}|{lab}|noFE"] = res(ols(d[y], X, cluster=d.code), "need")
                X = X.assign(r2=(d["round"] == 2).astype(int))
                R[f"{y}|{lab}|roundFE"] = res(ols(d[y], X, cluster=d.code), "need")
            else:
                R[f"{y}|{lab}"] = res(ols(d[y], X), "need")
    means = {}
    for y in OUT:
        for rnd in (1, 2):
            d = p[p["round"] == rnd]
            means[f"{y}|R{rnd}"] = {int(k): float(v) for k, v in d.groupby("pub_cat")[y].mean().items()}
            means[f"{y}|R{rnd}|rule"] = {int(k): float(v) for k, v in d.groupby("rule_cat")[y].mean().items()}
    return R, means


def rd(p, y, rnd, h, boundary=1):
    cuts = CUT1 if boundary == 1 else CUT2
    d = p if rnd == "pooled" else p[p["round"] == rnd]
    d = d.copy()
    d["r"] = d["rank"] - d["round"].map(cuts)
    d = d[d.r.abs() < h]
    d["w"] = 1 - d.r.abs() / h
    d["Z"] = (d.r < 0).astype(int)
    d["Dact"] = d["cat1_actual"] if boundary == 1 else d["cat12_actual"]
    d["rZ"] = d.r * d.Z
    ex = ["r", "rZ"] + (["r2"] if rnd == "pooled" else [])
    d["r2"] = (d["round"] == 2).astype(int)
    X = sm.add_constant(d[["Z"] + ex])
    cl = d.code if rnd == "pooled" else None
    rf = res(ols(d[y], X, w=d.w, cluster=cl), "Z")
    fs = res(ols(d.Dact, X, w=d.w, cluster=cl), "Z")
    Xex = sm.add_constant(d[ex]).values
    b, se, n = tsls(d[y], d.Dact, Xex, d.Z, d.w, d.code)
    out = dict(reduced_form=rf, first_stage=fs, late=dict(est=b, se=se, ci=ci(b, se), n=n),
               n_left=int((d.Z == 1).sum()), n_right=int((d.Z == 0).sum()),
               n_noncompliers=int((d.Z != d.Dact).sum()))
    out["sharp"] = bool((d.Z == d.Dact).all())
    return out


def h2(p):
    R = {}
    for boundary in (1, 2):
        for y in OUT:
            for rnd in (1, 2, "pooled"):
                for h in (50, 30, 75):
                    R[f"b{boundary}|{y}|{'R%s' % rnd if rnd != 'pooled' else 'pooled'}|bw{h}"] = rd(p, y, rnd, h, boundary)
    return R


def h3(p):
    R = {}
    specs = [("Y1", "Y1"), ("Y2", "Y2"), ("Y1p", "Y1p"), ("Y2p", "Y2p"),
             ("Y1_singlecouncil", "Y1s"), ("Y2_singlecouncil", "Y2s")]
    for lab, y in specs:
        for rl, d in (("R1", p[p["round"] == 1]), ("R2", p[p["round"] == 2]), ("pooled", p)):
            X = d[["district", "logpop", "need"]].copy()
            if rl == "pooled":
                X["r2"] = (d["round"] == 2).astype(int)
            X = sm.add_constant(X)
            f = ols(d[y], X, cluster=d.code if rl == "pooled" else None)
            R[f"{lab}|{rl}"] = {"district": res(f, "district"), "logpop": res(f, "logpop"), "need": res(f, "need")}
    return R


def h4(p, bids):
    R = {}
    for rnd in (1, 2):
        d = p[p["round"] == rnd]
        tot_pop = d["pop"].sum()
        for catcol in ("pub_cat", "rule_cat"):
            for sfx, mcol, ncol, ycol in (("", "award_gbp", "n_awards_frac", "Y1"),
                                          ("_p", "award_gbp_p", "n_awards_frac_p", "Y1p")):
                g = d.groupby(catcol)
                R[f"R{rnd}|{catcol}{sfx}"] = {
                    int(c): dict(pop_share=float(gg["pop"].sum() / tot_pop),
                                 money_share=float(gg[mcol].sum() / d[mcol].sum()),
                                 award_share=float(gg[ncol].sum() / d[ncol].sum()),
                                 winner_share=float(gg[ycol].sum() / d[ycol].sum()),
                                 money_gbp=float(gg[mcol].sum()), n_councils=int(len(gg)))
                    for c, gg in g}
    return R


def main():
    p, bids, idx1, idx2 = build_panel()
    # validation
    val = {}
    for rnd, idx in ((1, idx1), (2, idx2)):
        val[f"R{rnd}"] = dict(n=len(idx), pub_missing=int(idx.pub_cat.isna().sum()),
                              pub_eq_rule=int((idx.pub_cat == idx.rule_cat).sum()),
                              sheet_eq_rule=int((idx.sheet_cat == idx.rule_cat).sum()),
                              pub_eq_sheet=int((idx.pub_cat == idx.sheet_cat).sum()),
                              crosstab_pub_vs_rule={f"{a}->{b}": int(n) for (a, b), n in
                                                    idx.groupby(["rule_cat", "pub_cat"]).size().items()})
    m = idx2.merge(idx1[["code", "rule_cat"]].rename(columns={"rule_cat": "r1cat"}), on="code", how="inner")
    hh = np.minimum(m.r1cat, m.rule_cat)
    val["R2_hold_harmless"] = dict(matched=len(m), pub_eq_min=int((m.pub_cat == hh).sum()),
                                   pub_eq_rule=int((m.pub_cat == m.rule_cat).sum()))
    # award-list names absent from the index (Amendment 1.3)
    eng = bids[bids.country == "England"]
    counts = {f"R{r}": {k: int(v) for k, v in eng[eng["round"] == r].kind.value_counts().items()} for r in (1, 2)}
    counts.update({f"R{r}_dropped_non_england": int(((bids["round"] == r) & (bids.country != "England")).sum())
                   for r in (1, 2)})
    counts.update({f"R{r}_place_specific": int(((eng["round"] == r) & (eng.place_rule == "place_specific")).sum())
                   for r in (1, 2)})
    counts.update({f"R{r}_value_gbp": float(eng[eng["round"] == r].value.sum()) for r in (1, 2)})
    counts["R2_large_star_england"] = int((eng["round"] == 2).sum() and eng[(eng["round"] == 2)].large_star.sum())
    popsrc = {f"R{r}": {k: int(v) for k, v in p[p["round"] == r].pop_source.value_counts().items()} for r in (1, 2)}
    winners = {f"R{r}": {y: int(p[p["round"] == r][y].sum()) for y in ("Y1", "Y1p", "Y1s")} for r in (1, 2)}

    H1, means = h1(p)
    out = dict(validation=val, bid_counts=counts, pop_sources=popsrc, winners=winners,
               H1=H1, H1_means_by_category=means, H2=h2(p), H3=h3(p), H4=h4(p, bids))
    p.to_csv(os.path.join(HERE, "panel_reimpl.csv"), index=False)
    bids.to_csv(os.path.join(HERE, "attribution_reimpl.csv"), index=False)
    json.dump(out, open(os.path.join(HERE, "results_reimpl.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: o[k] for k in ("validation", "bid_counts", "pop_sources", "winners")}, indent=1))
