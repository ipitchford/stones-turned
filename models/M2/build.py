"""Build the M2 analysis panel (PREREG.md + Amendment 1). Writes data/m2/panel.csv, attribution.csv, build_log.txt."""
import json, re, sys, pathlib
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import ods

ROOT = pathlib.Path(__file__).resolve().parents[2]; RAW = ROOT / "data/raw"; OUT = ROOT / "data/m2"; OUT.mkdir(exist_ok=True)
log = []
def L(*a): log.append(" ".join(str(x) for x in a)); print(*a)

def norm(s):
    s = str(s).lower().replace("&", "and").replace(",", "").replace("*", "")
    s = re.sub(r"\b(london borough of|borough|district|city|metropolitan|county|council|royal|of|the|mbc|bc|dc|cc)\b", " ", s)
    return re.sub(r"[^a-z]", "", s)

ALIAS = {"bcp": "bournemouthchristchurchandpoole"}

# ---- need index, categories --------------------------------------------------------------------
def index(f, sheet):
    d = pd.read_excel(RAW / "m2_probe" / f, sheet_name=sheet)
    d = d[d.iloc[:, 0].astype(str).str.startswith("E")].iloc[:, :5]
    d.columns = ["code", "name", "score", "rank", "cat_model"]
    return d
I = {1: index("luf_r1_prioritisation_model.xlsx", "England_index-categories"),
     2: index("luf_r2_prioritisation_model_v02.xlsx", "England_index-categories_R2")}
CUT = {1: (93.5, 201.5), 2: (100.5, 198.5)}

def published(f):
    rows = []
    for r in pd.read_excel(RAW / "m2_probe" / f, header=None).itertuples(index=False):
        vals = [v for v in r if pd.notna(v)]
        if len(vals) >= 3 and str(vals[0]).strip() in ("England",):
            rows.append((norm(vals[1]), int(float(vals[-1]))))
    return dict(rows)
PUB = {1: published("luf_r1_priority_category.xlsx"), 2: published("luf_r2_priority_category.xlsx")}

# ---- population ------------------------------------------------------------------------------------
# Order of preference (Nomis NM_2002_1 now blanks districts abolished since 2020):
#   1. ONS mid-year estimate for the round's year on matching boundaries;  2. Census 2021 usual residents (2022 districts);
#   3. R1 Northamptonshire districts (abolished April 2021): Census 2011 scaled to the successor unitary's Census 2021 total.
def mye(f):
    d = pd.read_csv(RAW / "nomis_popest_m2" / f).dropna(subset=["OBS_VALUE"]); return dict(zip(d.GEOGRAPHY_CODE, d.OBS_VALUE))
pop20, pop21 = mye("pop_TYPE434_2020.csv"), mye("pop_TYPE432_2021.csv")
c21 = pd.read_csv(RAW / "nomis_popest_m2/census2021_TYPE154.csv"); c21 = c21[c21.C2021_RESTYPE_3_NAME.str.startswith("Total")]
c21 = dict(zip(c21.GEOGRAPHY_CODE, c21.OBS_VALUE))
c11 = pd.read_csv(RAW / "nomis_popest_m2/census2011_TYPE464.csv"); c11 = dict(zip(c11.GEOGRAPHY_CODE, c11.OBS_VALUE))
BUCKS = ["E07000004", "E07000005", "E07000006", "E07000007"]          # merged into E06000060 in April 2020
NORTHANTS = {"E06000061": ["E07000150", "E07000152", "E07000153", "E07000156"], "E06000062": ["E07000151", "E07000154", "E07000155"]}
POPSRC = {1: {}, 2: {}}
for rnd, d in ((1, pop20), (2, pop21)):
    for k in list(c21):
        if k not in d: d[k] = c21[k]; POPSRC[rnd][k] = "census2021"
for uni, ds in NORTHANTS.items():
    s = sum(c11[x] for x in ds)
    for x in ds:
        if x not in pop20: pop20[x] = c21[uni] * c11[x] / s; POPSRC[1][x] = "census2011_scaled"
