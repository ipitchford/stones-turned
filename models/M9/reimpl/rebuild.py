#!python3
"""Blind replication of SPEC.md using only the files in data/.

Run with:
    python3 -I rebuild.py

The script writes RESULTS.json and RESULTS.md beside itself.  All random
resampling is deterministic from SEED.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import statsmodels.api as sm
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SEED = 20261223
N_BOOT = 499
PERIODS = {
    "early_2004_2006": (2004, 2006),
    "main_2017_2019": (2017, 2019),
    "late_2019_2021": (2019, 2021),
}
CORE_PEERS = ["FR", "DE", "IT", "ES", "NL"]
OPTIONAL_PEERS = ["BE", "AT", "DK", "SE", "FI", "NO", "CH", "IE"]
EIGHT_CODES = ["UK002F", "UK008F", "UK003F", "UK006F", "UK010F", "UK011F", "UK013F", "UK029F"]
EIGHT_LABELS = {
    "UK002F": "Birmingham / West Midlands",
    "UK008F": "Manchester",
    "UK003F": "Leeds",
    "UK006F": "Liverpool",
    "UK010F": "Sheffield",
    "UK011F": "Bristol",
    "UK013F": "Newcastle",
    "UK029F": "Nottingham",
}
CITY_ITL3 = {
    "Newcastle": ["TLC43", "TLC44"],
    "Manchester": ["TLD33", "TLD34", "TLD35", "TLD36", "TLD37"],
    "Liverpool": ["TLD71", "TLD72", "TLD73", "TLD74"],
    "Sheffield": ["TLE32", "TLE33", "TLE34"],
    "Leeds": ["TLE41", "TLE42", "TLE44", "TLE45"],
    "Nottingham": ["TLF14", "TLF16"],
    "Birmingham": ["TLG31", "TLG32", "TLG36", "TLG37", "TLG38", "TLG39"],
    "Bristol": ["TLK51", "TLK52"],
}
INDUSTRIES = ["AB", "C", "DE", "F", "G", "H", "I", "J", "K", "M", "N", "O", "P", "Q", "R", "S", "T"]
DECOMP_INDUSTRIES = [x for x in INDUSTRIES if x != "T"]
INDUSTRY_LABELS = {
    "AB": "Agriculture, forestry, fishing, mining and quarrying",
    "C": "Manufacturing",
    "DE": "Utilities, water, sewerage and waste",
    "F": "Construction",
    "G": "Wholesale and retail trade; motor repair",
    "H": "Transportation and storage",
    "I": "Accommodation and food services",
    "J": "Information and communication",
    "K": "Financial and insurance activities",
    "M": "Professional, scientific and technical activities",
    "N": "Administrative and support services",
    "O": "Public administration and defence",
    "P": "Education",
    "Q": "Human health and social work",
    "R": "Arts, entertainment and recreation",
    "S": "Other services",
    "T": "Household activities",
}


def pct_interval(values: Iterable[float]) -> list[float | None]:
    a = np.asarray(list(values), dtype=float)
    a = a[np.isfinite(a)]
    if len(a) == 0:
        return [None, None]
    return [float(np.quantile(a, 0.025)), float(np.quantile(a, 0.975))]


def estimate(value: float, draws: Iterable[float], scale: float = 1.0) -> dict:
    interval = pct_interval(draws)
    return {
        "estimate": float(value * scale) if np.isfinite(value) else None,
        "ci95": [x * scale if x is not None else None for x in interval],
    }


def fe_slope(frame: pd.DataFrame, y_col: str = "log_prod", group_col: str = "boot_country") -> float:
    x = frame["log_pop"].to_numpy(float)
    y = frame[y_col].to_numpy(float)
    g = frame[group_col]
    xw = x - pd.Series(x).groupby(g.to_numpy()).transform("mean").to_numpy()
    yw = y - pd.Series(y).groupby(g.to_numpy()).transform("mean").to_numpy()
    den = float(xw @ xw)
    return float((xw @ yw) / den) if den > 0 else math.nan


def simple_slope(frame: pd.DataFrame, y_col: str = "log_prod") -> float:
    x = frame["log_pop"].to_numpy(float)
    y = frame[y_col].to_numpy(float)
    xc = x - x.mean()
    return float((xc @ (y - y.mean())) / (xc @ xc))


def robust_simple_se(frame: pd.DataFrame, y_col: str = "log_prod") -> tuple[float, float]:
    X = sm.add_constant(frame["log_pop"].to_numpy(float))
    fit = sm.OLS(frame[y_col].to_numpy(float), X).fit(cov_type="HC3")
    return float(fit.params[1]), float(fit.bse[1])


def robust_fe_se(frame: pd.DataFrame, y_col: str = "log_prod", group_col: str = "country") -> tuple[float, float]:
    dummies = pd.get_dummies(frame[group_col], drop_first=True, dtype=float)
    X = np.column_stack([np.ones(len(frame)), frame["log_pop"].to_numpy(float), dummies.to_numpy(float)])
    fit = sm.OLS(frame[y_col].to_numpy(float), X).fit(
        cov_type="cluster", cov_kwds={"groups": frame[group_col].to_numpy(), "use_correction": True}
    )
    return float(fit.params[1]), float(fit.bse[1])


def weighted_productivity(frame: pd.DataFrame) -> float:
    emp = frame["emp_filled"].to_numpy(float)
    return float(np.sum(frame["prod"].to_numpy(float) * emp) / np.sum(emp))


def ratio_2_9_to_lower(frame: pd.DataFrame, resample: bool = False, rng: np.random.Generator | None = None) -> float:
    ranked = frame.sort_values("pop", ascending=False).reset_index(drop=True)
    high = ranked.iloc[1:9]
    low = ranked.iloc[9:]
    if len(high) != 8 or len(low) < 5:
        return math.nan
    if resample:
        assert rng is not None
        high = high.iloc[rng.integers(0, len(high), len(high))]
        low = low.iloc[rng.integers(0, len(low), len(low))]
    return weighted_productivity(high) / weighted_productivity(low)


def remove_largest(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.loc[frame.groupby("country")["pop"].transform("max") != frame["pop"]].copy()


def load_economy() -> tuple[pd.DataFrame, pd.DataFrame]:
    raw = pd.read_csv(DATA / "economy.csv")
    raw[["city_code", "city_name"]] = raw["REF_AREA: Reference area"].str.split(": ", n=1, expand=True)
    raw["country"] = raw["city_code"].str.extract(r"^([A-Z]+)")
    raw["unit"] = raw["UNIT_MEASURE: Unit of measure"].str.split(":").str[0]
    raw["year"] = pd.to_numeric(raw["TIME_PERIOD: Time period"])
    multiplier = pd.to_numeric(raw["UNIT_MULT: Unit multiplier"].str.split(":").str[0])
    raw["value_scaled"] = pd.to_numeric(raw["OBS_VALUE: Observation value"]) * np.power(10.0, multiplier)
    annual = (
        raw.groupby(["country", "city_code", "city_name", "year", "unit"], observed=True)["value_scaled"]
        .first().unstack("unit").reset_index()
    )
    annual["pop"] = annual["USD_PPP"] / annual["USD_PPP_PS"]
    return raw, annual


def make_period(annual: pd.DataFrame, years: tuple[int, int]) -> pd.DataFrame:
    lo, hi = years
    z = annual.loc[annual["year"].between(lo, hi)].copy()
    out = z.groupby(["country", "city_code", "city_name"], observed=True).agg(
        pop=("pop", "mean"), prod=("USD_PPP_WR", "mean"), emp=("PS", "mean"),
        pop_years=("pop", "count"), prod_years=("USD_PPP_WR", "count"), emp_years=("PS", "count"),
    ).reset_index()
    out = out.loc[(out["pop"] >= 250_000) & out["prod"].notna()].copy()
    out["emp_filled"] = out["emp"].fillna(0.47 * out["pop"])
    out["log_pop"] = np.log(out["pop"])
    out["log_prod"] = np.log(out["prod"])
    out["boot_country"] = out["country"]
    return out


def eligible_peers(frame: pd.DataFrame) -> list[str]:
    counts = frame.groupby("country").size()
    return [c for c in CORE_PEERS + OPTIONAL_PEERS if int(counts.get(c, 0)) >= 5]


def infer_uk_gdp_ppp(raw: pd.DataFrame, years: tuple[int, int]) -> float:
    """Infer national GDP from each FUA's GDP and rounded national percentage.

    A median is taken within year to damp the rounding in PT_NAT, then the
    available annual medians are averaged over the period.
    """
    lo, hi = years
    z = raw.loc[(raw["country"] == "UK") & raw["year"].between(lo, hi)]
    p = z.pivot_table(index=["city_code", "year"], columns="unit", values="value_scaled", aggfunc="first").reset_index()
    p = p.loc[(p["PT_NAT"] > 0) & p["USD_PPP"].notna()].copy()
    p["national"] = p["USD_PPP"] / (p["PT_NAT"] / 100.0)
    return float(p.groupby("year")["national"].median().mean())


def sample_rows(frame: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    return frame.iloc[rng.integers(0, len(frame), len(frame))].copy()


def sample_peer_pool(frame: pd.DataFrame, peers: list[str], rng: np.random.Generator, omit_largest: bool) -> pd.DataFrame:
    chosen = rng.choice(peers, size=len(peers), replace=True)
    pieces = []
    for j, c in enumerate(chosen):
        g = frame.loc[frame["country"] == c].sort_values("pop", ascending=False)
        if omit_largest:
            g = g.iloc[1:]
        s = sample_rows(g, rng)
        s["boot_country"] = f"{c}_{j}"
        pieces.append(s)
    return pd.concat(pieces, ignore_index=True)


def wild_slope_difference_p(frame: pd.DataFrame, peers: list[str], n_draws: int, rng: np.random.Generator) -> float:
    peer = remove_largest(frame.loc[frame["country"].isin(peers)]).copy()
    uk = frame.loc[frame["country"] == "UK"].sort_values("pop", ascending=False).iloc[1:].copy()
    both = pd.concat([peer, uk], ignore_index=True)
    common = fe_slope(both.assign(boot_country=both["country"]), group_col="boot_country")
    means_x = both.groupby("country")["log_pop"].transform("mean")
    means_y = both.groupby("country")["log_prod"].transform("mean")
    fitted = means_y + common * (both["log_pop"] - means_x)
    resid = both["log_prod"] - fitted
    observed = simple_slope(uk) - fe_slope(peer.assign(boot_country=peer["country"]))
    _, peer_se = robust_fe_se(peer)
    _, uk_se = robust_simple_se(uk)
    observed_t = observed / math.sqrt(peer_se**2 + uk_se**2)
    stats = []
    countries = peer["country"].unique().tolist()
    for _ in range(n_draws):
        signs = {c: rng.choice([-1.0, 1.0]) for c in countries}
        mult = np.array([
            (rng.choice([-1.0, 1.0]) if c == "UK" else signs[c]) for c in both["country"]
        ])
        b = both.copy()
        b["log_prod_star"] = fitted.to_numpy() + resid.to_numpy() * mult
        bp = b.loc[b["country"].isin(peers)].copy()
        bu = b.loc[b["country"] == "UK"].copy()
        dp, sep = robust_fe_se(bp, "log_prod_star")
        du, seu = robust_simple_se(bu, "log_prod_star")
        stats.append((du - dp) / math.sqrt(sep**2 + seu**2))
    return float((1 + np.sum(np.abs(stats) >= abs(observed_t))) / (n_draws + 1))


def anchor1(frame: pd.DataFrame, peer_slope: float) -> tuple[float, dict, pd.DataFrame]:
    uk = frame.loc[frame["country"] == "UK"].copy()
    base = uk.loc[uk["pop"].between(250_000, 600_000) & ~uk["city_code"].isin(EIGHT_CODES)].copy()
    targets = uk.set_index("city_code").loc[EIGHT_CODES].reset_index()
    base_log_prod = float(base["log_prod"].mean())
    base_log_pop = float(base["log_pop"].mean())
    targets["counterfactual_prod"] = np.exp(base_log_prod + peer_slope * (targets["log_pop"] - base_log_pop))
    targets["actual_output"] = targets["prod"] * targets["emp_filled"]
    targets["gap_output"] = (targets["counterfactual_prod"] - targets["prod"]) * targets["emp_filled"]
    shortfall = float(targets["gap_output"].sum() / targets["actual_output"].sum())
    detail = {
        "base_city_count": int(len(base)),
        "base_geometric_mean_population": float(math.exp(base_log_pop)),
        "base_geometric_mean_productivity": float(math.exp(base_log_prod)),
    }
    return shortfall, detail, targets


def anchor2(frame: pd.DataFrame, peers: list[str]) -> tuple[float, float, float, list[str]]:
    eligible = [c for c in peers if len(frame.loc[frame["country"] == c]) >= 14]
    peer_ratios = [ratio_2_9_to_lower(frame.loc[frame["country"] == c]) for c in eligible]
    peer_mean = float(np.mean(peer_ratios))
    uk_ratio = ratio_2_9_to_lower(frame.loc[frame["country"] == "UK"])
    return peer_mean / uk_ratio - 1.0, uk_ratio, peer_mean, eligible


def period_analysis(
    frame: pd.DataFrame,
    peers: list[str],
    uk_gdp_ppp: float,
    uk_2024_pounds: float,
    rng: np.random.Generator,
) -> tuple[dict, dict[str, np.ndarray]]:
    peer_all = frame.loc[frame["country"].isin(peers)].copy()
    peer_ex = remove_largest(peer_all)
    uk_all = frame.loc[frame["country"] == "UK"].copy()
    uk_ex = uk_all.sort_values("pop", ascending=False).iloc[1:].copy()
    usa_all = frame.loc[frame["country"] == "USA"].copy()
    usa_ex = usa_all.sort_values("pop", ascending=False).iloc[1:].copy()

    peer_s, peer_se = robust_fe_se(peer_ex)
    uk_s, uk_se = robust_simple_se(uk_ex)
    usa_s, usa_se = robust_simple_se(usa_ex)
    peer_put, peer_put_se = robust_fe_se(peer_all)
    uk_put, uk_put_se = robust_simple_se(uk_all)
    usa_put, usa_put_se = robust_simple_se(usa_all)
    a1, a1_detail, targets = anchor1(frame, peer_s)
    a2, uk_ratio, peer_ratio, anchor2_peers = anchor2(frame, peers)
    target_output = float((targets["prod"] * targets["emp_filled"]).sum())

    draws = {k: [] for k in [
        "peer_slope", "uk_slope", "diff_slope", "usa_slope", "peer_put", "uk_put", "usa_put",
        "anchor1", "anchor2", "anchor1_worth", "anchor2_worth", "anchor1_share", "anchor2_share",
    ]}
    base = uk_all.loc[uk_all["pop"].between(250_000, 600_000) & ~uk_all["city_code"].isin(EIGHT_CODES)].copy()
    uk_rank = uk_all.sort_values("pop", ascending=False).reset_index(drop=True)
    uk_high, uk_low = uk_rank.iloc[1:9], uk_rank.iloc[9:]
    for _ in range(N_BOOT):
        bp = sample_peer_pool(frame, peers, rng, True)
        bp_all = sample_peer_pool(frame, peers, rng, False)
        bs = fe_slope(bp)
        bu = sample_rows(uk_ex, rng)
        bus = simple_slope(bu)
        bup = simple_slope(sample_rows(uk_all, rng))
        busa = simple_slope(sample_rows(usa_ex, rng))
        busap = simple_slope(sample_rows(usa_all, rng))
        bbase = sample_rows(base, rng)
        pred = np.exp(bbase["log_prod"].mean() + bs * (targets["log_pop"] - bbase["log_pop"].mean()))
        ba1 = float(np.sum((pred - targets["prod"]) * targets["emp_filled"]) / target_output)

        chosen = rng.choice(anchor2_peers, size=len(anchor2_peers), replace=True)
        ratios = [ratio_2_9_to_lower(frame.loc[frame["country"] == c], True, rng) for c in chosen]
        uh = sample_rows(uk_high, rng)
        ul = sample_rows(uk_low, rng)
        bur = weighted_productivity(uh) / weighted_productivity(ul)
        ba2 = float(np.mean(ratios) / bur - 1.0)
        for name, value in [
            ("peer_slope", bs), ("uk_slope", bus), ("diff_slope", bus - bs), ("usa_slope", busa),
            ("peer_put", fe_slope(bp_all)), ("uk_put", bup), ("usa_put", busap),
            ("anchor1", ba1), ("anchor2", ba2),
            ("anchor1_worth", ba1 * target_output / uk_gdp_ppp * uk_2024_pounds),
            ("anchor2_worth", ba2 * target_output / uk_gdp_ppp * uk_2024_pounds),
            ("anchor1_share", ba1 * target_output / uk_gdp_ppp),
            ("anchor2_share", ba2 * target_output / uk_gdp_ppp),
        ]:
            draws[name].append(value)
    draws = {k: np.asarray(v, dtype=float) for k, v in draws.items()}
    wild_p = wild_slope_difference_p(frame, peers, N_BOOT, rng)

    def worth(shortfall: float, key: str) -> dict:
        share = shortfall * target_output / uk_gdp_ppp
        return {
            "output_gap_usd_ppp": estimate(shortfall * target_output, draws[key] / uk_2024_pounds * uk_gdp_ppp),
            "share_of_inferred_uk_gdp_percent": estimate(share, draws[key.replace("worth", "share")], 100.0),
            "pounds_at_2024_national_total": estimate(share * uk_2024_pounds, draws[key]),
        }

    result = {
        "sample": {
            "peer_countries": peers,
            "peer_country_count": len(peers),
            "peer_city_count_excluding_largest": int(len(peer_ex)),
            "uk_city_count_excluding_london": int(len(uk_ex)),
            "usa_city_count_excluding_largest": int(len(usa_ex)),
            "inferred_uk_gdp_usd_ppp": uk_gdp_ppp,
        },
        "slopes": {
            "peer_country_fe": {**estimate(peer_s, draws["peer_slope"]), "cluster_robust_se": peer_se},
            "uk": {**estimate(uk_s, draws["uk_slope"]), "hc3_se": uk_se},
            "uk_minus_peer": {**estimate(uk_s - peer_s, draws["diff_slope"]), "wild_bootstrap_p_two_sided": wild_p},
            "usa": {**estimate(usa_s, draws["usa_slope"]), "hc3_se": usa_se},
        },
        "largest_city_put_back_check": {
            "peer_country_fe": {**estimate(peer_put, draws["peer_put"]), "cluster_robust_se": peer_put_se},
            "uk": {**estimate(uk_put, draws["uk_put"]), "hc3_se": uk_put_se},
            "usa": {**estimate(usa_put, draws["usa_put"]), "hc3_se": usa_put_se},
        },
        "anchor1": {
            "shortfall_percent": estimate(a1, draws["anchor1"], 100.0),
            **a1_detail,
            "worth": worth(a1, "anchor1_worth"),
            "city_counterfactuals": {
                EIGHT_LABELS[r.city_code]: {
                    "population": float(r.pop), "actual_productivity_usd_ppp_per_worker": float(r.prod),
                    "counterfactual_productivity_usd_ppp_per_worker": float(r.counterfactual_prod),
                } for r in targets.itertuples()
            },
        },
        "anchor2": {
            "shortfall_percent": estimate(a2, draws["anchor2"], 100.0),
            "uk_ratio_2_to_9_over_lower": uk_ratio,
            "mean_peer_ratio": peer_ratio,
            "peer_countries_with_at_least_14_cities": anchor2_peers,
            "worth_applied_to_named_eight": worth(a2, "anchor2_worth"),
        },
    }
    return result, draws


def workbook_rows(sheet: str) -> tuple[list[str], list[tuple]]:
    wb = load_workbook(DATA / "regionalgrossvalueaddedbalancedbyindustryandallinternationalterritoriallevelsitlregions.xlsx", read_only=True, data_only=True)
    ws = wb[sheet]
    it = ws.iter_rows(values_only=True)
    next(it)
    header = [str(x) if x is not None else "" for x in next(it)]
    return header, list(it)


def load_uk_2024_total() -> float:
    header, rows = workbook_rows("Table 1c")
    ix = header.index("2024")
    for row in rows:
        if row[0] == "UK" and str(row[2]) == "Total":
            return float(row[ix]) * 1_000_000.0
    raise ValueError("2024 UK total not found")


def load_part_b_units() -> pd.DataFrame:
    header, rows = workbook_rows("Table 3c")
    ix = header.index("2023")
    records = []
    for row in rows:
        code = str(row[2]).split(" ")[0]
        if code in INDUSTRIES:
            records.append({
                "itl3": str(row[0]), "itl3_name": str(row[1]), "industry": code,
                "gva": float(row[ix]) * 1_000_000.0,
            })
    gva = pd.DataFrame(records)
    if gva.groupby("itl3")["industry"].nunique().min() != len(INDUSTRIES):
        raise ValueError("Not every ITL3 has all required broad industry rows")

    with open(DATA / "lookup.json", encoding="utf-8") as f:
        look = pd.DataFrame([x["attributes"] for x in json.load(f)["features"]])
    england = look.loc[look["ITL125CD"].between("TLC", "TLK"), ["LAD24CD", "ITL325CD", "ITL125CD"]].drop_duplicates()
    if england.groupby("LAD24CD")["ITL325CD"].nunique().max() != 1:
        raise ValueError("An English LAD maps to more than one ITL3")
    bres = pd.read_csv(DATA / "bres_lad_ind_2023.csv")
    bres["section"] = bres["INDUSTRY_NAME"].str.extract(r"^([A-U])")
    bres["industry"] = bres["section"].replace({"A": "AB", "B": "AB", "D": "DE", "E": "DE"})
    bres = bres.loc[bres["industry"].isin(INDUSTRIES)].copy()
    bres["jobs"] = pd.to_numeric(bres["OBS_VALUE"])
    bres = bres.merge(england, left_on="GEOGRAPHY_CODE", right_on="LAD24CD", how="inner", validate="many_to_one")
    if bres["GEOGRAPHY_CODE"].nunique() != 296:
        raise ValueError("Not all 296 English BRES geographies mapped")
    jobs = bres.groupby(["ITL325CD", "ITL125CD", "industry"], as_index=False)["jobs"].sum()
    jobs = jobs.rename(columns={"ITL325CD": "itl3", "ITL125CD": "itl1"})
    units = gva.merge(jobs, on=["itl3", "industry"], how="inner", validate="one_to_one")
    if units["itl3"].nunique() != england["ITL325CD"].nunique():
        raise ValueError("GVA/jobs merge lost English ITL3 areas")
    return units


def aggregate_units(units: pd.DataFrame, codes: list[str]) -> pd.DataFrame:
    z = units.loc[units["itl3"].isin(codes)].groupby("industry", as_index=False)[["gva", "jobs"]].sum()
    z = z.set_index("industry").loc[INDUSTRIES].reset_index()
    z["output_per_job"] = np.divide(
        z["gva"], z["jobs"], out=np.full(len(z), np.nan, dtype=float), where=z["jobs"].to_numpy() != 0
    )
    return z


def kitagawa(target: pd.DataFrame, reference: pd.DataFrame, industries: list[str] | None = None) -> dict[str, float]:
    industries = DECOMP_INDUSTRIES if industries is None else industries
    t = target.set_index("industry").loc[industries]
    r = reference.set_index("industry").loc[industries]
    st, sr = t["jobs"] / t["jobs"].sum(), r["jobs"] / r["jobs"].sum()
    pt, pr = t["output_per_job"], r["output_per_job"]
    mix = float(np.sum((sr - st) * (pr + pt) / 2.0))
    within = float(np.sum((pr - pt) * (sr + st) / 2.0))
    gap = float(np.sum(sr * pr) - np.sum(st * pt))
    return {
        "target_output_per_job": float(np.sum(st * pt)),
        "reference_output_per_job": float(np.sum(sr * pr)),
        "gap_reference_minus_eight": gap,
        "industry_mix_component": mix,
        "within_industry_component": within,
        "industry_mix_share_of_gap": mix / gap if gap != 0 else math.nan,
        "identity_error": (mix + within) - gap,
    }


def resampled_aggregate(units: pd.DataFrame, codes: list[str], rng: np.random.Generator) -> pd.DataFrame:
    chosen = rng.choice(codes, size=len(codes), replace=True).tolist()
    pieces = []
    for j, code in enumerate(chosen):
        p = units.loc[units["itl3"] == code, ["industry", "gva", "jobs"]].copy()
        p["copy"] = j
        pieces.append(p)
    z = pd.concat(pieces).groupby("industry", as_index=False)[["gva", "jobs"]].sum()
    z = z.set_index("industry").loc[INDUSTRIES].reset_index()
    z["output_per_job"] = np.divide(
        z["gva"], z["jobs"], out=np.full(len(z), np.nan, dtype=float), where=z["jobs"].to_numpy() != 0
    )
    return z


def bootstrap_aggregate_arrays(
    units: pd.DataFrame, codes: list[str], rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return bootstrap GVA, jobs and output/job arrays, shape (draw, industry)."""
    indexed = units.set_index(["itl3", "industry"])
    gva = np.array([[indexed.loc[(c, i), "gva"] for i in INDUSTRIES] for c in codes], dtype=float)
    jobs = np.array([[indexed.loc[(c, i), "jobs"] for i in INDUSTRIES] for c in codes], dtype=float)
    counts = rng.multinomial(len(codes), np.full(len(codes), 1.0 / len(codes)), size=N_BOOT)
    bg = counts @ gva
    bj = counts @ jobs
    bp = np.divide(bg, bj, out=np.full_like(bg, np.nan), where=bj != 0)
    return bg, bj, bp


