"""M4 post-hoc analyses (NOT pre-registered; written after the pre-registered results were seen).

PH1  Part B with NISTA range end dates ("Low: .. Mid: .. High: ..") read at their Mid (and High) value,
     so the 2025 and 2026 vintages can pass the parse check.
PH2  Part A stage S5 (recommendation -> decision) robustness to very long cases (redeterminations after
     a quashed decision): medians by period, and A2's mean change with S5 > 365 days excluded.
PH3  Share of GMPP rows whose end date is withheld (FOI exemption), given as a range or otherwise not a date,
     by vintage.

python -I models/M4/posthoc.py -> models/M4/results/posthoc.json
"""
import datetime as dt
import json
import pathlib
import random
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import estimate as E  # noqa: E402


def range_value(s, which):
    m = re.search(which + r"\s*:\s*([^,;\n]+)", s or "", re.I)
    return E.pdate(m.group(1).strip().rstrip(".")) if m else None


def gmpp_rows():
    M = json.load(open(E.DATA / "gmpp_manifest.json"))
    V = defaultdict(list)
    for m in M:
        v = E.vintage_of(m)
        if v is None or v < 2020:
            continue
        for rec in E.records(E.read_csv(E.DATA / "gmpp" / pathlib.Path(m["path"]).name)):
            gid = E.pick(rec, r"^(GMPP ID|Major Projects ID)")
            if gid is None or not gid.strip():
                continue
            V[v].append(dict(id=re.sub(r"\s+", "", gid).upper(), end_raw=E.pick(rec, r"end date") or "",
                             dca=E.norm(E.pick(rec, r"^IPA Delivery Confidence") or ""),
                             cat=E.norm(E.pick(rec, r"^Annual Report Category") or "")))
    return V


def ph1(V, which):
    rng = random.Random(E.SEED)
    panel = defaultdict(dict)
    for v, recs in V.items():
        for r in recs:
            e = E.pdate(r["end_raw"]) or range_value(r["end_raw"], which)
            if e and v not in panel[r["id"]]:
                panel[r["id"]][v] = dict(end=e, dca=r["dca"], cat=r["cat"])
    proj = []
    for gid, d in panel.items():
        if len(d) < 2:
            continue
        vs = sorted(d)
        slip = (d[vs[-1]]["end"] - d[vs[0]]["end"]).days / 365.25
        el = (SNAPSHOT(vs[-1]) - SNAPSHOT(vs[0])).days / 365.25
        proj.append(dict(slip=slip, per_year=slip / (vs[-1] - vs[0]), per_elapsed_year=slip / el, infra=d[vs[0]]["cat"].lower().startswith("infrastructure"),
                         dca0=d[vs[0]]["dca"]))
    s = [p["slip"] for p in proj]
    inf = [p["slip"] for p in proj if p["infra"]]
    oth = [p["slip"] for p in proj if not p["infra"]]
    red = [p["slip"] for p in proj if re.fullmatch(r"(red|amber/red)", p["dca0"].lower())]
    rest = [p["slip"] for p in proj if p["dca0"] and not re.fullmatch(r"(red|amber/red)", p["dca0"].lower())
            and p["dca0"].lower() in ("amber", "amber/green", "green")]
    return dict(n=len(proj), share_slip_gt0=sum(x > 0 for x in s) / len(s), share_slip_ge1y=sum(x >= 1 for x in s) / len(s),
                median_slip_years=E.median(s), median_slip_per_portfolio_year=E.median([p["per_year"] for p in proj]),
                median_slip_per_elapsed_year=E.median([p["per_elapsed_year"] for p in proj]),
                infra_minus_other_median=E.median(inf) - E.median(oth), infra_ci95=E.boot_diff(oth, inf, E.median, rng),
                n_infra=len(inf), red_minus_other_median=E.median(red) - E.median(rest), red_ci95=E.boot_diff(rest, red, E.median, rng),
                n_red=len(red), n_rest=len(rest))


def SNAPSHOT(v):
    """Approximate snapshot date of each vintage (Sol N3): the "2020" release holds September 2019 data;
    later departmental releases and the NISTA reports are at 31 March of the release year."""
    return dt.date(2019, 9, 30) if v == 2020 else dt.date(v, 3, 31)