POP = {1: pop20, 2: pop21}

# ---- upper-tier membership -------------------------------------------------------------------------
def utla(dirname, a, b):
    f = json.load(open(RAW / dirname / "lookup.json"))["features"]
    m = {}
    for x in f:
        at = x["attributes"]; m.setdefault(norm(at[b]), []).append(at[a])
    return m
UT = {1: utla("ons_lookup_lad20_utla20", "LTLA20CD", "UTLA20NM"), 2: utla("ons_lookup_lad21_utla21", "LTLA21CD", "UTLA21NM")}
CA = {"liverpoolregion": ["Halton", "Knowsley", "Liverpool", "St. Helens", "Sefton", "Wirral"],
      "teesvalleycombinedauthority": ["Darlington", "Hartlepool", "Middlesbrough", "Redcar and Cleveland", "Stockton-on-Tees"],
      "westyorkshirecombinedauthority": ["Bradford", "Calderdale", "Kirklees", "Leeds", "Wakefield"],
      "northeastcombinedauthority": ["County Durham", "Gateshead", "South Tyneside", "Sunderland"],
      "cambridgeshireandpeterboroughcombinedauthority": ["Peterborough", "Cambridge", "East Cambridgeshire", "Fenland", "Huntingdonshire", "South Cambridgeshire"]}
# Amendment 1: place named in the bid -> council(s). Post-results corrections 2026-12-20 (Sol review + re-implementation):
#   A16 Corridor is a road, not a named place -> primary rule; Exceat Bridge also Wealden; East Lancashire = 4 districts
#   (Lancashire FBC); Mid-Staffordshire = East Staffordshire, Cannock Chase, Stafford (Staffordshire BSIP).
PLACE = {("Derbyshire", "South Derby Growth Zone"): ["South Derbyshire", "Derby"],
         ("East Sussex", "Exceat Bridge"): ["Lewes", "Wealden"],
         ("Gloucestershire", "Gloucester Docks"): ["Gloucester"],
         ("Somerset", "Bridgwater"): ["Sedgemoor"],
         ("Cumbria County Council", "Energy Coast"): ["Allerdale", "Copeland"],
         ("Devon County Council", "Exmouth"): ["East Devon"],
         ("Kent County Council*", "Dover"): ["Dover"],
         ("Lancashire County Council*", "East Lancashire"): ["Burnley", "Hyndburn", "Pendle", "Rossendale"],
         ("Norfolk County Council*", "King's Lynn"): ["King's Lynn and West Norfolk"],
         ("Staffordshire County Council", "Mid-Staffordshire"): ["East Staffordshire", "Cannock Chase", "Stafford"],
         ("Cambridgeshire and Peterborough Combined Authority*", "Peterborough Station"): ["Peterborough"],
         ("Greater London Authority*", "Colindale and Leyton"): ["Barnet", "Waltham Forest"]}