def part_b_analysis(units: pd.DataFrame, rng: np.random.Generator) -> tuple[dict, dict]:
    area_codes = {}
    for itl1 in sorted(units["itl1"].unique()):
        area_codes[f"ITL1 {itl1}"] = sorted(units.loc[units["itl1"] == itl1, "itl3"].unique())
    target_codes = sorted({c for codes in CITY_ITL3.values() for c in codes})
    itl3_names = units.drop_duplicates("itl3").set_index("itl3")["itl3_name"].to_dict()
    for code in target_codes:
        area_codes[f"ITL3 {code} — {itl3_names[code]}"] = [code]
    area_codes.update({f"City {name}": codes for name, codes in CITY_ITL3.items()})

    area_results = {}
    for label, codes in area_codes.items():
        point = aggregate_units(units, codes).set_index("industry")
        _, _, bp = bootstrap_aggregate_arrays(units, codes, rng)
        vals = {i: bp[:, j] for j, i in enumerate(INDUSTRIES)}
        area_results[label] = {
            i: {**estimate(float(point.loc[i, "output_per_job"]), vals[i]), "label": INDUSTRY_LABELS[i]}
            for i in INDUSTRIES
        }

    non_london_codes = sorted(units.loc[units["itl1"] != "TLI", "itl3"].unique())
    london_codes = sorted(units.loc[units["itl1"] == "TLI", "itl3"].unique())
    target = aggregate_units(units, target_codes)
    refs = {
        "england_excluding_london": aggregate_units(units, non_london_codes),
        "london": aggregate_units(units, london_codes),
    }
    decompositions = {}
    decomp_draws = {}
    for label, ref in refs.items():
        point = kitagawa(target, ref)
        rcodes = non_london_codes if label == "england_excluding_london" else london_codes
        tg, tj, tp = bootstrap_aggregate_arrays(units, target_codes, rng)
        rg, rj, rp = bootstrap_aggregate_arrays(units, rcodes, rng)
        ix = np.array([INDUSTRIES.index(i) for i in DECOMP_INDUSTRIES])
        tg, tj, tp, rg, rj, rp = tg[:, ix], tj[:, ix], tp[:, ix], rg[:, ix], rj[:, ix], rp[:, ix]
        st = tj / tj.sum(axis=1, keepdims=True)
        sr = rj / rj.sum(axis=1, keepdims=True)
        target_p = np.sum(st * tp, axis=1)
        reference_p = np.sum(sr * rp, axis=1)
        gap = reference_p - target_p
        mix = np.sum((sr - st) * (rp + tp) / 2.0, axis=1)
        within = np.sum((rp - tp) * (sr + st) / 2.0, axis=1)
        vals = {
            "target_output_per_job": target_p,
            "reference_output_per_job": reference_p,
            "gap_reference_minus_eight": gap,
            "industry_mix_component": mix,
            "within_industry_component": within,
            "industry_mix_share_of_gap": np.divide(mix, gap, out=np.full_like(mix, np.nan), where=gap != 0),
        }
        decompositions[label] = {
            k: estimate(v, vals[k]) if k != "identity_error" else v for k, v in point.items()
        }
        decomp_draws[label] = {k: np.asarray(v) for k, v in vals.items()}
    return {
        "year": 2023,
        "real_estate_excluded": True,
        "output_per_job_by_area_and_industry_gbp": area_results,
        "decompositions": decompositions,
        "target_itl3_count": len(target_codes),
        "england_excluding_london_itl3_count": len(non_london_codes),
        "london_itl3_count": len(london_codes),
    }, decomp_draws


