#!/usr/bin/env python3
"""Blind replication of the model in SPEC.md using only files in data/."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SEED = 20261223
DRAWS = 200_000
LINE_NAMES = ("P1", "P2", "P3", "P4", "P5", "A1", "A2", "A3")


AMBIGUITIES = [
    {
        "issue": "The second P1 formula uses the word 'homes' after first defining extra homes.",
        "choice": "Both value terms are applied to the modeled extra homes per year, not to the entire eligible housing stock.",
    },
    {
        "issue": "The scale parameter in normal(mean, scale) is not named.",
        "choice": "The second parameter is treated as the standard deviation for P1 and P2.",
    },
    {
        "issue": "Normal distributions permit negative gains.",
        "choice": "Negative P1 and P2 draws are retained; no truncation or adjustment is made.",
    },
    {
        "issue": "'Before 23 December 2021' does not explicitly classify a plan adopted on that date.",
        "choice": "Older means strictly before 2021-12-23; current means on or after that date. Blank dates alone mean no plan.",
    },
    {
        "issue": "UK GDP is not supplied as a single cell and population and GDP-per-head values are rounded.",
        "choice": "UK GDP 2024 is reconstructed by joining all 361 local-authority rows in Tables 6 and 7 by LA code, multiplying 2024 population by 2024 GDP per head, summing, and converting pounds to GBP billions.",
    },
    {
        "issue": "The sensitivity instruction 'repeat with every share fixed' could apply only to P3-P5 or to every downstream statistic.",
        "choice": "P3-P5 line summaries and the P1-P5 total are repeated at fixed shares of 0.1 and 0.5. Comparisons and ranks use the primary independent-uniform-share model.",
    },
    {
        "issue": "The word 'total' in exceedance comparisons could include the A-lines.",
        "choice": "Total means Total P1 to P5, matching the explicitly requested total immediately before the comparison request.",
    },
    {
        "issue": "A2 and A3 costs could be subtracted from their line values.",
        "choice": "The eight ranked lines are gross modeled annual gains; stated public costs are used only for gain-per-cost calculations and are not subtracted.",
    },
    {
        "issue": "'Share of the mean total' could mean mean of draw-level ratios.",
        "choice": "It is calculated as mean(P3+P4+P5) divided by mean(P1+...+P5), with a delta-method Monte Carlo confidence interval.",
    },
    {
        "issue": "Ranking conventions and ties are unspecified.",
        "choice": "Ranks are descending by gross gain; rank is one plus the number of strictly larger lines. The continuous primary model produced no ties.",
    },
    {
        "issue": "'At the middle of their ranges, 100% delivered' is not explicit for each P-line.",
        "choice": "Full-delivery reference gains use P3's midpoint factor 0.175 and delivery share 1, P4 share 1, and P5 share 1: GBP 4.19825bn, GBP 1.584bn, and GBP 6.7bn.",
    },
    {
        "issue": "The final required-share sentence can be read as asking for one or several targets.",
        "choice": "To avoid dropping a plausible requested quantity, required delivery shares are reported for four targets: GBP 1bn, the full stochastic A2 gain, the full stochastic A3 gain, and GBP 10m a year. Shares above 100% are retained.",
    },
    {
        "issue": "'To repay GBP 10m a year' does not state financing mechanics.",
        "choice": "It is treated as an annual gain target of GBP 0.01bn, with no discounting, interest, or repayment horizon.",
    },
    {
        "issue": "The requested meaning of 'intervals' outside the explicitly requested line percentiles is unspecified.",
        "choice": "Amounts and ratios receive 5th/50th/95th model percentiles; simulated probabilities receive 95% Wilson Monte Carlo confidence intervals; fixed counts and deterministic targets have no sampling interval.",
    },
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def as_float(value: Any) -> float:
    return float(value)


def distribution_summary(values: np.ndarray, uk_gdp: float | None = None) -> dict[str, float]:
    values = np.asarray(values, dtype=float)
    q05, q50, q95 = np.quantile(values, [0.05, 0.50, 0.95])
    result = {
        "p05": as_float(q05),
        "median": as_float(q50),
        "p95": as_float(q95),
    }
    if uk_gdp is not None:
        result["median_pct_uk_gdp"] = as_float(100.0 * q50 / uk_gdp)
    return result


def wilson_interval(successes: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        raise ValueError("n must be positive")
    p = successes / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / denom
    return center - half, center + half


def probability_summary(mask: np.ndarray) -> dict[str, float | int]:
    mask = np.asarray(mask, dtype=bool)
    successes = int(mask.sum())
    low, high = wilson_interval(successes, len(mask))
    return {
        "count": successes,
        "draws": int(len(mask)),
        "probability": successes / len(mask),
        "mc_95ci_low": low,
        "mc_95ci_high": high,
    }


def ratio_of_means_summary(numerator: np.ndarray, denominator: np.ndarray) -> dict[str, float]:
    """Ratio of means and a 95% delta-method Monte Carlo confidence interval."""
    numerator = np.asarray(numerator, dtype=float)
    denominator = np.asarray(denominator, dtype=float)
    n = len(numerator)
    mean_num = float(np.mean(numerator))
    mean_den = float(np.mean(denominator))
    ratio = mean_num / mean_den
    influence = (numerator - ratio * denominator) / mean_den
    se = float(np.std(influence, ddof=1) / math.sqrt(n))
    z = 1.959963984540054
    return {
        "ratio": ratio,
        "percent": 100.0 * ratio,
        "mc_95ci_low": ratio - z * se,
        "mc_95ci_high": ratio + z * se,
        "mc_95ci_low_percent": 100.0 * (ratio - z * se),
        "mc_95ci_high_percent": 100.0 * (ratio + z * se),
    }


def load_inputs() -> tuple[pd.DataFrame, float, dict[str, Any]]:
    councils = pd.read_csv(DATA / "councils.csv", dtype={"code": "string", "name": "string"})
    expected_council_columns = {"code", "name", "last_adopted", "homes"}
    if set(councils.columns) != expected_council_columns:
        raise ValueError(f"Unexpected council columns: {list(councils.columns)}")
    if councils["code"].isna().any() or councils["code"].duplicated().any():
        raise ValueError("Council codes must be present and unique")
    if councils["homes"].isna().any() or (councils["homes"] < 0).any():
        raise ValueError("Council homes must be present and nonnegative")

    councils["adoption_date"] = pd.to_datetime(councils["last_adopted"], errors="coerce")
    invalid_date = councils["last_adopted"].notna() & councils["adoption_date"].isna()
    if invalid_date.any():
        raise ValueError("Unparseable nonblank council adoption date")

    population = pd.read_excel(DATA / "gdp_local_authority.xlsx", sheet_name="Table 6", header=1)
    gdp_per_head = pd.read_excel(DATA / "gdp_local_authority.xlsx", sheet_name="Table 7", header=1)
    needed = {"LA code", "LA name", "2024"}
    if not needed.issubset(population.columns) or not needed.issubset(gdp_per_head.columns):
        raise ValueError("Expected Table 6/Table 7 headers were not found on the second row")
    for label, table in (("Table 6", population), ("Table 7", gdp_per_head)):
        if table["LA code"].isna().any() or table["LA code"].duplicated().any():
            raise ValueError(f"{label} LA codes must be present and unique")
        if table["2024"].isna().any() or (table["2024"] < 0).any():
            raise ValueError(f"{label} 2024 values must be present and nonnegative")

    joined = population[["LA code", "LA name", "2024"]].merge(
        gdp_per_head[["LA code", "LA name", "2024"]],
        on="LA code",
        how="outer",
        suffixes=("_population", "_gdp_per_head"),
        validate="one_to_one",
        indicator=True,
    )
    if not (joined["_merge"] == "both").all():
        raise ValueError("Table 6 and Table 7 LA codes do not match exactly")
    if not (joined["LA name_population"] == joined["LA name_gdp_per_head"]).all():
        raise ValueError("Table 6 and Table 7 LA names differ")
    uk_gdp = float((joined["2024_population"] * joined["2024_gdp_per_head"]).sum() / 1e9)

    cutoff = pd.Timestamp("2021-12-23")
    no_plan = councils["adoption_date"].isna()
    older = councils["adoption_date"].notna() & (councils["adoption_date"] < cutoff)
    current = councils["adoption_date"].notna() & (councils["adoption_date"] >= cutoff)
    if not (no_plan | older | current).all() or int((no_plan.astype(int) + older.astype(int) + current.astype(int)).max()) != 1:
        raise AssertionError("Council categories do not partition the data")

    council_stats = {
        "number_of_councils": int(len(councils)),
        "counts": {
            "no_plan": int(no_plan.sum()),
            "older_plan": int(older.sum()),
            "current_plan": int(current.sum()),
        },
        "homes": {
            "no_plan": int(round(councils.loc[no_plan, "homes"].sum())),
            "older_plan": int(round(councils.loc[older, "homes"].sum())),
            "no_or_older_plan_combined": int(round(councils.loc[no_plan | older, "homes"].sum())),
        },
        "cutoff": "2021-12-23",
    }
    gdp_stats = {
        "local_authority_rows": int(len(joined)),
        "uk_gdp_2024_gbp_bn": uk_gdp,
        "method": "sum(Table 6 population 2024 * Table 7 GDP per head 2024) / 1e9",
    }
    return councils, uk_gdp, {"councils": council_stats, "gdp": gdp_stats}


def simulate(eligible_homes: float, uk_gdp: float, draws: int, seed: int) -> tuple[dict[str, np.ndarray], dict[str, dict[str, np.ndarray]]]:
    rng = np.random.default_rng(seed)

    p1_rate_per_1000 = rng.normal(0.42, 0.47, draws)
    extra_homes = p1_rate_per_1000 * eligible_homes / 1000.0
    p1_value_per_extra_home = 60_000.0 + 10.0 * (2_000_000_000.0 / 170_000.0)
    p1 = extra_homes * p1_value_per_extra_home / 1e9
    p2 = rng.normal(3.7, 1.65, draws)

    p3_factor = rng.uniform(0.10, 0.25, draws)
    p3_share = rng.uniform(0.0, 1.0, draws)
    p4_share = rng.uniform(0.0, 1.0, draws)
    p5_share = rng.uniform(0.0, 1.0, draws)

    primary_p = {
        "P1": p1,
        "P2": p2,
        "P3": (239.9 / 10.0) * p3_factor * p3_share,
        "P4": (9.9 / 10.0) * 1.6 * p4_share,
        "P5": 6.7 * p5_share,
    }

    fixed_scenarios: dict[str, dict[str, np.ndarray]] = {}
    for share, label in ((0.1, "shares_fixed_0_1"), (0.5, "shares_fixed_0_5")):
        fixed_scenarios[label] = {
            "P1": p1,
            "P2": p2,
            "P3": (239.9 / 10.0) * p3_factor * share,
            "P4": np.full(draws, (9.9 / 10.0) * 1.6 * share),
            "P5": np.full(draws, 6.7 * share),
        }

    a1 = (
        0.004
        * uk_gdp
        * (1.0 / 3.0 + (2.0 / 3.0) * (rng.uniform(0.3, 0.7, draws) / 0.5) * (rng.uniform(0.25, 0.75, draws) / 0.5))
        * rng.uniform(0.5, 1.2, draws)
    )
    a2 = rng.uniform(0.003, 0.005, draws) * uk_gdp
    a3 = rng.uniform(0.0005, 0.002, draws) * uk_gdp

    lines = {**primary_p, "A1": a1, "A2": a2, "A3": a3}
    scenarios = {"random_independent_shares": primary_p, **fixed_scenarios}
    return lines, scenarios


def scenario_summary(lines: dict[str, np.ndarray], uk_gdp: float) -> dict[str, Any]:
    total = np.sum(np.vstack([lines[name] for name in ("P1", "P2", "P3", "P4", "P5")]), axis=0)
    return {
        "lines_gbp_bn_per_year": {name: distribution_summary(lines[name], uk_gdp) for name in ("P1", "P2", "P3", "P4", "P5")},
        "total_P1_to_P5_gbp_bn_per_year": distribution_summary(total, uk_gdp),
    }


def rank_summaries(lines: dict[str, np.ndarray]) -> dict[str, Any]:
    matrix = np.column_stack([lines[name] for name in LINE_NAMES])
    # Minimum competition rank: 1 + the number of strictly larger values.
    ranks = 1 + (matrix[:, :, None] < matrix[:, None, :]).sum(axis=2)
    tied_draws = int((np.sort(matrix, axis=1)[:, 1:] == np.sort(matrix, axis=1)[:, :-1]).any(axis=1).sum())
    result: dict[str, Any] = {}
    for index, name in enumerate(LINE_NAMES):
        result[name] = {
            "ranks_first": probability_summary(ranks[:, index] == 1),
            "ranks_top_three": probability_summary(ranks[:, index] <= 3),
        }
    return {"tie_draws": tied_draws, "lines": result}


def required_share_results(a2: np.ndarray, a3: np.ndarray) -> dict[str, Any]:
    full = {
        "P3": (239.9 / 10.0) * ((0.10 + 0.25) / 2.0),
        "P4": (9.9 / 10.0) * 1.6,
        "P5": 6.7,
    }
    result: dict[str, Any] = {
        "full_delivery_reference_gbp_bn_per_year": full,
        "targets": {},
    }
    target_specs: dict[str, float | np.ndarray] = {
        "GBP_1bn_per_year": 1.0,
        "full_A2_gain": a2,
        "full_A3_gain": a3,
        "GBP_10m_per_year": 0.01,
    }
    for target_name, target in target_specs.items():
        line_results: dict[str, Any] = {}
        for line_name, full_value in full.items():
            share = np.asarray(target, dtype=float) / full_value
            if share.ndim == 0:
                value = float(share)
                line_results[line_name] = {"share": value, "percent": 100.0 * value}
            else:
                summary = distribution_summary(share)
                line_results[line_name] = {
                    **summary,
                    "p05_percent": 100.0 * summary["p05"],
                    "median_percent": 100.0 * summary["median"],
                    "p95_percent": 100.0 * summary["p95"],
                }
        result["targets"][target_name] = line_results
    return result


def build_results(draws: int = DRAWS, seed: int = SEED) -> dict[str, Any]:
    councils, uk_gdp, input_stats = load_inputs()
    cutoff = pd.Timestamp("2021-12-23")
    eligible = councils["adoption_date"].isna() | (councils["adoption_date"] < cutoff)
    eligible_homes = float(councils.loc[eligible, "homes"].sum())
    lines, scenarios = simulate(eligible_homes, uk_gdp, draws, seed)

    primary_total = sum(lines[name] for name in ("P1", "P2", "P3", "P4", "P5"))
    p3_to_p5 = sum(lines[name] for name in ("P3", "P4", "P5"))
    comparisons = {
        "P1_plus_P2_gbp_bn_per_year": distribution_summary(lines["P1"] + lines["P2"], uk_gdp),
        "P3_to_P5_share_of_mean_total": ratio_of_means_summary(p3_to_p5, primary_total),
        "action_exceeds_total_P1_to_P5": {
            name: probability_summary(lines[name] > primary_total) for name in ("A1", "A2", "A3")
        },
        "rank_among_eight_lines": rank_summaries(lines),
    }

    action_summaries = {
        name: distribution_summary(lines[name], uk_gdp) for name in ("A1", "A2", "A3")
    }
    action_summaries["A2"]["public_cost_gbp_bn_per_year"] = 20.0
    action_summaries["A2"]["gain_per_GBP_1bn_public_cost"] = distribution_summary(lines["A2"] / 20.0)
    action_summaries["A3"]["public_cost_gbp_bn_per_year"] = 10.935
    action_summaries["A3"]["gain_per_GBP_1bn_public_cost"] = distribution_summary(lines["A3"] / 10.935)

    return {
        "metadata": {
            "model": "M13 blind replication",
            "seed": seed,
            "draws": draws,
            "rng": "numpy.random.Generator(PCG64)",
            "quantile_method": "numpy default linear interpolation",
            "inputs_independent": True,
            "units_for_modeled_amounts": "GBP billion per year",
            "input_sha256": {
                "SPEC.md": sha256(ROOT / "SPEC.md"),
                "data/councils.csv": sha256(DATA / "councils.csv"),
                "data/gdp_local_authority.xlsx": sha256(DATA / "gdp_local_authority.xlsx"),
            },
            "self_tests": "passed before input loading and simulation",
        },
        "input_derived": input_stats,
        "scenarios": {name: scenario_summary(values, uk_gdp) for name, values in scenarios.items()},
        "actions_gbp_bn_per_year": action_summaries,
        "comparisons_primary_random_share_model": comparisons,
        "required_delivery_shares": required_share_results(lines["A2"], lines["A3"]),
        "ambiguities_and_choices": AMBIGUITIES,
    }


def fmt_amount_summary(summary: dict[str, float]) -> str:
    return (
        f"{summary['p05']:.3f} | {summary['median']:.3f} | {summary['p95']:.3f} | "
        f"{summary['median_pct_uk_gdp']:.3f}%"
    )


def fmt_probability(summary: dict[str, float | int]) -> str:
    return (
        f"{100.0 * float(summary['probability']):.2f}% "
        f"(95% MC CI {100.0 * float(summary['mc_95ci_low']):.2f}%–{100.0 * float(summary['mc_95ci_high']):.2f}%)"
    )


def render_markdown(results: dict[str, Any]) -> str:
    meta = results["metadata"]
    derived = results["input_derived"]
    scenarios = results["scenarios"]
    actions = results["actions_gbp_bn_per_year"]
    comparisons = results["comparisons_primary_random_share_model"]
    required = results["required_delivery_shares"]

    out = [
        "# M13 blind-replication results",
        "",
        f"This report rebuilds the model from `SPEC.md` and the two files in `data/`. It uses {meta['draws']:,} independent Monte Carlo draws with seed {meta['seed']}. Unless stated otherwise, amounts are GBP billion per year. The 5th–95th percentiles are model-distribution intervals; probability confidence intervals measure Monte Carlo error only.",
        "",
        "## Input-derived quantities",
        "",
        f"UK GDP in 2024 is **GBP {derived['gdp']['uk_gdp_2024_gbp_bn']:.3f}bn**, reconstructed across {derived['gdp']['local_authority_rows']} local authorities from population × GDP per head.",
        "",
        "| Council group | Councils | Homes |",
        "|---|---:|---:|",
        f"| No plan | {derived['councils']['counts']['no_plan']} | {derived['councils']['homes']['no_plan']:,} |",
        f"| Older plan (before 23 Dec 2021) | {derived['councils']['counts']['older_plan']} | {derived['councils']['homes']['older_plan']:,} |",
        f"| Current plan (on/after 23 Dec 2021) | {derived['councils']['counts']['current_plan']} | — |",
        f"| No plan or older plan, combined | {derived['councils']['counts']['no_plan'] + derived['councils']['counts']['older_plan']} | {derived['councils']['homes']['no_or_older_plan_combined']:,} |",
        "",
        "## Primary model: independent uniform delivery shares",
        "",
        "| Line | 5th percentile | Median | 95th percentile | Median as % of UK GDP |",
        "|---|---:|---:|---:|---:|",
    ]
    primary = scenarios["random_independent_shares"]
    for name in ("P1", "P2", "P3", "P4", "P5"):
        s = primary["lines_gbp_bn_per_year"][name]
        out.append(f"| {name} | {s['p05']:.3f} | {s['median']:.3f} | {s['p95']:.3f} | {s['median_pct_uk_gdp']:.3f}% |")
    s = primary["total_P1_to_P5_gbp_bn_per_year"]
    out.append(f"| **Total P1–P5** | **{s['p05']:.3f}** | **{s['median']:.3f}** | **{s['p95']:.3f}** | **{s['median_pct_uk_gdp']:.3f}%** |")
    s = comparisons["P1_plus_P2_gbp_bn_per_year"]
    out.append(f"| **P1 + P2** | **{s['p05']:.3f}** | **{s['median']:.3f}** | **{s['p95']:.3f}** | **{s['median_pct_uk_gdp']:.3f}%** |")

    share = comparisons["P3_to_P5_share_of_mean_total"]
    out += [
        "",
        f"P3–P5 contribute **{share['percent']:.2f}%** of the mean P1–P5 total (95% Monte Carlo CI {share['mc_95ci_low_percent']:.2f}%–{share['mc_95ci_high_percent']:.2f}%).",
        "",
        "## Fixed-share sensitivity cases",
        "",
        "| Scenario and line | 5th percentile | Median | 95th percentile | Median as % of UK GDP |",
        "|---|---:|---:|---:|---:|",
    ]
    for scenario_name, label in (("shares_fixed_0_1", "Every P3–P5 share = 0.1"), ("shares_fixed_0_5", "Every P3–P5 share = 0.5")):
        scenario = scenarios[scenario_name]
        for name in ("P3", "P4", "P5"):
            s = scenario["lines_gbp_bn_per_year"][name]
            out.append(f"| {label}: {name} | {s['p05']:.3f} | {s['median']:.3f} | {s['p95']:.3f} | {s['median_pct_uk_gdp']:.3f}% |")
        s = scenario["total_P1_to_P5_gbp_bn_per_year"]
        out.append(f"| **{label}: Total P1–P5** | **{s['p05']:.3f}** | **{s['median']:.3f}** | **{s['p95']:.3f}** | **{s['median_pct_uk_gdp']:.3f}%** |")

    out += [
        "",
        "P1 and P2 do not depend on delivery shares, so their fixed-share rows would duplicate the primary table.",
        "",
        "## A-lines, costs and exceedance",
        "",
        "| Line | 5th percentile | Median | 95th percentile | Median as % of UK GDP | Chance line exceeds total P1–P5 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name in ("A1", "A2", "A3"):
        s = actions[name]
        exceed = comparisons["action_exceeds_total_P1_to_P5"][name]
        out.append(f"| {name} | {s['p05']:.3f} | {s['median']:.3f} | {s['p95']:.3f} | {s['median_pct_uk_gdp']:.3f}% | {fmt_probability(exceed)} |")

    for name in ("A2", "A3"):
        s = actions[name]["gain_per_GBP_1bn_public_cost"]
        out += [
            "",
            f"{name}'s public cost is GBP {actions[name]['public_cost_gbp_bn_per_year']:.3f}bn a year. Its modeled gain per GBP 1bn of public cost is **{s['median']:.3f}** (5th–95th percentile **{s['p05']:.3f}–{s['p95']:.3f}**).",
        ]

    out += [
        "",
        "## Rank among all eight gross-gain lines",
        "",
        "| Line | Ranks first | Ranks in top three |",
        "|---|---:|---:|",
    ]
    ranks = comparisons["rank_among_eight_lines"]
    for name in LINE_NAMES:
        out.append(f"| {name} | {fmt_probability(ranks['lines'][name]['ranks_first'])} | {fmt_probability(ranks['lines'][name]['ranks_top_three'])} |")
    out += [
        "",
        f"Observed tie draws: {ranks['tie_draws']:,} of {meta['draws']:,}.",
        "",
        "## Delivery share needed for specified targets",
        "",
        "The 100%-delivery reference gains, using P3's midpoint factor, are: "
        + ", ".join(f"{name} GBP {value:.5g}bn" for name, value in required["full_delivery_reference_gbp_bn_per_year"].items())
        + ".",
        "",
        "| Target | P3 share | P4 share | P5 share |",
        "|---|---:|---:|---:|",
    ]
    target_labels = {
        "GBP_1bn_per_year": "GBP 1bn a year",
        "full_A2_gain": "Full A2 gain",
        "full_A3_gain": "Full A3 gain",
        "GBP_10m_per_year": "GBP 10m a year",
    }
    for target_name, label in target_labels.items():
        row = required["targets"][target_name]
        cells = []
        for line in ("P3", "P4", "P5"):
            item = row[line]
            if "share" in item:
                cells.append(f"{item['percent']:.3f}%")
            else:
                cells.append(f"{item['median_percent']:.1f}% ({item['p05_percent']:.1f}%–{item['p95_percent']:.1f}%)")
        out.append(f"| {label} | {cells[0]} | {cells[1]} | {cells[2]} |")
    out += [
        "",
        "Shares above 100% mean the target is larger than that P-line's full-delivery reference gain. Intervals for A2 and A3 reflect their modeled distributions.",
        "",
        "## Ambiguities and choices",
        "",
    ]
    for index, item in enumerate(results["ambiguities_and_choices"], start=1):
        out.append(f"{index}. **Ambiguity:** {item['issue']} **Choice:** {item['choice']}")
        out.append("")
    out += [
        "## Reproducibility",
        "",
        f"Run: `python3 -I rebuild.py`. The script runs its hand-checked self-tests before loading the real inputs. Seed: {meta['seed']}; draws: {meta['draws']:,}. Full-precision results and input hashes are in `RESULTS.json`.",
        "",
    ]
    return "\n".join(out)


def run_self_tests() -> None:
    # Hand-check P1: one modeled extra home from 1,000 eligible homes at rate 1.
    eligible_homes = 1_000.0
    rate = 1.0
    extra = rate * eligible_homes / 1_000.0
    expected_value = (60_000.0 + 10.0 * (2_000_000_000.0 / 170_000.0)) / 1e9
    calculated_value = extra * (60_000.0 + 10.0 * (2_000_000_000.0 / 170_000.0)) / 1e9
    assert extra == 1.0
    assert math.isclose(calculated_value, expected_value, rel_tol=0.0, abs_tol=1e-15)

    # Hand-check GDP reconstruction arithmetic on two fictional authorities.
    populations = np.array([100.0, 50.0])
    per_head = np.array([20_000.0, 10_000.0])
    assert float(np.sum(populations * per_head)) == 2_500_000.0

    # Exact quantiles for a constant and Wilson/probability boundary sanity checks.
    constant = distribution_summary(np.full(20, 3.25), uk_gdp=100.0)
    assert constant == {"p05": 3.25, "median": 3.25, "p95": 3.25, "median_pct_uk_gdp": 3.25}
    none = probability_summary(np.zeros(10, dtype=bool))
    all_ = probability_summary(np.ones(10, dtype=bool))
    assert none["probability"] == 0.0 and 0.0 <= none["mc_95ci_low"] <= none["mc_95ci_high"] < 1.0
    assert all_["probability"] == 1.0 and 0.0 < all_["mc_95ci_low"] <= all_["mc_95ci_high"] <= 1.0

    # Hand-check ranks on strictly ordered rows.
    mock = {name: np.array([float(8 - i), float(i + 1)]) for i, name in enumerate(LINE_NAMES)}
    ranks = rank_summaries(mock)
    assert ranks["tie_draws"] == 0
    assert ranks["lines"]["P1"]["ranks_first"]["count"] == 1
    assert ranks["lines"]["A3"]["ranks_first"]["count"] == 1
    assert sum(ranks["lines"][name]["ranks_first"]["count"] for name in LINE_NAMES) == 2

    # Seeded miniature simulation: sizes, finite values, and fixed-share formulas.
    sim_lines, sim_scenarios = simulate(10_000.0, 1_000.0, 100, 7)
    assert all(values.shape == (100,) and np.isfinite(values).all() for values in sim_lines.values())
    fixed = sim_scenarios["shares_fixed_0_1"]
    assert np.allclose(fixed["P4"], 0.1584)
    assert np.allclose(fixed["P5"], 0.67)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true", help="run hand-checked tests without loading real inputs")
    args = parser.parse_args()
    run_self_tests()
    if args.self_test:
        print("Self-tests passed.")
        return
    results = build_results()
    (ROOT / "RESULTS.json").write_text(json.dumps(results, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    (ROOT / "RESULTS.md").write_text(render_markdown(results), encoding="utf-8")
    print(f"Self-tests passed; wrote RESULTS.json and RESULTS.md using {DRAWS:,} draws.")


if __name__ == "__main__":
    main()
