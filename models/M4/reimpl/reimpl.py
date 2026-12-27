"""Independent re-implementation of M4 (models/M4/PREREG.md).

Written from the pre-registration and the raw data only. Run with:
  OMP_NUM_THREADS=1 python3 -I models/M4/reimpl/reimpl.py
Outputs models/M4/reimpl/results_reimpl.json.
"""
import csv
import collections
import datetime as dt
import hashlib
import io
import json
import math
import os
import re
import sys

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RAW = os.path.join(REPO, "data", "raw", "m4_probe")
SEED = 20261221
NBOOT = 2000
CENSOR = dt.date(2026, 12, 21)
YEAR_DAYS = 365.25

OUT = {"meta": {"seed": SEED, "n_boot": NBOOT, "censor_date": CENSOR.isoformat(),
                "python": sys.version.split()[0], "numpy": np.__version__}}


# ---------------------------------------------------------------- hashes
def verify_hashes():
    bad, ok = [], 0
    with open(os.path.join(RAW, "SHA256SUMS.txt")) as fh:
        for line in fh:
            if not line.strip():
                continue
            h, p = line.split(None, 1)
            p = p.strip()
            got = hashlib.sha256(open(os.path.join(RAW, p), "rb").read()).hexdigest()
            if got == h:
                ok += 1
            else:
                bad.append(p)
    return {"files_checked": ok + len(bad), "ok": ok, "mismatch": bad}


# ---------------------------------------------------------------- helpers
def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [None, None]
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [max(0.0, c - h), min(1.0, c + h)]


