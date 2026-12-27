#!/usr/bin/env python3
"""Blind reconstruction of the statistical model specified in SPEC.md.

Inputs are restricted to SPEC.md and data/.  The script runs hand-checked
self-tests before loading the supplied data, then writes RESULTS.json and
RESULTS.md next to this file.
"""

from __future__ import annotations

import itertools
import json
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SEED = 20261223
BOOTSTRAP_REPS = 5_000
PERMUTATIONS = 999
CI_LEVEL = 0.95
CODE_CHANGES = {
    "E08000016": "E08000038",  # Barnsley
    "E08000019": "E08000039",  # Sheffield
}


def canonical_code(value: str) -> str:
    return CODE_CHANGES.get(str(value), str(value))


def shares(weights: np.ndarray) -> np.ndarray:
    weights = np.asarray(weights, dtype=float)
    if weights.ndim != 1 or len(weights) == 0:
        raise ValueError("weights must be a non-empty one-dimensional array")
    if np.any(~np.isfinite(weights)) or np.any(weights < 0):
        raise ValueError("weights must be finite and non-negative")
    total = weights.sum()
    if total <= 0:
        raise ValueError("weights must have a positive sum")
    return weights / total


def money_moved_percent(actual: np.ndarray, formula: np.ndarray) -> float:
    """Half the L1 distance between normalized allocations, in percent."""
    return float(50.0 * np.abs(shares(actual) - shares(formula)).sum())