def self_tests() -> list[dict]:
    tests = []
    # Exact within-group slope with different group intercepts.
    f = pd.DataFrame({
        "log_pop": [0.0, 1.0, 2.0, 0.0, 2.0, 4.0],
        "log_prod": [3.0, 3.5, 4.0, -2.0, -1.0, 0.0],
        "boot_country": ["a", "a", "a", "b", "b", "b"],
    })
    got = fe_slope(f)
    assert abs(got - 0.5) < 1e-12
    tests.append({"test": "country fixed-effect slope", "expected": 0.5, "observed": got, "passed": True})

    # Hand-check Kitagawa identity on two industries.
    t = pd.DataFrame({"industry": ["x", "y"], "gva": [80.0, 120.0], "jobs": [1.0, 3.0], "output_per_job": [80.0, 40.0]})
    r = pd.DataFrame({"industry": ["x", "y"], "gva": [180.0, 60.0], "jobs": [2.0, 2.0], "output_per_job": [90.0, 30.0]})
    d = kitagawa(t, r, ["x", "y"])
    assert abs(d["identity_error"]) < 1e-12
    tests.append({"test": "Kitagawa exact identity", "expected_error": 0.0, "observed_error": d["identity_error"], "passed": True})

    # Weighted productivity hand check.
    w = pd.DataFrame({"prod": [10.0, 20.0], "emp_filled": [1.0, 3.0]})
    got_w = weighted_productivity(w)
    assert abs(got_w - 17.5) < 1e-12
    tests.append({"test": "employment-weighted productivity", "expected": 17.5, "observed": got_w, "passed": True})
    return tests


