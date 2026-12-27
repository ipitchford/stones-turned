"""M4: decision latency (NSIP register) and schedule drift (GMPP), as pre-registered in PREREG.md.

python -I models/M4/estimate.py   -> models/M4/results/{a_checks,a1,a2,a3,a4,b_checks,b1,b2}.json
"""
import csv
import datetime as dt
import io
import json
import math
import pathlib
import random
import re
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data/raw/m4_probe"
OUT = ROOT / "models/M4/results"
OUT.mkdir(parents=True, exist_ok=True)
SNAP = dt.date(2026, 12, 21)
SEED, NBOOT = 20261221, 2000


def dump(name, obj):
    (OUT / f"{name}.json").write_text(json.dumps(obj, indent=1, default=str) + "\n")


def pdate(s):
    s = (s or "").strip()
    if not s:
        return None
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y", "%d-%m-%Y", "%d %B %Y", "%d %b %Y", "%Y-%m-%d %H:%M:%S", "%d.%m.%Y", "%m/%d/%Y"):
        try:
            return dt.datetime.strptime(s, f).date()
        except ValueError:
            pass
    m = re.fullmatch(r"([A-Za-z]{3,9})[- ](\d{2}|\d{4})", s)   # Mar-26, March 2026
    if m:
        for f in ("%b", "%B"):
            try:
                mon = dt.datetime.strptime(m.group(1)[:3] if f == "%b" else m.group(1), f).month
                y = int(m.group(2)); y += 2000 if y < 100 else 0
                nxt = dt.date(y + (mon == 12), mon % 12 + 1, 1)
                return nxt - dt.timedelta(days=1)          # end of month
            except ValueError:
                pass
    return None


def quantile(xs, q):
    xs = sorted(xs)
    if not xs:
        return None
    k = (len(xs) - 1) * q
    f = math.floor(k)
    return xs[f] + (xs[min(f + 1, len(xs) - 1)] - xs[f]) * (k - f)


def median(xs):
    return quantile(xs, 0.5)


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [(c - h) / d, (c + h) / d]


def boot_diff(a, b, stat, rng):
    out = []
    for _ in range(NBOOT):
        ra = [a[rng.randrange(len(a))] for _ in a]
        rb = [b[rng.randrange(len(b))] for _ in b]
        out.append(stat(rb) - stat(ra))
    out.sort()
    return [out[int(0.025 * NBOOT)], out[int(0.975 * NBOOT) - 1]]