def equal_count_groups(score: np.ndarray, keys: np.ndarray, k: int) -> np.ndarray:
    """Assign exact, near-equal groups after stable sorting by score then key.

    Groups are numbered 1..k from lowest to highest score.  Ties are resolved
    deterministically by the supplied key so that group sizes differ by at most
    one even when a score lies on a boundary.
    """
    score = np.asarray(score, dtype=float)
    keys = np.asarray(keys, dtype=str)
    n = len(score)
    if n != len(keys) or n < k or np.any(~np.isfinite(score)):
        raise ValueError("invalid inputs for equal-count grouping")
    order = np.lexsort((keys, score))
    result = np.empty(n, dtype=int)
    result[order] = (np.arange(n) * k // n) + 1
    return result


def categorical_r_squared(y: np.ndarray, groups: np.ndarray) -> float:
    """R-squared for an intercept plus categorical group indicators."""
    y = np.asarray(y, dtype=float)
    groups = np.asarray(groups)
    if len(y) != len(groups) or len(y) == 0 or np.any(~np.isfinite(y)):
        raise ValueError("invalid regression inputs")
    total_ss = float(np.square(y - y.mean()).sum())
    if total_ss == 0:
        return 0.0
    fitted = np.empty_like(y)
    for group in np.unique(groups):
        mask = groups == group
        fitted[mask] = y[mask].mean()
    residual_ss = float(np.square(y - fitted).sum())
    return float(1.0 - residual_ss / total_ss)


def percentile_interval(values: np.ndarray, level: float = CI_LEVEL) -> list[float]:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if len(values) == 0:
        raise ValueError("cannot form interval from no finite values")
    alpha = (1.0 - level) / 2.0
    return [float(np.quantile(values, alpha)), float(np.quantile(values, 1 - alpha))]


def bootstrap_paired_stat(
    arrays: list[np.ndarray],
    statistic: Callable[..., float],
    rng: np.random.Generator,
    reps: int = BOOTSTRAP_REPS,
) -> np.ndarray:
    n = len(arrays[0])
    if n == 0 or any(len(a) != n for a in arrays):
        raise ValueError("bootstrap arrays must have the same positive length")
    out = np.empty(reps, dtype=float)
    for b in range(reps):
        idx = rng.integers(0, n, n)
        out[b] = statistic(*(np.asarray(a)[idx] for a in arrays))
    return out


def bootstrap_one_sample(
    values: np.ndarray,
    statistic: Callable[[np.ndarray], float],
    rng: np.random.Generator,
    reps: int = BOOTSTRAP_REPS,
) -> np.ndarray:
    values = np.asarray(values)
    n = len(values)
    out = np.empty(reps, dtype=float)
    for b in range(reps):
        out[b] = statistic(values[rng.integers(0, n, n)])
    return out


def estimate_with_interval(estimate: float, draws: np.ndarray, unit: str) -> dict:
    return {
        "estimate": float(estimate),
        "interval_95_percent": percentile_interval(draws),
        "interval_method": f"percentile bootstrap, {BOOTSTRAP_REPS} resamples of {unit}",
    }


def exact_with_interval(value: float | int) -> dict:
    scalar = int(value) if isinstance(value, (int, np.integer)) else float(value)
    return {
        "estimate": scalar,
        "interval_95_percent": [scalar, scalar],
        "interval_method": "exact finite-data quantity; no sampling uncertainty imposed",
    }


def read_gdp_table(sheet: str) -> pd.DataFrame:
    df = pd.read_excel(DATA / "gdp_local_authority.xlsx", sheet_name=sheet, header=1)
    df = df.rename(columns={"LA code": "code", "LA name": "name", "ITL1 Region": "region"})
    df["code"] = df["code"].map(canonical_code)
    years = [str(year) for year in range(1998, 2025)]
    df[years] = df[years].apply(pd.to_numeric, errors="raise")
    if df["code"].duplicated().any() or df[years].isna().any().any():
        raise ValueError(f"duplicate codes or missing values in {sheet}")
    return df[["region", "code", "name", *years]].copy()


def run_self_tests() -> None:
    # Money moved and normalization invariants.
    assert np.isclose(money_moved_percent(np.array([75, 25]), np.array([1, 3])), 50.0)
    assert np.isclose(money_moved_percent(np.array([75, 25]), np.array([1, 0])), 25.0)
    assert np.isclose(money_moved_percent(np.array([75, 25]), np.array([10, 0])), 25.0)
    assert np.isclose(money_moved_percent(np.array([1, 3]), np.array([2, 6])), 0.0)
    assert np.isclose(money_moved_percent(np.array([1, 0]), np.array([0, 1])), 100.0)

    # Categorical R-squared and an exhaustive permutation calculation.
    groups = np.repeat(np.arange(10), 2)
    y = np.repeat(np.arange(10, dtype=float), 2)
    assert np.isclose(categorical_r_squared(y, groups), 1.0)
    y4 = np.array([0.0, 0.0, 1.0, 1.0])
    g4 = np.array([0, 0, 1, 1])
    exhaustive = [categorical_r_squared(y4[list(p)], g4) for p in itertools.permutations(range(4))]
    assert np.isclose(np.mean(exhaustive), 1.0 / 3.0)

    # Exact equal-count grouping and percentile convention.
    scores = np.arange(10, dtype=float)
    q = equal_count_groups(scores, np.array([f"c{i}" for i in range(10)]), 5)
    assert np.array_equal(np.bincount(q)[1:], np.repeat(2, 5))
    assert np.isclose(np.median([0.0, 10.0]), 5.0)
    assert np.isclose(np.quantile([0.0, 10.0], 0.9), 9.0)

    # UK weighted average and allocation changes.
    assert np.isclose(np.average([50.0, 100.0], weights=[1.0, 9.0]), 95.0)
    cutoff_1 = shares(np.array([1.0, 0.0]))
    cutoff_2 = shares(np.array([1.0, 1.0]))
    sliding_1 = shares(np.array([0.2, 0.0]))
    sliding_2 = shares(np.array([0.1, 0.2]))
    assert np.isclose(50 * np.abs(cutoff_2 - cutoff_1).sum(), 50.0)
    assert np.isclose(50 * np.abs(sliding_2 - sliding_1).sum(), 66.66666666666666)
    assert np.isclose(100 * np.max(np.abs(sliding_2 - sliding_1)), 66.66666666666666)

    # Code changes are applied before joins.
    assert canonical_code("E08000016") == "E08000038"
    assert canonical_code("E08000019") == "E08000039"


def allocation_shares(pop: np.ndarray, ratio: np.ndarray, scheme: str) -> np.ndarray:
    if scheme == "cutoff":
        weights = pop * (ratio < 1.0)
    elif scheme in {"sliding", "sliding_five_year"}:
        weights = pop * np.maximum(1.0 - ratio, 0.0)
    else:
        raise ValueError(f"unknown scheme: {scheme}")
    return shares(weights)


def main() -> None:
    run_self_tests()
    rng = np.random.default_rng(SEED)

    # Load and validate the data.
    luf_raw = pd.read_csv(DATA / "levelling_up_fund.csv")
    luf_raw["code"] = luf_raw["code"].map(canonical_code)
    if luf_raw.duplicated(["code", "round"]).any():
        raise ValueError("duplicate LUF council-round rows after code reconciliation")
    required_luf = ["code", "score", "cat_published", "y2p_gbp", "population", "round"]
    if luf_raw[required_luf].isna().any().any():
        raise ValueError("missing required LUF values")

    population = read_gdp_table("Table 6")
    real_gdp_head = read_gdp_table("Table 11")
    years = [str(year) for year in range(1998, 2025)]
    if not population["code"].equals(real_gdp_head["code"]):
        raise ValueError("GDP population and real-per-head tables are not aligned")

    gdp = population[["code", "name", *years]].copy()
    for year in years:
        gdp[f"pop_{year}"] = population[year]
        gdp[f"real_head_{year}"] = real_gdp_head[year]
    gdp = gdp[["code", "name", *[x for year in years for x in (f"pop_{year}", f"real_head_{year}")]]]
    gdp_codes = set(gdp["code"])

    uk_real_head = {
        year: float(np.average(gdp[f"real_head_{year}"], weights=gdp[f"pop_{year}"]))
        for year in years
    }

    # Council-level LUF panel: round awards are added; round-varying population
    # and need are averaged; category 1 is true if it occurs in either round.
    luf = (
        luf_raw.groupby("code", as_index=False)
        .agg(
            name=("name", "first"),
            award_gbp=("y2p_gbp", "sum"),
            population=("population", "mean"),
            mean_need_score=("score", "mean"),
            category_1_any=("cat_published", lambda s: bool((s == 1).any())),
            rounds_observed=("round", "nunique"),
        )
        .sort_values("code")
        .reset_index(drop=True)
    )
    luf["award_per_head_gbp"] = luf["award_gbp"] / luf["population"]

    # Section 1: LUF.
    scilly = canonical_code("E06000053")
    luf_s1 = luf.loc[luf["code"] != scilly].copy()
    luf_s1["equal_weight"] = luf_s1["population"]
    luf_s1["category_1_weight"] = luf_s1["population"] * luf_s1["category_1_any"].astype(float)

    section1_luf: dict[str, object] = {
        "all_available_universe": {
            "councils": int(len(luf_s1)),
            "actual_award_total_gbp": float(luf_s1["award_gbp"].sum()),
            "excluded": ["E06000053 Isles of Scilly, as specified"],
        }
    }
    for label, weight_col in [
        ("equal_per_head", "equal_weight"),
        ("category_1_population", "category_1_weight"),
    ]:
        actual = luf_s1["award_gbp"].to_numpy(float)
        weight = luf_s1[weight_col].to_numpy(float)
        estimate = money_moved_percent(actual, weight)
        draws = bootstrap_paired_stat([actual, weight], money_moved_percent, rng)
        section1_luf[label] = estimate_with_interval(estimate, draws, "councils")

    luf_gdp = luf_s1.merge(
        gdp[["code", "real_head_2019"]], on="code", how="inner", validate="one_to_one"
    )
    missing_luf_gdp = sorted(set(luf_s1["code"]) - set(luf_gdp["code"]))
    luf_gdp["shortfall_weight"] = luf_gdp["population"] * np.maximum(
        uk_real_head["2019"] - luf_gdp["real_head_2019"], 0.0
    )
    actual = luf_gdp["award_gbp"].to_numpy(float)
    weight = luf_gdp["shortfall_weight"].to_numpy(float)
    estimate = money_moved_percent(actual, weight)
    draws = bootstrap_paired_stat([actual, weight], money_moved_percent, rng)
    section1_luf["gdp_shortfall_2019"] = estimate_with_interval(estimate, draws, "GDP-complete councils")
    section1_luf["gdp_shortfall_2019"]["universe"] = {
        "councils": int(len(luf_gdp)),
        "actual_award_total_gbp": float(luf_gdp["award_gbp"].sum()),
        "uk_real_gdp_per_head_gbp": float(uk_real_head["2019"]),
        "excluded_missing_gdp_count": int(len(missing_luf_gdp)),
        "excluded_missing_gdp_codes": missing_luf_gdp,
    }

    # Section 1: Local Growth Fund partnerships.
    awards = pd.read_csv(DATA / "awards.csv")
    partnership_map = pd.read_csv(DATA / "council_to_partnership.csv")
    partnership_map["code"] = partnership_map.pop("council_code").map(canonical_code)
    if partnership_map["code"].duplicated().any() or awards["partnership"].duplicated().any():
        raise ValueError("partnership keys are not unique as expected")
    if set(awards["partnership"]) != set(partnership_map["partnership"]):
        raise ValueError("partnership mapping and award universes differ")
    partner_councils = partnership_map.merge(
        gdp[["code", "pop_2014", "real_head_2014"]], on="code", how="left", validate="one_to_one"
    )
    if partner_councils[["pop_2014", "real_head_2014"]].isna().any().any():
        raise ValueError("partnership council failed to match GDP data")
    partner_councils["real_gdp_proxy_2014"] = (
        partner_councils["pop_2014"] * partner_councils["real_head_2014"]
    )
    partners = (
        partner_councils.groupby("partnership", as_index=False)
        .agg(population_2014=("pop_2014", "sum"), real_gdp_proxy_2014=("real_gdp_proxy_2014", "sum"))
        .merge(awards, on="partnership", how="left", validate="one_to_one")
        .sort_values("partnership")
        .reset_index(drop=True)
    )
    partners["real_gdp_per_head_2014"] = partners["real_gdp_proxy_2014"] / partners["population_2014"]
    partners["shortfall_weight"] = partners["population_2014"] * np.maximum(
        uk_real_head["2014"] - partners["real_gdp_per_head_2014"], 0.0
    )
    partner_actual = partners["award_gbp_m_rounds_1_to_3"].to_numpy(float)
    section1_lgf: dict[str, object] = {
        "universe": {
            "partnerships": int(len(partners)),
            "constituent_councils": int(len(partner_councils)),
            "actual_award_total_gbp_millions": float(partner_actual.sum()),
            "uk_real_gdp_per_head_gbp": float(uk_real_head["2014"]),
        }
    }
    for label, weight_col in [
        ("equal_per_head", "population_2014"),
        ("gdp_shortfall_2014", "shortfall_weight"),
    ]:
        weight = partners[weight_col].to_numpy(float)
        estimate = money_moved_percent(partner_actual, weight)
        draws = bootstrap_paired_stat([partner_actual, weight], money_moved_percent, rng)
        section1_lgf[label] = estimate_with_interval(estimate, draws, "partnerships")

    # Section 2: categorical-decile R-squared and 999 random reassignments.
    deciles = equal_count_groups(
        luf["mean_need_score"].to_numpy(float), luf["code"].to_numpy(str), 10
    )
    y = luf["award_per_head_gbp"].to_numpy(float)
    observed_r2 = categorical_r_squared(y, deciles)

    def r2_boot_stat(y_b: np.ndarray, score_b: np.ndarray, key_b: np.ndarray) -> float:
        groups_b = equal_count_groups(score_b, key_b, 10)
        return categorical_r_squared(y_b, groups_b)

    r2_draws = bootstrap_paired_stat(
        [y, luf["mean_need_score"].to_numpy(float), luf["code"].to_numpy(str)],
        r2_boot_stat,
        rng,
    )
    permuted_r2 = np.empty(PERMUTATIONS, dtype=float)
    for i in range(PERMUTATIONS):
        permuted_r2[i] = categorical_r_squared(rng.permutation(y), deciles)
    random_mean = float(permuted_r2.mean())
    random_mean_se = float(permuted_r2.std(ddof=1) / np.sqrt(PERMUTATIONS))
    normal_halfwidth = 1.959963984540054 * random_mean_se
    section2 = {
        "councils": int(len(luf)),
        "groups": 10,
        "observed_r_squared": estimate_with_interval(observed_r2, r2_draws, "councils"),
        "random_reassignment_r_squared": {
            "reassignments": PERMUTATIONS,
            "mean": random_mean,
            "central_95_percent_null_interval": percentile_interval(permuted_r2),
            "monte_carlo_95_percent_interval_for_mean": [
                random_mean - normal_halfwidth,
                random_mean + normal_halfwidth,
            ],
            "randomization": "award-per-head values permuted across fixed equal-count need groups",
        },
    }

    # Section 3: fixed observed need quintiles; bootstrap within each quintile.
    quintiles = equal_count_groups(
        luf["mean_need_score"].to_numpy(float), luf["code"].to_numpy(str), 5
    )
    luf_q = luf.assign(need_fifth=quintiles)
    section3_groups = []
    for q in range(1, 6):
        group = luf_q.loc[luf_q["need_fifth"] == q]
        per_head = group["award_per_head_gbp"].to_numpy(float)
        nothing = (group["award_gbp"].to_numpy(float) == 0.0).astype(float)
        zero_draws = bootstrap_one_sample(nothing, lambda z: 100.0 * float(np.mean(z)), rng)
        median_draws = bootstrap_one_sample(per_head, lambda z: float(np.quantile(z, 0.5)), rng)
        p90_draws = bootstrap_one_sample(per_head, lambda z: float(np.quantile(z, 0.9)), rng)
        section3_groups.append(
            {
                "need_fifth": q,
                "need_label": "lowest need" if q == 1 else ("highest need" if q == 5 else f"fifth {q}"),
                "councils": int(len(group)),
                "mean_need_score_range": [
                    float(group["mean_need_score"].min()),
                    float(group["mean_need_score"].max()),
                ],
                "share_with_nothing_percent": estimate_with_interval(
                    100.0 * float(nothing.mean()), zero_draws, "councils within the fifth"
                ),
                "median_award_per_head_gbp": estimate_with_interval(
                    float(np.quantile(per_head, 0.5)), median_draws, "councils within the fifth"
                ),
                "p90_award_per_head_gbp": estimate_with_interval(
                    float(np.quantile(per_head, 0.9)), p90_draws, "councils within the fifth"
                ),
            }
        )

    # Section 4: exact arithmetic.  Show all-bid and rejected-only readings.
    total_bids = 834
    rejected_bids = 618
    section4 = {
        "bids": exact_with_interval(total_bids),
        "rejected_bids": exact_with_interval(rejected_bids),
        "all_bids_cost_gbp": {
            "at_20000_per_bid": exact_with_interval(total_bids * 20_000),
            "at_30000_per_bid": exact_with_interval(total_bids * 30_000),
        },
        "rejected_bids_cost_gbp": {
            "at_20000_per_bid": exact_with_interval(rejected_bids * 20_000),
            "at_30000_per_bid": exact_with_interval(rejected_bids * 30_000),
        },
    }

    # Section 5: fixed 2026 mayoral membership applied to all years.
    mayoral_map = pd.read_csv(DATA / "council_to_mayoral_area.csv")
    mayoral_map["code"] = mayoral_map.pop("council_code").map(canonical_code)
    if mayoral_map["code"].duplicated().any():
        raise ValueError("a council maps to more than one mayoral area")
    mayoral = mayoral_map.merge(gdp, on="code", how="left", validate="one_to_one")
    needed_cols = [f"pop_{year}" for year in years] + [f"real_head_{year}" for year in years]
    if mayoral[needed_cols].isna().any().any():
        raise ValueError("mayoral council failed to match a complete GDP series")
    for year in years:
        mayoral[f"real_gdp_proxy_{year}"] = mayoral[f"pop_{year}"] * mayoral[f"real_head_{year}"]

    area_rows = []
    for area, part in mayoral.groupby("mayoral_area", sort=True):
        row: dict[str, object] = {"mayoral_area": area, "councils": int(len(part))}
        for year in years:
            pop_y = float(part[f"pop_{year}"].sum())
            area_head = float(part[f"real_gdp_proxy_{year}"].sum() / pop_y)
            row[f"pop_{year}"] = pop_y
            row[f"ratio_{year}"] = area_head / uk_real_head[year]
        area_rows.append(row)
    areas = pd.DataFrame(area_rows).sort_values("mayoral_area").reset_index(drop=True)

    # Trailing arithmetic five-year mean of annual ratios, inclusive of year.
    ratio_matrix = areas[[f"ratio_{year}" for year in years]].to_numpy(float)
    five_year_ratio = np.full_like(ratio_matrix, np.nan)
    for j in range(4, len(years)):
        five_year_ratio[:, j] = ratio_matrix[:, j - 4 : j + 1].mean(axis=1)

    scheme_shares: dict[str, dict[str, np.ndarray]] = {
        "cutoff": {},
        "sliding": {},
        "sliding_five_year": {},
    }
    for j, year in enumerate(years):
        pop_y = areas[f"pop_{year}"].to_numpy(float)
        ratio_y = ratio_matrix[:, j]
        scheme_shares["cutoff"][year] = allocation_shares(pop_y, ratio_y, "cutoff")
        scheme_shares["sliding"][year] = allocation_shares(pop_y, ratio_y, "sliding")
        if j >= 4:
            scheme_shares["sliding_five_year"][year] = allocation_shares(
                pop_y, five_year_ratio[:, j], "sliding_five_year"
            )

    change_end_years = [str(year) for year in range(2003, 2025)]
    scheme_results = {}
    for scheme in ["cutoff", "sliding", "sliding_five_year"]:
        moved = []
        all_area_changes = []
        records = []
        for end_year in change_end_years:
            start_year = str(int(end_year) - 1)
            before = scheme_shares[scheme][start_year]
            after = scheme_shares[scheme][end_year]
            delta_pp = 100.0 * (after - before)
            moved_value = float(50.0 * np.abs(after - before).sum())
            moved.append(moved_value)
            all_area_changes.extend(np.abs(delta_pp).tolist())
            idx = int(np.argmax(np.abs(delta_pp)))
            records.append(
                {
                    "from_year": int(start_year),
                    "to_year": int(end_year),
                    "money_moved_percent": moved_value,
                    "largest_area_change_pp": float(abs(delta_pp[idx])),
                    "largest_area": str(areas.loc[idx, "mayoral_area"]),
                    "signed_change_pp": float(delta_pp[idx]),
                }
            )
        moved_array = np.asarray(moved)
        mean_draws = bootstrap_one_sample(moved_array, lambda z: float(np.mean(z)), rng)
        max_record = max(records, key=lambda rec: rec["largest_area_change_pp"])
        scheme_results[scheme] = {
            "transitions": len(change_end_years),
            "mean_yearly_money_moved_percent": estimate_with_interval(
                float(moved_array.mean()), mean_draws, "year-to-year transitions"
            ),
            "largest_one_year_change_in_any_area_share_pp": {
                **exact_with_interval(max_record["largest_area_change_pp"]),
                "area": max_record["largest_area"],
                "from_year": max_record["from_year"],
                "to_year": max_record["to_year"],
                "signed_change_pp": max_record["signed_change_pp"],
            },
        }

    crossings = []
    below = ratio_matrix < 1.0
    for i, area in areas.iterrows():
        count = int(np.count_nonzero(below[i, 1:] != below[i, :-1]))
        crossings.append(
            {
                "mayoral_area": str(area["mayoral_area"]),
                "crossings_1998_to_2024": exact_with_interval(count),
            }
        )
    below_2023 = []
    j2023 = years.index("2023")
    for i in np.where(below[:, j2023])[0]:
        ratio = float(ratio_matrix[i, j2023])
        below_2023.append(
            {
                "mayoral_area": str(areas.loc[i, "mayoral_area"]),
                "ratio_to_uk_average": exact_with_interval(ratio),
            }
        )

    annual_area_series = []
    for i, area in areas.iterrows():
        observations = []
        for j, year in enumerate(years):
            observations.append(
                {
                    "year": int(year),
                    "ratio_to_uk_average": float(ratio_matrix[i, j]),
                    "cutoff_share_percent": float(100.0 * scheme_shares["cutoff"][year][i]),
                    "sliding_share_percent": float(100.0 * scheme_shares["sliding"][year][i]),
                    "sliding_five_year_share_percent": (
                        float(100.0 * scheme_shares["sliding_five_year"][year][i])
                        if year in scheme_shares["sliding_five_year"]
                        else None
                    ),
                }
            )
        annual_area_series.append(
            {
                "mayoral_area": str(area["mayoral_area"]),
                "councils": int(area["councils"]),
                "observations": observations,
            }
        )

    ambiguities = [
        {
            "issue": "The confidence level and interval construction were not specified.",
            "choice": "Used two-sided 95% percentile bootstrap intervals with 5,000 resamples for geography-based estimates; resampled year-to-year transitions for the mean stability statistic. Fixed arithmetic, maxima, ratios, lists and crossing counts receive exact degenerate intervals rather than invented uncertainty.",
        },
        {
            "issue": "LUF population varies between rounds for most councils.",
            "choice": "Used the arithmetic mean of each council's available round populations for combined-round per-head outcomes and formula weights.",
        },
        {
            "issue": "Twenty-four historical LUF district codes have no GDP row and no supplied crosswalk.",
            "choice": "Used all non-Scilly councils for population/category formulas, but complete cases only for the 2019 GDP-shortfall formula, renormalizing actual and formula shares within that labelled universe. No external successor mapping was invented.",
        },
        {
            "issue": "How to construct the UK GDP-per-head average from local-authority rows was not explicit beyond 'sum over all UK local authorities'.",
            "choice": "Used the population-weighted mean across all 361 UK local authorities: sum(population times real GDP per head) divided by sum(population).",
        },
        {
            "issue": "The Barnsley and Sheffield code-change direction could be applied to one file or all files.",
            "choice": "Canonicalized the old codes to the stated new codes in every input before joining.",
        },
        {
            "issue": "LGF GDP shortfall could be calculated council by council then summed, or after aggregating each partnership.",
            "choice": "Aggregated population and GDP proxy to partnership first, then applied the shortfall, because the requested unit is the partnership.",
        },
        {
            "issue": "'R-squared ... on ten equal groups' could mean a numeric group trend or categorical indicators.",
            "choice": "Used an intercept plus categorical group indicators (a one-way grouped model).",
        },
        {
            "issue": "Equal groups and ties at group boundaries were not defined.",
            "choice": "Sorted by mean need score, broke ties by council code, and assigned near-equal counts; lower group numbers mean lower need score.",
        },
        {
            "issue": "The object randomly reassigned and random seed were unspecified.",
            "choice": "Permuted award per head across the fixed observed ten groups, preserving group sizes and outcomes, for exactly 999 reassignments with seed 20261223.",
        },
        {
            "issue": "The percentile interpolation rule and definition of 'nothing' were unspecified.",
            "choice": "Used NumPy's default linear quantile interpolation and defined nothing as an exactly zero combined-round attributed award.",
        },
        {
            "issue": "The bidding total could refer to all bids or rejected bids.",
            "choice": "Treated all 834 bids as the main total and also reported the 618-rejected-bid reading separately.",
        },
        {
            "issue": "Mayoral-area membership may not have existed in its supplied form throughout 1998-2024.",
            "choice": "Applied the supplied fixed 83-council, 13-area mapping to every year because no time-varying membership was supplied.",
        },
        {
            "issue": "A five-year average could pool GDP/population or average annual ratios, and could be trailing or centered.",
            "choice": "Used the trailing inclusive arithmetic mean of five annual area-to-UK ratios; the first available value is 2002.",
        },
        {
            "issue": "'For 2003 onwards' could omit or include the 2002-to-2003 change.",
            "choice": "Included changes ending in each year 2003 through 2024, so the first comparison is 2002 to 2003 (22 transitions).",
        },
        {
            "issue": "Equality to the UK average and the meaning of a crossing were unspecified.",
            "choice": "Defined below as ratio strictly less than 1; counted each adjacent-year change in that Boolean state, with equality on the not-below side.",
        },
        {
            "issue": "The units of the largest one-year share change were not stated.",
            "choice": "Reported the largest absolute change for one area in percentage points, with area and years.",
        },
    ]

    results = {
        "metadata": {
            "model": "M11 blind rebuild",
            "random_seed": SEED,
            "bootstrap_resamples": BOOTSTRAP_REPS,
            "random_reassignments": PERMUTATIONS,
            "self_tests": "passed before supplied data were analysed",
            "input_scope": ["SPEC.md", "data/"],
        },
        "section_1_money_that_would_move": {
            "metric": "100 times half the sum of absolute differences between actual and formula shares",
            "levelling_up_fund": section1_luf,
            "local_growth_fund": section1_lgf,
        },
        "section_2_explained_share": section2,
        "section_3_same_need_different_result": {"need_fifths": section3_groups},
        "section_4_bidding": section4,
        "section_5_cutoff_or_sliding_scale": {
            "mayoral_areas": int(len(areas)),
            "councils": int(len(mayoral)),
            "schemes": scheme_results,
            "line_crossings": crossings,
            "areas_below_uk_average_in_2023": below_2023,
            "supporting_annual_series": {
                "interval_note": "These are exact finite-data ratios and allocation shares; an uncertainty interval would be degenerate at each reported value.",
                "uk_real_gdp_per_head_gbp": {year: uk_real_head[year] for year in years},
                "areas": annual_area_series,
            },
        },
        "ambiguities_and_choices": ambiguities,
    }

    with (ROOT / "RESULTS.json").open("w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write("\n")

    def fmt_interval(item: dict, digits: int = 2) -> str:
        est = item["estimate"]
        lo, hi = item["interval_95_percent"]
        return f"{est:,.{digits}f} (95% interval {lo:,.{digits}f} to {hi:,.{digits}f})"

    md: list[str] = []
    md.append("# M11 blind rebuild results\n")
    md.append(
        "The reconstruction used only `SPEC.md` and `data/`. All hand-checked self-tests passed before the supplied data were analysed. Bootstrap intervals use 5,000 deterministic resamples with seed 20261223; exact finite-data quantities have degenerate intervals.\n"
    )
    md.append("## 1. Money that would move\n")
    md.append("### Levelling Up Fund\n")
    md.append(
        f"- Equal per head: **{fmt_interval(section1_luf['equal_per_head'])}%**."
    )
    md.append(
        f"- Population in councils that were category 1 in either round: **{fmt_interval(section1_luf['category_1_population'])}%**."
    )
    md.append(
        f"- Population times 2019 real-GDP-per-head shortfall: **{fmt_interval(section1_luf['gdp_shortfall_2019'])}%**. This estimate uses {len(luf_gdp)} GDP-complete councils; {len(missing_luf_gdp)} historical district codes lacked a supplied GDP match."
    )
    md.append("\n### Local Growth Fund\n")
    md.append(f"- Equal per head: **{fmt_interval(section1_lgf['equal_per_head'])}%**.")
    md.append(
        f"- Population times 2014 real-GDP-per-head shortfall: **{fmt_interval(section1_lgf['gdp_shortfall_2014'])}%**."
    )

    md.append("\n## 2. Explained share\n")
    md.append(
        f"The categorical ten-group model has **R² = {fmt_interval(section2['observed_r_squared'], 3)}**. Across 999 random reassignments, mean R² is **{random_mean:.3f}**; the central 95% null interval is **{percentile_interval(permuted_r2)[0]:.3f} to {percentile_interval(permuted_r2)[1]:.3f}**, and the Monte Carlo 95% interval for the null mean is **{random_mean-normal_halfwidth:.3f} to {random_mean+normal_halfwidth:.3f}**."
    )

    md.append("\n## 3. Same need, different result\n")
    md.append("Fifth 1 has the lowest mean need scores; fifth 5 has the highest.\n")
    md.append("| Need fifth | Councils | Share with nothing | Median award/head | 90th percentile award/head |")
    md.append("|---:|---:|---:|---:|---:|")
    for row in section3_groups:
        md.append(
            f"| {row['need_fifth']} | {row['councils']} | {fmt_interval(row['share_with_nothing_percent'], 1)}% | £{fmt_interval(row['median_award_per_head_gbp'], 2)} | £{fmt_interval(row['p90_award_per_head_gbp'], 2)} |"
        )

    md.append("\n## 4. Bidding\n")
    md.append(
        f"For all 834 bids, the total is **£{total_bids * 20_000:,.0f}** at £20,000 each and **£{total_bids * 30_000:,.0f}** at £30,000 each (exact intervals equal the stated values). For the 618 rejected bids alone, the corresponding totals are **£{rejected_bids * 20_000:,.0f}** and **£{rejected_bids * 30_000:,.0f}**."
    )

    md.append("\n## 5. Cut-off or sliding scale\n")
    md.append("Changes cover the 22 transitions ending in 2003 through 2024.\n")
    md.append("| Allocation rule | Mean yearly money moved | Largest one-area one-year change | Where |")
    md.append("|---|---:|---:|---|")
    labels = {
        "cutoff": "Cut-off",
        "sliding": "Sliding",
        "sliding_five_year": "Sliding, trailing five-year average ratio",
    }
    for key in ["cutoff", "sliding", "sliding_five_year"]:
        res = scheme_results[key]
        largest = res["largest_one_year_change_in_any_area_share_pp"]
        md.append(
            f"| {labels[key]} | {fmt_interval(res['mean_yearly_money_moved_percent'])}% | {fmt_interval(largest)} percentage points | {largest['area']}, {largest['from_year']}–{largest['to_year']} |"
        )
    md.append(
        "\nThe complete 1998–2024 area-to-UK ratios and annual allocation shares for all three rules are retained in `RESULTS.json` under `supporting_annual_series`; they are exact for the supplied finite data."
    )

    md.append("\n### Crossings of the UK-average line, 1998–2024\n")
    md.append("Counts are exact; their intervals are the same value.\n")
    md.append("| Mayoral area | Crossings |")
    md.append("|---|---:|")
    for row in crossings:
        md.append(f"| {row['mayoral_area']} | {row['crossings_1998_to_2024']['estimate']} |")

    md.append("\n### Areas below the UK average in 2023\n")
    md.append("Ratios are exact for the supplied finite data; their intervals equal the stated ratio.\n")
    md.append("| Mayoral area | Ratio to UK average |")
    md.append("|---|---:|")
    for row in below_2023:
        md.append(f"| {row['mayoral_area']} | {row['ratio_to_uk_average']['estimate']:.3f} |")

    md.append("\n## Ambiguities and choices\n")
    for i, item in enumerate(ambiguities, 1):
        md.append(f"{i}. **Ambiguity:** {item['issue']} **Choice:** {item['choice']}")

    md.append("\n## Reproducibility\n")
    md.append(
        "Run `python3 -I rebuild.py` in this directory. The script reruns its synthetic and hand-checked assertions before analysing the supplied files, and overwrites only `RESULTS.json` and `RESULTS.md`."
    )
    (ROOT / "RESULTS.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