AMBIGUITIES = [
    {
        "issue": "Whether the five named core peer countries are exempt from the five-city minimum.",
        "choice": "Applied the five-city minimum to every peer country; a country with no usable cities cannot enter a slope.",
    },
    {
        "issue": "Whether population should be the mean annual GDP/per-capita ratio or the ratio of period means.",
        "choice": "Computed annual GDP divided by annual GDP per person after applying unit multipliers, then averaged the available annual populations.",
    },
    {
        "issue": "Different variables sometimes have different numbers of available years within a period.",
        "choice": "Averaged every variable over its own available years, as the instruction says to average years available; did not impute missing years.",
    },
    {
        "issue": "The specification asks for robust country-clustered inference and a wild bootstrap, but the UK is only one country.",
        "choice": "Used country-clustered SEs for the peer FE slope, HC3 for UK and USA slopes, hierarchical country/city pairs bootstrap CIs, and a null-imposed hybrid wild test: one Rademacher sign per peer country and one per UK city.",
    },
    {
        "issue": "How to resample ranked cities for Anchor 2 without bootstrap draws deleting rank groups.",
        "choice": "Fixed the original rank strata (2-9 and 10+) and resampled cities with replacement within each stratum; resampled eligible peer countries with replacement.",
    },
    {
        "issue": "Anchor 2's UK ranks 2-9 are not exactly the named eight English cities (Glasgow enters and Nottingham does not).",
        "choice": "Estimated the prescribed national rank ratio literally, then applied its percentage shortfall to the actual output of the named eight only for the worth calculation.",
    },
    {
        "issue": "The supplied 2024 national-pound aggregate is UK GVA, while the text says 2024 GDP.",
        "choice": "Used the workbook's 2024 UK current-price all-industry total (£2.601632tn) as the only supplied 2024 pound-denominated national-total proxy; labelled it rather than silently treating it as GDP.",
    },
    {
        "issue": "How to infer the period UK GDP denominator in OECD USD PPP from rounded FUA shares of the national total.",
        "choice": "For each year, divided FUA GDP by its national percentage and took the median across FUAs, then averaged annual medians over the period.",
    },
    {
        "issue": "Whether 'England excluding London' also excludes the eight cities.",
        "choice": "Used all England outside London, including the eight cities, because that is the literal aggregate named in the specification.",
    },
    {
        "issue": "No Part B sampling or interval scheme is specified, although the requested deliverable asks for intervals.",
        "choice": "Reported descriptive spatial-bootstrap intervals by resampling constituent ITL3 areas with replacement. These describe geographic-composition sensitivity, not ONS/BRES measurement error.",
    },
    {
        "issue": "BRES reports zero section-T jobs in every supplied geography while the GVA workbook reports positive section-T output.",
        "choice": "Reported section-T output per job as not estimable and excluded T from the productivity totals and Kitagawa decomposition; otherwise division by zero makes the model undefined.",
    },
    {
        "issue": "How to pair early and late bootstrap draws for change intervals.",
        "choice": "Used the same peer-country eligibility intersection but independently resampled each period; change intervals are from subtracting the two deterministic draw arrays and are not a city-panel bootstrap.",
    },
]


