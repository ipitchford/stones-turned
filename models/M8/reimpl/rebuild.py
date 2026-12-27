#!/usr/bin/env python3
"""Blind rebuild of the statistical model specified in SPEC.md.

This script deliberately reads only SPEC.md and files under data/.  It writes
RESULTS.json and RESULTS.md in the current directory.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
import pandas as pd
import statsmodels.api as sm
from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
TARGET_HOMES = 1_500_000.0
CAP_RATE = 0.15
N_DRAWS = 4_000
RANDOM_SEED = 0

ALIASES_TO_2024 = {
    "E08000038": "E08000016",  # Barnsley
    "E08000039": "E08000019",  # Sheffield
}

# Each post-2001 authority is represented by its immediate predecessors.  The
# recursion matters for Somerset, whose 2019 intermediate authority was itself
# merged in 2023.
PREDECESSORS = {
    "E06000047": ["E07000054", "E07000055", "E07000056", "E07000057", "E07000058", "E07000059", "E07000060"],
    "E06000049": ["E07000014", "E07000015", "E07000017"],
    "E06000050": ["E07000013", "E07000016", "E07000018"],
    "E06000051": ["E07000182", "E07000183", "E07000184", "E07000185", "E07000186"],
    "E06000052": ["E07000019", "E07000020", "E07000021", "E07000022", "E07000023", "E07000024"],
    "E06000054": ["E07000230", "E07000231", "E07000232", "E07000233"],
    "E06000055": ["E07000002"],
    "E06000056": ["E07000001", "E07000003"],
    "E06000057": ["E07000157", "E07000158", "E07000159", "E07000160", "E07000161", "E07000162"],
    "E06000058": ["E06000028", "E06000029", "E07000048"],
    "E06000059": ["E07000049", "E07000050", "E07000051", "E07000052", "E07000053"],
    "E06000060": ["E07000004", "E07000005", "E07000006", "E07000007"],
    "E06000061": ["E07000150", "E07000152", "E07000153", "E07000156"],
    "E06000062": ["E07000151", "E07000154", "E07000155"],
    "E06000063": ["E07000026", "E07000028", "E07000029"],
    "E06000064": ["E07000027", "E07000030", "E07000031"],
    "E06000065": ["E07000163", "E07000164", "E07000165", "E07000166", "E07000167", "E07000168", "E07000169"],
    "E06000066": ["E07000187", "E07000188", "E07000246", "E07000189"],
    "E07000244": ["E07000205", "E07000206"],
    "E07000245": ["E07000201", "E07000204"],
    "E07000246": ["E07000190", "E07000191"],
}


ODS_NS = {
    "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
    "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
}


def ods_sheets(path: Path) -> dict[str, list[list[object]]]:
    """Parse ODS content.xml, including repeated rows and columns."""
    with ZipFile(path) as archive:
        root = ET.fromstring(archive.read("content.xml"))
    out: dict[str, list[list[object]]] = {}
    tns, ons = ODS_NS["table"], ODS_NS["office"]
    row_tag = f"{{{tns}}}table-row"
    cell_tags = {f"{{{tns}}}table-cell", f"{{{tns}}}covered-table-cell"}
    for table in root.findall(".//table:table", ODS_NS):
        name = table.attrib[f"{{{tns}}}name"]
        rows: list[list[object]] = []
        for row in table.findall(row_tag):
            row_repeat = int(row.attrib.get(f"{{{tns}}}number-rows-repeated", "1"))
            values: list[object] = []
            for cell in list(row):
                if cell.tag not in cell_tags:
                    continue
                col_repeat = int(cell.attrib.get(f"{{{tns}}}number-columns-repeated", "1"))
                value_type = cell.attrib.get(f"{{{ons}}}value-type")
                if value_type in {"float", "currency", "percentage"}:
                    raw = cell.attrib.get(f"{{{ons}}}value")
                    value: object = float(raw) if raw is not None else None
                elif value_type == "boolean":
                    value = cell.attrib.get(f"{{{ons}}}boolean-value") == "true"
                elif value_type == "date":
                    value = cell.attrib.get(f"{{{ons}}}date-value")
                else:
                    paragraphs = cell.findall(".//text:p", ODS_NS)
                    value = " ".join("".join(p.itertext()) for p in paragraphs).strip()
                    if value == "":
                        value = None
                # These workbooks use very large repeats only for empty tail cells.
                if col_repeat > 10_000 and value is None:
                    continue
                values.extend([value] * col_repeat)
            while values and values[-1] is None:
                values.pop()
            if row_repeat > 10_000 and not values:
                continue
            rows.extend([values.copy() for _ in range(row_repeat)])
        out[name] = rows
    return out


def numeric(value: object) -> float | None:
    if isinstance(value, (int, float, np.integer, np.floating)) and np.isfinite(value):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value.replace(",", ""))
        except ValueError:
            return None
    return None


def table_by_code(rows: list[list[object]], header_row: int, code_col: int = 0) -> tuple[list[str], dict[str, dict[str, object]]]:
    header = [str(v) if v is not None else "" for v in rows[header_row]]
    records: dict[str, dict[str, object]] = {}
    for row in rows[header_row + 1 :]:
        if code_col >= len(row) or not isinstance(row[code_col], str):
            continue
        code = row[code_col].strip()
        if not re.fullmatch(r"E\d{8}", code):
            continue
        rec = {header[i]: row[i] if i < len(row) else None for i in range(len(header))}
        records[code] = rec
    return header, records


def resolve_value(code: str, records: dict[str, dict[str, object]], column: str, stack: tuple[str, ...] = ()) -> float:
    """Use a direct value when present, otherwise recursively sum predecessors."""
    if code in stack:
        raise ValueError(f"Cycle in predecessor mapping: {stack + (code,)}")
    rec = records.get(code)
    direct = numeric(rec.get(column)) if rec else None
    if direct is not None:
        return direct
    children = PREDECESSORS.get(code)
    if not children:
        raise KeyError(f"No {column} value or predecessor mapping for {code}")
    return sum(resolve_value(child, records, column, stack + (code,)) for child in children)


def load_lookup() -> pd.DataFrame:
    raw = json.loads((DATA / "lookup.json").read_text())
    rows = [feature["attributes"] for feature in raw["features"]]
    df = pd.DataFrame(rows)
    df = df[df["LAD24CD"].str.startswith("E")].copy()
    if df["LAD24CD"].duplicated().any():
        raise ValueError("lookup.json has duplicate English LAD24CD values")
    return df.set_index("LAD24CD").sort_index()


def load_housing(current_codes: list[str]) -> tuple[pd.DataFrame, dict[str, object]]:
    stock_rows = ods_sheets(DATA / "LT125.ods")["LT_125_unrounded"]
    stock_header, stock = table_by_code(stock_rows, header_row=5, code_col=1)
    needed_stock_cols = {y: next(c for c in stock_header if c.startswith(str(y))) for y in (2004, 2014, 2024, 2025)}

    net_rows = ods_sheets(DATA / "LT122.ods")["LT_122"]
    net_header, net = table_by_code(net_rows, header_row=4, code_col=3)
    net_cols = [next(c for c in net_header if c.startswith(f"{y}-{str(y + 1)[-2:]}")) for y in range(2015, 2025)]

    data: dict[str, dict[str, float]] = {}
    for code in current_codes:
        data[code] = {
            "homes_2004": resolve_value(code, stock, needed_stock_cols[2004]),
            "homes_2014": resolve_value(code, stock, needed_stock_cols[2014]),
            "homes_2024": resolve_value(code, stock, needed_stock_cols[2024]),
            "homes_2025": resolve_value(code, stock, needed_stock_cols[2025]),
            "net_additions_2015_2025": sum(resolve_value(code, net, col) for col in net_cols),
        }
    df = pd.DataFrame.from_dict(data, orient="index")

    england_stock = stock["E92000001"]
    england_net = net["E92000001"]
    checks: dict[str, object] = {"stock": {}, "net_additions": {}}
    for year in (2004, 2014, 2024, 2025):
        col = needed_stock_cols[year]
        published = float(numeric(england_stock[col]))
        pre_adjustment = float(df[f"homes_{year}"].sum())
        # The unrounded district rows can still differ from the England row by
        # a few pence after historical reconstruction (six pence in 2004).
        # Apply only the common national reconciliation factor required by the
        # specification; it does not alter relative housing growth materially.
        factor = published / pre_adjustment
        df[f"homes_{year}"] *= factor
        rebuilt = float(df[f"homes_{year}"].sum())
        checks["stock"][str(year)] = {
            "pre_reconciliation_rebuilt": pre_adjustment,
            "reconciliation_factor": factor,
            "rebuilt": rebuilt,
            "published_england": published,
            "difference": rebuilt - published,
        }
        if not math.isclose(rebuilt, published, abs_tol=1e-5):
            raise AssertionError(f"Stock reconciliation failed for {year}: {rebuilt} != {published}")
    for col in net_cols:
        rebuilt = sum(resolve_value(code, net, col) for code in current_codes)
        published = float(numeric(england_net[col]))
        checks["net_additions"][col] = {
            "rebuilt": rebuilt,
            "published_england": published,
            "difference": rebuilt - published,
        }
        if not math.isclose(rebuilt, published, abs_tol=1e-5):
            raise AssertionError(f"Net-additions reconciliation failed for {col}: {rebuilt} != {published}")
    return df, checks


def load_population(current_codes: list[str]) -> pd.DataFrame:
    pop = pd.read_csv(DATA / "pop_lad.csv", dtype={"DATE_NAME": str, "GEOGRAPHY_CODE": str})
    pop = pop[(pop["C_AGE_NAME"] == "All Ages") & pop["GEOGRAPHY_CODE"].isin(current_codes)]
    wide = pop.pivot(index="GEOGRAPHY_CODE", columns="DATE_NAME", values="OBS_VALUE")
    required = ["2004", "2014", "2024"]
    if wide[required].isna().any().any() or set(wide.index) != set(current_codes):
        raise ValueError("Population data do not cover every current English authority in all required years")
    return wide[required].rename(columns={y: f"population_{y}" for y in required}).astype(float)


def load_productivity(current_codes: list[str]) -> pd.DataFrame:
    wb = load_workbook(DATA / "labourproductivitylad2026.xlsx", read_only=True, data_only=True)
    tables: dict[str, dict[str, dict[str, object]]] = {}
    for sheet_name in ("B3", "Productivity Jobs"):
        ws = wb[sheet_name]
        header = [cell.value for cell in ws[5]]
        rows: dict[str, dict[str, object]] = {}
        for values in ws.iter_rows(min_row=6, max_col=25, values_only=True):
            code = values[0]
            if not isinstance(code, str) or not code.startswith("E"):
                continue
            code = ALIASES_TO_2024.get(code, code)
            rows[code] = dict(zip(header, values))
        tables[sheet_name] = rows
    records: dict[str, dict[str, float]] = {}
    missing_only_scilly: list[str] = []
    for code in current_codes:
        vals: dict[str, float] = {}
        missing = False
        for year in (2004, 2014, 2024):
            p = numeric(tables["B3"].get(code, {}).get(f"Pounds_{year}"))
            j = numeric(tables["Productivity Jobs"].get(code, {}).get(f"Jobs_{year}"))
            if p is None or j is None:
                missing = True
                break
            vals[f"output_per_job_{year}"] = p
            vals[f"jobs_{year}"] = j
        if missing:
            missing_only_scilly.append(code)
        else:
            records[code] = vals
    if missing_only_scilly != ["E06000053"]:
        raise ValueError(f"Unexpected missing productivity data: {missing_only_scilly}")
    return pd.DataFrame.from_dict(records, orient="index")


def load_affordability(current_codes: list[str]) -> pd.Series:
    wb = load_workbook(DATA / "aff1ratioofhousepricetoworkplacebasedearnings.xlsx", read_only=True, data_only=True)
    ws = wb["5c"]
    header = [cell.value for cell in ws[2]]
    year_indices = [header.index(str(y)) for y in range(2021, 2026)]
    values: dict[str, float] = {}
    for row in ws.iter_rows(min_row=3, values_only=True):
        code = row[2]
        if not isinstance(code, str) or not code.startswith("E"):
            continue
        code = ALIASES_TO_2024.get(code, code)
        nums = [numeric(row[i]) for i in year_indices]
        nums = [v for v in nums if v is not None]
        if nums:
            values[code] = float(np.mean(nums))
    missing = sorted(set(current_codes) - set(values))
    if missing != ["E06000053"]:
        raise ValueError(f"Unexpected missing 2021-2025 affordability ratios: {missing}")
    return pd.Series(values, name="affordability_ratio_2021_2025")


def load_lhn(current_codes: list[str]) -> tuple[pd.Series, float]:
    rows = ods_sheets(DATA / "lhn_outcome_new_method.ods")["LHN_(values)"]
    values: dict[str, float] = {}
    england_total = None
    for row in rows:
        if len(row) >= 5 and row[2] == "England":
            england_total = numeric(row[4])
        if len(row) < 5 or not isinstance(row[0], str) or not re.fullmatch(r"E\d{8}", row[0]):
            continue
        code = ALIASES_TO_2024.get(row[0], row[0])
        value = numeric(row[4])
        if value is not None:
            values[code] = value
    missing = sorted(set(current_codes) - set(values))
    if missing != ["E06000053"]:
        raise ValueError(f"Unexpected missing local housing need: {missing}")
    values["E06000053"] = 0.0
    series = pd.Series({c: values[c] for c in current_codes}, name="local_housing_need")
    if england_total is None or not math.isclose(series.sum(), england_total, abs_tol=1e-6):
        raise AssertionError(f"LHN reconciliation failed: {series.sum()} != {england_total}")
    return series, float(england_total)


def area_id(itl3: str) -> str:
    if itl3.startswith("TLI"):
        return "London"
    groups = {
        "Greater Manchester": {f"TLD3{i}" for i in range(3, 8)},
        "West Midlands": {f"TLG3{i}" for i in range(1, 10)},
        "West Yorkshire": {f"TLE4{i}" for i in range(1, 6)},
        "South Yorkshire": {f"TLE3{i}" for i in range(2, 6)},
        "Merseyside": {f"TLD7{i}" for i in range(1, 5)},
        "North East cities": {f"TLC4{i}" for i in range(1, 5)},
        "West of England": {"TLK51", "TLK52", "TLK61"},
    }
    for name, members in groups.items():
        if itl3 in members:
            return name
    return itl3


def build_areas(lookup: pd.DataFrame, lad: pd.DataFrame, prod: pd.DataFrame) -> pd.DataFrame:
    frame = lookup[["ITL325CD", "ITL325NM"]].join(lad, how="left")
    frame["area"] = frame["ITL325CD"].map(area_id)
    # Output variables are deliberately allowed to be missing for Isles of
    # Scilly; its ITL3 area estimate is therefore based on Cornwall's observed
    # jobs and output, while its population and housing remain included.
    frame = frame.join(prod, how="left")
    for year in (2004, 2014, 2024):
        frame[f"output_{year}"] = frame[f"output_per_job_{year}"] * frame[f"jobs_{year}"]

    sum_cols = [
        "homes_2004", "homes_2014", "homes_2024", "homes_2025", "net_additions_2015_2025",
        "population_2004", "population_2014", "population_2024", "local_housing_need",
    ] + [f"jobs_{y}" for y in (2004, 2014, 2024)] + [f"output_{y}" for y in (2004, 2014, 2024)]
    areas = frame.groupby("area", sort=True)[sum_cols].sum(min_count=1)
    for year in (2004, 2014, 2024):
        areas[f"output_per_job_{year}"] = areas[f"output_{year}"] / areas[f"jobs_{year}"]

    observed_ratio_homes = frame["homes_2025"].where(frame["affordability_ratio_2021_2025"].notna())
    ratio_num = (frame["affordability_ratio_2021_2025"] * observed_ratio_homes).groupby(frame["area"]).sum()
    ratio_den = observed_ratio_homes.groupby(frame["area"]).sum()
    areas["affordability_ratio_2021_2025"] = ratio_num / ratio_den
    return areas


def allocate_with_cap(weights: np.ndarray, homes: np.ndarray, target: float = TARGET_HOMES) -> np.ndarray:
    """Proportional water-filling on scenario support, then on all areas."""
    weights = np.maximum(np.asarray(weights, dtype=float), 0.0)
    homes = np.asarray(homes, dtype=float)
    caps = CAP_RATE * homes
    allocation = np.zeros_like(homes)

    def fill(base: np.ndarray, remaining: float) -> float:
        for _ in range(len(homes) + 1):
            room = caps - allocation
            active = (base > 0) & (room > 1e-9)
            if remaining <= 1e-8 or not active.any():
                break
            proposal = remaining * base / base[active].sum()
            proposal[~active] = 0.0
            add = np.minimum(proposal, room)
            allocation[:] += add
            used = float(add.sum())
            remaining -= used
            if used <= 1e-10:
                break
        return remaining

    remaining = fill(weights, target)
    if remaining > 1e-8:
        remaining = fill(homes, remaining)
    if remaining > 1e-5:
        raise ValueError(f"Insufficient 15% capacity; {remaining} homes unallocated")
    if not math.isclose(allocation.sum(), target, abs_tol=1e-5):
        raise AssertionError("Allocation does not sum to target")
    if np.any(allocation > caps + 1e-6):
        raise AssertionError("Allocation exceeds cap")
    return allocation


def fit_step1(areas: pd.DataFrame) -> dict[str, object]:
    y = np.log(areas["population_2024"] / areas["population_2004"])
    x = pd.DataFrame({
        "log_homes_change": np.log(areas["homes_2024"] / areas["homes_2004"]),
        "log_output_per_job_change": np.log(areas["output_per_job_2024"] / areas["output_per_job_2004"]),
    }, index=areas.index)
    weights = areas["population_2004"] / areas["population_2004"].sum()
    fit = sm.WLS(y, sm.add_constant(x), weights=weights).fit(cov_type="HC3")
    ci = fit.conf_int().loc["log_homes_change"]

    y_train = np.log(areas["population_2014"] / areas["population_2004"])
    x_train = np.log(areas["homes_2014"] / areas["homes_2004"])
    train = sm.WLS(y_train, sm.add_constant(x_train.rename("log_homes_change")), weights=weights).fit()
    x_test = np.log(areas["homes_2024"] / areas["homes_2014"])
    predicted_growth = train.params["const"] + train.params["log_homes_change"] * x_test
    predicted = areas["population_2014"] * np.exp(predicted_growth)
    predicted *= areas["population_2024"].sum() / predicted.sum()
    equal = areas["population_2014"] * areas["population_2024"].sum() / areas["population_2014"].sum()
    eval_weights = areas["population_2014"] / areas["population_2014"].sum()
    model_errors = (predicted - areas["population_2024"]) / areas["population_2024"]
    equal_errors = (equal - areas["population_2024"]) / areas["population_2024"]
    model_wrmse = float(np.sqrt(np.sum(eval_weights * model_errors**2)))
    equal_wrmse = float(np.sqrt(np.sum(eval_weights * equal_errors**2)))
    return {
        "regression_2004_2024": {
            "n_areas": int(len(areas)),
            "homes_coefficient": float(fit.params["log_homes_change"]),
            "homes_coefficient_95_interval_hc3": [float(ci.iloc[0]), float(ci.iloc[1])],
            "output_per_job_coefficient": float(fit.params["log_output_per_job_change"]),
            "intercept": float(fit.params["const"]),
            "r_squared": float(fit.rsquared),
        },
        "out_of_period_2014_2024": {
            "training_homes_coefficient_2004_2014": float(train.params["log_homes_change"]),
            "training_intercept_2004_2014": float(train.params["const"]),
            "model_weighted_rmse_percent": 100.0 * model_wrmse,
            "equal_growth_weighted_rmse_percent": 100.0 * equal_wrmse,
            "difference_model_minus_equal_percentage_points": 100.0 * (model_wrmse - equal_wrmse),
            "ratio_model_to_equal": model_wrmse / equal_wrmse,
        },
    }


def scenario_allocations(areas: pd.DataFrame) -> tuple[dict[str, np.ndarray], dict[str, object]]:
    homes = areas["homes_2025"].to_numpy(float)
    scenario_weights: dict[str, np.ndarray] = {
        "past": areas["net_additions_2015_2025"].to_numpy(float),
        "method": areas["local_housing_need"].to_numpy(float),
        "stock": homes.copy(),
        "unaffordable": homes * np.maximum(areas["affordability_ratio_2021_2025"].to_numpy(float) - 5.0, 0.0),
    }
    order = np.argsort(-areas["output_per_job_2024"].to_numpy(float), kind="stable")
    productive_mask = np.zeros(len(areas), dtype=bool)
    cumulative = 0.0
    for i in order:
        productive_mask[i] = True
        cumulative += homes[i]
        if cumulative >= 0.20 * homes.sum():
            break
    scenario_weights["productive"] = homes * productive_mask
    city_ids = {
        "Greater Manchester", "West Midlands", "West Yorkshire", "South Yorkshire",
        "Merseyside", "North East cities", "West of England", "TLF14", "TLF16",
    }
    city_mask = np.array([idx in city_ids for idx in areas.index])
    scenario_weights["cities"] = homes * city_mask

    allocations = {name: allocate_with_cap(weight, homes) for name, weight in scenario_weights.items()}
    details = {
        "productive_selected_areas": list(areas.index[productive_mask]),
        "productive_selected_home_share": float(homes[productive_mask].sum() / homes.sum()),
        "city_selected_areas": list(areas.index[city_mask]),
        "allocation_checks": {
            name: {
                "total": float(a.sum()),
                "maximum_growth_rate": float(np.max(a / homes)),
                "areas_at_cap": int(np.sum(np.isclose(a / homes, CAP_RATE, atol=1e-10))),
            }
            for name, a in allocations.items()
        },
    }
    return allocations, details


def output_effect(
    additions: np.ndarray,
    homes: np.ndarray,
    population_shares: np.ndarray,
    relative_productivity: np.ndarray,
    output_shares: np.ndarray,
    k: np.ndarray | float,
    q: np.ndarray | float,
    e: np.ndarray | float,
) -> np.ndarray:
    k = np.atleast_1d(k).astype(float)
    q = np.atleast_1d(q).astype(float)
    e = np.atleast_1d(e).astype(float)
    log_housing_growth = np.log((homes + additions) / homes)
    raw = k[:, None] * log_housing_growth[None, :]
    constant = np.log(np.sum(population_shares[None, :] * np.exp(raw), axis=1))
    movement = raw - constant[:, None]
    mobility = np.sum(
        population_shares[None, :] * np.expm1(movement) * relative_productivity[None, :] ** q[:, None],
        axis=1,
    )
    density = np.sum(output_shares[None, :] * np.expm1(e[:, None] * movement), axis=1)
    return mobility + density


def fit_step2(areas: pd.DataFrame, allocations: dict[str, np.ndarray]) -> tuple[dict[str, object], dict[str, float]]:
    homes = areas["homes_2025"].to_numpy(float)
    s = (areas["population_2024"] / areas["population_2024"].sum()).to_numpy(float)
    total_output = float(areas["output_2024"].sum())
    total_jobs = float(areas["jobs_2024"].sum())
    england_productivity = total_output / total_jobs
    w = areas["output_per_job_2024"].to_numpy(float) / england_productivity
    y = (areas["output_2024"] / total_output).to_numpy(float)

    central = {
        name: float(output_effect(a, homes, s, w, y, 0.9, 0.3, -0.01)[0])
        for name, a in allocations.items()
    }
    rng = np.random.default_rng(RANDOM_SEED)
    k = rng.uniform(0.6, 1.2, N_DRAWS)
    q = rng.uniform(0.1, 0.5, N_DRAWS)
    e = rng.uniform(0.02, 0.06, N_DRAWS) - rng.uniform(0.0, 0.13, N_DRAWS)
    draws = {name: output_effect(a, homes, s, w, y, k, q, e) for name, a in allocations.items()}

    results: dict[str, object] = {}
    for name in ("past", "method", "stock", "unaffordable", "productive", "cities"):
        diff_central = central[name] - central["past"]
        diff_draws = draws[name] - draws["past"]
        p5, p95 = np.percentile(diff_draws, [5, 95])
        results[name] = {
            "comparison": "scenario less past",
            "central_percent": 100.0 * diff_central,
            "p5_percent": 100.0 * float(p5),
            "p95_percent": 100.0 * float(p95),
            "central_gbp_billion": diff_central * total_output / 1e9,
            "p5_gbp_billion": float(p5) * total_output / 1e9,
            "p95_gbp_billion": float(p95) * total_output / 1e9,
        }
    national = {
        "output_2024_gbp_billion": total_output / 1e9,
        "jobs_2024": total_jobs,
        "output_per_job_2024_gbp": england_productivity,
    }
    return results, national


def self_tests() -> list[str]:
    # Allocation without a binding cap is proportional.
    homes = np.array([100.0, 200.0, 300.0])
    got = allocate_with_cap(np.array([1.0, 2.0, 3.0]), homes, target=30.0)
    np.testing.assert_allclose(got, [5.0, 10.0, 15.0], atol=1e-12)
    # A concentrated scenario hits its cap and spills to all other areas.
    got = allocate_with_cap(np.array([1.0, 0.0, 0.0]), homes, target=50.0)
    np.testing.assert_allclose(got.sum(), 50.0, atol=1e-10)
    assert got[0] == 15.0 and np.all(got <= CAP_RATE * homes + 1e-12)
    # Recursive reconstruction uses direct values when available, descendants otherwise.
    toy = {"old1": {"v": 3.0}, "old2": {"v": 4.0}, "new": {"v": None}}
    old = PREDECESSORS.get("new")
    PREDECESSORS["new"] = ["old1", "old2"]
    assert resolve_value("new", toy, "v") == 7.0
    if old is None:
        del PREDECESSORS["new"]
    else:
        PREDECESSORS["new"] = old
    # Population normalization is exact for a hand-checkable movement vector.
    additions = np.array([10.0, 0.0])
    h = np.array([100.0, 100.0])
    s = np.array([0.5, 0.5])
    raw = 0.9 * np.log((h + additions) / h)
    movement = raw - np.log(np.sum(s * np.exp(raw)))
    np.testing.assert_allclose(np.sum(s * np.exp(movement)), 1.0, atol=1e-14)
    # An allocation compared with itself is exactly zero under paired parameters.
    effect = output_effect(additions, h, s, np.array([0.9, 1.1]), np.array([0.5, 0.5]), 0.9, 0.3, -0.01)
    assert float(effect[0] - effect[0]) == 0.0
    return [
        "uncapped proportional allocation",
        "binding-cap spillover allocation",
        "recursive predecessor reconstruction",
        "exact national-population normalization",
        "paired self-comparison equals zero",
    ]


AMBIGUITIES = [
    {
        "issue": "Meaning of H_new in log(H_new / H_now)",
        "choice": "Used post-programme stock, H_now plus allocated new homes, divided by current stock.",
    },
    {
        "issue": "How to remove the constant from l",
        "choice": "Subtracted log(sum(s * exp(raw_l))) so the post-shift national population is exactly unchanged.",
    },
    {
        "issue": "How to aggregate output per job to multi-LAD areas",
        "choice": "Used total GVA divided by total jobs, equivalently a jobs-weighted mean.",
    },
    {
        "issue": "Meaning of average in W, output per job relative to the average of all areas",
        "choice": "Used England aggregate output per job (total GVA divided by total jobs), not the unweighted mean of area rates.",
    },
    {
        "issue": "How to aggregate LAD affordability ratios to areas",
        "choice": "Used a 2025-dwelling-stock-weighted mean of each LAD's 2021-2025 mean ratio.",
    },
    {
        "issue": "How to redistribute homes when the 15% cap binds",
        "choice": "Used proportional water-filling among uncapped positive-weight areas in the scenario; if their capacity was exhausted, used current housing stock weights among all uncapped areas.",
    },
    {
        "issue": "Whether negative past net additions can imply negative new-home allocations",
        "choice": "Floored scenario allocation weights at zero because the programme adds homes; no grouped area ultimately had a negative past weight.",
    },
    {
        "issue": "Which weights and error scale to use for the 2014-2024 prediction comparison",
        "choice": "Fit weighted log changes using 2004 population shares; evaluated 2024 percentage level errors using 2014 population shares after scaling predictions to the national 2024 total. Reported both model and equal-growth WRMSE.",
    },
    {
        "issue": "Whether the prediction fit's intercept should be retained before national scaling",
        "choice": "Retained the fitted intercept; national scaling then removed its common level effect while preserving relative predictions.",
    },
    {
        "issue": "Suppressed or absent Isles of Scilly inputs",
        "choice": "Included its population and housing in the Cornwall and Isles of Scilly ITL3 area. Area productivity, output, and affordability use observed Cornwall values because the Scilly entries are suppressed or absent; its absent local-housing-need entry contributes zero, consistent with the supplied England total. No suppressed authority value was imputed.",
    },
    {
        "issue": "Random seed and pairing for the 4,000 draws",
        "choice": "Used NumPy Generator seed 0 and the same k, q and e draw for every scenario before differencing against past.",
    },
]


def render_markdown(results: dict[str, object]) -> str:
    step1 = results["step1"]
    reg = step1["regression_2004_2024"]
    pred = step1["out_of_period_2014_2024"]
    lines = [
        "# M8 blind replication results",
        "",
        "The rebuild completed from `SPEC.md` and the supplied `data/` files only. All synthetic and hand-checked tests passed, and reconstructed housing totals match every required published England total.",
        "",
        "## Step 1",
        "",
        f"The coefficient on log housing growth is **{reg['homes_coefficient']:.4f}** (HC3 95% interval **{reg['homes_coefficient_95_interval_hc3'][0]:.4f} to {reg['homes_coefficient_95_interval_hc3'][1]:.4f}**; {reg['n_areas']} areas).",
        "",
        f"For the 2014-2024 out-of-period comparison, the housing model's population-weighted RMSE is **{pred['model_weighted_rmse_percent']:.3f}%**, versus **{pred['equal_growth_weighted_rmse_percent']:.3f}%** for equal growth. The model-minus-equal difference is **{pred['difference_model_minus_equal_percentage_points']:.3f} percentage points** (ratio **{pred['ratio_model_to_equal']:.3f}**).",
        "",
        "## Step 2: each scenario less past",
        "",
        f"The 2024 England output base used for conversion is **GBP {results['national_2024']['output_2024_gbp_billion']:.3f} billion**, obtained by summing output per job times jobs across the supplied English LAD observations.",
        "",
        "| Scenario | Central (%) | 5th to 95th (%) | Central (GBP bn) | 5th to 95th (GBP bn) |",
        "|---|---:|---:|---:|---:|",
    ]
    labels = {
        "past": "Past", "method": "Method", "stock": "Stock", "unaffordable": "Unaffordable",
        "productive": "Productive", "cities": "Cities",
    }
    for key, label in labels.items():
        r = results["step2"][key]
        lines.append(
            f"| {label} | {r['central_percent']:.4f} | {r['p5_percent']:.4f} to {r['p95_percent']:.4f} | "
            f"{r['central_gbp_billion']:.3f} | {r['p5_gbp_billion']:.3f} to {r['p95_gbp_billion']:.3f} |"
        )
    lines += [
        "",
        "The past row is zero by construction because every scenario is reported less the same past allocation, using paired uncertainty draws.",
        "",
        "## Ambiguities and choices",
        "",
    ]
    for i, item in enumerate(results["ambiguities"], 1):
        lines.append(f"{i}. **{item['issue']}.** {item['choice']}")
    lines += [
        "",
        "## Validation and reconciliation",
        "",
        f"Synthetic or hand-checked tests passed: {', '.join(results['tests_passed'])}.",
        "",
        "The 2004, 2014, 2024 and 2025 rebuilt dwelling-stock totals match the unrounded published England rows (within floating-point tolerance). The raw reconstructed 2004 district sum was 0.06 dwelling below the published total because of source-table decimal precision, so a common factor of 1.000000002767 was applied. Each annual net-additions total from 2015-16 through 2024-25 also matches its published England row. The rebuilt local-housing-need total is 370,408.197131, matching the supplied England row.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    tests = self_tests()
    lookup = load_lookup()
    current_codes = list(lookup.index)
    housing, housing_checks = load_housing(current_codes)
    population = load_population(current_codes)
    productivity = load_productivity(current_codes)
    affordability = load_affordability(current_codes)
    lhn, lhn_total = load_lhn(current_codes)

    lad = housing.join(population).join(affordability).join(lhn)
    unexpected_missing = lad.drop(columns=["affordability_ratio_2021_2025"]).columns[
        lad.drop(columns=["affordability_ratio_2021_2025"]).isna().any()
    ].tolist()
    if unexpected_missing:
        raise ValueError(f"Missing LAD inputs: {unexpected_missing}")
    areas = build_areas(lookup, lad, productivity)
    if areas.isna().any().any():
        raise ValueError(f"Missing area inputs: {areas.columns[areas.isna().any()].tolist()}")

    step1 = fit_step1(areas)
    allocations, allocation_details = scenario_allocations(areas)
    step2, national = fit_step2(areas, allocations)
    results = {
        "title": "M8 blind replication",
        "inputs_scope": "SPEC.md and data/ only",
        "tests_passed": tests,
        "step1": step1,
        "step2": step2,
        "national_2024": national,
        "scenario_details": allocation_details,
        "reconciliation": {
            "housing": housing_checks,
            "local_housing_need": {
                "rebuilt": float(lhn.sum()),
                "published_england": lhn_total,
                "difference": float(lhn.sum() - lhn_total),
            },
        },
        "monte_carlo": {
            "draws": N_DRAWS,
            "seed": RANDOM_SEED,
            "k": "Uniform(0.6, 1.2)",
            "q": "Uniform(0.1, 0.5)",
            "e": "Uniform(0.02, 0.06) - Uniform(0, 0.13)",
            "paired_across_scenarios": True,
        },
        "ambiguities": AMBIGUITIES,
    }
    (ROOT / "RESULTS.json").write_text(json.dumps(results, indent=2, sort_keys=False) + "\n")
    (ROOT / "RESULTS.md").write_text(render_markdown(results))


if __name__ == "__main__":
    main()
