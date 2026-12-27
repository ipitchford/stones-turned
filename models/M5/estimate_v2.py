"""M5 estimation v2: estimate.py (v1) revised after Sol's adversarial review (REVIEW_SOL.md).
Post-review changes (all disclosed in RESULTS.md, none alters the registered point estimates of E1):
  R1 (M1) permutation p relabels treatment over the full analysis sample; v1's controls-only placebo kept as a secondary figure
  R2 (M3) the 95th percentile of |beta_perm| is reported as a null quantile, not as an MDE
  R3 (O1) each pre-period lead gets its own permutation p as well as the registered mean-lead test
  R4 (O2) suppressed ('low') cells are counted and the Y2 estimate is bounded by filling them with 0 and with 4
  R5 (O3, N1) E4 aggregates predecessor LADs to 2021 successors (Christchurch corrected to BCP) before the balance rule
  R6 (O4) E4 clustered SE uses the CR1 correction g/(g-1)*(N-1)/(N-K)
  R7 (N2) the national-total check is reported with and without the outside-England/unknown pseudo-LAD
python -I models/M5/estimate_v2.py  -> models/M5/results_v2/*.json"""
import csv, json, math, pathlib, random, collections
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw"
OUT = ROOT / "models/M5/results_v2"; OUT.mkdir(parents=True, exist_ok=True)
CSV = RAW / "m5_probe/fes2122_detailed/fes_geog_detailed_2016-17_to_2021-22.csv"
YEARS = ["201617", "201718", "201819", "201920", "202021", "202122"]
POST = {"201920", "202021", "202122"}
SEED, NPERM = 20261221, 5000

def attrs(p):
    d = json.load(open(p)); return [f.get("attributes", f) for f in d["features"]]

# ---- areas -------------------------------------------------------------------------------
WAVE1 = {"E47000001": "Greater Manchester", "E47000004": "Liverpool City Region", "E47000006": "Tees Valley",
         "E47000007": "West Midlands", "E47000008": "Cambridgeshire and Peterborough", "E47000009": "West of England"}
LATER = {"E47000002", "E47000003", "E47000011"}          # South Yorkshire, West Yorkshire, North of Tyne
cauth = {a["LAD23CD"]: a["CAUTH23CD"] for a in attrs(RAW / "ons_lookup_lad23_cauth23/lookup.json")}
utla = {a["LTLA21CD"]: (a["UTLA21CD"], a["UTLA21NM"]) for a in attrs(RAW / "ons_lookup_lad21_utla21/lookup.json")}
# LADs abolished before 2021 -> successor LAD21 code
SUCC = {"E06000028": "E06000058", "E06000029": "E06000058", "E07000048": "E06000058", "E07000049": "E06000059",
        "E07000050": "E06000059", "E07000051": "E06000059", "E07000052": "E06000059", "E07000053": "E06000059",
        "E07000004": "E06000060", "E07000005": "E06000060", "E07000006": "E06000060", "E07000007": "E06000060",
        "E07000150": "E06000061", "E07000152": "E06000061", "E07000153": "E06000061", "E07000156": "E06000061",
        "E07000151": "E06000062", "E07000154": "E06000062", "E07000155": "E06000062",
        "E07000201": "E07000245", "E07000204": "E07000245", "E07000205": "E07000244", "E07000206": "E07000244",
        "E07000190": "E07000246", "E07000191": "E07000246"}
MERGE = {"E06000058": "DORSET+BCP", "E06000059": "DORSET+BCP", "E06000061": "NORTHANTS", "E06000062": "NORTHANTS"}

def area_of(lad):
    l21 = SUCC.get(lad, lad)
    if l21.startswith("E09"): return ("T", "Greater London")
    ca = cauth.get(l21)
    if ca in WAVE1: return ("T", WAVE1[ca])
    if ca in LATER: return ("X", ca)
    if l21 in MERGE: return ("C", MERGE[l21])
    u = utla.get(l21)
    return ("C", u[0]) if u else None

# ---- read --------------------------------------------------------------------------------
num = lambda s: float(s) if s not in ("z", "x", "c", "", ":", "low") else None
LOWFILL = float(__import__("os").environ.get("M5_LOWFILL", "0"))
suppressed = collections.Counter()
def cnt(s, key):
    if s == "low": suppressed[key] += 1; return LOWFILL
    return num(s) or 0
cell = collections.defaultdict(float)        # (lad, year, key) -> value
nat = {}
STREAM = {"Education and training: Total": "ET", "Community learning: Total": "CL", "Apprenticeships: Total": "AP",
          "Further education and skills: Total": "FES"}