def fmt_est(d: dict, digits: int = 3, suffix: str = "") -> str:
    if d["estimate"] is None or d["ci95"][0] is None or d["ci95"][1] is None:
        return "not estimable"
    return f"{d['estimate']:.{digits}f}{suffix} [{d['ci95'][0]:.{digits}f}, {d['ci95'][1]:.{digits}f}]"


def build_markdown(results: dict) -> str:
    lines = [
        "# Blind replication results", "",
        f"The rebuild used only `SPEC.md` and `data/`, with {N_BOOT} deterministic bootstrap draws (seed {SEED}). Brackets are 95% bootstrap intervals.", "",
        "## Part A: size and productivity", "",
    ]
    for key in ["main_2017_2019", "early_2004_2006", "late_2019_2021"]:
        p = results["part_a"][key]
        label = key.replace("_", " ").title()
        lines += [f"### {label}", "", f"Peers: {', '.join(p['sample']['peer_countries'])}.", ""]
        lines += [
            "| Quantity | Estimate [95% interval] |",
            "|---|---:|",
            f"Peer elasticity | {fmt_est(p['slopes']['peer_country_fe'])} |",
            f"UK elasticity | {fmt_est(p['slopes']['uk'])} |",
            f"UK minus peer elasticity | {fmt_est(p['slopes']['uk_minus_peer'])} |",
            f"USA elasticity | {fmt_est(p['slopes']['usa'])} |",
            f"Anchor 1 shortfall | {fmt_est(p['anchor1']['shortfall_percent'], 2, '%')} |",
            f"Anchor 2 shortfall | {fmt_est(p['anchor2']['shortfall_percent'], 2, '%')} |",
            f"Anchor 1 worth, £bn | {fmt_est({k: v / 1e9 if k == 'estimate' else [x / 1e9 for x in v] for k, v in p['anchor1']['worth']['pounds_at_2024_national_total'].items()}, 2)} |",
            f"Anchor 2 worth, £bn | {fmt_est({k: v / 1e9 if k == 'estimate' else [x / 1e9 for x in v] for k, v in p['anchor2']['worth_applied_to_named_eight']['pounds_at_2024_national_total'].items()}, 2)} |",
            "",
            f"Wild-bootstrap two-sided p-value for the UK–peer slope difference: {p['slopes']['uk_minus_peer']['wild_bootstrap_p_two_sided']:.3f}.", "",
            "Largest-city put-back check: peer " + fmt_est(p["largest_city_put_back_check"]["peer_country_fe"]) +
            ", UK " + fmt_est(p["largest_city_put_back_check"]["uk"]) +
            ", USA " + fmt_est(p["largest_city_put_back_check"]["usa"]) + ".", "",
        ]
    lines += ["### Change from early to late", "", "| Quantity | Late minus early [95% interval] |", "|---|---:|"]
    for label, k in [("UK minus peer elasticity", "slope_difference"), ("Anchor 1 shortfall, percentage points", "anchor1_shortfall_percentage_points"), ("Anchor 2 shortfall, percentage points", "anchor2_shortfall_percentage_points")]:
        lines.append(f"| {label} | {fmt_est(results['part_a']['trend_changes'][k])} |")
    lines += ["", "## Part B: 2023 industry decomposition", ""]
    for comp, label in [("england_excluding_london", "England excluding London"), ("london", "London")]:
        d = results["part_b"]["decompositions"][comp]
        lines += [f"### Eight cities compared with {label}", "", "| Quantity | £ per job [95% interval] |", "|---|---:|",
                  f"Eight-city output per job | {fmt_est(d['target_output_per_job'], 0)} |",
                  f"Comparator output per job | {fmt_est(d['reference_output_per_job'], 0)} |",
                  f"Gap | {fmt_est(d['gap_reference_minus_eight'], 0)} |",
                  f"Industry-mix component | {fmt_est(d['industry_mix_component'], 0)} |",
                  f"Within-industry component | {fmt_est(d['within_industry_component'], 0)} |",
                  f"Industry-mix share of gap | {fmt_est({k: v * 100 if k == 'estimate' else [x * 100 for x in v] for k, v in d['industry_mix_share_of_gap'].items()}, 1, '%')} |", ""]
    lines += ["### Output per job by section and area", "",
              "Each cell is £ per job with a 95% spatial-bootstrap interval. Section L (real estate) is excluded. Section T is shown as not estimable because all supplied BRES section-T job counts are zero. A one-area ITL3 has a degenerate spatial interval equal to its point estimate.", ""]
    area = results["part_b"]["output_per_job_by_area_and_industry_gbp"]
    lines.append("| Area | " + " | ".join(INDUSTRIES) + " |")
    lines.append("|---|" + "---:|" * len(INDUSTRIES))
    for name, vals in area.items():
        cells = [fmt_est(vals[i], 0) for i in INDUSTRIES]
        lines.append("| " + name + " | " + " | ".join(cells) + " |")
    lines += ["", "## Pre-registered decision rules", "", f"Outcome: **{results['decision']['outcome']}**.", ""]
    for k, v in results["decision"].items():
        if k != "outcome":
            lines.append(f"- {k.replace('_', ' ').capitalize()}: {v}")
    lines += ["", "## Ambiguities and choices", ""]
    for i, a in enumerate(results["ambiguities"], 1):
        lines += [f"{i}. **Ambiguity:** {a['issue']}  ", f"   **Choice:** {a['choice']}"]
    lines += ["", "## Validation", ""]
    for t in results["validation_tests"]:
        lines.append(f"- PASS — {t['test']} (observed {t.get('observed', t.get('observed_error'))}).")
    lines += ["", "The full machine-readable results, including sample counts, city counterfactuals, all intervals, and identity checks, are in `RESULTS.json`.", ""]
    return "\n".join(lines)