# ---------------------------------------------------------------- Part A
def part_a():
    rows = list(csv.DictReader(open(DATA / "pins/applications.csv", encoding="utf-8-sig")))
    F = {"app": "Date of application", "acc": "Date application accepted", "exs": "Date Examination started",
         "exc": "Date Examination closed", "rec": "Date of recommendation", "dec": "Date of decision", "wd": "Date withdrawn"}
    P, quarantined, non_project = [], [], 0
    for r in rows:
        # v2 (Sol O5): the register ends with blank rows and a quality-guide footer; keep only real project references
        if not re.fullmatch(r"[A-Z]{2}\d{6,7}", (r.get("Project reference") or "").strip()):
            non_project += 1
            continue
        d = {k: pdate(r[v]) for k, v in F.items()}
        code = r["Application type"].strip()[:2].upper()
        d["sector"] = {"EN": "energy", "TR": "transport", "WA": "water", "WW": "water", "WS": "waste", "BC": "business"}.get(code, "other")
        d["ref"] = r["Project reference"]
        d["stage"] = r["Stage"]
        # v2 (Sol O3): a withdrawal date before the application, or before any later stage that the row records,
        # belongs to another episode under the same reference; treat it as missing and record the row
        if d["wd"] and (any(d[k] and d[k] > d["wd"] for k in ("acc", "exs", "exc", "rec", "dec")) or (d["app"] and d["wd"] < d["app"])):
            quarantined.append(d["ref"])
            d["wd"] = None
        P.append(d)
    seq = ["app", "acc", "exs", "exc", "rec", "dec"]
    complete = [p for p in P if all(p[k] for k in seq)]
    ordered = [p for p in complete if all(p[a] <= p[b] for a, b in zip(seq, seq[1:]))]
    s1 = [(p["acc"] - p["app"]).days for p in P if p["app"] and p["acc"]]
    checks = dict(n_rows=len(rows), n_non_project_rows=non_project, withdrawal_quarantined=quarantined,
                  n_with_application=sum(1 for p in P if p["app"]),
                  no_application_by_stage=dict(Counter(p["stage"] for p in P if not p["app"])),
                  n_projects=len(P), n_complete=len(complete), share_ordered=len(ordered) / len(complete),
                  n_s1=len(s1), share_s1_le28=sum(x <= 28 for x in s1) / len(s1))
    checks["pass"] = checks["share_ordered"] >= 0.95 and checks["share_s1_le28"] >= 0.90
    checks["unparsed_dates"] = {k: sum(1 for r in rows if r[v].strip() and not pdate(r[v])) for k, v in F.items()}
    dump("a_checks", checks)

    # A1: Kaplan-Meier application -> decision by application cohort
    def cohort(y):
        for lo, hi in ((2011, 2014), (2015, 2018), (2019, 2022), (2023, 2026)):
            if lo <= y <= hi:
                return f"{lo}-{hi}"
    data = defaultdict(list)   # cohort -> [(t, event, cause)] cause 1 decision, 2 withdrawn, 0 censored
    excluded = Counter()
    for p in P:
        if not p["app"]:
            excluded["no application date"] += 1
            continue
        c = cohort(p["app"].year)
        if not c:
            excluded[f"application year {p['app'].year}"] += 1
            continue
        if p["dec"]:
            data[c].append(((p["dec"] - p["app"]).days, 1))
        elif p["wd"]:
            data[c].append(((p["wd"] - p["app"]).days, 2))
        else:
            data[c].append(((SNAP - p["app"]).days, 0))

    def km(obs):
        times = sorted({t for t, e in obs if e == 1})
        s, curve = 1.0, []
        for t in times:
            n = sum(1 for u, _ in obs if u >= t)
            d = sum(1 for u, e in obs if u == t and e == 1)
            s *= 1 - d / n
            curve.append((t, s))
        def q(p):
            for t, v in curve:
                if v <= 1 - p:
                    return t
            return None
        return dict(n=len(obs), events=sum(e == 1 for _, e in obs), withdrawn=sum(e == 2 for _, e in obs),
                    censored=sum(e == 0 for _, e in obs), median_days=q(0.5), p75_days=q(0.75))

    def cif(obs, horizons=(365, 730, 1095, 1461)):
        times = sorted({t for t, e in obs if e in (1, 2)})
        s, F1, out_curve = 1.0, 0.0, []
        for t in times:
            n = sum(1 for u, _ in obs if u >= t)
            d1 = sum(1 for u, e in obs if u == t and e == 1)
            d2 = sum(1 for u, e in obs if u == t and e == 2)
            F1 += s * d1 / n
            s *= 1 - (d1 + d2) / n
            out_curve.append((t, F1))
        at = {}
        for h in horizons:
            v = 0.0
            for t, f in out_curve:
                if t <= h:
                    v = f
            at[str(h)] = v
        t50 = next((t for t, f in out_curve if f >= 0.5), None)
        return dict(cif_decision_at_days=at, days_to_cif_050=t50)

    def logrank(a, b):
        allobs = [(t, e, 0) for t, e in a] + [(t, e, 1) for t, e in b]
        times = sorted({t for t, e, _ in allobs if e == 1})
        O = E = V = 0.0
        for t in times:
            n = sum(1 for u, _, _ in allobs if u >= t)
            n1 = sum(1 for u, _, g in allobs if u >= t and g == 1)
            d = sum(1 for u, e, _ in allobs if u == t and e == 1)
            d1 = sum(1 for u, e, g in allobs if u == t and e == 1 and g == 1)
            O += d1
            E += d * n1 / n
            if n > 1:
                V += d * (n1 / n) * (1 - n1 / n) * (n - d) / (n - 1)
        chi = (O - E) ** 2 / V
        return dict(chi2=chi, p=math.erfc(math.sqrt(chi / 2)), observed_later=O, expected_later=E)

    a1 = {"cohorts": {c: {**km(v), **cif(v)} for c, v in sorted(data.items())}, "excluded": dict(excluded)}
    lr = logrank(data["2011-2014"], data["2019-2022"])
    a1["logrank_2011_14_vs_2019_22"] = lr
    m0, m1 = a1["cohorts"]["2011-2014"]["median_days"], a1["cohorts"]["2019-2022"]["median_days"]
    a1["median_diff_days"] = (m1 - m0) if (m0 is not None and m1 is not None) else None
    if m0 is not None and m1 is not None and m1 > m0 and lr["p"] < 0.05:
        a1["classification"] = "lengthened"
    elif m0 is not None and m1 is not None and abs(m1 - m0) < 30:
        a1["classification"] = "no material change"
    else:
        a1["classification"] = "inconclusive"
    dump("a1", a1)

    # A2: stage durations by calendar year in which the stage ended
    stages = {"S1": ("app", "acc"), "S2": ("acc", "exs"), "S3": ("exs", "exc"), "S4": ("exc", "rec"), "S5": ("rec", "dec")}
    def grp(y):
        for lo, hi in ((2012, 2015), (2016, 2019), (2020, 2023), (2024, 2026)):
            if lo <= y <= hi:
                return f"{lo}-{hi}"
    rng = random.Random(SEED)
    a2 = {}
    mean = lambda x: sum(x) / len(x)
    for s, (a, b) in stages.items():
        g = defaultdict(list)
        for p in P:
            if p[a] and p[b] and grp(p[b].year):
                g[grp(p[b].year)].append((p[b] - p[a]).days)
        x0, x1 = g.get("2012-2015", []), g.get("2020-2023", [])
        a2[s] = dict(by_end_year={k: dict(n=len(v), mean=mean(v), median=median(v)) for k, v in sorted(g.items())},
                     change_mean_2012_15_to_2020_23=mean(x1) - mean(x0),
                     ci95=boot_diff(x0, x1, mean, rng))
    tot = sum(v["change_mean_2012_15_to_2020_23"] for v in a2.values())
    main = max(a2, key=lambda k: a2[k]["change_mean_2012_15_to_2020_23"] * (1 if tot >= 0 else -1))
    dump("a2", dict(stages=a2, sum_of_changes=tot, main_contributor=main))

    # A3: statutory deadlines
    a3 = {"decision_over_92_days_after_recommendation": {}, "examination_over_184_days": {}}
    for key, (a, b, lim) in {"decision_over_92_days_after_recommendation": ("rec", "dec", 92),
                             "examination_over_184_days": ("exs", "exc", 184)}.items():
        g = defaultdict(list)
        for p in P:
            # v2 (Sol O2): PREREG groups both A3 measures by year of decision; v1 grouped examinations by close year
            if p[a] and p[b] and p["dec"] and grp(p["dec"].year):
                g[grp(p["dec"].year)].append((p[b] - p[a]).days > lim)
        for k, v in sorted(g.items()):
            a3[key][k] = dict(n=len(v), over=sum(v), share=sum(v) / len(v), wilson95=wilson(sum(v), len(v)))
    dump("a3", a3)

    # A4: sector medians, decisions 2016-2026
    a4 = {}
    for sec in sorted({p["sector"] for p in P}):
        q = [p for p in P if p["sector"] == sec and p["dec"] and 2016 <= p["dec"].year <= 2026]
        s5 = [(p["dec"] - p["rec"]).days for p in q if p["rec"]]
        t = [(p["dec"] - p["app"]).days for p in q if p["app"]]
        a4[sec] = dict(n_decisions=len(q), median_S5=median(s5), median_T=median(t))
    dump("a4", a4)


