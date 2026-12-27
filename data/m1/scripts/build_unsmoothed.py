"""Build the Amendment 4 sensitivity panels (unsmoothed productivity).

S1: LAD panel. gva_per_hour_nominal := balanced GVA, current prices (Table 3, all-industry total, GBP m)
    / (weekly hours from the LAD productivity workbook x 52).
S2: ITL3 panel. gva_per_hour_nominal := Table A4 (current price, unsmoothed, GBP per hour), English ITL3 outside
    London; an ITL3 is treated in year g if >= 50% of its LAD population (2023) is in CAs with treatment year g.
Writes data/m1/panel_s1.csv, data/m1/panel_s2_itl3.csv, data/m1/treatment_s2_itl3.csv, data/m1/s2_itl3_mapping.csv.
"""
import json, pathlib, sys
import openpyxl, pandas as pd

ROOT = pathlib.Path(sys.argv[1]).resolve()          # project root
RAW, OUT = ROOT / "data/raw", ROOT / "data/m1"
panel = pd.read_csv(OUT / "panel.csv")
treat = pd.read_csv(OUT / "treatment.csv")
ALIAS = {"E08000016": "E08000038", "E08000019": "E08000039"}

# ---- S1 -------------------------------------------------------------------------------------------
rows = []
for f in sorted((RAW / "ons_gva_balanced_lad").glob("*.xlsx")):
    ws = openpyxl.load_workbook(f, read_only=True)["Table 3"]
    it = ws.iter_rows(values_only=True); next(it); hdr = [str(c) for c in next(it)]
    for r in it:
        if r and r[3] == "Total":
            for y, v in zip(hdr[5:], r[5:]):
                if y.isdigit() and v not in (None, "", "[x]", "[c]"):
                    rows.append((ALIAS.get(r[1], r[1]), int(y), float(v)))
gva = pd.DataFrame(rows, columns=["lad_code", "year", "gva_cp_gbp_m"])
missing = sorted(set(panel.lad_code) - set(gva.lad_code))
print("S1: GVA LADs", gva.lad_code.nunique(), "| panel LADs without GVA:", missing)
s1 = panel.drop(columns=["gva_per_hour_nominal"]).merge(gva, on=["lad_code", "year"], how="left")
s1["gva_per_hour_nominal"] = s1["gva_cp_gbp_m"] * 1e6 / (s1["hours_worked"] * 52)
s1.to_csv(OUT / "panel_s1.csv", index=False)
print("S1 rows with outcome:", int(s1.gva_per_hour_nominal.notna().sum()), "years",
      int(s1.loc[s1.gva_per_hour_nominal.notna(), "year"].min()), "-", int(s1.loc[s1.gva_per_hour_nominal.notna(), "year"].max()))

# ---- S2 -------------------------------------------------------------------------------------------
lk = pd.DataFrame([x["attributes"] for x in json.load(open(RAW / "ons_lookup_lad24_itl325/lookup.json"))["features"]])
lc = [c for c in lk.columns if c.startswith("LAD")][0]
lk = lk[[lc, "ITL325CD", "ITL325NM", "ITL125CD"]].drop_duplicates(lc).rename(columns={lc: "lad_code"})
lk["lad_code"] = lk["lad_code"].map(lambda c: ALIAS.get(c, c))
pop = panel[panel.year == 2023][["lad_code", "population"]]
g = treat.groupby("lad_code").agg(g=("treatment_year", "min"), deal=("deal_year", "min"), ca=("ca_name", "first"))
m = lk.merge(pop, on="lad_code", how="inner").merge(g, left_on="lad_code", right_index=True, how="left")
m = m[m["ITL125CD"] != "TLI"]                       # panel already excludes London
recs = []
for code, d in m.groupby("ITL325CD"):
    tot = d.population.sum(); best = None
    for gy, dd in d[d.g.notna()].groupby("g"):
        share = dd.population.sum() / tot
        if share >= 0.5:
            best = (int(gy), int(dd.deal.min()), dd.ca.mode().iloc[0], share)
    any_ca = d.g.notna().any()
    recs.append({"itl3": code, "name": d.ITL325NM.iloc[0], "n_lads": len(d),
                 "ca_pop_share": d.loc[d.g.notna(), "population"].sum() / tot,
                 "status": "treated" if best else ("dropped_mixed" if any_ca else "control"),
                 "treatment_year": best[0] if best else None, "deal_year": best[1] if best else None,
                 "ca_name": best[2] if best else None})
mp = pd.DataFrame(recs); mp.to_csv(OUT / "s2_itl3_mapping.csv", index=False)
print("S2 ITL3 status:", mp.status.value_counts().to_dict())

ws = openpyxl.load_workbook(RAW / "ons_productivity_itl3/labourproductivityitls2026.xlsx", read_only=True)["A4"]
it = list(ws.iter_rows(values_only=True)); hdr = it[4]
yrs = [(i, int(str(h).split("_")[1])) for i, h in enumerate(hdr) if h and str(h).startswith("Pounds_")]
p2 = [(r[1], y, float(r[i])) for r in it[5:] if r and r[0] == "ITL3" for i, y in yrs if r[i] not in (None, "", "[x]")]
p2 = pd.DataFrame(p2, columns=["lad_code", "year", "gva_per_hour_nominal"])     # 'lad_code' = unit id for estimate.py
keep = mp[mp.status != "dropped_mixed"]
p2 = p2[p2.lad_code.isin(keep.itl3)]
p2["utla_code"] = p2["lad_code"]; p2["rgn_name"] = ""
p2.to_csv(OUT / "panel_s2_itl3.csv", index=False)
t2 = keep[keep.status == "treated"].rename(columns={"itl3": "lad_code"})[["lad_code", "ca_name", "treatment_year", "deal_year"]]
t2.to_csv(OUT / "treatment_s2_itl3.csv", index=False)
print("S2 units", p2.lad_code.nunique(), "treated", len(t2), "CAs", t2.ca_name.nunique(), "years", p2.year.min(), "-", p2.year.max())