def main() -> None:
    tests = self_tests()
    raw, annual = load_economy()
    frames = {k: make_period(annual, v) for k, v in PERIODS.items()}
    main_peers = eligible_peers(frames["main_2017_2019"])
    early_eligible = eligible_peers(frames["early_2004_2006"])
    late_eligible = eligible_peers(frames["late_2019_2021"])
    trend_peers = [c for c in CORE_PEERS + OPTIONAL_PEERS if c in early_eligible and c in late_eligible]
    peer_sets = {
        "main_2017_2019": main_peers,
        "early_2004_2006": trend_peers,
        "late_2019_2021": trend_peers,
    }
    uk_2024_total = load_uk_2024_total()
    rng = np.random.default_rng(SEED)
    part_a, boot = {}, {}
    for key, years in PERIODS.items():
        gdp = infer_uk_gdp_ppp(raw, years)
        part_a[key], boot[key] = period_analysis(frames[key], peer_sets[key], gdp, uk_2024_total, rng)

    early, late = part_a["early_2004_2006"], part_a["late_2019_2021"]
    changes = {
        "slope_difference": estimate(
            late["slopes"]["uk_minus_peer"]["estimate"] - early["slopes"]["uk_minus_peer"]["estimate"],
            boot["late_2019_2021"]["diff_slope"] - boot["early_2004_2006"]["diff_slope"],
        ),
        "anchor1_shortfall_percentage_points": estimate(
            late["anchor1"]["shortfall_percent"]["estimate"] - early["anchor1"]["shortfall_percent"]["estimate"],
            boot["late_2019_2021"]["anchor1"] - boot["early_2004_2006"]["anchor1"], 100.0,
        ),
        "anchor2_shortfall_percentage_points": estimate(
            late["anchor2"]["shortfall_percent"]["estimate"] - early["anchor2"]["shortfall_percent"]["estimate"],
            boot["late_2019_2021"]["anchor2"] - boot["early_2004_2006"]["anchor2"], 100.0,
        ),
    }
    # The shortfall point values above are already percentages; correct the
    # two point estimates after using estimate() for percent-scaled draws.
    changes["anchor1_shortfall_percentage_points"]["estimate"] = (
        late["anchor1"]["shortfall_percent"]["estimate"] - early["anchor1"]["shortfall_percent"]["estimate"]
    )
    changes["anchor2_shortfall_percentage_points"]["estimate"] = (
        late["anchor2"]["shortfall_percent"]["estimate"] - early["anchor2"]["shortfall_percent"]["estimate"]
    )
    part_a["trend_changes"] = changes

    units = load_part_b_units()
    part_b, _ = part_b_analysis(units, rng)
    m = part_a["main_2017_2019"]
    slope_support = m["slopes"]["uk_minus_peer"]["ci95"][1] < 0
    anchors_support = m["anchor1"]["shortfall_percent"]["ci95"][0] > 0 and m["anchor2"]["shortfall_percent"]["ci95"][0] > 0
    both_shortfalls_include_zero = all(
        x["ci95"][0] <= 0 <= x["ci95"][1]
        for x in [m["anchor1"]["shortfall_percent"], m["anchor2"]["shortfall_percent"]]
    )
    mix_share = part_b["decompositions"]["england_excluding_london"]["industry_mix_share_of_gap"]["estimate"]
    against_mix = mix_share > 0.5
    supports = slope_support or anchors_support
    against = both_shortfalls_include_zero or against_mix
    outcome = "supports the case for large-city policy" if supports and not against else (
        "counts against the case" if against and not supports else "mixed"
    )
    decision = {
        "outcome": outcome,
        "uk_slope_below_peer_with_interval_excluding_zero": slope_support,
        "both_anchor_shortfalls_positive_with_intervals_excluding_zero": anchors_support,
        "both_shortfall_intervals_include_zero": both_shortfalls_include_zero,
        "industry_mix_explains_more_than_half_of_england_ex_london_gap": against_mix,
    }
    results = {
        "metadata": {
            "blind_replication": True,
            "bootstrap_draws": N_BOOT,
            "seed": SEED,
            "uk_2024_current_price_all_industry_total_gbp_used_as_gdp_proxy": uk_2024_total,
            "input_files": ["SPEC.md", "data/economy.csv", "data/bres_lad_ind_2023.csv", "data/lookup.json", "data/regionalgrossvalueaddedbalancedbyindustryandallinternationalterritoriallevelsitlregions.xlsx"],
        },
        "part_a": part_a,
        "part_b": part_b,
        "decision": decision,
        "ambiguities": AMBIGUITIES,
        "validation_tests": tests,
    }
    (ROOT / "RESULTS.json").write_text(json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    (ROOT / "RESULTS.md").write_text(build_markdown(results), encoding="utf-8")


if __name__ == "__main__":
    main()
