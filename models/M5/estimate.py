"""M5 estimation, implementing models/M5/PREREG.md (frozen 2026-12-21).
python -I models/M5/estimate.py  -> models/M5/results/*.json"""
import csv, json, math, pathlib, random, collections
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw"
OUT = ROOT / "models/M5/results"; OUT.mkdir(parents=True, exist_ok=True)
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
SUCC = {"E06000028": "E06000058", "E06000029": "E06000058", "E07000048": "E06000059", "E07000049": "E06000059",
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
        cell[(lad, y, "Y1")] += num(r["participation"]) or 0
        cell[(lad, y, "Y3")] += num(r["achievements"]) or 0
    if s in ("CL", "AP") and ag in ("19-24", "25+"):
        cell[(lad, y, "Y2" if s == "CL" else "P1")] += num(r["participation"]) or 0

# ---- data checks -------------------------------------------------------------------------
checks = {}
for y in YEARS:
    tot = sum(v for (l, yy, k), v in cell.items() if yy == y and k == "Y1")
    checks[f"lad_sum_vs_national_{y}"] = {"lad_sum": tot, "national": nat.get(y), "ratio": tot / nat[y] if nat.get(y) else None}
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
# Deviation D1 (post-freeze, before any beta was read): the Isles of Scilly (E06000053) has zero 19+ apprenticeship
# participation in every year, so its log rate is undefined; it is dropped from the comparison set for all outcomes.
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
    rng = random.Random(seed); nT = len(use_T); perm, perm_pre = [], []
    Yc = Y[~m]; idx = list(range(len(C)))
    for _ in range(NPERM):
        pick = set(rng.sample(idx, nT)); mm = np.array([i in pick for i in idx])
        perm.append(twfe_did(Yc, mm)); e = event(Yc, mm); perm_pre.append((e["201617"] + e["201718"]) / 2)
    perm, perm_pre = np.array(perm), np.array(perm_pre)
    p = (1 + int((np.abs(perm) >= abs(b)).sum())) / (NPERM + 1)
    ppre = (1 + int((np.abs(perm_pre) >= abs(pre)).sum())) / (NPERM + 1)
    mde = float(np.quantile(np.abs(perm), 0.95))
    cls = "increase" if (b > 0 and p < 0.05) else "decrease" if (b < 0 and p < 0.05) else "not distinguishable from zero"
    return {"outcome": k, "n_treated": nT, "n_comparison": len(C), "beta": b, "pct": 100 * (math.exp(b) - 1),
            "p_perm": p, "mde_log": mde, "mde_pct": 100 * (math.exp(mde) - 1), "classification": cls,
            "event": ev, "pretrend_mean": pre, "pretrend_p": ppre,
            "treated_mean_log_rate": {y: float(Y[m][:, j].mean()) for j, y in enumerate(YEARS)},
            "comparison_mean_log_rate": {y: float(Y[~m][:, j].mean()) for j, y in enumerate(YEARS)}}

def run_lad(k):
    # E4: LAD level, LAD and year FE, cluster-robust SE by area; permutation reassigns whole comparison areas
    lads = sorted({l for (l, y) in lad_rows if all((l, yy) in lad_rows and popsrc.get((l, yy)) and cell.get((l, yy, k), 0) > 0
                                                    for yy in YEARS) and area_of(l) and area_of(l)[0] != "X" and area_of(l)[1] not in DROPPED})
    Y = np.array([[math.log(cell[(l, y, k)] * 1e5 / popsrc[(l, y)]) for y in YEARS] for l in lads])
    ar = [area_of(l)[1] for l in lads]; m = np.array([area_of(l)[0] == "T" for l in lads])
    b = twfe_did(Y, m)
    post = np.array([y in POST for y in YEARS]); D = np.outer(m, post).astype(float)
    dm = lambda M: M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()
    Yd, Dd = dm(Y), dm(D); e = Yd - b * Dd
    G = collections.defaultdict(float)
    for i, a in enumerate(ar): G[a] += float((Dd[i] * e[i]).sum())
    g = len(G); se = math.sqrt(sum(v * v for v in G.values()) * g / (g - 1)) / float((Dd * Dd).sum())
    rng = random.Random(SEED); carea = sorted({a for a, t in zip(ar, m) if not t}); perm = []
    Ym = Y[~m]; arc = [a for a, t in zip(ar, m) if not t]
    for _ in range(NPERM):
        pick = set(rng.sample(carea, len(T))); mm = np.array([a in pick for a in arc]); perm.append(twfe_did(Ym, mm))
    perm = np.array(perm); p = (1 + int((np.abs(perm) >= abs(b)).sum())) / (NPERM + 1)
    return {"outcome": k, "n_lads": len(lads), "n_treated_lads": int(m.sum()), "beta": b, "pct": 100 * (math.exp(b) - 1),
            "se_cluster_area": se, "p_perm_area": p}

res = {"checks": checks}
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
