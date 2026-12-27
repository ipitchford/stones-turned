#!/usr/bin/env python3
"""Blind rebuild of the statistical model described in SPEC.md.

This script intentionally reads only SPEC.md and files below data/.  It runs
small, deterministic self-tests before the real analysis.  Results are written
to RESULTS.json and RESULTS.md in the current directory.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from openpyxl import load_workbook
from scipy.stats import norm
import statsmodels.api as sm


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SEED = 20261223
Z95 = 1.959963984540054
POWER_Z = 1.96
SIM_B = 150
SIM_C = 1500
SIM_C2 = 1500  # not specified; recorded as an ambiguity
YEARS = list(range(1998, 2025))


def py(value: Any) -> Any:
    """Recursively convert numpy values and non-finite floats for JSON."""
    if isinstance(value, dict):
        return {str(k): py(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [py(v) for v in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        v = float(value)
        return v if math.isfinite(v) else None
    if isinstance(value, np.ndarray):
        return py(value.tolist())
    return value


def wilson_interval(successes: int, trials: int, z: float = Z95) -> list[float]:
    if trials <= 0:
        raise ValueError("trials must be positive")
    p = successes / trials
    den = 1.0 + z * z / trials
    center = (p + z * z / (2.0 * trials)) / den
    half = z * math.sqrt(p * (1.0 - p) / trials + z * z / (4.0 * trials**2)) / den
    return [center - half, center + half]


def ols_hc3_fast(y: np.ndarray, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """OLS coefficients and HC3 standard errors for a full-rank design."""
    y = np.asarray(y, dtype=float)
    x = np.asarray(x, dtype=float)
    xtx_inv = np.linalg.inv(x.T @ x)
    beta = xtx_inv @ (x.T @ y)
    resid = y - x @ beta
    leverage = np.einsum("ij,jk,ik->i", x, xtx_inv, x)
    adjusted_sq = (resid / (1.0 - leverage)) ** 2
    meat = x.T @ (x * adjusted_sq[:, None])
    covariance = xtx_inv @ meat @ xtx_inv
    return beta, np.sqrt(np.maximum(np.diag(covariance), 0.0))


def run_self_tests() -> dict[str, Any]:
    """Hand/simulation checks that do not use the supplied empirical data."""
    checks: dict[str, Any] = {}

    # HC3 implementation against statsmodels on a fixed hand-checkable design.
    x0 = np.array([0.0, 1.0, 2.0, 4.0, 7.0, 8.0])
    z0 = np.array([1.0, 0.0, 1.0, 0.0, 1.0, 1.0])
    x = np.column_stack([np.ones(len(x0)), x0, z0])
    y = np.array([1.0, 2.2, 2.5, 5.1, 6.8, 8.4])
    b_fast, se_fast = ols_hc3_fast(y, x)
    fit = sm.OLS(y, x).fit(cov_type="HC3")
    assert np.allclose(b_fast, fit.params, rtol=1e-11, atol=1e-11)
    assert np.allclose(se_fast, fit.bse, rtol=1e-10, atol=1e-10)
    checks["hc3_matches_statsmodels"] = True

    # Population-weighted aggregation: (100*10 + 300*20)/(100+300)=17.5.
    pops = np.array([100.0, 300.0])
    pcs = np.array([10.0, 20.0])
    weighted = float(np.sum(pops * pcs) / np.sum(pops))
    assert weighted == 17.5
    checks["population_weighted_gdp_hand_check"] = weighted

    # Effect conversion is algebraically reversible.
    q, mean_end = 0.2, 30_000.0
    beta = q * 10_000.0 / mean_end
    assert math.isclose(beta * mean_end / 10_000.0, q, rel_tol=0, abs_tol=1e-15)
    checks["effect_conversion_round_trip"] = True

    # Welch statistic is zero when group means are exactly equal.
    a = np.array([0.0, 2.0, 4.0])
    b = np.array([1.0, 2.0, 3.0])
    t = (a.mean() - b.mean()) / math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    assert t == 0.0
    checks["welch_zero_difference_hand_check"] = True

    # With zero prior variance, the optional rollout decision cannot learn.
    # This checks the limiting logic separately from the positive-s grid.
    post = expected_selected_net(m=0.8, s=0.0, error=0.5)
    assert post == 0.0
    checks["posterior_zero_variance_limit"] = True
    return checks


def read_excel_table(sheet: str) -> pd.DataFrame:
    wb = load_workbook(DATA / "gdp_local_authority.xlsx", read_only=True, data_only=True)
    ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True))
    header = [str(v).strip() if v is not None else None for v in rows[1]]
    frame = pd.DataFrame(rows[2:], columns=header)
    cols = ["LA code", "LA name"] + [str(y) for y in YEARS]
    frame = frame.loc[:, cols].copy()
    frame = frame[frame["LA code"].notna()].copy()
    frame["LA code"] = frame["LA code"].astype(str).replace(
        {"E08000016": "E08000038", "E08000019": "E08000039"}
    )
    for y in YEARS:
        frame[str(y)] = pd.to_numeric(frame[str(y)], errors="coerce")
    return frame


def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    pop = read_excel_table("Table 6").set_index("LA code")
    pc = read_excel_table("Table 11").set_index("LA code")
    mapping = pd.read_csv(DATA / "council_to_partnership.csv")
    mapping["council_code"] = mapping["council_code"].replace(
        {"E08000016": "E08000038", "E08000019": "E08000039"}
    )
    awards = pd.read_csv(DATA / "awards.csv")

    if mapping["council_code"].duplicated().any():
        raise ValueError("Council-to-partnership mapping is not one-to-one")
    if awards["partnership"].duplicated().any():
        raise ValueError("Awards contain duplicate partnerships")
    if set(mapping["partnership"]) != set(awards["partnership"]):
        raise ValueError("Partnership names do not match between mapping and awards")
    missing_pop = sorted(set(mapping["council_code"]) - set(pop.index))
    missing_pc = sorted(set(mapping["council_code"]) - set(pc.index))
    if missing_pop or missing_pc:
        raise ValueError(f"Mapped councils absent from workbook: pop={missing_pop}, pc={missing_pc}")

    if pop.index.duplicated().any() or pc.index.duplicated().any():
        raise ValueError("Duplicate council codes in workbook after code normalization")
    if set(pop.index) != set(pc.index):
        raise ValueError("Population and GDP workbook tables have different council codes")
    pc = pc.loc[pop.index]
    if pop[[str(y) for y in YEARS]].isna().any().any() or pc[[str(y) for y in YEARS]].isna().any().any():
        raise ValueError("Missing population or GDP-per-head values in the council panel")

    # Council panel, indexed by code, and partnership aggregates.
    councils = pd.DataFrame(index=pop.index)
    councils["name"] = pop["LA name"]
    for y in YEARS:
        councils[f"pop_{y}"] = pop[str(y)].astype(float)
        councils[f"pc_{y}"] = pc[str(y)].astype(float)
        councils[f"gdp_{y}"] = councils[f"pop_{y}"] * councils[f"pc_{y}"]

    joined = mapping.set_index("council_code").join(councils, how="left")
    partnership = pd.DataFrame(index=sorted(awards["partnership"]))
    for y in YEARS:
        partnership[f"pop_{y}"] = joined.groupby("partnership")[f"pop_{y}"].sum()
        total_gdp = joined.groupby("partnership")[f"gdp_{y}"].sum()
        partnership[f"pc_{y}"] = total_gdp / partnership[f"pop_{y}"]
    partnership = partnership.join(awards.set_index("partnership"))
    partnership["award_gbp"] = partnership["award_gbp_m_rounds_1_to_3"] * 1_000_000.0
    partnership["dose"] = partnership["award_gbp"] / partnership["pop_2014"] / 100.0

    j15 = pd.read_csv(DATA / "jobs_by_small_area_2015.csv")
    j19 = pd.read_csv(DATA / "jobs_by_small_area_2019.csv")
    for df, year in [(j15, 2015), (j19, 2019)]:
        if df["GEOGRAPHY_CODE"].duplicated().any():
            raise ValueError(f"Duplicate small-area codes in {year}")
    jobs = j15[["GEOGRAPHY_CODE", "OBS_VALUE"]].rename(columns={"OBS_VALUE": "jobs_2015"}).merge(
        j19[["GEOGRAPHY_CODE", "OBS_VALUE"]].rename(columns={"OBS_VALUE": "jobs_2019"}),
        on="GEOGRAPHY_CODE",
        how="inner",
        validate="one_to_one",
    )
    jobs["jobs_2015"] = pd.to_numeric(jobs["jobs_2015"], errors="raise").astype(float)
    jobs["jobs_2019"] = pd.to_numeric(jobs["jobs_2019"], errors="raise").astype(float)

    diagnostics = {
        "partnerships": len(partnership),
        "councils_in_workbook_panel": len(councils),
        "mapped_partnership_councils": len(mapping),
        "small_areas_matched": len(jobs),
        "award_total_gbp_m": float(awards["award_gbp_m_rounds_1_to_3"].sum()),
        "missing_values_in_council_panel": 0,
        "normalized_code_changes": {
            "E08000016": "E08000038",
            "E08000019": "E08000039",
        },
    }
    return councils, partnership, jobs, diagnostics


def fit_a_window(partnership: pd.DataFrame, start: int, end: int, prior_start: int) -> dict[str, Any]:
    y = 100.0 * (np.log(partnership[f"pc_{end}"].to_numpy()) - np.log(partnership[f"pc_{start}"].to_numpy()))
    dose = partnership["dose"].to_numpy()
    start_log = np.log(partnership[f"pc_{start}"].to_numpy())
    prior_growth = 100.0 * (
        np.log(partnership[f"pc_{start}"].to_numpy()) - np.log(partnership[f"pc_{prior_start}"].to_numpy())
    )
    x = np.column_stack([np.ones(len(y)), dose, start_log, prior_growth])
    fit = sm.OLS(y, x).fit(cov_type="HC3")
    beta = float(fit.params[1])
    se = float(fit.bse[1])
    mean_end_pc = float(partnership[f"pc_{end}"].mean())
    factor = mean_end_pc / 10_000.0
    q = beta * factor
    q_se = se * factor
    return {
        "window": f"{start}-{end}",
        "prior_growth_window": f"{prior_start}-{start}",
        "n": len(y),
        "dose_coefficient": beta,
        "dose_coefficient_se_hc3": se,
        "dose_coefficient_95ci": [beta - Z95 * se, beta + Z95 * se],
        "mean_end_real_gdp_per_head_gbp": mean_end_pc,
        "annual_gdp_per_award_gbp": q,
        "annual_gdp_per_award_gbp_se": q_se,
        "annual_gdp_per_award_gbp_95ci": [q - Z95 * q_se, q + Z95 * q_se],
        "smallest_detectable_effect_gbp_per_gbp": 2.8 * q_se,
        "r_squared": float(fit.rsquared),
    }


def analysis_a(partnership: pd.DataFrame) -> list[dict[str, Any]]:
    return [
        fit_a_window(partnership, 2014, 2019, 2004),
        fit_a_window(partnership, 2014, 2024, 2004),
        fit_a_window(partnership, 2004, 2009, 1999),
        fit_a_window(partnership, 2009, 2014, 2004),
    ]


def analysis_b(partnership: pd.DataFrame, rng: np.random.Generator) -> list[dict[str, Any]]:
    qs = [0.0, 0.2, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0]
    dose = partnership["dose"].to_numpy()
    out: list[dict[str, Any]] = []
    for start in range(1999, 2010):
        end = start + 5
        start_log = np.log(partnership[f"pc_{start}"].to_numpy())
        actual = 100.0 * (np.log(partnership[f"pc_{end}"].to_numpy()) - start_log)
        base_x = np.column_stack([np.ones(len(actual)), start_log])
        base_beta = np.linalg.lstsq(base_x, actual, rcond=None)[0]
        fitted = base_x @ base_beta
        residual = actual - fitted
        full_x = np.column_stack([np.ones(len(actual)), dose, start_log])
        pc_end = partnership[f"pc_{end}"].to_numpy()
        award_per_head = dose * 100.0
        permutations = np.vstack([rng.permutation(len(actual)) for _ in range(SIM_B)])
        for q in qs:
            induced = 100.0 * np.log1p(q * award_per_head / pc_end)
            successes = 0
            for perm in permutations:
                y = fitted + residual[perm] + induced
                beta, se = ols_hc3_fast(y, full_x)
                successes += int(beta[1] / se[1] > POWER_Z)
            out.append(
                {
                    "window": f"{start}-{end}",
                    "q_gbp_per_gbp": q,
                    "detections": successes,
                    "draws": SIM_B,
                    "power": successes / SIM_B,
                    "power_95ci_wilson": wilson_interval(successes, SIM_B),
                }
            )
    return out


def stable_large_mask(councils: pd.DataFrame) -> np.ndarray:
    pop_cols = [f"pop_{y}" for y in YEARS]
    return (councils[pop_cols].to_numpy() > 20_000.0).all(axis=1)


def eligible_at_year(councils: pd.DataFrame, start: int, stable_mask: np.ndarray) -> np.ndarray:
    pcs = councils[f"pc_{start}"].to_numpy()
    pops = councils[f"pop_{start}"].to_numpy()
    median = float(np.median(pcs[stable_mask]))
    return np.flatnonzero((pops > 20_000.0) & (pcs <= median))


def simulate_c_scenario(
    councils: pd.DataFrame,
    n_requested: int,
    funding_denominator: int,
    q: float,
    rng: np.random.Generator,
) -> dict[str, Any]:
    stable = stable_large_mask(councils)
    detected = 0
    actual_ns: list[int] = []
    eligible_counts: list[int] = []
    for _ in range(SIM_C):
        start = int(rng.integers(1999, 2020))
        end = start + 5
        eligible = eligible_at_year(councils, start, stable)
        eligible_counts.append(len(eligible))
        n = min(n_requested, len(eligible))
        actual_ns.append(n)
        chosen = rng.choice(eligible, size=n, replace=False)
        funded_n = max(1, n // funding_denominator)
        funded_local = rng.choice(n, size=funded_n, replace=False)
        treated = np.zeros(n, dtype=float)
        treated[funded_local] = 1.0

        pop_start = councils[f"pop_{start}"].to_numpy()[chosen]
        pc_start = councils[f"pc_{start}"].to_numpy()[chosen]
        pc_end = councils[f"pc_{end}"].to_numpy()[chosen]
        total_funded_pop = float(pop_start[funded_local].sum())
        award_pc = 4_540_000_000.0 / total_funded_pop
        observed_growth = np.log(pc_end) - np.log(pc_start)
        effect = treated * np.log1p(q * award_pc / pc_end)
        y = observed_growth + effect
        x = np.column_stack([np.ones(n), treated, np.log(pc_start)])
        beta, se = ols_hc3_fast(y, x)
        detected += int(beta[1] / se[1] > POWER_Z)
    return {
        "n_requested": n_requested,
        "actual_n_min": min(actual_ns),
        "actual_n_max": max(actual_ns),
        "eligible_count_min": min(eligible_counts),
        "eligible_count_max": max(eligible_counts),
        "funding_probability": 1.0 / funding_denominator,
        "q_gbp_per_gbp": q,
        "detections": detected,
        "draws": SIM_C,
        "power": detected / SIM_C,
        "power_95ci_wilson": wilson_interval(detected, SIM_C),
    }


def analysis_c(councils: pd.DataFrame, rng: np.random.Generator) -> list[dict[str, Any]]:
    out = []
    for n in [50, 100, 150]:
        for den in [2, 4]:
            out.append(simulate_c_scenario(councils, n, den, 0.2, rng))
    for q in [0.5, 1.0, 2.0, 3.0]:
        out.append(simulate_c_scenario(councils, 150, 2, q, rng))
    return out


def analysis_c2(jobs: pd.DataFrame, rng: np.random.Generator) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    eligible = jobs[(jobs["jobs_2015"] > 500.0) & (jobs["jobs_2019"] > 500.0)].copy()
    base = np.log(eligible["jobs_2019"].to_numpy()) - np.log(eligible["jobs_2015"].to_numpy())
    jobs19 = eligible["jobs_2019"].to_numpy()
    out: list[dict[str, Any]] = []
    for n_requested in [300, 600, 1200]:
        n = min(n_requested, len(eligible))
        treated_n = n // 2
        for q in [1.0, 5.0]:
            extra_jobs = q * 0.20 * 7_500_000.0 / 58_303.0
            detected = 0
            for _ in range(SIM_C2):
                chosen = rng.choice(len(eligible), size=n, replace=False)
                treated_local = rng.choice(n, size=treated_n, replace=False)
                is_treated = np.zeros(n, dtype=bool)
                is_treated[treated_local] = True
                growth = base[chosen].copy()
                growth[is_treated] += np.log1p(extra_jobs / jobs19[chosen][is_treated])
                g1 = growth[is_treated]
                g0 = growth[~is_treated]
                denom = math.sqrt(g1.var(ddof=1) / len(g1) + g0.var(ddof=1) / len(g0))
                t = (g1.mean() - g0.mean()) / denom
                detected += int(t > POWER_Z)
            out.append(
                {
                    "n_requested": n_requested,
                    "actual_n": n,
                    "q_multiplier": q,
                    "extra_jobs_per_treated_area": extra_jobs,
                    "detections": detected,
                    "draws": SIM_C2,
                    "power": detected / SIM_C2,
                    "power_95ci_wilson": wilson_interval(detected, SIM_C2),
                }
            )
    aux = {
        "eligible_small_areas": len(eligible),
        "log_job_growth_sd_sample": float(np.std(base, ddof=1)),
    }
    return out, aux


def expected_selected_net(m: float, s: float, error: float) -> float:
    """E[(B-1) 1{posterior mean exceeds 1}] for normal prior/noise."""
    if s == 0.0:
        return max(m - 1.0, 0.0)
    variance_z = s * s + error * error
    k = s * s / variance_z
    threshold_z = m + (1.0 - m) / k
    sd_z = math.sqrt(variance_z)
    a = (threshold_z - m) / sd_z
    probability = norm.sf(a)
    selection_term = (s * s / sd_z) * norm.pdf(a)
    return (m - 1.0) * probability + selection_term


def d_values(m: float, s: float, error: float) -> dict[str, Any]:
    discount = np.array([1.0 / 1.035**t for t in range(10)])
    never = 0.0
    immediate = float((m - 1.0) * discount.sum())
    test_phase = float(0.1 * (m - 1.0) * discount[:3].sum() - 0.02)
    selected_net = expected_selected_net(m, s, error)
    test = float(test_phase + selected_net * discount[3:].sum())
    gain = test - max(immediate, never)
    return {
        "m": m,
        "s": s,
        "estimate_error_sd": error,
        "roll_out_at_once_net_value": immediate,
        "never_net_value": never,
        "test_then_decide_net_value": test,
        "gain_over_better_alternative": gain,
        "interval": None,
        "interval_reason": "Exact expected values under the specified normal model; no sampling or Monte Carlo uncertainty.",
    }


def analysis_d() -> dict[str, Any]:
    grid = [
        d_values(m, s, 0.5)
        for m in [0.6, 0.8, 1.0, 1.2, 1.5, 2.0]
        for s in [0.25, 0.5, 0.75, 1.0, 1.5]
    ]
    errors = [d_values(1.0, 0.75, e) for e in [0.25, 1.0, 2.0, 5.0]]
    return {
        "base_grid": grid,
        "negative_gain_cells": sum(row["gain_over_better_alternative"] < 0.0 for row in grid),
        "base_grid_cells": len(grid),
        "alternative_error_cases_m1_s075": errors,
    }


def sample_size_entry(label: str, g: float, y: float, sd: float) -> dict[str, Any]:
    b = 0.20
    n_raw = 2.0 * (1.96 + 0.8416) ** 2 * (sd / (b * g / y)) ** 2
    n_ceiling = math.ceil(n_raw)
    return {
        "case": label,
        "support_per_unit_gbp": g,
        "yearly_output_per_unit_gbp": y,
        "sd": sd,
        "units_per_arm_raw": n_raw,
        "units_per_arm_ceiling": n_ceiling,
        "total_support_one_arm_gbp_using_ceiling": n_ceiling * g,
        "interval": None,
        "interval_reason": "Deterministic formula evaluated on the supplied data or constants.",
    }


def analysis_e(councils: pd.DataFrame, jobs: pd.DataFrame, c2_aux: dict[str, Any]) -> dict[str, Any]:
    stable = stable_large_mask(councils)
    eligible_idx = eligible_at_year(councils, 2014, stable)
    eligible = councils.iloc[eligible_idx]
    spreads = []
    for start in range(1999, 2020):
        growth = np.log(eligible[f"pc_{start + 5}"].to_numpy()) - np.log(eligible[f"pc_{start}"].to_numpy())
        spreads.append(float(np.std(growth, ddof=1)))
    council_sd = float(np.mean(spreads))
    council_g = 4_540_000_000.0 / (len(eligible) / 2.0)
    council_y = float(eligible["gdp_2014"].mean())

    jobs_above_2015 = jobs[jobs["jobs_2015"] > 500.0]
    small_y = float(jobs_above_2015["jobs_2015"].mean() * 58_303.0)
    common_sd = 0.022 * math.sqrt(8_855.0 * 0.75 * 0.25)
    entries = [
        sample_size_entry("whole_councils", council_g, council_y, council_sd),
        sample_size_entry("small_area_projects", 7_500_000.0, small_y, c2_aux["log_job_growth_sd_sample"]),
        sample_size_entry("vouchers", 1_714.0 * 0.33, 0.35 * 773_000.0, common_sd),
    ]
    grant_g = 531_000_000.0 / 1_688.0
    for y in [250_000.0, 1_000_000.0, 2_500_000.0]:
        entries.append(sample_size_entry(f"grants_Y_{int(y)}", grant_g, y, common_sd))
    return {
        "eligible_councils_2014": len(eligible),
        "council_window_sd_values": spreads,
        "entries": entries,
    }


AMBIGUITIES = [
    {
        "issue": "Confidence-interval convention was not stated.",
        "choice": "Use two-sided normal 95% intervals for HC3 regression estimates and 95% Wilson binomial intervals for simulated detection proportions.",
    },
    {
        "issue": "The two changed council codes could be treated as old or new identifiers.",
        "choice": "Normalize E08000016 to E08000038 and E08000019 to E08000039 in both the workbook data and mapping before joining.",
    },
    {
        "issue": "The scale of the prior-growth control was not explicit.",
        "choice": "Use 100 times the log change, matching the response scale; rescaling this control does not change the dose coefficient or fit.",
    },
    {
        "issue": "The conversion from a log-growth coefficient to GBP could be exact or a marginal approximation, and the mean could be weighted.",
        "choice": "Use the specified mean of areas as the unweighted partnership mean and the marginal conversion q = beta times mean end-year GDP per head divided by 10,000.",
    },
    {
        "issue": "The placebo residual-shuffle construction did not say whether to retain fitted values or how to translate q into growth.",
        "choice": "Retain fitted growth from the starting-level-only regression, permute its residuals, and add each area's exact induced growth, 100*log(1 + q*award_per_head/end-year_GDP_per_head), using the fixed 2014 award dose.",
    },
    {
        "issue": "Whether placebo simulations should use independent shuffles for each q was unstated.",
        "choice": "Use the same 150 residual permutations for all q values within a window, reducing Monte Carlo noise in comparisons.",
    },
    {
        "issue": "No random seed was given.",
        "choice": "Use NumPy generator seed 20261223, with separate spawned streams for B, C, and C2.",
    },
    {
        "issue": "The council eligibility phrase 'always had more than 20,000 people' did not identify the year span.",
        "choice": "Interpret always as every supplied year, 1998-2024. For each simulated start year, form the median among those always-large councils, then require candidate population above 20,000 in that start year and GDP per head at or below the median.",
    },
    {
        "issue": "C and E did not say whether 'councils' meant only councils in the partnership mapping or every local authority in the workbook.",
        "choice": "Use all 361 local authorities in the workbook for C and E. Use the 296 mapped councils only when constructing the 38 partnership aggregates for A and B.",
    },
    {
        "issue": "Sharing council funds 'equally per head' could refer to equal council awards or equal resident awards.",
        "choice": "Allocate the GBP 4.54bn in proportion to funded councils' start-year populations, yielding one common per-resident award among funded councils.",
    },
    {
        "issue": "How the true council effect enters log GDP growth was unstated.",
        "choice": "Add q times award per resident to end-year annual GDP per head, so the added log growth is log(1 + q*award_per_head/end-year_GDP_per_head). Population for allocating support is measured at the window start.",
    },
    {
        "issue": "Random-year sampling and non-divisible funded counts were not specified.",
        "choice": "Sample integer start years 1999-2019 uniformly; sample councils without replacement; fund exactly floor(N/2) or floor(N/4), with at least one funded council.",
    },
    {
        "issue": "The phrase '50, 100, 150 or all if fewer' could mean a separate all-council scenario.",
        "choice": "Treat 50, 100, and 150 as the requested N scenarios and cap each at all eligible councils if fewer; do not add a fourth all-council scenario.",
    },
    {
        "issue": "C2 did not state a simulation count, sampling scheme, or cutoff reference distribution.",
        "choice": "Use 1,500 draws as in C, sample n eligible areas without replacement and exactly floor(n/2) treated, add extra jobs to 2019 before taking logs, use the Welch unequal-variance statistic, and apply the specified one-sided t > 1.96 rule as a fixed normal cutoff.",
    },
    {
        "issue": "In D, 'error 0.5' could be a variance or standard deviation, and cost timing was not explicit.",
        "choice": "Treat error as the estimate's standard deviation. Compute exact normal-model expected values; charge the one-off 0.02 test cost undiscounted in year 1; apply 10% net scale in years 1-3 and full rollout, if selected, in years 4-10.",
    },
    {
        "issue": "The meaning of 'spread' and 'sd from C2' in E was not defined.",
        "choice": "Use the sample standard deviation (ddof=1) of five-year log growth. For councils, fix the eligibility set using 2014 as instructed and average the 21 window-specific SDs. For small areas, use the sample SD of log job growth among areas above 500 jobs in both years.",
    },
    {
        "issue": "E's formula produces non-integer n and did not say how to report total support.",
        "choice": "Report the raw n and round up to a whole unit for the headline units per arm; compute total support for one supported arm as ceiling(n) times g.",
    },
]


def fmt(x: float, digits: int = 3) -> str:
    return f"{x:,.{digits}f}"


def pct_ci(row: dict[str, Any]) -> str:
    lo, hi = row["power_95ci_wilson"]
    return f"{100*row['power']:.1f}% [{100*lo:.1f}%, {100*hi:.1f}%]"


def render_markdown(results: dict[str, Any]) -> str:
    lines = [
        "# Blind replication results",
        "",
        f"Rebuilt from `SPEC.md` and `data/` only. Random seed: {SEED}. All internal self-tests passed.",
        "",
        "Intervals are 95% intervals. Regression intervals use normal HC3 standard errors; simulation intervals are Wilson binomial intervals. Deterministic expected values and formula outputs have no sampling interval.",
        "",
        "## A. Dose and response",
        "",
        "| Window | Prior growth | Annual GDP per £1 award (95% CI) | HC3 SE | Smallest detectable effect | Dose coefficient (95% CI) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in results["A_dose_response"]:
        qlo, qhi = r["annual_gdp_per_award_gbp_95ci"]
        blo, bhi = r["dose_coefficient_95ci"]
        lines.append(
            f"| {r['window']} | {r['prior_growth_window']} | {fmt(r['annual_gdp_per_award_gbp'])} "
            f"[{fmt(qlo)}, {fmt(qhi)}] | {fmt(r['annual_gdp_per_award_gbp_se'])} | "
            f"{fmt(r['smallest_detectable_effect_gbp_per_gbp'])} | {fmt(r['dose_coefficient'])} "
            f"[{fmt(blo)}, {fmt(bhi)}] |"
        )

    lines += [
        "",
        "## B. Power in placebo windows",
        "",
        "Each cell is detections/150 and power with its 95% Monte Carlo interval.",
        "",
        "| Window | q=0 | q=0.2 | q=0.5 | q=1 | q=2 | q=3 | q=4 | q=5 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    b_rows = results["B_placebo_power"]
    for window in sorted({r["window"] for r in b_rows}):
        rs = [r for r in b_rows if r["window"] == window]
        cells = [f"{r['detections']}/150; {pct_ci(r)}" for r in rs]
        lines.append(f"| {window} | " + " | ".join(cells) + " |")

    lines += [
        "",
        "## C. Councils by lot",
        "",
        "| Requested N | Funded share | True effect q | Detections/1,500 | Power (95% MC interval) | Actual N | Eligible range |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results["C_councils_by_lot"]:
        lines.append(
            f"| {r['n_requested']} | {r['funding_probability']:.2f} | {r['q_gbp_per_gbp']:.1f} | "
            f"{r['detections']}/1,500 | {pct_ci(r)} | {r['actual_n_min']}-{r['actual_n_max']} | "
            f"{r['eligible_count_min']}-{r['eligible_count_max']} |"
        )

    lines += [
        "",
        "## C2. Small areas by lot",
        "",
        "| n | q | Extra jobs per treated area | Detections/1,500 | Power (95% MC interval) |",
        "|---:|---:|---:|---:|---:|",
    ]
    for r in results["C2_small_areas_by_lot"]:
        lines.append(
            f"| {r['actual_n']} | {r['q_multiplier']:.1f} | {fmt(r['extra_jobs_per_treated_area'], 2)} | "
            f"{r['detections']}/1,500 | {pct_ci(r)} |"
        )
    lines.append("")
    lines.append(
        f"Eligible small areas: {results['C2_auxiliary']['eligible_small_areas']:,}; sample SD of 2015-2019 log job growth: "
        f"{fmt(results['C2_auxiliary']['log_job_growth_sd_sample'], 6)}."
    )

    lines += [
        "",
        "## D. Value of testing",
        "",
        f"Negative-gain cells: **{results['D_value_of_testing']['negative_gain_cells']} of {results['D_value_of_testing']['base_grid_cells']}**.",
        "",
        "These are exact expected net values per £1 of annual budget under the stated normal model, so sampling intervals are not applicable.",
        "",
        "| m | s | Roll out now | Never | Test then decide | Gain |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results["D_value_of_testing"]["base_grid"]:
        lines.append(
            f"| {r['m']:.2f} | {r['s']:.2f} | {fmt(r['roll_out_at_once_net_value'])} | "
            f"{fmt(r['never_net_value'])} | {fmt(r['test_then_decide_net_value'])} | "
            f"{fmt(r['gain_over_better_alternative'])} |"
        )
    lines += [
        "",
        "For m=1 and s=0.75 with alternative estimate errors:",
        "",
        "| Error SD | Roll out now | Never | Test then decide | Gain |",
        "|---:|---:|---:|---:|---:|",
    ]
    for r in results["D_value_of_testing"]["alternative_error_cases_m1_s075"]:
        lines.append(
            f"| {r['estimate_error_sd']:.2f} | {fmt(r['roll_out_at_once_net_value'])} | "
            f"{fmt(r['never_net_value'])} | {fmt(r['test_then_decide_net_value'])} | "
            f"{fmt(r['gain_over_better_alternative'])} |"
        )

    lines += [
        "",
        "## E. What can be tested",
        "",
        "Formula outputs are deterministic; sampling intervals are not applicable. Units are per arm, rounded up; support is for one supported arm.",
        "",
        "| Case | Raw n | Units per arm | Support per unit | Total support |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in results["E_what_can_be_tested"]["entries"]:
        lines.append(
            f"| {r['case']} | {fmt(r['units_per_arm_raw'], 2)} | {r['units_per_arm_ceiling']:,} | "
            f"£{fmt(r['support_per_unit_gbp'], 2)} | £{fmt(r['total_support_one_arm_gbp_using_ceiling'], 2)} |"
        )

    lines += [
        "",
        "## Ambiguities and choices",
        "",
    ]
    for i, a in enumerate(results["ambiguities"], 1):
        lines.append(f"{i}. **Ambiguity:** {a['issue']} **Choice:** {a['choice']}")
        lines.append("")
    lines += [
        "## Reproducibility checks",
        "",
        f"- Self-tests: {len(results['self_tests'])} passed.",
        f"- Partnerships: {results['data_diagnostics']['partnerships']}.",
        f"- Councils in the full workbook panel: {results['data_diagnostics']['councils_in_workbook_panel']}.",
        f"- Councils mapped to partnerships for A/B: {results['data_diagnostics']['mapped_partnership_councils']}.",
        f"- Matched small areas: {results['data_diagnostics']['small_areas_matched']:,}.",
        "- The script fails on duplicate mappings, mismatched partnerships, absent mapped councils, or missing council-year population/GDP values.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true", help="run only synthetic/hand checks")
    args = parser.parse_args()
    tests = run_self_tests()
    if args.self_test:
        print(json.dumps(tests, indent=2))
        return

    councils, partnership, jobs, diagnostics = load_data()
    seed_sequence = np.random.SeedSequence(SEED)
    rng_b, rng_c, rng_c2 = [np.random.default_rng(s) for s in seed_sequence.spawn(3)]
    c2, c2_aux = analysis_c2(jobs, rng_c2)
    results = {
        "metadata": {
            "title": "M10 blind replication",
            "seed": SEED,
            "confidence_level": 0.95,
            "simulation_detection_rule": "one-sided t > 1.96",
            "inputs": [
                "SPEC.md",
                "data/gdp_local_authority.xlsx",
                "data/awards.csv",
                "data/council_to_partnership.csv",
                "data/jobs_by_small_area_2015.csv",
                "data/jobs_by_small_area_2019.csv",
            ],
        },
        "self_tests": tests,
        "data_diagnostics": diagnostics,
        "A_dose_response": analysis_a(partnership),
        "B_placebo_power": analysis_b(partnership, rng_b),
        "C_councils_by_lot": analysis_c(councils, rng_c),
        "C2_small_areas_by_lot": c2,
        "C2_auxiliary": c2_aux,
        "D_value_of_testing": analysis_d(),
        "E_what_can_be_tested": analysis_e(councils, jobs, c2_aux),
        "ambiguities": AMBIGUITIES,
    }
    clean = py(results)
    (ROOT / "RESULTS.json").write_text(json.dumps(clean, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    (ROOT / "RESULTS.md").write_text(render_markdown(clean), encoding="utf-8")
    print("Wrote RESULTS.json and RESULTS.md")


if __name__ == "__main__":
    main()