lad_rows = collections.Counter(); popsrc = {}
for r in csv.DictReader(open(CSV, encoding="utf-8-sig")):
    s = STREAM.get(r["level_or_type"]); y = r["time_period"]
    if not s or y not in YEARS: continue
    if r["geographic_level"] == "National" and s == "ET" and r["age_group"] == "Total":
        nat[y] = num(r["participation"])
    if r["geographic_level"] != "Local authority district": continue
    lad, ag = r["lad_code"], r["age_group"]
    if s == "FES" and ag == "Total":
        p, rt = num(r["participation"]), num(r["participation_rate_per_100000_population"])
        if p and rt: popsrc[(lad, y)] = p * 100000 / rt
    if s == "ET" and ag == "Total":
        lad_rows[(lad, y)] += 1
        cell[(lad, y, "Y1")] += cnt(r["participation"], "Y1")
        cell[(lad, y, "Y3")] += cnt(r["achievements"], "Y3")
    if s in ("CL", "AP") and ag in ("19-24", "25+"):
        k = "Y2" if s == "CL" else "P1"; cell[(lad, y, k)] += cnt(r["participation"], k)

# ---- data checks -------------------------------------------------------------------------
checks = {}
for y in YEARS:
    tot = sum(v for (l, yy, k), v in cell.items() if yy == y and k == "Y1")
    totx = sum(v for (l, yy, k), v in cell.items() if yy == y and k == "Y1" and l != "z")
    checks[f"lad_sum_vs_national_{y}"] = {"lad_sum": tot, "national": nat.get(y), "ratio": tot / nat[y] if nat.get(y) else None,
                                          "lad_sum_excl_unknown": totx, "ratio_excl_unknown": totx / nat[y] if nat.get(y) else None}
mapped = [k for k in lad_rows if area_of(k[0]) is not None]
checks["lad_year_rows"] = len(lad_rows); checks["mapped_share"] = len(mapped) / len(lad_rows)
checks["unmapped"] = sorted({k[0] for k in lad_rows if area_of(k[0]) is None})
checks["no_population"] = sorted({f"{l}:{y}" for (l, y) in lad_rows if (l, y) not in popsrc})

# ---- area panel --------------------------------------------------------------------------
A = collections.defaultdict(lambda: collections.defaultdict(float)); group = {}
for (lad, y) in lad_rows:
    a = area_of(lad)
    if a is None or a[0] == "X": continue
    group[a[1]] = a[0]
    A[(a[1], y)]["pop"] += popsrc.get((lad, y), 0)
    for k in ("Y1", "Y2", "Y3", "P1"): A[(a[1], y)][k] += cell.get((lad, y, k), 0)
# Deviation D1 (post-freeze, before any beta was read): the Isles of Scilly's (E06000053) 19+ apprenticeship counts are
# suppressed ('low', under 5) or absent in every year, so its log rate cannot be formed; dropped for all outcomes.
DROPPED = ["E06000053"]
areas = sorted(a for a in group if a not in DROPPED); T = sorted(a for a in areas if group[a] == "T"); C = sorted(a for a in areas if group[a] == "C")
incomplete = [a for a in areas if any((a, y) not in A or A[(a, y)]["pop"] <= 0 for y in YEARS)]
checks["dropped_areas_D1"] = DROPPED; checks["areas_treated"] = T; checks["n_comparison"] = len(C); checks["incomplete_areas"] = incomplete
checks["pass"] = (all(abs(c["ratio"] - 1) <= 0.05 for k, c in checks.items() if k.startswith("lad_sum") and c["ratio"])
                  and checks["mapped_share"] >= 0.95 and not incomplete)

def panel(k, use):
    Y = np.array([[math.log(A[(a, y)][k] * 1e5 / A[(a, y)]["pop"]) for y in YEARS] for a in use])
    return Y

def twfe_did(Y, treated_mask, post=np.array([y in POST for y in YEARS])):
    # two-way within transformation for a balanced panel; regress on D
    D = np.outer(treated_mask, post).astype(float)
    dm = lambda M: M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()
    Yd, Dd = dm(Y), dm(D)
    return float((Yd * Dd).sum() / (Dd * Dd).sum())

def event(Y, treated_mask):
    out = {}
    for j, y in enumerate(YEARS):
        if y == "201819": continue
        t = Y[treated_mask].mean(0) - Y[~treated_mask].mean(0)
        out[y] = float((t[j] - t[YEARS.index("201819")]) - 0)  # with area+year FE and one treated-year dummy per year,
    return out                                                   # OLS equals this difference-of-differences vs 2018/19