# ---------------------------------------------------------------- Part B
def read_csv(path):
    b = path.read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            t = b.decode(enc)
            break
        except UnicodeDecodeError:
            pass
    return list(csv.reader(io.StringIO(t.replace("\r\n", "\n").replace("\r", "\n"), newline="")))


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip())


def vintage_of(m):
    page = m["page"]
    if "nista-major-projects-annual-report-2025-26" in page:
        return 2026
    if "nista-annual-report-2024-2025" in page:
        return 2025
    y = re.search(r"data-(20\d\d)$", page) or re.search(r"(20\d\d)$", page)
    return int(y.group(1)) if y else None


def records(rows):
    """Return list of dict(field->value) from either layout."""
    head = [norm(c) for c in rows[0]]
    idcol = next((i for i, c in enumerate(head) if re.match(r"(GMPP ID|Major Projects ID)", c)), None)
    # row layout: an ID column header and field names (not project IDs) across the first row
    # (v1 also required more than one data row, which misread single-project files as transposed)
    if idcol is not None and not re.match(r"[A-Za-z]+_\d{4}_", head[1] if len(head) > 1 else ""):
        out = []
        for r in rows[1:]:
            if any(x.strip() for x in r):
                out.append({head[i]: (r[i] if i < len(r) else "") for i in range(len(head))})
        return out
    # transposed: field names in column 0
    out = []
    ncol = max(len(r) for r in rows)
    for j in range(1, ncol):
        d = {norm(r[0]): (r[j] if j < len(r) else "") for r in rows if r and r[0].strip()}
        if any(v.strip() for v in d.values()):
            out.append(d)
    return out


def pick(d, pattern):
    for k, v in d.items():
        if re.search(pattern, k, re.I):
            return v
    return None


