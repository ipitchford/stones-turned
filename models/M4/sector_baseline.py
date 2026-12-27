"""Post-results analysis (not pre-registered): M4's A1 Kaplan-Meier median, application to decision,
split by sector and application cohort. Written 2026-12-22 to archive the baseline used in the
outcome test of Recommendation A11-04. Same register, snapshot date, sector coding and event rules as A1.

python -I models/M4/sector_baseline.py -> models/M4/results/sector_a1.json
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import estimate as E  # noqa: E402

SECT = {"EN": "energy", "TR": "transport", "WA": "water", "WW": "water", "WS": "waste", "BC": "business"}


def cohort(y):
    for lo, hi in ((2011, 2014), (2015, 2018), (2019, 2022), (2023, 2026)):
        if lo <= y <= hi:
            return f"{lo}-{hi}"


def km(obs):
    times = sorted({t for t, e in obs if e == 1})
    s, curve = 1.0, []
    for t in times:
        n = sum(1 for u, _ in obs if u >= t)
        d = sum(1 for u, e in obs if u == t and e == 1)
        s *= 1 - d / n
        curve.append((t, s))
    med = next((t for t, v in curve if v <= 0.5), None)
    return dict(n=len(obs), decided=sum(e == 1 for _, e in obs), withdrawn=sum(e == 2 for _, e in obs),
                censored=sum(e == 0 for _, e in obs), median_days=med)


rows = list(csv.DictReader(open(E.DATA / "pins/applications.csv", encoding="utf-8-sig")))
data = defaultdict(list)
for r in rows:
    if not re.fullmatch(r"[A-Z]{2}\d{6,7}", (r.get("Project reference") or "").strip()):
        continue
    app, dec, wd = (E.pdate(r[k]) for k in ("Date of application", "Date of decision", "Date withdrawn"))
    if wd and app and wd < app:
        wd = None
    if not app or not cohort(app.year):
        continue
    sec = SECT.get(r["Application type"].strip()[:2].upper(), "other")
    obs = ((dec - app).days, 1) if dec else ((wd - app).days, 2) if wd else ((E.SNAP - app).days, 0)
    data[(sec, cohort(app.year))].append(obs)

out = {"note": "post-results; not pre-registered; snapshot " + str(E.SNAP),
       "cells": {f"{s}|{c}": km(v) for (s, c), v in sorted(data.items())}}
(E.OUT / "sector_a1.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out["cells"].get("energy|2019-2022")))