def run(k, drop_london=False, seed=SEED):
    use_T = [a for a in T if not (drop_london and a == "Greater London")]
    use = use_T + C; Y = panel(k, use); m = np.array([a in use_T for a in use])
    b = twfe_did(Y, m); ev = event(Y, m); pre = (ev["201617"] + ev["201718"]) / 2
    rng = random.Random(seed); nT = len(use_T); perm, perm_pre, leads = [], [], {"201617": [], "201718": []}
    idx = list(range(len(use)))
    for _ in range(NPERM):                      # R1: relabel nT of all units in the fitted sample
        pick = set(rng.sample(idx, nT)); mm = np.array([i in pick for i in idx])
        perm.append(twfe_did(Y, mm)); e = event(Y, mm); perm_pre.append((e["201617"] + e["201718"]) / 2)
        for j in leads: leads[j].append(e[j])
    perm, perm_pre = np.array(perm), np.array(perm_pre)
    p = (1 + int((np.abs(perm) >= abs(b)).sum())) / (NPERM + 1)
    ppre = (1 + int((np.abs(perm_pre) >= abs(pre)).sum())) / (NPERM + 1)
    plead = {j: (1 + int((np.abs(np.array(v)) >= abs(ev[j])).sum())) / (NPERM + 1) for j, v in leads.items()}
    rng = random.Random(seed); Yc = Y[~m]; cidx = list(range(len(C))); pc = []
    for _ in range(NPERM):                      # v1 controls-only placebo, kept as a secondary figure
        pick = set(rng.sample(cidx, nT)); pc.append(twfe_did(Yc, np.array([i in pick for i in cidx])))
    p_ctrl = (1 + int((np.abs(np.array(pc)) >= abs(b)).sum())) / (NPERM + 1)
    q95 = float(np.quantile(np.abs(perm), 0.95))
    cls = "increase" if (b > 0 and p < 0.05) else "decrease" if (b < 0 and p < 0.05) else "not distinguishable from zero"
    return {"outcome": k, "n_treated": nT, "n_comparison": len(C), "beta": b, "pct": 100 * (math.exp(b) - 1),
            "p_perm": p, "p_placebo_controls_only": p_ctrl, "null_q95_abs_beta": q95,
            "null_q95_pct_low": 100 * (math.exp(-q95) - 1), "null_q95_pct_high": 100 * (math.exp(q95) - 1), "classification": cls,
            "event": ev, "pretrend_mean": pre, "pretrend_p": ppre, "lead_p": plead,
            "treated_mean_log_rate": {y: float(Y[m][:, j].mean()) for j, y in enumerate(YEARS)},
            "comparison_mean_log_rate": {y: float(Y[~m][:, j].mean()) for j, y in enumerate(YEARS)}}

def run_lad(k):
    # E4: LAD level, LAD and year FE, cluster-robust SE by area; permutation reassigns whole comparison areas
    S = collections.defaultdict(float); Pp = collections.defaultdict(float); seen = set()
    for (l, y) in lad_rows:                     # R5: aggregate predecessors to 2021 successor LADs
        a = area_of(l)
        if not a or a[0] == "X" or a[1] in DROPPED: continue
        s2 = SUCC.get(l, l); seen.add(s2); S[(s2, y)] += cell.get((l, y, k), 0); Pp[(s2, y)] += popsrc.get((l, y), 0)
    lads = sorted(l for l in seen if all(S[(l, y)] > 0 and Pp[(l, y)] > 0 for y in YEARS))
    attr = sorted(l for l in seen if l not in lads)
    Y = np.array([[math.log(S[(l, y)] * 1e5 / Pp[(l, y)]) for y in YEARS] for l in lads])
    ar = [area_of(l)[1] for l in lads]; m = np.array([area_of(l)[0] == "T" for l in lads])
    b = twfe_did(Y, m)
    post = np.array([y in POST for y in YEARS]); D = np.outer(m, post).astype(float)
    dm = lambda M: M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()
    Yd, Dd = dm(Y), dm(D); e = Yd - b * Dd
    G = collections.defaultdict(float)
    for i, a in enumerate(ar): G[a] += float((Dd[i] * e[i]).sum())
    g = len(G); N = Y.size; K = len(lads) + len(YEARS) - 1 + 1
    se = math.sqrt(sum(v * v for v in G.values()) * g / (g - 1) * (N - 1) / (N - K)) / float((Dd * Dd).sum())   # R6: CR1
    rng = random.Random(SEED); allarea = sorted(set(ar)); perm = []
    for _ in range(NPERM):                      # R1: relabel whole areas over all clusters
        pick = set(rng.sample(allarea, len(T))); mm = np.array([a in pick for a in ar]); perm.append(twfe_did(Y, mm))
    perm = np.array(perm); p = (1 + int((np.abs(perm) >= abs(b)).sum())) / (NPERM + 1)
    return {"outcome": k, "n_lads": len(lads), "n_treated_lads": int(m.sum()), "beta": b, "pct": 100 * (math.exp(b) - 1),
            "n_clusters": g, "se_cluster_area_cr1": se, "p_perm_area": p, "dropped_unbalanced": attr}

res = {"checks": checks}
checks["suppressed_low_cells"] = dict(suppressed); checks["lowfill"] = LOWFILL
if checks["pass"]:
    res["E1"] = {k: run(k) for k in ("Y1", "Y2", "Y3", "P1")}
    res["E3_no_london"] = {k: run(k, drop_london=True) for k in ("Y1", "Y2", "Y3", "P1")}
    res["E4_lad"] = {k: run_lad(k) for k in ("Y1", "Y2", "Y3", "P1")}
    res["flags"] = {"placebo_confounded": res["E1"]["P1"]["p_perm"] < 0.05,
                    "pretrends_Y1": res["E1"]["Y1"]["pretrend_p"] < 0.10}
for name, obj in res.items():
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")
print(json.dumps({"checks_pass": checks["pass"], "mapped_share": checks["mapped_share"], "incomplete": incomplete,
                  "unmapped": checks["unmapped"][:10], "ratios": {k[-6:]: round(v["ratio"], 4) for k, v in checks.items()
                  if k.startswith("lad_sum") and v["ratio"]}}, indent=1))