rows, attr = [], []
NONENG = {}
for rnd, f, namecol in [(1, "luf_r1_successful_bids.ods", 1), (2, "luf_r2_successful_bids.ods", 1)]:
    idx = I[rnd]; by = {norm(n): c for c, n in zip(idx.code, idx.name)}
    by.update({k: by[v] for k, v in ALIAS.items() if v in by})
    names = dict(zip(idx.code, idx.name))
    def codes(lst): return [by[norm(n)] for n in lst if norm(n) in by]
    bids = ods.read(RAW / "m2_probe" / f)[1:]
    for b in bids:
        if len(b) < 5 or not str(b[-1]).replace(".", "").isdigit():
            continue
        if rnd == 2 and b[3] != "England":
            NONENG[rnd] = NONENG.get(rnd, 0) + 1; continue
        who, bidname, val = b[1], b[3] if rnd == 1 else b[2], float(b[-1])
        k = norm(ALIAS.get(norm(who), who))
        if k in by:
            prim, kind = [by[k]], "single"
        elif norm(who) in CA or k in CA:
            prim, kind = codes(CA.get(norm(who), CA.get(k))), "combined_authority"
        elif norm(who).startswith("greaterlondon"):
            prim, kind = [c for c in idx.code if c.startswith("E09")], "GLA"
        elif k in UT[rnd]:
            if all(c.startswith("W") for c in UT[rnd][k]):
                NONENG[rnd] = NONENG.get(rnd, 0) + 1; continue                                   # Welsh principal area (R1 list has no country column)
            prim, kind = [c for c in UT[rnd][k] if c in names], "county"
        else:
            if rnd == 1:
                NONENG[rnd] = NONENG.get(rnd, 0) + 1; continue   # Scotland, NI (R1 has no country column)
            prim, kind = [], "unmatched"
        alt = prim
        for (w, frag), places in PLACE.items():
            if w == who and frag.lower() in bidname.lower():
                alt = codes(places)
        attr.append({"round": rnd, "applicant": who, "bid": bidname, "value": val, "kind": kind,
                     "primary": ";".join(prim), "place_specific": ";".join(alt)})
        if not prim:
            L("UNMATCHED", rnd, who, bidname); continue
attr = pd.DataFrame(attr); attr.to_csv(OUT / "attribution.csv", index=False)
L("non-English bids excluded:", NONENG)
L("bids attributed:", attr.groupby(["round", "kind"]).size().to_dict())

for rnd in (1, 2):
    idx = I[rnd].copy(); a = attr[attr["round"] == rnd]
    for col, tag in [("primary", ""), ("place_specific", "p")]:
        y1 = {c: 0 for c in idx.code}; y2 = {c: 0.0 for c in idx.code}; y1s = {c: 0 for c in idx.code}; y2s = {c: 0.0 for c in idx.code}
        for _, b in a.iterrows():
            cs = [c for c in b[col].split(";") if c]
            if not cs: continue
            tot = sum(POP[rnd].get(c, 0) for c in cs)
            for c in cs:
                y1[c] = 1; y2[c] += b["value"] * POP[rnd].get(c, 0) / tot
                if b["kind"] == "single":
                    y1s[c] = 1; y2s[c] += b["value"]
        idx["y1" + tag] = idx.code.map(y1); idx["y2" + tag + "_gbp"] = idx.code.map(y2)
        if tag == "":
            idx["y1_single"] = idx.code.map(y1s); idx["y2_single_gbp"] = idx.code.map(y2s)
    idx["round"] = rnd; idx["population"] = idx.code.map(POP[rnd]); idx["pop_source"] = idx.code.map(POPSRC[rnd]).fillna("mye")
    L("round", rnd, "population sources:", idx.pop_source.value_counts().to_dict())
    missing = idx[idx.population.isna()]
    if len(missing): L("round", rnd, "no population:", missing.name.tolist())
    for c in ["y2_gbp", "y2p_gbp", "y2_single_gbp"]:
        idx[c.replace("_gbp", "_per_head")] = idx[c] / idx.population
    idx["district"] = idx.code.str.startswith("E07").astype(int)
    idx["cat_published"] = idx.name.map(lambda n: PUB[rnd].get(norm(n)))
    c1, c2 = CUT[rnd]
    idx["cat_rank_rule"] = (idx["rank"] > c1).astype(int) + (idx["rank"] > c2).astype(int) + 1
    mm = idx[(idx.cat_published.notna()) & (idx.cat_published != idx.cat_rank_rule)]
    L("round", rnd, "LAs", len(idx), "| published category missing:", int(idx.cat_published.isna().sum()),
      "| model cat != rank rule:", int((idx.cat_model != idx.cat_rank_rule).sum()), "| published != rank rule:", len(mm))
    if len(mm): L("   mismatches:", mm[["name", "rank", "cat_published", "cat_rank_rule"]].values.tolist())
    rows.append(idx)
panel = pd.concat(rows); panel.to_csv(OUT / "panel.csv", index=False)
(OUT / "build_log.txt").write_text("\n".join(log) + "\n")