def boot_diff(fn, a, b, rng):
    """Percentile bootstrap of fn(a) - fn(b); groups resampled independently."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    if len(a) == 0 or len(b) == 0:
        return [None, None]
    reps = np.empty(NBOOT)
    for i in range(NBOOT):
        reps[i] = fn(rng.choice(a, len(a), replace=True)) - fn(rng.choice(b, len(b), replace=True))
    return [float(np.percentile(reps, 2.5)), float(np.percentile(reps, 97.5))]


def km(times, events):
    """Kaplan-Meier. Returns list of (t, S(t)) at event times."""
    t = np.asarray(times, float)
    e = np.asarray(events, bool)
    out = []
    s = 1.0
    for u in np.unique(t[e]):
        n_risk = np.sum(t >= u)
        d = np.sum((t == u) & e)
        s *= 1 - d / n_risk
        out.append((float(u), s))
    return out


def km_quantile(curve, p):
    """Smallest t with S(t) <= 1-p (p=0.5 median, p=0.75 75th percentile)."""
    for t, s in curve:
        if s <= 1 - p + 1e-12:
            return t
    return None


def logrank(t1, e1, t2, e2):
    t = np.concatenate([t1, t2]).astype(float)
    e = np.concatenate([e1, e2]).astype(bool)
    g = np.concatenate([np.zeros(len(t1)), np.ones(len(t2))])
    O1 = E1 = V = 0.0
    for u in np.unique(t[e]):
        at = t >= u
        n = at.sum()
        n1 = (at & (g == 0)).sum()
        d = ((t == u) & e).sum()
        d1 = ((t == u) & e & (g == 0)).sum()
        O1 += d1
        E1 += d * n1 / n
        if n > 1:
            V += d * (n1 / n) * (1 - n1 / n) * (n - d) / (n - 1)
    chi2 = (O1 - E1) ** 2 / V
    return {"chi2": float(chi2), "p": float(stats.chi2.sf(chi2, 1)), "O_first": O1, "E_first": E1}


def cif(times, cause):
    """Aalen-Johansen cumulative incidence for cause 1 with competing cause 2; 0 = censored."""
    t = np.asarray(times, float)
    c = np.asarray(cause, int)
    s = 1.0
    F = 0.0
    out = []
    for u in np.unique(t[c > 0]):
        n = np.sum(t >= u)
        d1 = np.sum((t == u) & (c == 1))
        d = np.sum((t == u) & (c > 0))
        F += s * d1 / n
        s *= 1 - d / n
        out.append((float(u), F))
    return out


# ================================================================ PART A
def parse_iso(x):
    x = (x or "").strip()
    if not x:
        return None
    return dt.date.fromisoformat(x)


def part_a():
    res = {}
    with open(os.path.join(RAW, "pins", "applications.csv"), newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    res["n_rows_file"] = len(rows)
    proj = [r for r in rows if re.fullmatch(r"[A-Z]{2}\d+", (r["Project reference"] or "").strip())]
    res["n_projects"] = len(proj)
    res["n_footer_rows_dropped"] = len(rows) - len(proj)
    F = [("app", "Date of application"), ("acc", "Date application accepted"),
         ("exs", "Date Examination started"), ("exc", "Date Examination closed"),
         ("rec", "Date of recommendation"), ("dec", "Date of decision"),
         ("wd", "Date withdrawn")]
    fails = 0
    recs = []
    for r in proj:
        d = {"ref": r["Project reference"].strip(), "type": (r["Application type"] or "").strip()}
        for k, col in F:
            try:
                d[k] = parse_iso(r[col])
            except ValueError:
                d[k] = None
                fails += 1
        recs.append(d)
    res["date_parse_failures"] = fails
    units = [d for d in recs if d["app"] is not None]
    res["n_units_with_application_date"] = len(units)

    def sector(t):
        c = t[:2]
        return {"EN": "Energy", "TR": "Transport", "WA": "Water", "WW": "Water",
                "WS": "Waste", "BC": "Business and commercial"}.get(c, "Other")
    for d in units:
        d["sector"] = sector(d["type"] or d["ref"])
        d["S1"] = (d["acc"] - d["app"]).days if d["acc"] and d["app"] else None
        d["S2"] = (d["exs"] - d["acc"]).days if d["exs"] and d["acc"] else None
        d["S3"] = (d["exc"] - d["exs"]).days if d["exc"] and d["exs"] else None
        d["S4"] = (d["rec"] - d["exc"]).days if d["rec"] and d["exc"] else None
        d["S5"] = (d["dec"] - d["rec"]).days if d["dec"] and d["rec"] else None
        d["T"] = (d["dec"] - d["app"]).days if d["dec"] and d["app"] else None
    res["sector_counts"] = dict(collections.Counter(d["sector"] for d in units))

    # ---- data checks
    seq = ["app", "acc", "exs", "exc", "rec", "dec"]
    complete = [d for d in units if all(d[k] for k in seq)]
    ordered = [d for d in complete if all(d[seq[i]] <= d[seq[i + 1]] for i in range(5))]
    s1 = [d["S1"] for d in units if d["S1"] is not None]
    s1_ok = sum(1 for x in s1 if x <= 28)
    order_share = len(ordered) / len(complete)
    s1_share = s1_ok / len(s1)
    res["checks"] = {
        "complete_cases": len(complete), "ordered": len(ordered), "order_share": order_share,
        "order_pass": order_share >= 0.95,
        "out_of_order_refs": [d["ref"] for d in complete if d not in ordered],
        "S1_n": len(s1), "S1_le_28": s1_ok, "S1_share": s1_share, "S1_pass": s1_share >= 0.90,
        "S1_max": max(s1), "S1_gt28_values": sorted(x for x in s1 if x > 28),
    }
    res["checks"]["part_a_status"] = ("pass" if res["checks"]["order_pass"] and res["checks"]["S1_pass"]
                                      else "data-limited")
    neg = {k: sum(1 for d in units if d[k] is not None and d[k] < 0) for k in ["S1", "S2", "S3", "S4", "S5", "T"]}
    res["negative_durations"] = neg

    # ---- A1 Kaplan-Meier
    cohorts = [(2011, 2014), (2015, 2018), (2019, 2022), (2023, 2026)]
    anomalies = []
    for d in units:
        if d["dec"]:
            d["km_t"], d["km_e"], d["cause"] = (d["dec"] - d["app"]).days, 1, 1
        elif d["wd"] and d["wd"] >= d["app"]:
            d["km_t"], d["km_e"], d["cause"] = (d["wd"] - d["app"]).days, 0, 2
        else:
            if d["wd"]:
                anomalies.append({"ref": d["ref"], "app": str(d["app"]), "withdrawn": str(d["wd"]),
                                  "handling": "withdrawal precedes application; ignored, censored at 2026-12-21"})
            d["km_t"], d["km_e"], d["cause"] = (CENSOR - d["app"]).days, 0, 0
    a1 = {"withdrawal_anomalies": anomalies, "cohorts": {}}
    groups = {}
    for lo, hi in cohorts:
        g = [d for d in units if lo <= d["app"].year <= hi]
        groups[(lo, hi)] = g
        t = [d["km_t"] for d in g]
        e = [d["km_e"] for d in g]
        curve = km(t, e)
        ci = cif(t, [d["cause"] for d in g])
        cif_med = next((u for u, f in ci if f >= 0.5 - 1e-12), None)
        cif_p75 = next((u for u, f in ci if f >= 0.75 - 1e-12), None)
        a1["cohorts"][f"{lo}-{hi}"] = {
            "n": len(g), "events": int(sum(e)),
            "withdrawn_censored": sum(1 for d in g if d["cause"] == 2),
            "admin_censored": sum(1 for d in g if d["cause"] == 0),
            "km_median_days": km_quantile(curve, 0.5), "km_p75_days": km_quantile(curve, 0.75),
            "cr_cif_median_days": cif_med, "cr_cif_p75_days": cif_p75,
            "cr_cif_final": ci[-1][1] if ci else None,
        }
    excluded = [d["ref"] for d in units if not (2011 <= d["app"].year <= 2026)]
    a1["outside_cohorts"] = excluded
    g1, g3 = groups[(2011, 2014)], groups[(2019, 2022)]
    lr = logrank(np.array([d["km_t"] for d in g1]), np.array([d["km_e"] for d in g1]),
                 np.array([d["km_t"] for d in g3]), np.array([d["km_e"] for d in g3]))
    a1["logrank_2011_14_vs_2019_22"] = lr
    m1 = a1["cohorts"]["2011-2014"]["km_median_days"]
    m3 = a1["cohorts"]["2019-2022"]["km_median_days"]
    if m3 > m1 and lr["p"] < 0.05:
        verdict = "lengthened"
    elif abs(m3 - m1) < 30:
        verdict = "no material change"
    else:
        verdict = "inconclusive"
    a1["median_diff_days_2019_22_minus_2011_14"] = m3 - m1
    a1["verdict"] = verdict
    res["A1"] = a1

    # ---- A2 stage durations by year the stage ended
    stage_end = {"S1": "acc", "S2": "exs", "S3": "exc", "S4": "rec", "S5": "dec", "T": "dec"}
    periods = [(2012, 2015), (2016, 2019), (2020, 2023), (2024, 2026)]
    rng = np.random.default_rng(SEED)
    a2 = {"by_stage": {}}
    changes = {}
    for st in ["S1", "S2", "S3", "S4", "S5", "T"]:
        rowp = {}
        vals = {}
        for lo, hi in periods:
            v = [d[st] for d in units if d[st] is not None and lo <= d[stage_end[st]].year <= hi]
            vals[(lo, hi)] = v
            rowp[f"{lo}-{hi}"] = {"n": len(v), "mean": float(np.mean(v)) if v else None,
                                   "median": float(np.median(v)) if v else None}
        a, b = vals[(2020, 2023)], vals[(2012, 2015)]
        ch = float(np.mean(a) - np.mean(b))
        ci = boot_diff(np.mean, a, b, rng) if st != "T" else None
        rowp["change_mean_2020_23_minus_2012_15"] = ch
        rowp["boot95"] = ci
        a2["by_stage"][st] = rowp
        if st != "T":
            changes[st] = ch
    tot = sum(changes.values())
    a2["sum_stage_mean_change"] = tot
    a2["stage_changes"] = changes
    a2["main_contributor_signed"] = max(changes, key=lambda k: changes[k] * (1 if tot >= 0 else -1))
    a2["main_contributor_abs"] = max(changes, key=lambda k: abs(changes[k]))
    a2["bootstrap_note"] = "one default_rng(20261221) stream, stages S1..S5 in order; groups resampled independently"
    res["A2"] = a2

    # ---- A3 statutory deadlines
    a3 = {"decision_gt92_by_decision_year": {}, "exam_gt184_by_decision_year": {},
          "exam_gt184_by_exam_close_year_sensitivity": {}}
    for lo, hi in periods:
        k = f"{lo}-{hi}"
        v = [d["S5"] for d in units if d["S5"] is not None and lo <= d["dec"].year <= hi]
        x = sum(1 for s in v if s > 92)
        a3["decision_gt92_by_decision_year"][k] = {"n": len(v), "k": x, "share": x / len(v) if v else None,
                                                   "wilson95": wilson(x, len(v))}
        v = [d["S3"] for d in units if d["S3"] is not None and d["dec"] and lo <= d["dec"].year <= hi]
        x = sum(1 for s in v if s > 184)
        a3["exam_gt184_by_decision_year"][k] = {"n": len(v), "k": x, "share": x / len(v) if v else None,
                                                "wilson95": wilson(x, len(v))}
        v = [d["S3"] for d in units if d["S3"] is not None and lo <= d["exc"].year <= hi]
        x = sum(1 for s in v if s > 184)
        a3["exam_gt184_by_exam_close_year_sensitivity"][k] = {
            "n": len(v), "k": x, "share": x / len(v) if v else None, "wilson95": wilson(x, len(v))}
    res["A3"] = a3

    # ---- A4 sector
    a4 = {}
    for sec in sorted(set(d["sector"] for d in units)):
        g = [d for d in units if d["sector"] == sec and d["dec"] and 2016 <= d["dec"].year <= 2026]
        s5 = [d["S5"] for d in g if d["S5"] is not None]
        t = [d["T"] for d in g if d["T"] is not None]
        a4[sec] = {"n_decisions": len(g), "median_S5": float(np.median(s5)) if s5 else None, "n_S5": len(s5),
                   "median_T": float(np.median(t)) if t else None, "n_T": len(t)}
    res["A4"] = a4
    return res


# ================================================================ PART B
def read_csv_any(path):
    b = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            t = b.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    t = t.replace("\r\n", "\n").replace("\r", "\n")
    return enc, list(csv.reader(io.StringIO(t)))


def findkey(d, prefixes):
    for p in prefixes:
        for k in d:
            if re.sub(r"\s+", " ", k).strip().lower().startswith(p.lower()):
                return d[k]
    return None


DATE_PATS = [
    (re.compile(r"^(\d{4})-(\d{2})-(\d{2})(?:[ T]\d{2}:\d{2}:\d{2})?$"), "ymd"),
    (re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$"), "dmy"),
]


def parse_date(x):
    x = (x or "").strip()
    for pat, kind in DATE_PATS:
        m = pat.match(x)
        if m:
            a, b, c = map(int, m.groups())
            try:
                return dt.date(a, b, c) if kind == "ymd" else dt.date(c, b, a)
            except ValueError:
                return None
    return None


RANGE = re.compile(r"^(?:(Low|Mid|High):\s*(\d{1,2}/\d{1,2}/\d{4})\s*,?\s*)+$")


def parse_end(x, range_rule):
    """Return (date or None, kind). range_rule: 'strict' | 'mid' | 'high'."""
    x = (x or "").strip()
    d = parse_date(x)
    if d:
        return d, "date"
    if not x:
        return None, "blank"
    if RANGE.match(x):
        parts = dict((k, parse_date(v)) for k, v in re.findall(r"(Low|Mid|High):\s*(\d{1,2}/\d{1,2}/\d{4})", x))
        if range_rule == "strict":
            return None, "range"
        if range_rule == "mid":
            return parts.get("Mid"), "range"
        if range_rule == "high":
            return parts.get("High") or parts.get("Mid"), "range"
    return None, "text"


def load_gmpp():
    man = json.load(open(os.path.join(RAW, "gmpp_manifest.json")))
    sel = []
    for e in man:
        y = e["year"]
        fn = os.path.basename(e["path"])
        if y == "2025":
            if "2025-26" in e["page"] or "2025-2026" in fn:
                v = 2026
            elif "2024-2025" in e["page"] or "2425" in fn:
                v = 2025
            else:
                raise RuntimeError(fn)
        elif y in ("2020", "2021", "2022", "2023", "2024"):
            v = int(y)
        else:
            continue
        sel.append((v, fn, e["page"]))
    rows = []
    file_info = []
    for v, fn, page in sel:
        enc, r = read_csv_any(os.path.join(RAW, "gmpp", fn))
        n0 = len(rows)
        if v == 2020:  # transposed: field names in column A, one project per column
            keys = [x[0] if x else "" for x in r]
            for j in range(1, max(len(x) for x in r)):
                d = {k: (r[i][j] if j < len(r[i]) else "") for i, k in enumerate(keys)}
                if not any(val.strip() for val in d.values()):
                    continue  # empty spreadsheet column
                rows.append((v, fn, d))
        else:
            h = r[0]
            for x in r[1:]:
                if not any(c.strip() for c in x):
                    continue
                rows.append((v, fn, dict(zip(h, x))))
        file_info.append({"vintage": v, "file": fn, "page": page, "encoding": enc, "rows": len(rows) - n0})
    recs = []
    for v, fn, d in rows:
        gid = findkey(d, ["GMPP ID", "Major Projects ID"]) or ""
        gid = re.sub(r"\s+", "", gid).upper()
        end_raw = findkey(d, ["Project - End Date"]) if v <= 2024 else d.get("End Date")
        dca = (findkey(d, ["IPA Delivery Confidence Assessment"]) or "").strip()
        cat = (findkey(d, ["Annual Report Category"]) or "").strip()
        recs.append({"v": v, "file": fn, "id": gid, "end_raw": end_raw or "", "dca_raw": dca, "cat": cat,
                     "name": (findkey(d, ["Project Name"]) or "").strip()})
    return recs, file_info


DCA_MAP = {"red": "Red", "amber/red": "Amber/Red", "amber": "Amber", "amber/green": "Amber/Green", "green": "Green"}


def part_b(recs, range_rule):
    res = {"range_rule": range_rule}
    vint = sorted(set(r["v"] for r in recs))
    for r in recs:
        r["end"], r["end_kind"] = parse_end(r["end_raw"], range_rule)
        r["dca"] = DCA_MAP.get(re.sub(r"\s+", "", r["dca_raw"]).lower())
    checks = {}
    keep = []
    for v in vint:
        R = [r for r in recs if r["v"] == v]
        ids = [r["id"] for r in R if r["id"]]
        cnt = collections.Counter(ids)
        uniq_share = len(cnt) / len(R)  # distinct non-blank IDs / all rows
        parse_share = sum(1 for r in R if r["end"]) / len(R)
        kinds = collections.Counter(r["end_kind"] for r in R)
        c = {"rows": len(R), "rows_blank_id": sum(1 for r in R if not r["id"]), "distinct_ids": len(cnt),
             "unique_id_share": uniq_share, "dup_ids": {k: n for k, n in cnt.items() if n > 1},
             "parseable_end": sum(1 for r in R if r["end"]), "parse_share": parse_share,
             "end_value_kinds": dict(kinds),
             "unparseable_end_set_missing": len(R) - sum(1 for r in R if r["end"])}
        c["pass_unique"] = uniq_share >= 0.90
        c["pass_parse"] = parse_share >= 0.80
        c["pass_size"] = (len(R) >= 150) if v == 2026 else None
        c["used"] = c["pass_unique"] and c["pass_parse"] and (c["pass_size"] is not False)
        checks[v] = c
        if c["used"]:
            keep.append(v)
    res["checks"] = checks
    res["vintages_used"] = keep
    res["vintages_dropped"] = [v for v in vint if v not in keep]

    # one observation per (id, vintage): first row with parseable end date
    obs = collections.defaultdict(dict)
    dup_conflicts = []
    for r in recs:
        if r["v"] not in keep or not r["id"] or not r["end"]:
            continue
        prev = obs[r["id"]].get(r["v"])
        if prev is None:
            obs[r["id"]][r["v"]] = r
        elif prev["end"] != r["end"]:
            dup_conflicts.append({"id": r["id"], "vintage": r["v"], "kept": str(prev["end"]), "dropped": str(r["end"])})
    res["duplicate_conflicts"] = dup_conflicts
    proj = []
    for gid, byv in obs.items():
        if len(byv) < 2:
            continue
        vs = sorted(byv)
        f, l = byv[vs[0]], byv[vs[-1]]
        slip = (l["end"] - f["end"]).days / YEAR_DAYS
        span = vs[-1] - vs[0]
        proj.append({"id": gid, "first_v": vs[0], "last_v": vs[-1], "n_v": len(vs), "slip": slip,
                     "slip_per_year": slip / span, "cat_first": f["cat"], "cat_last": l["cat"],
                     "dca_first": f["dca"], "dca_first_raw": f["dca_raw"]})
    res["n_ids_any_parseable"] = len(obs)

    def summ(P):
        s = np.array([p["slip"] for p in P])
        spy = np.array([p["slip_per_year"] for p in P])
        if len(P) == 0:
            return {"n": 0}
        return {"n": len(P), "share_slip_gt0": float(np.mean(s > 0)), "share_slip_ge1y": float(np.mean(s >= 1)),
                "share_slip_lt0": float(np.mean(s < 0)),
                "median_slip_years": float(np.median(s)), "mean_slip_years": float(np.mean(s)),
                "median_slip_per_portfolio_year": float(np.median(spy))}
    b1 = {"overall": summ(proj)}
    for catkey in ("cat_first", "cat_last"):
        ic = [p for p in proj if p[catkey] == "Infrastructure and Construction"]
        ot = [p for p in proj if p[catkey] != "Infrastructure and Construction"]
        rng = np.random.default_rng(SEED)
        diff = float(np.median([p["slip"] for p in ic]) - np.median([p["slip"] for p in ot]))
        b1[f"by_category_{catkey}"] = {
            "IC": summ(ic), "others": summ(ot), "diff_median_slip_IC_minus_others": diff,
            "boot95": boot_diff(np.median, [p["slip"] for p in ic], [p["slip"] for p in ot], rng)}
    b1["n_category_changed"] = sum(1 for p in proj if p["cat_first"] != p["cat_last"])
    b1["first_vintage_counts"] = dict(collections.Counter(p["first_v"] for p in proj))
    b1["last_vintage_counts"] = dict(collections.Counter(p["last_v"] for p in proj))
    res["B1"] = b1

    # B2
    P = [p for p in proj if p["dca_first"]]
    hi = [p["slip"] for p in P if p["dca_first"] in ("Red", "Amber/Red")]
    lo = [p["slip"] for p in P if p["dca_first"] not in ("Red", "Amber/Red")]
    rng = np.random.default_rng(SEED)
    b2 = {"n_with_first_dca": len(P), "n_without_first_dca": len(proj) - len(P),
          "first_dca_counts": dict(collections.Counter(p["dca_first"] for p in P)),
          "unrecorded_first_dca_values": dict(collections.Counter(p["dca_first_raw"][:60] for p in proj if not p["dca_first"])),
          "n_red_or_amber_red": len(hi), "n_other": len(lo),
          "median_slip_red_ar": float(np.median(hi)) if hi else None,
          "median_slip_other": float(np.median(lo)) if lo else None}
    if hi and lo:
        b2["diff"] = b2["median_slip_red_ar"] - b2["median_slip_other"]
        b2["boot95"] = boot_diff(np.median, hi, lo, rng)
        b2["verdict"] = ("predictive" if b2["diff"] > 0 and b2["boot95"][0] > 0 else "not predictive")
    res["B2"] = b2
    return res


def main():
    OUT["hashes"] = verify_hashes()
    OUT["part_a"] = part_a()
    recs, finfo = load_gmpp()
    OUT["gmpp_files"] = finfo
    OUT["gmpp_encodings"] = dict(collections.Counter(f["encoding"] for f in finfo))
    nista_dup = os.path.join(RAW, "gmpp", "nista_ar_2025-26.csv")
    other = [f["file"] for f in finfo if f["vintage"] == 2026][0]
    OUT["nista_2025_26_duplicate_identical"] = (open(nista_dup, "rb").read() ==
                                                open(os.path.join(RAW, "gmpp", other), "rb").read())
    OUT["part_b_primary_strict"] = part_b([dict(r) for r in recs], "strict")
    OUT["part_b_sensitivity_mid"] = part_b([dict(r) for r in recs], "mid")
    OUT["part_b_sensitivity_high"] = part_b([dict(r) for r in recs], "high")
    with open(os.path.join(HERE, "results_reimpl.json"), "w") as fh:
        json.dump(OUT, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
