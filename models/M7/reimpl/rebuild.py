#!/usr/bin/env python3
"""Blind rebuild of the M7 model described in SPEC.md.

The script deliberately reads only SPEC.md and data/* and writes RESULTS.json and
RESULTS.md.  ODS files are parsed directly from content.xml (no ODS library).
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import chi2


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PYTHON_REQUIRED = "python3 -I"
BOOTSTRAP_DRAWS = 299
RNG_SEED = 20261223
YEARS = range(2001, 2026)

CODE_REMAP = {
    "E08000016": "E08000038",  # Barnsley
    "E08000019": "E08000039",  # Sheffield
}

TNS = "urn:oasis:names:tc:opendocument:xmlns:table:1.0"
XNS = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"
ONS = "urn:oasis:names:tc:opendocument:xmlns:office:1.0"

OUTCOME_LABELS = {
    "Y1": "Refusal share, major dwellings",
    "Y2": "Net additional dwellings per 1,000 stock",
    "Y3": "Major dwelling permissions per 1,000 stock",
    "P1": "Refusal share, householder developments",
}

AMBIGUITIES = [
    {
        "issue": "Exact no-covariate group-time estimating equation",
        "choice": (
            "Used the panel two-period DID: the cohort mean change from base to t "
            "minus the eligible-control mean change over the same two years, using "
            "complete cases for those two years."
        ),
    },
    {
        "issue": "Meaning of the minimum 10 controls",
        "choice": (
            "Required at least 10 distinct eligible authorities with non-missing "
            "outcomes in both the base year and comparison year. The focal cohort is "
            "always excluded from its own control group, including in placebo years."
        ),
    },
    {
        "issue": "Cohort-size weights with outcome missingness",
        "choice": (
            "Weighted each group-time cell by the number of cohort authorities "
            "actually contributing a two-period change, not the nominal cohort size."
        ),
    },
    {
        "issue": "Bootstrap implementation",
        "choice": (
            "Used an ordinary authority-cluster bootstrap represented by multinomial "
            "authority multiplicities. Original cohort and cell eligibility were held "
            "fixed; means and aggregation weights were re-estimated in every draw."
        ),
    },
    {
        "issue": "Bootstrap p-values for the two primary outcomes",
        "choice": (
            "Used two-sided centered bootstrap p-values, with a plus-one correction, "
            "then applied Holm's step-down correction to Y1 and Y2. Percentile "
            "intervals remain the specified unadjusted 95% intervals."
        ),
    },
    {
        "issue": "Pre-trend joint test",
        "choice": (
            "Used a Wald test of the five aggregated event effects (-8 through -4) "
            "against zero, with covariance estimated from the cluster bootstrap and "
            "a chi-square reference distribution using the covariance rank."
        ),
    },
    {
        "issue": "P1 sparse-decision rule",
        "choice": (
            "Applied the explicit fewer-than-three-decisions rule only to Y1. P1 is "
            "missing only when its denominator is zero or a required quarterly cell is missing."
        ),
    },
    {
        "issue": "All-four-quarters rule with non-numeric cells",
        "choice": (
            "Required all four distinct calendar-quarter rows and all four numeric "
            "values for the numerator and denominator components used by an outcome."
        ),
    },
    {
        "issue": "Nearest earlier dwelling stock",
        "choice": (
            "Used stock at 31 March of financial year t as directed by Amendment 1; "
            "if that cell was unavailable, used the nearest earlier non-missing stock "
            "for the same authority, as allowed by the original outcome definition."
        ),
    },
    {
        "issue": "Within-region demeaning",
        "choice": (
            "Formed two regions (London/South East/East of England versus all other "
            "regions) and subtracted the unweighted available-authority mean separately "
            "for each financial year before estimating effects."
        ),
    },
    {
        "issue": "Controls in the at-least-six-years-later robustness check",
        "choice": (
            "Required a control adoption year at least six years after the later of "
            "the comparison year and base year; never-treated authorities also qualify."
        ),
    },
    {
        "issue": "No-anticipation robustness controls",
        "choice": (
            "Changed the base to g-1 and required controls to be untreated after the "
            "later of base and comparison years, with no additional clean-period gap."
        ),
    },
    {
        "issue": "Post-NPPF adoption cutoff",
        "choice": (
            "Included treated cohorts whose exact first-adoption date is after "
            "31 March 2012; earlier-treated authorities remain in the universe but can "
            "never qualify as not-yet-treated controls."
        ),
    },
    {
        "issue": "Dwelling-stock weighting",
        "choice": (
            "Used the authority's stock in the cell's base year for treated and control "
            "means and for cohort aggregation, avoiding a post-treatment weight."
        ),
    },
    {
        "issue": "Pre-adoption mean for the Y2 smallest effect of interest",
        "choice": (
            "Used the unweighted mean of all available treated-authority Y2 observations "
            "strictly before each authority's adoption year."
        ),
    },
    {
        "issue": "Meaning of a P1 effect of similar size",
        "choice": (
            "Treated P1 as reassuring only when its headline interval includes zero and "
            "its point estimate is smaller than 3 percentage points in absolute value."
        ),
    },
    {
        "issue": "Smallest effect the design could have detected",
        "choice": (
            "Reported the conventional two-sided 5% test, 80% power approximation "
            "(1.96 + 0.84) times the bootstrap standard deviation."
        ),
    },
    {
        "issue": "Replacement-plan dose robustness check",
        "choice": (
            "Not estimated: the supplied files contain first-adoption dates only and "
            "no second/replacement-plan event dates."
        ),
    },
]


def _cell_text(cell: ET.Element) -> str:
    paragraphs = ["".join(p.itertext()) for p in cell.findall(f"{{{XNS}}}p")]
    text = " | ".join(x for x in paragraphs if x != "")
    if text:
        return text.strip()
    return (cell.get(f"{{{ONS}}}value") or "").strip()


def ods_rows(path: Path, sheet_name: str, max_columns: int = 80) -> list[list[str]]:
    """Return rows from one ODS sheet by parsing content.xml directly."""
    with ZipFile(path) as archive:
        root = ET.fromstring(archive.read("content.xml"))
    sheet = next(
        (x for x in root.findall(f".//{{{TNS}}}table")
         if x.get(f"{{{TNS}}}name") == sheet_name),
        None,
    )
    if sheet is None:
        raise ValueError(f"Sheet {sheet_name!r} not found in {path.name}")
    output: list[list[str]] = []
    for row in sheet.findall(f"{{{TNS}}}table-row"):
        row_repeat = int(row.get(f"{{{TNS}}}number-rows-repeated", "1"))
        values: list[str] = []
        for cell in row.findall(f"{{{TNS}}}table-cell"):
            repeat = int(cell.get(f"{{{TNS}}}number-columns-repeated", "1"))
            if len(values) >= max_columns:
                break
            values.extend([_cell_text(cell)] * min(repeat, max_columns - len(values)))
        values = values[:max_columns]
        while values and values[-1] == "":
            values.pop()
        # Relevant sheets do not use repeated non-empty rows. Avoid expanding huge blank ranges.
        if values:
            output.extend([values.copy() for _ in range(min(row_repeat, 10_000))])
    return output


def parse_number(value: object) -> float:
    if value is None:
        return math.nan
    s = str(value).strip().replace(",", "")
    if s in {"", "..", "-", "[x]", "[p]", "[r]"}:
        return math.nan
    # Footnote suffixes are not expected in body values but tolerate them.
    s = re.sub(r"\s*\[[^]]+\]\s*$", "", s)
    try:
        return float(s)
    except ValueError:
        return math.nan


def combine_nonconflicting(records: pd.DataFrame, keys: list[str], value: str) -> pd.DataFrame:
    """Combine time-split code rows, rejecting contradictory overlapping values."""
    def choose(series: pd.Series) -> float:
        vals = series.dropna().astype(float).to_numpy()
        if not len(vals):
            return math.nan
        if not np.allclose(vals, vals[0], rtol=0, atol=1e-9):
            raise ValueError(f"Conflicting values after code merge: {vals.tolist()}")
        return float(vals[0])

    return records.groupby(keys, as_index=False, dropna=False)[value].agg(choose)


def load_supply() -> pd.DataFrame:
    rows = ods_rows(DATA / "LT122.ods", "LT_122", 40)
    header_i = next(i for i, r in enumerate(rows) if len(r) > 4 and r[3] == "Current ONS code")
    header = rows[header_i]
    year_cols = [(j, int(re.match(r"(20\d{2})-", h).group(1)))
                 for j, h in enumerate(header) if re.match(r"20\d{2}-", h)]
    records = []
    for row in rows[header_i + 1:]:
        if len(row) <= 4:
            continue
        code = CODE_REMAP.get(row[3], row[3])
        if not re.fullmatch(r"E\d{8}", code or ""):
            continue
        for j, year in year_cols:
            records.append((code, year, parse_number(row[j] if j < len(row) else "")))
    frame = pd.DataFrame(records, columns=["code", "year", "net_additions"])
    return combine_nonconflicting(frame, ["code", "year"], "net_additions")


def load_stock() -> pd.DataFrame:
    rows = ods_rows(DATA / "LT125.ods", "LT_125_unrounded", 40)
    header_i = next(i for i, r in enumerate(rows) if len(r) > 2 and r[1] == "New ONS code")
    header = rows[header_i]
    year_cols = []
    for j, h in enumerate(header):
        match = re.match(r"(20\d{2})", h)
        if match:
            year_cols.append((j, int(match.group(1))))
    records = []
    for row in rows[header_i + 1:]:
        if len(row) <= 2:
            continue
        code = CODE_REMAP.get(row[1], row[1])
        if not re.fullmatch(r"E\d{8}", code or ""):
            continue
        for j, year in year_cols:
            records.append((code, year, parse_number(row[j] if j < len(row) else "")))
    frame = pd.DataFrame(records, columns=["code", "year", "stock"])
    return combine_nonconflicting(frame, ["code", "year"], "stock")


def load_decisions() -> pd.DataFrame:
    use = {
        "Total granted; major dwellings (all)": "major_granted",
        "Total refused; major dwellings (all)": "major_refused",
        "Total granted; (other) householder developments (all)": "hh_granted",
        "Total refused; (other) householder developments (all)": "hh_refused",
    }
    raw = pd.read_csv(
        DATA / "PS2_202609.csv", encoding="cp1252", skiprows=2,
        usecols=["LPACD", "Quarter", *use], dtype=str,
    ).rename(columns=use)
    raw["code"] = raw["LPACD"].map(lambda x: CODE_REMAP.get(x, x))
    qparts = raw["Quarter"].str.extract(r"^(\d{4}) Q([1-4])$")
    raw["calendar_year"] = pd.to_numeric(qparts[0], errors="coerce")
    raw["quarter"] = pd.to_numeric(qparts[1], errors="coerce")
    raw["year"] = raw["calendar_year"] - (raw["quarter"] == 1).astype(float)
    raw = raw[raw["year"].between(2001, 2025)].copy()
    raw["year"] = raw["year"].astype(int)
    for col in use.values():
        raw[col] = pd.to_numeric(raw[col], errors="coerce")

    # There should be one row per code-quarter after the two documented code remaps.
    keys = ["code", "year", "quarter"]
    duplicate_counts = raw.groupby(keys).size()
    if (duplicate_counts > 1).any():
        dup_keys = duplicate_counts[duplicate_counts > 1].index.tolist()[:5]
        raise ValueError(f"Conflicting duplicate PS2 code-quarter rows, examples: {dup_keys}")

    grouped = raw.groupby(["code", "year"], as_index=False)
    annual = grouped[list(use.values())].sum(min_count=4)
    quarter_count = grouped["quarter"].nunique().rename(columns={"quarter": "quarters"})
    annual = annual.merge(quarter_count, on=["code", "year"], how="left")
    component_cols = list(use.values())
    annual.loc[annual["quarters"] != 4, component_cols] = np.nan
    return annual


def load_panel() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    units = pd.read_csv(DATA / "units.csv", dtype={"code": str})
    units["g"] = pd.to_numeric(units["g"], errors="coerce")
    units["first_date"] = pd.to_datetime(units["first"], errors="coerce")
    cohort_sizes = units.loc[units["g"].notna()].groupby("g").size()
    small_cohorts = sorted(int(x) for x in cohort_sizes[cohort_sizes < 3].index)
    small_codes = units.loc[units["g"].isin(small_cohorts), "code"].tolist()
    units = units.loc[~units["code"].isin(small_codes)].copy().reset_index(drop=True)

    records = []
    for u in units.itertuples():
        for year in range(int(u.y0), int(u.y1) + 1):
            records.append((u.code, year))
    panel = pd.DataFrame(records, columns=["code", "year"])
    panel = panel.merge(units[["code", "name", "region", "g", "first_date"]], on="code")
    panel = panel.merge(load_decisions(), on=["code", "year"], how="left")
    panel = panel.merge(load_supply(), on=["code", "year"], how="left")
    panel = panel.merge(load_stock(), on=["code", "year"], how="left")

    # Explicit nearest-earlier fallback, never carrying stock backward from the future.
    panel = panel.sort_values(["code", "year"])
    panel["stock_source_year"] = panel["year"].where(panel["stock"].notna())
    panel[["stock", "stock_source_year"]] = (
        panel.groupby("code")[["stock", "stock_source_year"]].ffill()
    )

    major_total = panel["major_granted"] + panel["major_refused"]
    hh_total = panel["hh_granted"] + panel["hh_refused"]
    panel["Y1"] = panel["major_refused"] / major_total
    panel.loc[major_total < 3, "Y1"] = np.nan
    panel["Y2"] = 1000 * panel["net_additions"] / panel["stock"]
    panel["Y3"] = 1000 * panel["major_granted"] / panel["stock"]
    panel["P1"] = panel["hh_refused"] / hh_total
    panel.loc[hh_total <= 0, "P1"] = np.nan

    diagnostics = {
        "units_input": int(len(pd.read_csv(DATA / "units.csv"))),
        "units_analysis": int(len(units)),
        "never_treated_analysis": int(units["g"].isna().sum()),
        "dropped_small_cohort_years": small_cohorts,
        "dropped_small_cohort_codes": small_codes,
        "panel_rows": int(len(panel)),
        "outcome_nonmissing": {k: int(panel[k].notna().sum()) for k in OUTCOME_LABELS},
        "stock_fallback_rows": int(
            ((panel["stock_source_year"] < panel["year"]) & panel["stock"].notna()).sum()
        ),
    }
    return panel, units, diagnostics


@dataclass(frozen=True)
class Config:
    name: str
    description: str
    base_lag: int = 3
    control_gap: int = 2
    control_six_years: bool = False
    demean_region_year: bool = False
    exclude_covid: bool = False
    post_nppf: bool = False
    stock_weighted: bool = False


CONFIGS = [
    Config("baseline", "Pre-registered baseline"),
    Config(
        "controls_six_years_later",
        "Never-treated plus authorities treated at least six years later",
        control_six_years=True,
    ),
    Config(
        "within_region_demeaned",
        "Outcomes demeaned by two-region group and year",
        demean_region_year=True,
    ),
    Config(
        "exclude_2020_2021",
        "Financial years 2020-21 and 2021-22 excluded",
        exclude_covid=True,
    ),
    Config(
        "no_anticipation",
        "No anticipation; base year g-1",
        base_lag=1,
        control_gap=0,
    ),
    Config(
        "post_nppf",
        "First-adoption dates after 31 March 2012 only",
        post_nppf=True,
    ),
    Config(
        "stock_weighted",
        "Authority effects weighted by base-year dwelling stock",
        stock_weighted=True,
    ),
]


@dataclass
class Cell:
    event: int
    cohort: int
    treated_idx: np.ndarray
    treated_delta: np.ndarray
    treated_weight: np.ndarray
    control_idx: np.ndarray
    control_delta: np.ndarray
    control_weight: np.ndarray


def macro_region(region: str) -> str:
    return "LSE_E" if region in {"London", "South East", "East of England"} else "REST"


def transformed_outcome(panel: pd.DataFrame, outcome: str, config: Config) -> pd.Series:
    values = panel[outcome].copy()
    if config.exclude_covid:
        values.loc[panel["year"].isin([2020, 2021])] = np.nan
    if config.demean_region_year:
        macro = panel["region"].map(macro_region)
        means = values.groupby([macro, panel["year"]]).transform("mean")
        values = values - means
    return values


def build_cells(panel: pd.DataFrame, units: pd.DataFrame, outcome: str, config: Config) -> list[Cell]:
    data = panel[["code", "year", "stock"]].copy()
    data["value"] = transformed_outcome(panel, outcome, config)
    value = data.set_index(["code", "year"])["value"]
    stock = data.set_index(["code", "year"])["stock"]
    code_index = {code: i for i, code in enumerate(units["code"])}
    gmap = units.set_index("code")["g"]
    treated_units = units.loc[units["g"].notna()].copy()
    if config.post_nppf:
        treated_units = treated_units.loc[treated_units["first_date"] > pd.Timestamp("2012-03-31")]

    cells: list[Cell] = []
    for g_float, cohort_frame in treated_units.groupby("g"):
        g = int(g_float)
        cohort_codes = cohort_frame["code"].tolist()
        base = g - config.base_lag
        for event in range(-8, 8):
            year = g + event
            if base not in YEARS or year not in YEARS or year == base:
                continue
            later = max(year, base)
            if config.control_six_years:
                control_ok = gmap.isna() | (gmap >= later + 6)
            else:
                control_ok = gmap.isna() | (gmap > later + config.control_gap)
            control_ok.loc[cohort_codes] = False
            candidate_controls = control_ok.index[control_ok].tolist()

            def extract(codes: Iterable[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
                idx, delta, weights = [], [], []
                for code in codes:
                    y0 = value.get((code, base), math.nan)
                    y1 = value.get((code, year), math.nan)
                    w = stock.get((code, base), math.nan) if config.stock_weighted else 1.0
                    if pd.notna(y0) and pd.notna(y1) and pd.notna(w) and w > 0:
                        idx.append(code_index[code])
                        delta.append(float(y1 - y0))
                        weights.append(float(w))
                return (
                    np.asarray(idx, dtype=int), np.asarray(delta, dtype=float),
                    np.asarray(weights, dtype=float),
                )

            ti, td, tw = extract(cohort_codes)
            ci, cd, cw = extract(candidate_controls)
            if len(ti) == 0 or len(ci) < 10:
                continue
            cells.append(Cell(event, g, ti, td, tw, ci, cd, cw))
    return cells


def evaluate_cells(cells: list[Cell], multiplicities: np.ndarray) -> dict[int, float]:
    event_numer: dict[int, float] = {}
    event_denom: dict[int, float] = {}
    for cell in cells:
        mt = multiplicities[cell.treated_idx] * cell.treated_weight
        mc = multiplicities[cell.control_idx] * cell.control_weight
        tw = float(mt.sum())
        cw = float(mc.sum())
        if tw <= 0 or cw <= 0:
            continue
        att = float(np.dot(mt, cell.treated_delta) / tw - np.dot(mc, cell.control_delta) / cw)
        event_numer[cell.event] = event_numer.get(cell.event, 0.0) + tw * att
        event_denom[cell.event] = event_denom.get(cell.event, 0.0) + tw
    return {e: event_numer[e] / event_denom[e] for e in event_numer if event_denom[e] > 0}


def average_events(events: dict[int, float], event_set: Iterable[int]) -> float:
    vals = [events[e] for e in event_set if e in events and np.isfinite(events[e])]
    return float(np.mean(vals)) if vals else math.nan


def percentile_interval(values: np.ndarray) -> list[float | None]:
    finite = values[np.isfinite(values)]
    if not len(finite):
        return [None, None]
    lo, hi = np.percentile(finite, [2.5, 97.5])
    return [float(lo), float(hi)]


def centered_bootstrap_p(point: float, draws: np.ndarray) -> float | None:
    finite = draws[np.isfinite(draws)]
    if not len(finite) or not np.isfinite(point):
        return None
    exceed = int(np.sum(np.abs(finite - point) >= abs(point)))
    return float((exceed + 1) / (len(finite) + 1))


def estimate(panel: pd.DataFrame, units: pd.DataFrame, outcome: str, config: Config,
             boot_mult: np.ndarray) -> dict:
    cells = build_cells(panel, units, outcome, config)
    point_events = evaluate_cells(cells, np.ones(len(units), dtype=float))
    draw_events = [evaluate_cells(cells, row) for row in boot_mult]
    summaries = {
        "headline": list(range(0, 6)),
        "longer_run": list(range(3, 8)),
        "average_pretrend": list(range(-8, -3)),
    }
    output: dict = {
        "label": OUTCOME_LABELS[outcome],
        "config": config.description,
        "group_time_cells": int(len(cells)),
        "events": {},
        "summaries": {},
    }
    for e in range(-8, 8):
        if e not in point_events:
            continue
        draws = np.array([x.get(e, math.nan) for x in draw_events], dtype=float)
        output["events"][str(e)] = {
            "estimate": float(point_events[e]),
            "interval_95_percentile": percentile_interval(draws),
            "bootstrap_draws_valid": int(np.isfinite(draws).sum()),
            "cohorts": int(sum(c.event == e for c in cells)),
        }
    draw_summary_cache = {}
    for name, event_set in summaries.items():
        point = average_events(point_events, event_set)
        draws = np.array([average_events(x, event_set) for x in draw_events], dtype=float)
        draw_summary_cache[name] = draws
        output["summaries"][name] = {
            "estimate": point if np.isfinite(point) else None,
            "interval_95_percentile": percentile_interval(draws),
            "bootstrap_sd": float(np.nanstd(draws, ddof=1)),
            "bootstrap_draws_valid": int(np.isfinite(draws).sum()),
            "event_years_requested": event_set,
            "event_years_available": [e for e in event_set if e in point_events],
        }

    # Joint pre-trend test from the five event-level effects.
    pre_events = [e for e in range(-8, -3) if e in point_events]
    if pre_events:
        matrix = np.array([[x.get(e, math.nan) for e in pre_events] for x in draw_events])
        matrix = matrix[np.all(np.isfinite(matrix), axis=1)]
        theta = np.array([point_events[e] for e in pre_events])
        if len(matrix) >= 2:
            covariance = np.cov(matrix, rowvar=False, ddof=1)
            covariance = np.atleast_2d(covariance)
            rank = int(np.linalg.matrix_rank(covariance))
            stat = float(theta @ np.linalg.pinv(covariance) @ theta)
            pvalue = float(chi2.sf(stat, rank)) if rank else None
        else:
            rank, stat, pvalue = 0, None, None
    else:
        matrix = np.empty((0, 0))
        rank, stat, pvalue = 0, None, None
    output["pretrend_joint_test"] = {
        "event_years": pre_events,
        "wald_chi2": stat,
        "df": rank,
        "p_value": pvalue,
        "bootstrap_rows": int(len(matrix)),
    }
    headline = output["summaries"]["headline"]
    headline_draws = draw_summary_cache["headline"]
    headline["p_value_centered_bootstrap_two_sided"] = centered_bootstrap_p(
        headline["estimate"], headline_draws
    )
    headline["mde_80pct_power_two_sided_5pct"] = (
        float(2.8 * headline["bootstrap_sd"]) if headline["estimate"] is not None else None
    )
    pre = output["summaries"]["average_pretrend"]
    if headline["estimate"] is not None and pre["estimate"] is not None:
        lo, hi = pre["interval_95_percentile"]
        excludes_zero = lo is not None and (lo > 0 or hi < 0)
        output["not_interpretable_by_pretrend_rule"] = bool(
            abs(pre["estimate"]) > 0.5 * abs(headline["estimate"]) and excludes_zero
        )
    else:
        output["not_interpretable_by_pretrend_rule"] = None
    return output


def holm_adjust(pvalues: dict[str, float | None]) -> dict[str, float | None]:
    valid = sorted((p, name) for name, p in pvalues.items() if p is not None)
    m = len(valid)
    adjusted: dict[str, float | None] = {name: None for name in pvalues}
    running = 0.0
    for rank, (p, name) in enumerate(valid):
        running = max(running, (m - rank) * p)
        adjusted[name] = float(min(1.0, running))
    return adjusted


def evidence_classification(baseline: dict, y2_pre_mean: float) -> dict:
    y1 = baseline["Y1"]
    y2 = baseline["Y2"]
    p1 = baseline["P1"]
    h1, h2, hp = (x["summaries"]["headline"] for x in (y1, y2, p1))
    y2_soi = 0.10 * y2_pre_mean
    y1_good = (
        not y1["not_interpretable_by_pretrend_rule"]
        and h1["interval_95_percentile"][1] < 0
        and h1.get("holm_adjusted_p_value", 1) <= 0.05
    )
    y2_good = (
        not y2["not_interpretable_by_pretrend_rule"]
        and h2["interval_95_percentile"][0] > 0
        and h2.get("holm_adjusted_p_value", 1) <= 0.05
    )
    p1_reassuring = (
        hp["interval_95_percentile"][0] <= 0 <= hp["interval_95_percentile"][1]
        and abs(hp["estimate"]) < 0.03
    )
    y1_excludes_soi = h1["interval_95_percentile"][0] > -0.03
    y2_excludes_soi = h2["interval_95_percentile"][1] < y2_soi
    wrong_way = (
        h1["interval_95_percentile"][0] > 0
        or h2["interval_95_percentile"][1] < 0
    )
    if (y1_good or y2_good) and p1_reassuring:
        classification = "supports 11.1"
        reason = "At least one interpretable primary outcome is beneficial and significant after Holm correction, while P1 is reassuring under the stated operational rule."
    elif (y1_excludes_soi and y2_excludes_soi) or wrong_way:
        classification = "counts against 11.1"
        reason = "Both primary intervals exclude the pre-specified favourable effects, or at least one primary outcome is significantly adverse."
    else:
        classification = "inconclusive"
        reason = "The pre-specified support and counts-against conditions are not met."
    return {
        "classification": classification,
        "reason": reason,
        "y1_beneficial_holm_significant": bool(y1_good),
        "y2_beneficial_holm_significant": bool(y2_good),
        "p1_reassuring": bool(p1_reassuring),
        "y1_smallest_effect_of_interest": -0.03,
        "y2_pre_adoption_mean": float(y2_pre_mean),
        "y2_smallest_effect_of_interest": float(y2_soi),
        "mde": {
            "Y1": h1["mde_80pct_power_two_sided_5pct"],
            "Y2": h2["mde_80pct_power_two_sided_5pct"],
        },
    }


def _synthetic_panel_test() -> None:
    """Hand-check: common trend 1 plus treatment effect 2 gives ATT exactly 2."""
    codes = [f"T{i:02d}" for i in range(3)] + [f"C{i:02d}" for i in range(12)]
    units = pd.DataFrame({
        "code": codes,
        "name": codes,
        "region": ["North East"] * 15,
        "g": [2005.0] * 3 + [math.nan] * 12,
        "first_date": [pd.Timestamp("2005-06-01")] * 3 + [pd.NaT] * 12,
    })
    rows = []
    for code in codes:
        for year in range(2001, 2011):
            treated = code.startswith("T") and year >= 2005
            placebo_shock = code.startswith("T") and year == 2001
            rows.append((code, year, "North East", 100.0,
                         float(year - 2000 + 2 * treated + 2 * placebo_shock)))
    panel = pd.DataFrame(rows, columns=["code", "year", "region", "stock", "Y2"])
    cells = build_cells(panel, units, "Y2", CONFIGS[0])
    events = evaluate_cells(cells, np.ones(len(units)))
    assert abs(events[0] - 2.0) < 1e-12
    assert abs(events[3] - 2.0) < 1e-12
    # A focal-cohort-only placebo shock must not leak into its control mean.
    assert abs(events[-4] - 2.0) < 1e-12

    # Hand-check weighted two-group change: (1,3) with weights (1,3) -> 2.5.
    delta = np.array([1.0, 3.0])
    weight = np.array([1.0, 3.0])
    assert abs(np.dot(delta, weight) / weight.sum() - 2.5) < 1e-12
    assert parse_number("1,234") == 1234.0 and math.isnan(parse_number("[x]"))


def clean_json(value):
    if isinstance(value, dict):
        return {str(k): clean_json(v) for k, v in value.items()}
    if isinstance(value, list):
        return [clean_json(x) for x in value]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        return None if not np.isfinite(value) else float(value)
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    return value


def fmt_num(x: float | None, digits: int = 3) -> str:
    return "NA" if x is None else f"{x:.{digits}f}"


def fmt_effect(outcome: str, summary: dict) -> str:
    est = summary["estimate"]
    lo, hi = summary["interval_95_percentile"]
    if est is None:
        return "NA"
    if outcome in {"Y1", "P1"}:
        return f"{100*est:.2f} pp [{100*lo:.2f}, {100*hi:.2f}]"
    return f"{est:.3f} [{lo:.3f}, {hi:.3f}]"


def render_markdown(results: dict) -> str:
    lines = [
        "# M7 blind replication results",
        "",
        f"Generated {results['generated_at']} from `SPEC.md` and `data/` only. ",
        f"Inference uses {results['bootstrap']['draws']} authority-cluster bootstrap draws ",
        "and 95% percentile intervals.",
        "",
        "## Baseline results",
        "",
        "Shares are reported in percentage points (pp). Y2 and Y3 are per 1,000 dwellings.",
        "",
        "| Outcome | Headline (0 to 5) | Longer run (3 to 7) | Average pre-trend (-8 to -4) | Joint pre-trend p | Interpretation flag |",
        "|---|---:|---:|---:|---:|---|",
    ]
    baseline = results["estimates"]["baseline"]
    for outcome in OUTCOME_LABELS:
        x = baseline[outcome]
        lines.append(
            f"| {outcome} — {OUTCOME_LABELS[outcome]} | "
            f"{fmt_effect(outcome, x['summaries']['headline'])} | "
            f"{fmt_effect(outcome, x['summaries']['longer_run'])} | "
            f"{fmt_effect(outcome, x['summaries']['average_pretrend'])} | "
            f"{fmt_num(x['pretrend_joint_test']['p_value'])} | "
            f"{'not interpretable' if x['not_interpretable_by_pretrend_rule'] else 'none'} |"
        )
    lines += [
        "",
        "The bracketed figures are 95% percentile bootstrap intervals.",
        "",
        "## Primary tests and pre-specified assessment",
        "",
    ]
    for outcome in ["Y1", "Y2"]:
        h = baseline[outcome]["summaries"]["headline"]
        lines.append(
            f"- {outcome}: centered bootstrap p = {fmt_num(h['p_value_centered_bootstrap_two_sided'])}; "
            f"Holm-adjusted p = {fmt_num(h['holm_adjusted_p_value'])}."
        )
    ev = results["evidence_assessment"]
    lines += [
        "",
        f"**Assessment: {ev['classification']}.** {ev['reason']}",
        "",
        f"The Y2 pre-adoption mean is {ev['y2_pre_adoption_mean']:.3f}; its 10% smallest effect "
        f"of interest is {ev['y2_smallest_effect_of_interest']:.3f} per 1,000. "
        f"The approximate 80%-power MDEs are {100*ev['mde']['Y1']:.2f} pp for Y1 and "
        f"{ev['mde']['Y2']:.3f} per 1,000 for Y2.",
        "",
        "## Fixed robustness checks",
        "",
        "Each cell below is the headline estimate with its 95% percentile interval.",
        "",
        "| Check | Y1 | Y2 | Y3 | P1 |",
        "|---|---:|---:|---:|---:|",
    ]
    for config in CONFIGS[1:]:
        row = results["estimates"][config.name]
        lines.append(
            f"| {config.description} | " + " | ".join(
                fmt_effect(o, row[o]["summaries"]["headline"]) for o in OUTCOME_LABELS
            ) + " |"
        )
    lines += [
        "| Replacement-plan dose | unavailable: no replacement dates in supplied files | — | — | — |",
        "",
    ]
    if results["robustness_notes"]["covid_exclusion_identical_to_baseline"]:
        lines += [
            "The COVID-year exclusion is exactly identical to baseline: after applying the "
            "minimum-ten-controls rule, no estimable baseline group-time cell uses financial "
            "year 2020 or 2021 as its base or comparison year.",
            "",
        ]
    lines += [
        "Full longer-run, average-pretrend, event-study, support, and interval results for every "
        "estimated robustness variant are in `RESULTS.json`.",
        "",
        "## Data and estimator checks",
        "",
        f"- {results['diagnostics']['units_input']} input authorities; "
        f"{results['diagnostics']['units_analysis']} remain after dropping cohorts smaller than three.",
        f"- Dropped cohort years: {results['diagnostics']['dropped_small_cohort_years']}.",
        f"- Non-missing authority-years: " + ", ".join(
            f"{k} {v}" for k, v in results["diagnostics"]["outcome_nonmissing"].items()
        ) + ".",
        "- Before reading the real outcomes, the estimator passed a deterministic synthetic-panel "
        "test (known ATT = 2), a hand-calculated weighted-mean test, and numeric-parser checks.",
        "",
        "## Ambiguities and choices",
        "",
    ]
    for i, item in enumerate(results["ambiguities"], 1):
        lines.append(f"{i}. **{item['issue']}.** {item['choice']}")
        lines.append("")
    lines += [
        "## Reproduction",
        "",
        f"Run `{PYTHON_REQUIRED} rebuild.py` from this directory. The script reruns its tests before "
        "loading the supplied outcome files, fixes the random seed, and rewrites both result files.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    # Required ordering: validate the estimator before loading the real outcome data.
    _synthetic_panel_test()
    panel, units, diagnostics = load_panel()
    rng = np.random.default_rng(RNG_SEED)
    boot_mult = rng.multinomial(len(units), np.full(len(units), 1 / len(units)), BOOTSTRAP_DRAWS)

    estimates = {}
    for config in CONFIGS:
        estimates[config.name] = {}
        for outcome in OUTCOME_LABELS:
            estimates[config.name][outcome] = estimate(
                panel, units, outcome, config, boot_mult
            )

    primary_p = {
        outcome: estimates["baseline"][outcome]["summaries"]["headline"][
            "p_value_centered_bootstrap_two_sided"
        ]
        for outcome in ["Y1", "Y2"]
    }
    adjusted = holm_adjust(primary_p)
    for outcome in ["Y1", "Y2"]:
        estimates["baseline"][outcome]["summaries"]["headline"][
            "holm_adjusted_p_value"
        ] = adjusted[outcome]

    joined = panel.merge(units[["code", "g"]], on="code", suffixes=("", "_unit"))
    pre_mask = joined["g_unit"].notna() & (joined["year"] < joined["g_unit"])
    y2_pre_mean = float(joined.loc[pre_mask, "Y2"].mean())
    assessment = evidence_classification(estimates["baseline"], y2_pre_mean)
    covid_identical = all(
        estimates["baseline"][outcome]["events"]
        == estimates["exclude_2020_2021"][outcome]["events"]
        for outcome in OUTCOME_LABELS
    )

    results = clean_json({
        "model": "M7: local plans, planning permission and housebuilding",
        "replication": "blind; inputs restricted to SPEC.md and data/",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "bootstrap": {
            "type": "authority cluster bootstrap via multinomial multiplicities",
            "draws": BOOTSTRAP_DRAWS,
            "seed": RNG_SEED,
            "interval": "95% percentile",
        },
        "tests_before_real_data": {
            "synthetic_known_att": "passed (expected and obtained ATT = 2)",
            "hand_weighted_mean": "passed (expected and obtained 2.5)",
            "numeric_parser": "passed",
        },
        "diagnostics": diagnostics,
        "estimates": estimates,
        "evidence_assessment": assessment,
        "robustness_notes": {
            "covid_exclusion_identical_to_baseline": covid_identical,
            "covid_exclusion_reason": (
                "The minimum-ten-controls rule already removes every otherwise relevant "
                "group-time cell with 2020 or 2021 as base or comparison year."
            ),
        },
        "robustness_7_replacement_plan_dose": {
            "status": "not estimable from supplied data",
            "reason": "No second or replacement plan dates are present in units.csv or the other supplied files.",
        },
        "ambiguities": AMBIGUITIES,
    })
    (ROOT / "RESULTS.json").write_text(
        json.dumps(results, indent=2, sort_keys=False) + "\n", encoding="utf-8"
    )
    (ROOT / "RESULTS.md").write_text(render_markdown(results), encoding="utf-8")
    print(json.dumps({
        "status": "ok",
        "results_json": str(ROOT / "RESULTS.json"),
        "results_md": str(ROOT / "RESULTS.md"),
        "classification": assessment["classification"],
    }))


if __name__ == "__main__":
    main()