def part_b():
    M = json.load(open(DATA / "gmpp_manifest.json"))
    V = defaultdict(list)
    for m in M:
        v = vintage_of(m)
        if v is None or v < 2020:
            continue
        p = DATA / "gmpp" / pathlib.Path(m["path"]).name
        for rec in records(read_csv(p)):
            gid = pick(rec, r"^(GMPP ID|Major Projects ID)")
            if gid is None:
                continue
            V[v].append(dict(id=re.sub(r"\s+", "", gid).upper(),
                             end_raw=pick(rec, r"end date"),
                             dca=norm(pick(rec, r"^IPA Delivery Confidence") or ""),
                             cat=norm(pick(rec, r"^Annual Report Category") or "")))
    checks, keep = {}, {}
    for v in sorted(V):
        recs = [r for r in V[v] if r["id"]]
        ids = [r["id"] for r in recs]
        has_end = any(r["end_raw"] is not None for r in recs)
        parsed = [r for r in recs if pdate(r["end_raw"])]
        c = dict(n=len(recs), share_unique_ids=len(set(ids)) / len(ids) if ids else 0,
                 end_field_present=has_end, share_end_parsed=len(parsed) / len(recs) if recs else 0,
                 unparsed_examples=sorted({r["end_raw"] for r in recs if r["end_raw"] and not pdate(r["end_raw"])})[:8])
        c["pass"] = c["share_unique_ids"] >= 0.90 and c["share_end_parsed"] >= 0.80 and (v != 2026 or c["n"] >= 150)
        checks[v] = c
        if c["pass"]:
            keep[v] = {r["id"]: r for r in recs}
    dump("b_checks", dict(vintages=checks, kept=sorted(keep)))

    panel = defaultdict(dict)
    for v, d in keep.items():
        for gid, r in d.items():
            e = pdate(r["end_raw"])
            if e:
                panel[gid][v] = dict(end=e, dca=r["dca"], cat=r["cat"])
    # v2 (Sol M3): inclusion flow over every ID seen in a kept vintage
    all_ids = {gid for d in keep.values() for gid in d}
    n_parsed = Counter(len(panel.get(gid, {})) for gid in all_ids)
    flow = dict(ids_in_kept_vintages=len(all_ids), ge2_parseable=sum(v for k, v in n_parsed.items() if k >= 2),
                one_parseable=n_parsed.get(1, 0), none_parseable=n_parsed.get(0, 0))
    proj = []
    for gid, d in panel.items():
        if len(d) < 2:
            continue
        vs = sorted(d)
        first, last = d[vs[0]], d[vs[-1]]
        slip = (last["end"] - first["end"]).days / 365.25
        proj.append(dict(id=gid, first=vs[0], last=vs[-1], slip=slip, per_year=slip / (vs[-1] - vs[0]),
                         infra=first["cat"].lower().startswith("infrastructure"), dca0=first["dca"]))
    rng = random.Random(SEED)

    def summ(ps):
        s = [p["slip"] for p in ps]
        return dict(n=len(ps), share_slip_gt0=sum(x > 0 for x in s) / len(s), share_slip_ge1y=sum(x >= 1 for x in s) / len(s),
                    median_slip_years=median(s), median_slip_per_portfolio_year=median([p["per_year"] for p in ps]))
    inf, oth = [p for p in proj if p["infra"]], [p for p in proj if not p["infra"]]
    s_all = [p["slip"] for p in proj]
    b1 = dict(inclusion_flow=flow, direction=dict(later=sum(x > 0 for x in s_all), unchanged=sum(x == 0 for x in s_all), earlier=sum(x < 0 for x in s_all)),
              all=summ(proj), infrastructure=summ(inf), other=summ(oth),
              diff_median_infra_minus_other=median([p["slip"] for p in inf]) - median([p["slip"] for p in oth]),
              diff_ci95=boot_diff([p["slip"] for p in oth], [p["slip"] for p in inf], median, rng),
              first_category_values=Counter(panel[p["id"]][p["first"]]["cat"] for p in proj).most_common())
    dump("b1", b1)

    # v2 (Sol O4): only traffic-light ratings count as "recorded"; NA, exemptions and prose are excluded and counted
    valid = r"(red|amber/red|amber-red|amber red|amber|amber/green|amber-green|amber green|green)"
    rated = [p for p in proj if p["dca0"] and re.fullmatch(valid, p["dca0"].lower())]
    not_rated = Counter(p["dca0"] or "(blank)" for p in proj if p not in rated)
    red = [p for p in rated if re.fullmatch(r"(red|amber/red|amber-red|amber red)", p["dca0"].lower())]
    rest = [p for p in rated if p not in red]
    b2 = dict(n_rated=len(rated), excluded_first_dca=not_rated.most_common(), dca_values=Counter(p["dca0"] for p in rated).most_common(),
              red_or_amber_red=summ(red) if red else None, others=summ(rest) if rest else None)
    if red and rest:
        b2["diff_median_red_minus_other"] = median([p["slip"] for p in red]) - median([p["slip"] for p in rest])
        b2["diff_ci95"] = boot_diff([p["slip"] for p in rest], [p["slip"] for p in red], median, rng)
        lo, hi = b2["diff_ci95"]
        b2["classification"] = "predictive" if (lo > 0 and b2["diff_median_red_minus_other"] > 0) else "not predictive"
    dump("b2", b2)


if __name__ == "__main__":
    part_a()
    part_b()
    for f in sorted(OUT.glob("*.json")):
        print(f.name)