def ph4(V):
    """Sol M3 / N2: (a) value conflicts among duplicate IDs within a vintage; (b) B1 on the pre-registered
    panel (2020-2024, exact dates only) after mapping the DHSC prefix change DH_ -> DOH_."""
    conflicts, dups = [], 0
    for v, recs in V.items():
        seen = {}
        for r in recs:
            if r["id"] in seen:
                dups += 1
                if (seen[r["id"]]["end_raw"], seen[r["id"]]["dca"]) != (r["end_raw"], r["dca"]):
                    conflicts.append((v, r["id"]))
            seen[r["id"]] = r
    rng = random.Random(E.SEED)
    panel = defaultdict(dict)
    remapped = set()
    for v, recs in V.items():
        if v > 2024:
            continue
        for r in recs:
            gid = r["id"]
            if gid.startswith("DH_"):
                remapped.add(gid)
                gid = "DOH_" + gid[3:]
            e = E.pdate(r["end_raw"])
            if e:
                panel[gid][v] = e
    slips = [(d[max(d)] - d[min(d)]).days / 365.25 for d in panel.values() if len(d) >= 2]
    return dict(duplicate_ids_within_vintage=dups, duplicate_value_conflicts=conflicts, ids_remapped_DH_to_DOH=len(remapped),
                b1_with_crosswalk=dict(n=len(slips), share_slip_gt0=sum(x > 0 for x in slips) / len(slips),
                                       share_slip_ge1y=sum(x >= 1 for x in slips) / len(slips), median_slip_years=E.median(slips)))


def ph3(V):
    out = {}
    for v in sorted(V):
        c = Counter()
        for r in V[v]:
            t = r["end_raw"].strip()
            if E.pdate(t):
                c["date"] += 1
            elif re.search(r"low\s*:", t, re.I):
                c["range"] += 1
            elif re.search(r"exempt", t, re.I):
                c["exempt"] += 1
            elif not t:
                c["blank"] += 1
            else:
                c["other_text"] += 1
        n = sum(c.values())
        out[v] = dict(n=n, **{k: c[k] for k in ("date", "range", "exempt", "blank", "other_text")},
                      share_not_date=1 - c["date"] / n)
    return out


def ph2():
    import csv
    rows = list(csv.DictReader(open(E.DATA / "pins/applications.csv", encoding="utf-8-sig")))
    P = []
    for r in rows:
        rec, dec = E.pdate(r["Date of recommendation"]), E.pdate(r["Date of decision"])
        if rec and dec:
            P.append(((dec - rec).days, dec.year, r["Project reference"], r["Project name"]))
    def grp(y):
        for lo, hi in ((2012, 2015), (2016, 2019), (2020, 2023), (2024, 2026)):
            if lo <= y <= hi:
                return f"{lo}-{hi}"
    g = defaultdict(list)
    for d, y, *_ in P:
        if grp(y):
            g[grp(y)].append(d)
    rng = random.Random(E.SEED)
    x0 = [d for d in g["2012-2015"] if d <= 365]
    x1 = [d for d in g["2020-2023"] if d <= 365]
    mean = lambda x: sum(x) / len(x)
    long_cases = sorted([dict(days=d, decision_year=y, ref=ref, name=nm) for d, y, ref, nm in P if d > 365], key=lambda x: -x["days"])
    return dict(median_S5_by_decision_period={k: dict(n=len(v), median=E.median(v), p75=E.quantile(v, 0.75)) for k, v in sorted(g.items())},
                mean_change_excl_over_365=dict(change=mean(x1) - mean(x0), ci95=E.boot_diff(x0, x1, mean, rng),
                                               n0=len(x0), n1=len(x1)),
                cases_over_365_days=long_cases,
                main_contributor_note="A2 (pre-registered) S2 change is +48.7 days; with S5 > 365 excluded the S5 change is the figure above, so S2 is the larger")


if __name__ == "__main__":
    V = gmpp_rows()
    out = dict(PH1_mid=ph1(V, "Mid"), PH1_high=ph1(V, "High"), PH2=ph2(), PH3=ph3(V), PH4=ph4(V))
    (E.OUT / "posthoc.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "PH2"}, indent=1, default=str)[:3000])
    print(json.dumps({k: v for k, v in out["PH2"].items() if k != "cases_over_365_days"}, indent=1))
    print(len(out["PH2"]["cases_over_365_days"]), out["PH2"]["cases_over_365_days"][:6])
