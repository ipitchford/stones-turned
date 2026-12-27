#!/usr/bin/env python3
"""Blind reconstruction of the model specified in SPEC.md.

Inputs are restricted to SPEC.md (used as the human specification) and data/.
The script runs deterministic hand checks before reading the real data, then writes
RESULTS.json and RESULTS.md in the current directory.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import unicodedata
import warnings
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Iterable

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
MANIFEST = DATA / "gmpp_manifest.json"
N_BOOT = 499
SEED = 20261223
DISCOUNT_RATE = 0.035
SNAPSHOT_T = {**{y: y + 0.72 for y in range(2012, 2020)},
              **{y: y + 0.22 for y in range(2021, 2027)}}


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).replace("\ufeff", "").replace("\u200b", "").strip()


def ascii_text(value: Any) -> str:
    return unicodedata.normalize("NFKD", clean_text(value)).encode(
        "ascii", "ignore"
    ).decode("ascii")


def norm_header(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", " ", ascii_text(value).lower()).strip()


def norm_name(value: Any) -> str:
    text = unicodedata.normalize("NFKD", clean_text(value)).lower().replace("&", " and ")
    # Map punctuation (including non-ASCII dashes) to separators before dropping
    # combining marks, so "A—B" cannot accidentally become "ab".
    mapped = []
    for char in text:
        if unicodedata.combining(char):
            continue
        mapped.append(char if char.isascii() and char.isalnum() else " ")
    return " ".join("".join(mapped).split())


def norm_id(value: Any) -> str:
    return "".join(re.findall(r"[a-z0-9]+", ascii_text(value).lower()))


def read_csv_rows(path: Path) -> tuple[list[list[str]], str]:
    raw = path.read_bytes()
    for encoding in ("utf-8-sig", "cp1252", "latin1"):
        try:
            text = raw.decode(encoding)
            return list(csv.reader(text.splitlines())), encoding
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Could not decode {path.name}")


def records_from_table(path: Path) -> tuple[list[dict[str, str]], str, str]:
    rows, encoding = read_csv_rows(path)
    rows = [r for r in rows if any(clean_text(x) for x in r)]
    if not rows:
        return [], "empty", encoding
    first_row = [norm_header(x) for x in rows[0]]
    first_col = [norm_header(r[0]) for r in rows if r]
    if "project name" in first_row and "department" in first_row:
        headers = [norm_header(x) for x in rows[0]]
        out = []
        for row in rows[1:]:
            out.append({h: clean_text(row[i]) if i < len(row) else ""
                        for i, h in enumerate(headers) if h})
        return out, "projects_in_rows", encoding
    if "project name" in first_col and "department" in first_col:
        fields = {norm_header(r[0]): [clean_text(x) for x in r[1:]]
                  for r in rows if r and norm_header(r[0])}
        width = max((len(v) for v in fields.values()), default=0)
        out = []
        for j in range(width):
            out.append({h: values[j] if j < len(values) else ""
                        for h, values in fields.items()})
        return out, "projects_in_columns", encoding
    raise ValueError(f"Could not detect table orientation: {path.name}")


def pick_field(row: dict[str, str], kind: str) -> str:
    exact = {
        "name": ("project name",),
        "department": ("department",),
        "id": ("gmpp id number", "gmpp id", "major projects id"),
        "category": ("annual report category",),
        "end": ("project end date latest approved end date",
                "project end date", "end date"),
    }
    if kind in exact:
        for key in exact[kind]:
            if key in row:
                return row[key]
        return ""
    if kind == "cost":
        prefixes = ("total budgeted whole life costs",
                    "whole life cost total baseline",
                    "total baseline whole life costs",
                    "whole life cost m")
    elif kind == "benefit":
        prefixes = ("total baseline benefits m", "benefits m")
    else:
        raise KeyError(kind)
    for key, value in row.items():
        if key.startswith(prefixes):
            return value
    return ""


def parse_amount(value: Any) -> float | None:
    text = clean_text(value)
    if not text:
        return None
    mid = re.search(r"(?i)\bmid\s*:\s*([£$()0-9,.+\- ]+)", text)
    if mid:
        text = mid.group(1).strip()
    elif re.search(r"(?i)\b(?:low|high)\s*:", text):
        parts = re.findall(r"(?i)(?:low|high)\s*:\s*([£$()0-9,.+\- ]+)", text)
        parsed = [parse_amount(x) for x in parts]
        parsed = [x for x in parsed if x is not None]
        if parsed and max(parsed) == min(parsed):
            return parsed[0]
        return None
    # Some supplied exports contain CP1252 currency mojibake (notably œ and
    # ÿœ) in cells that are otherwise plain numbers. Treat these explicit
    # leading currency artifacts like £; do not extract numbers from prose.
    text = (text.replace(",", "").replace("£", "").replace("$", "")
            .replace("œ", "").replace("ÿ", "").replace("Â", "").strip())
    negative_parentheses = text.startswith("(") and text.endswith(")")
    if negative_parentheses:
        text = text[1:-1].strip()
    text = re.sub(r"(?i)\s*(?:million|m)\s*$", "", text).strip()
    if not re.fullmatch(r"[+\-]?(?:\d+(?:\.\d*)?|\.\d+)", text):
        return None
    number = float(text)
    return -number if negative_parentheses else number


def date_locale_for_file(raw_values: Iterable[str]) -> str:
    dmy_evidence = 0
    mdy_evidence = 0
    for value in raw_values:
        for first, second, _ in re.findall(
            r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{2,4})(?!\d)", clean_text(value)
        ):
            a, b = int(first), int(second)
            if a > 12 >= b:
                dmy_evidence += 1
            elif b > 12 >= a:
                mdy_evidence += 1
    return "MDY" if mdy_evidence > dmy_evidence else "DMY"


def select_date_point(value: Any) -> str | None:
    text = clean_text(value)
    if not text:
        return None
    mid = re.search(r"(?i)\bmid\s*:\s*([^,;]+)", text)
    if mid:
        return mid.group(1).strip()
    if re.search(r"(?i)\b(?:low|high)\s*:", text):
        values = [x.strip() for x in re.findall(
            r"(?i)(?:low|high)\s*:\s*([^,;]+)", text
        )]
        if values and len(set(values)) == 1:
            return values[0]
        return None
    return text


def parse_date(value: Any, locale: str = "DMY") -> pd.Timestamp | None:
    text = select_date_point(value)
    if not text or not re.search(r"\d", text):
        return None
    numeric = re.fullmatch(r"\s*(\d{1,2})/(\d{1,2})/(\d{2,4})(?:\s+00:00:00)?\s*", text)
    if numeric:
        a, b, y = (int(x) for x in numeric.groups())
        if y < 100:
            y += 2000 if y < 70 else 1900
        day, month = (b, a) if locale == "MDY" else (a, b)
        try:
            return pd.Timestamp(datetime(y, month, day))
        except ValueError:
            return None
    iso = re.fullmatch(r"\s*(\d{4})-(\d{1,2})-(\d{1,2})(?:\s+00:00:00)?\s*", text)
    if iso:
        y, month, day = (int(x) for x in iso.groups())
        try:
            return pd.Timestamp(datetime(y, month, day))
        except ValueError:
            return None
    if len(text) > 60:
        return None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        parsed = pd.to_datetime(text, errors="coerce", dayfirst=(locale == "DMY"))
    return None if pd.isna(parsed) else pd.Timestamp(parsed)


def snapshot_year(path: Path, meta: dict[str, Any]) -> int:
    name = path.name.lower()
    if "2025-2026" in name or "2025-26" in name:
        return 2026
    if "2425" in name:
        return 2025
    year = str(meta.get("year", "?"))
    if year == "?":
        match = re.search(r"september[_ -]*(20\d{2})", name)
        if not match:
            raise ValueError(f"No snapshot year for {path.name}")
        return int(match.group(1))
    value = int(year)
    return value - 1 if 2013 <= value <= 2020 else value


def canonical_category(value: Any) -> str | None:
    text = norm_name(value)
    if not text:
        return None
    if "infrastructure" in text or "construction" in text:
        return "infrastructure"
    if "military" in text:
        return "military"
    if "information and communications technology" in text or text == "ict":
        return "ict"
    if "government transformation" in text or "service delivery" in text:
        return "transformation"
    return "other"


def department_fallback(departments: Iterable[str]) -> str:
    text = " ".join(norm_name(x) for x in departments)
    military = (" mod ", "ministry of defence", "defence")
    padded = f" {text} "
    if any(token in padded for token in military):
        return "military"
    infrastructure = (" dft ", "department for transport", " decc ",
                      "department of energy", " beis ", " desnz ")
    if any(token in padded for token in infrastructure):
        return "infrastructure"
    return "other"


@dataclass
class Observation:
    node: int
    project: str
    snapshot: int
    name: str
    department: str
    project_id_raw: str
    project_id_norm: str
    category_raw: str
    category: str | None
    cost: float | None
    end_date: pd.Timestamp | None
    benefit: float | None
    source: str


class UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        a, b = self.find(a), self.find(b)
        if a == b:
            return
        if self.rank[a] < self.rank[b]:
            a, b = b, a
        self.parent[b] = a
        if self.rank[a] == self.rank[b]:
            self.rank[a] += 1


def componentise(observations: list[Observation]) -> dict[str, list[Observation]]:
    uf = UnionFind(len(observations))
    by_id: dict[str, int] = {}
    by_name_department: dict[tuple[str, str], int] = {}
    for obs in observations:
        if obs.project_id_norm:
            if obs.project_id_norm in by_id:
                uf.union(obs.node, by_id[obs.project_id_norm])
            else:
                by_id[obs.project_id_norm] = obs.node
        key = (norm_name(obs.department), norm_name(obs.name))
        if all(key):
            if key in by_name_department:
                uf.union(obs.node, by_name_department[key])
            else:
                by_name_department[key] = obs.node
    raw_components: dict[int, list[Observation]] = defaultdict(list)
    for obs in observations:
        raw_components[uf.find(obs.node)].append(obs)
    components: dict[str, list[Observation]] = {}
    for members in raw_components.values():
        ids = sorted({x.project_id_norm for x in members if x.project_id_norm})
        if ids:
            key = f"id:{ids[0]}"
        else:
            first = min(members, key=lambda x: (x.snapshot, norm_name(x.department), norm_name(x.name)))
            key = f"name:{norm_name(first.department)}:{norm_name(first.name)}"
        for obs in members:
            obs.project = key
        components[key] = members
    return components


def project_category(members: list[Observation], cutoff: int | None = None) -> str:
    eligible = [x for x in members if cutoff is None or x.snapshot <= cutoff]
    stated = [x for x in eligible if x.category]
    if stated:
        return max(stated, key=lambda x: (x.snapshot, x.source)).category or "other"
    return department_fallback(x.department for x in eligible or members)


def forecast_group(category: str) -> str:
    return category if category in ("infrastructure", "military") else "other"


def load_observations() -> tuple[list[Observation], dict[str, Any]]:
    manifest_rows = json.loads(MANIFEST.read_text(encoding="utf-8"))
    metadata = {Path(x["path"]).name: x for x in manifest_rows}
    candidates = sorted((DATA / "gmpp").glob("*.csv"))
    by_hash: dict[str, list[Path]] = defaultdict(list)
    for path in candidates:
        by_hash[hashlib.sha256(path.read_bytes()).hexdigest()].append(path)
    selected: list[Path] = []
    duplicate_sources: list[dict[str, Any]] = []
    for digest, paths in sorted(by_hash.items()):
        def preference(p: Path) -> tuple[int, int, str]:
            meta = metadata.get(p.name)
            return (1 if meta else 0, 1 if meta and str(meta.get("year")) != "?" else 0, p.name)
        keep = max(paths, key=preference)
        selected.append(keep)
        if len(paths) > 1:
            duplicate_sources.append({"sha256": digest, "kept": keep.name,
                                      "omitted": sorted(p.name for p in paths if p != keep)})

    staged: list[dict[str, Any]] = []
    layouts: Counter[str] = Counter()
    encodings: Counter[str] = Counter()
    locale_counts: Counter[str] = Counter()
    source_counts: Counter[int] = Counter()
    for path in sorted(selected):
        meta = metadata.get(path.name, {})
        year = snapshot_year(path, meta)
        if year not in SNAPSHOT_T:
            raise AssertionError(f"Unexpected snapshot {year}: {path.name}")
        rows, layout, encoding = records_from_table(path)
        layouts[layout] += 1
        encodings[encoding] += 1
        raw_ends = [pick_field(row, "end") for row in rows]
        locale = date_locale_for_file(raw_ends)
        locale_counts[locale] += 1
        for row in rows:
            name = pick_field(row, "name")
            if not clean_text(name):
                continue
            staged.append({
                "snapshot": year,
                "name": name,
                "department": pick_field(row, "department"),
                "project_id_raw": pick_field(row, "id"),
                "category_raw": pick_field(row, "category"),
                "cost": parse_amount(pick_field(row, "cost")),
                "end_date": parse_date(pick_field(row, "end"), locale),
                "benefit": parse_amount(pick_field(row, "benefit")),
                "source": path.name,
            })
            source_counts[year] += 1

    # Remove only same-snapshot duplicates identified by the published ID, or by
    # department/name when no ID exists. Prefer the lexicographically first source.
    staged.sort(key=lambda x: x["source"])
    unique: dict[tuple[Any, ...], dict[str, Any]] = {}
    duplicate_observations: list[dict[str, Any]] = []
    for row in staged:
        identity = norm_id(row["project_id_raw"])
        if identity:
            key = (row["snapshot"], "id", identity)
        else:
            key = (row["snapshot"], "name", norm_name(row["department"]), norm_name(row["name"]))
        if key not in unique:
            unique[key] = row
        else:
            old = unique[key]
            core_old = (old["name"], old["department"], old["project_id_raw"], old["category_raw"],
                        old["cost"], str(old["end_date"]), old["benefit"])
            core_new = (row["name"], row["department"], row["project_id_raw"], row["category_raw"],
                        row["cost"], str(row["end_date"]), row["benefit"])
            duplicate_observations.append({
                "snapshot": row["snapshot"], "identity": str(key[1:]),
                "kept": old["source"], "omitted": row["source"],
                "identical_core_values": core_old == core_new,
            })

    observations = []
    for node, row in enumerate(unique.values()):
        observations.append(Observation(
            node=node, project="", snapshot=row["snapshot"], name=row["name"],
            department=row["department"], project_id_raw=row["project_id_raw"],
            project_id_norm=norm_id(row["project_id_raw"]),
            category_raw=row["category_raw"], category=canonical_category(row["category_raw"]),
            cost=row["cost"], end_date=row["end_date"], benefit=row["benefit"],
            source=row["source"],
        ))
    diagnostics = {
        "candidate_csv_files": len(candidates),
        "unique_source_files": len(selected),
        "duplicate_source_groups": duplicate_sources,
        "table_layouts": dict(layouts),
        "encodings": dict(encodings),
        "date_locale_by_file": dict(locale_counts),
        "raw_project_rows_by_snapshot": {str(k): v for k, v in sorted(source_counts.items())},
        "deduplicated_observations": len(observations),
        "duplicate_observations": duplicate_observations,
    }
    return observations, diagnostics


def select_one_per_snapshot(members: list[Observation]) -> list[Observation]:
    by_year: dict[int, list[Observation]] = defaultdict(list)
    for obs in members:
        by_year[obs.snapshot].append(obs)
    chosen = []
    for year, values in sorted(by_year.items()):
        # An ID-linked collision after graph construction is not silently averaged.
        values.sort(key=lambda x: (x.source, x.name))
        chosen.append(values[0])
    return chosen


def gap_to_k(gap: float) -> int | None:
    k = math.floor(gap + 0.5 + 1e-12)
    if 1 <= k <= 5 and k - 0.5 <= gap < k + 0.5:
        return k
    return None


def build_pairs(components: dict[str, list[Observation]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    pairs: list[dict[str, Any]] = []
    cost_candidates = 0
    factor10_excluded = 0
    component_snapshot_collisions = 0
    for project, members in components.items():
        if len({x.snapshot for x in members}) != len(members):
            component_snapshot_collisions += len(members) - len({x.snapshot for x in members})
        observations = select_one_per_snapshot(members)
        for i, start in enumerate(observations):
            for end in observations[i + 1:]:
                gap = SNAPSHOT_T[end.snapshot] - SNAPSHOT_T[start.snapshot]
                k = gap_to_k(gap)
                if k is None:
                    continue
                row = {
                    "project": project,
                    "category": project_category(members, end.snapshot),
                    "forecast_group": forecast_group(project_category(members, end.snapshot)),
                    "start_year": start.snapshot,
                    "end_year": end.snapshot,
                    "gap_years": gap,
                    "k": k,
                    "cost_log": None,
                    "cost_start": None,
                    "cost_end": None,
                    "cost_outlier": False,
                    "slip_years": None,
                }
                if (start.cost is not None and end.cost is not None and
                        start.cost > 0 and end.cost > 0 and end.snapshot != 2026):
                    cost_candidates += 1
                    ratio = end.cost / start.cost
                    row["cost_log"] = math.log(ratio)
                    row["cost_start"] = start.cost
                    row["cost_end"] = end.cost
                    if ratio > 10 or ratio < 0.1:
                        row["cost_outlier"] = True
                        factor10_excluded += 1
                if start.end_date is not None and end.end_date is not None:
                    row["slip_years"] = (end.end_date - start.end_date).days / 365.2425
                if row["cost_log"] is not None or row["slip_years"] is not None:
                    pairs.append(row)
    diagnostics = {
        "linked_projects": len(components),
        "component_snapshot_collisions_after_linking": component_snapshot_collisions,
        "pair_rows_with_at_least_one_measure": len(pairs),
        "positive_cost_pair_candidates": cost_candidates,
        "factor_of_10_cost_pairs_excluded_main": factor10_excluded,
    }
    return pairs, diagnostics


def finite(value: Any) -> Any:
    if isinstance(value, (np.floating, float)):
        return None if not math.isfinite(float(value)) else float(value)
    if isinstance(value, (np.integer, int)):
        return int(value)
    return value


def quantile(values: np.ndarray, q: float) -> float:
    return float(np.quantile(values, q, method="linear"))


def cost_stat_values(rows: list[dict[str, Any]]) -> dict[str, float]:
    logs = np.array([x["cost_log"] for x in rows], dtype=float)
    starts = np.array([x["cost_start"] for x in rows], dtype=float)
    ends = np.array([x["cost_end"] for x in rows], dtype=float)
    if len(logs) == 0:
        return {}
    pct = lambda z: 100.0 * math.expm1(float(z))
    return {
        "p10_percent": pct(quantile(logs, 0.10)),
        "p25_percent": pct(quantile(logs, 0.25)),
        "median_percent": pct(quantile(logs, 0.50)),
        "p75_percent": pct(quantile(logs, 0.75)),
        "p90_percent": pct(quantile(logs, 0.90)),
        "mean_log_as_percent": pct(float(np.mean(logs))),
        "cost_weighted_percent": 100.0 * float(np.sum(ends - starts) / np.sum(starts)),
        "share_up_more_than_10_percent": float(np.mean(logs > math.log(1.1))),
    }


def time_stat_values(rows: list[dict[str, Any]]) -> dict[str, float]:
    slips = np.array([x["slip_years"] for x in rows], dtype=float)
    if len(slips) == 0:
        return {}
    return {
        "p10_years": quantile(slips, 0.10),
        "p25_years": quantile(slips, 0.25),
        "median_years": quantile(slips, 0.50),
        "mean_years": float(np.mean(slips)),
        "p75_years": quantile(slips, 0.75),
        "p90_years": quantile(slips, 0.90),
        "share_later": float(np.mean(slips > 0)),
        "share_at_least_one_year_later": float(np.mean(slips >= 1.0)),
    }


def cluster_bootstrap(
    rows: list[dict[str, Any]], stat_fn: Callable[[list[dict[str, Any]]], dict[str, float]],
    rng: np.random.Generator,
) -> dict[str, Any]:
    if not rows:
        return {"n_pairs": 0, "n_projects": 0, "estimates": {}}
    clusters: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        clusters[row["project"]].append(row)
    projects = sorted(clusters)
    estimates = stat_fn(rows)
    draws: dict[str, list[float]] = {key: [] for key in estimates}
    for _ in range(N_BOOT):
        sampled = rng.choice(projects, size=len(projects), replace=True)
        boot_rows = [row for project in sampled for row in clusters[str(project)]]
        stats = stat_fn(boot_rows)
        for key in estimates:
            if key in stats and math.isfinite(stats[key]):
                draws[key].append(stats[key])
    rendered = {}
    for key, estimate in estimates.items():
        values = np.asarray(draws[key], dtype=float)
        rendered[key] = {
            "estimate": finite(estimate),
            "ci95": [finite(quantile(values, 0.025)), finite(quantile(values, 0.975))]
            if len(values) else [None, None],
        }
    return {"n_pairs": len(rows), "n_projects": len(projects), "estimates": rendered}


def descriptive_results(pairs: list[dict[str, Any]], seed: int = SEED) -> tuple[dict[str, Any], dict[str, Any]]:
    groups = ("all", "infrastructure", "military", "transformation", "ict", "other")
    main: dict[str, Any] = {}
    sensitivity: dict[str, Any] = {}
    rng = np.random.default_rng(seed)
    for k in (1, 3, 5):
        main[str(k)] = {}
        sensitivity[str(k)] = {}
        for group in groups:
            eligible = [x for x in pairs if x["k"] == k and
                        (group == "all" or x["category"] == group)]
            cost_rows = [x for x in eligible if x["cost_log"] is not None and not x["cost_outlier"]]
            time_rows = [x for x in eligible if x["slip_years"] is not None]
            main[str(k)][group] = {
                "cost": cluster_bootstrap(cost_rows, cost_stat_values, rng),
                "time": cluster_bootstrap(time_rows, time_stat_values, rng),
            }
            if group in ("all", "infrastructure"):
                cost_all = [x for x in eligible if x["cost_log"] is not None]
                sensitivity[str(k)][group] = {
                    "cost_including_factor_of_10_outliers": cluster_bootstrap(
                        cost_all, cost_stat_values, rng
                    )
                }
    return main, sensitivity


TAUS = np.array([0.10, 0.25, 0.50, 0.75, 0.90])


def pinball(y: float, forecast: float, tau: float) -> float:
    error = y - forecast
    return float(tau * error if error >= 0 else (tau - 1.0) * error)


def oos_metrics(target: list[dict[str, Any]], forecasts: dict[str, np.ndarray], measure: str) -> dict[str, float]:
    ys = np.array([row[measure] for row in target], dtype=float)
    qs = np.vstack([forecasts[row["forecast_group"]] for row in target])
    errors = ys - qs[:, 2]
    model_losses = [pinball(y, f, t) for y, rowq in zip(ys, qs) for t, f in zip(TAUS, rowq)]
    zero_losses = [pinball(y, 0.0, t) for y in ys for t in TAUS]
    return {
        "coverage_50": float(np.mean((ys >= qs[:, 1]) & (ys <= qs[:, 3]))),
        "coverage_80": float(np.mean((ys >= qs[:, 0]) & (ys <= qs[:, 4]))),
        "median_error_native": float(np.median(errors)),
        "pinball_model": float(np.mean(model_losses)),
        "pinball_no_change": float(np.mean(zero_losses)),
        "pinball_difference_model_minus_no_change": float(np.mean(model_losses) - np.mean(zero_losses)),
    }


def oos_one_measure(
    pairs: list[dict[str, Any]], measure: str, rng: np.random.Generator,
    n_2019_projects: int,
) -> dict[str, Any]:
    training = [x for x in pairs if x["k"] == 3 and x["end_year"] <= 2019 and
                x[measure] is not None and (measure != "cost_log" or not x["cost_outlier"])]
    target = [x for x in pairs if x["start_year"] == 2019 and x["end_year"] == 2022 and
              x[measure] is not None and (measure != "cost_log" or not x["cost_outlier"])]
    train_by_group: dict[str, list[float]] = defaultdict(list)
    for row in training:
        train_by_group[row["forecast_group"]].append(float(row[measure]))
    forecasts: dict[str, np.ndarray] = {}
    for group in ("infrastructure", "military", "other"):
        values = np.asarray(train_by_group[group], dtype=float)
        if len(values):
            forecasts[group] = np.quantile(values, TAUS, method="linear")
    target = [row for row in target if row["forecast_group"] in forecasts]
    if not target:
        return {"status": "not_evaluable", "n_2019_projects": n_2019_projects,
                "n_evaluable": 0, "pass": False}
    point = oos_metrics(target, forecasts, measure)
    draws = {key: [] for key in point}
    projects = sorted({x["project"] for x in target})
    by_project = defaultdict(list)
    for row in target:
        by_project[row["project"]].append(row)
    for _ in range(N_BOOT):
        sampled = rng.choice(projects, size=len(projects), replace=True)
        sample = [row for project in sampled for row in by_project[str(project)]]
        stats = oos_metrics(sample, forecasts, measure)
        for key, value in stats.items():
            draws[key].append(value)
    metrics = {}
    for key, value in point.items():
        arr = np.asarray(draws[key], dtype=float)
        metrics[key] = {"estimate": finite(value),
                        "ci95": [finite(quantile(arr, 0.025)), finite(quantile(arr, 0.975))]}
    if measure == "cost_log":
        med = metrics["median_error_native"]
        med["estimate_as_percent"] = 100.0 * math.expm1(med["estimate"])
        med["ci95_as_percent"] = [100.0 * math.expm1(x) for x in med["ci95"]]
    coverage_pass = (abs(point["coverage_50"] - 0.50) <= 0.10 and
                     abs(point["coverage_80"] - 0.80) <= 0.10)
    loss_pass = point["pinball_model"] < point["pinball_no_change"]
    return {
        "status": "evaluated",
        "n_2019_projects": n_2019_projects,
        "n_evaluable": len({x["project"] for x in target}),
        "n_training_pairs": len(training),
        "training_pairs_by_group": {g: len(train_by_group[g])
                                    for g in ("infrastructure", "military", "other")},
        "forecast_quantiles_native_by_group": {
            g: {str(t): finite(v) for t, v in zip(TAUS, values)}
            for g, values in forecasts.items()
        },
        "metrics": metrics,
        "coverage_pass": coverage_pass,
        "pinball_pass": loss_pass,
        "pass": bool(coverage_pass and loss_pass),
    }


def out_of_sample_results(
    pairs: list[dict[str, Any]], components: dict[str, list[Observation]], seed: int = SEED + 1,
) -> dict[str, Any]:
    projects_2019 = {project for project, members in components.items()
                     if any(x.snapshot == 2019 for x in members)}
    rng = np.random.default_rng(seed)
    cost = oos_one_measure(pairs, "cost_log", rng, len(projects_2019))
    slip = oos_one_measure(pairs, "slip_years", rng, len(projects_2019))
    return {
        "cost": cost,
        "slip": slip,
        "overall_pass_for_publication": bool(cost.get("pass") and slip.get("pass")),
        "pass_rule": "Each outcome must have 50% and 80% coverage within 10 percentage points of nominal and lower mean five-quantile pinball loss than no change.",
    }


def distribution_summary(values: np.ndarray) -> dict[str, float | list[float]]:
    return {
        "p2_5": finite(quantile(values, 0.025)),
        "p10": finite(quantile(values, 0.10)),
        "p25": finite(quantile(values, 0.25)),
        "median": finite(quantile(values, 0.50)),
        "p75": finite(quantile(values, 0.75)),
        "p90": finite(quantile(values, 0.90)),
        "p97_5": finite(quantile(values, 0.975)),
    }


def simulate_measure(
    historical: list[dict[str, Any]], current: list[Observation], measure: str,
    rng: np.random.Generator,
) -> dict[str, Any]:
    values_by_group: dict[str, list[float]] = defaultdict(list)
    for row in historical:
        values_by_group[row["forecast_group"]].append(float(row[measure]))
    means = {g: float(np.mean(v)) for g, v in values_by_group.items() if v}
    shock_values: dict[int, list[float]] = defaultdict(list)
    for row in historical:
        g = row["forecast_group"]
        if g in means:
            shock_values[row["end_year"]].append(float(row[measure]) - means[g])
    shocks = np.array([np.mean(v) for _, v in sorted(shock_values.items())], dtype=float)
    residuals: dict[str, np.ndarray] = {}
    for group in means:
        vals = []
        for row in historical:
            if row["forecast_group"] == group:
                shock = np.mean(shock_values[row["end_year"]])
                vals.append(float(row[measure]) - means[group] - shock)
        residuals[group] = np.asarray(vals, dtype=float)
    if not len(shocks) or not residuals:
        return {"status": "not_estimable"}

    project_groups = [forecast_group(obs.category or "other") for obs in current]
    totals = np.zeros((N_BOOT, len(current)), dtype=float)
    for draw in range(N_BOOT):
        for _ in range(5):
            common = float(rng.choice(shocks))
            for j, group in enumerate(project_groups):
                use_group = group if group in residuals and len(residuals[group]) else "other"
                if use_group not in residuals or not len(residuals[use_group]):
                    use_group = next(iter(residuals))
                totals[draw, j] += means[use_group] + common + float(rng.choice(residuals[use_group]))
    return {
        "status": "estimated",
        "totals": totals,
        "group_means": means,
        "historical_common_shocks": shocks,
        "n_historical_pairs": len(historical),
        "n_historical_shock_years": len(shocks),
    }


def forecast_results(
    pairs: list[dict[str, Any]], components: dict[str, list[Observation]],
    oos: dict[str, Any], seed: int = SEED + 2,
) -> dict[str, Any]:
    if not oos["overall_pass_for_publication"]:
        return {
            "status": "not_usable",
            "reason": "The pre-registered out-of-sample pass rule did not pass for both cost and slip.",
            "numerical_forecast_published": False,
        }
    current_raw = []
    for project, members in components.items():
        current = [x for x in members if x.snapshot == 2026]
        if current:
            obs = sorted(current, key=lambda x: x.source)[0]
            obs.category = project_category(members)
            current_raw.append(obs)
    rng = np.random.default_rng(seed)
    cost_current = [x for x in current_raw if x.cost is not None and x.cost > 0]
    slip_current = list(current_raw)
    cost_history = [x for x in pairs if x["k"] == 1 and x["cost_log"] is not None and not x["cost_outlier"]]
    slip_history = [x for x in pairs if x["k"] == 1 and x["slip_years"] is not None]
    cost_model = simulate_measure(cost_history, cost_current, "cost_log", rng)
    slip_model = simulate_measure(slip_history, slip_current, "slip_years", rng)
    result: dict[str, Any] = {"status": "usable", "numerical_forecast_published": True}
    if cost_model["status"] == "estimated":
        costs = np.array([x.cost for x in cost_current], dtype=float)
        total_pct = 100.0 * (np.sum(costs[None, :] * np.exp(cost_model["totals"]), axis=1) /
                             np.sum(costs) - 1.0)
        result["total_portfolio_cost_change_percent"] = distribution_summary(total_pct)
        result["cost_model"] = {
            "n_2026_projects": len(cost_current),
            "published_2026_cost_total_gbp_m": float(np.sum(costs)),
            "n_historical_one_year_pairs": cost_model["n_historical_pairs"],
            "n_common_shock_years": cost_model["n_historical_shock_years"],
            "common_shock_sd_log_points": float(np.std(cost_model["historical_common_shocks"], ddof=1))
            if len(cost_model["historical_common_shocks"]) > 1 else 0.0,
        }
    if slip_model["status"] == "estimated":
        mean_slip = np.mean(slip_model["totals"], axis=1)
        result["portfolio_mean_slippage_years"] = distribution_summary(mean_slip)
        result["project_slippage_years_pooled"] = distribution_summary(slip_model["totals"].ravel())
        result["slip_model"] = {
            "n_2026_projects": len(slip_current),
            "n_historical_one_year_pairs": slip_model["n_historical_pairs"],
            "n_common_shock_years": slip_model["n_historical_shock_years"],
            "common_shock_sd_years": float(np.std(slip_model["historical_common_shocks"], ddof=1))
            if len(slip_model["historical_common_shocks"]) > 1 else 0.0,
        }
    return result


def simple_bootstrap_mean(values: np.ndarray, rng: np.random.Generator) -> dict[str, Any]:
    if len(values) == 0:
        return {"estimate": None, "ci95": [None, None]}
    draws = np.array([np.mean(rng.choice(values, size=len(values), replace=True))
                      for _ in range(N_BOOT)])
    return {"estimate": float(np.mean(values)),
            "ci95": [quantile(draws, 0.025), quantile(draws, 0.975)]}


def simple_bootstrap_total(values: np.ndarray, rng: np.random.Generator) -> dict[str, Any]:
    if len(values) == 0:
        return {"estimate": 0.0, "ci95": [None, None]}
    draws = np.array([np.sum(rng.choice(values, size=len(values), replace=True))
                      for _ in range(N_BOOT)])
    return {"estimate": float(np.sum(values)),
            "ci95": [quantile(draws, 0.025), quantile(draws, 0.975)]}


def cost_of_delay_results(
    components: dict[str, list[Observation]], seed: int = SEED + 3,
) -> dict[str, Any]:
    rows = []
    factor = 1.0 - 1.0 / (1.0 + DISCOUNT_RATE)
    for project, members in components.items():
        if project_category(members) != "infrastructure":
            continue
        current = sorted((x for x in members if x.snapshot == 2026), key=lambda x: x.source)
        if not current or current[0].benefit is None:
            continue
        obs = current[0]
        rows.append({
            "project": obs.name,
            "department": obs.department,
            "published_benefits_gbp_m": obs.benefit,
            "one_year_delay_pv_fall_gbp_m": obs.benefit * factor,
        })
    rows.sort(key=lambda x: (-x["one_year_delay_pv_fall_gbp_m"], x["project"]))
    losses = np.array([x["one_year_delay_pv_fall_gbp_m"] for x in rows], dtype=float)
    benefits = np.array([x["published_benefits_gbp_m"] for x in rows], dtype=float)
    rng = np.random.default_rng(seed)
    return {
        "discount_rate": DISCOUNT_RATE,
        "formula": "published benefits * (1 - 1 / 1.035)",
        "n_infrastructure_projects_with_numeric_published_benefits": len(rows),
        "total_published_benefits_gbp_m": simple_bootstrap_total(benefits, rng),
        "total_one_year_delay_pv_fall_gbp_m": simple_bootstrap_total(losses, rng),
        "mean_one_year_delay_pv_fall_gbp_m": simple_bootstrap_mean(losses, rng),
        "projects": rows,
    }


def recommendation_result(descriptive: dict[str, Any]) -> dict[str, Any]:
    by_horizon = {}
    for k in (1, 3, 5):
        estimates = descriptive[str(k)]["infrastructure"]["cost"]["estimates"]
        median = estimates.get("median_percent")
        weighted = estimates.get("cost_weighted_percent")
        median_zero = bool(median and median["ci95"][0] <= 0 <= median["ci95"][1])
        weighted_zero = bool(weighted and weighted["ci95"][0] <= 0 <= weighted["ci95"][1])
        by_horizon[str(k)] = {
            "median_ci_includes_zero": median_zero,
            "cost_weighted_mean_ci_includes_zero": weighted_zero,
            "criterion_triggered": bool(median_zero and weighted_zero),
        }
    return {
        "interpretation_rule": "The Recommendation 11.3 claim is unsupported at a reported horizon when both the infrastructure median and cost-weighted mean 95% intervals include zero.",
        "by_horizon": by_horizon,
        "criterion_triggered_at_all_reported_horizons": all(x["criterion_triggered"] for x in by_horizon.values()),
    }


AMBIGUITIES = [
    {"issue": "Manifest year versus snapshot year",
     "choice": "Manifest years 2013-2020 were treated as the following publication year for September data, hence snapshots 2012-2019. March data use the stated year. Filenames identify the two NISTA files as 2025 and 2026."},
    {"issue": "Duplicate files and rows",
     "choice": "Byte-identical source files were included once. Same-snapshot duplicate observations were included once only when the ID (or department/name without an ID) matched; conflicting duplicates were not averaged."},
    {"issue": "CSV orientation",
     "choice": "Orientation was detected from whether Project Name and Department appeared in the first row or first column; manifest layout labels were not used for parsing."},
    {"issue": "Name and ID normalisation",
     "choice": "Names were Unicode-normalised, lower-cased, ampersands expanded to 'and', punctuation removed and whitespace collapsed. IDs were lower-cased and stripped to letters and digits. No fuzzy matching or manual aliases were used."},
    {"issue": "Project graph linkage",
     "choice": "Observations were transitively joined when either normalised ID matched or normalised name within the exactly normalised published department matched. A name was not matched across department renames unless an ID-bearing observation connected the records."},
    {"issue": "Category across releases",
     "choice": "For each pair, the most recent category published at or before its endpoint was used, preventing later classifications from entering the historical out-of-sample test. If none was yet published, DfT/transport and DECC/BEIS/DESNZ/energy were assigned to infrastructure, MOD/defence to military, and all others to other. The 2026 cohort uses its 2026 category."},
    {"issue": "Date conventions and ranges",
     "choice": "Each file's slash-date order was inferred from impossible month values, defaulting to UK day-month-year on a tie. For Low/Mid/High ranges the Mid date was used; an equal Low/High date was accepted, otherwise a range lacking Mid was missing."},
    {"issue": "Which release pairs",
     "choice": "All pairs of observations for a linked project were used when their actual snapshot-time gap fell in [k-0.5,k+0.5), not only consecutive appearances."},
    {"issue": "Price basis",
     "choice": "All cost pairs ending in 2026 were excluded because 2026 is explicitly on a 2024/25-price basis. Earlier supplied costs were treated as the published nominal series."},
    {"issue": "Log summaries as percentages",
     "choice": "Log-change means, medians and quantiles were exponentiated and reported as 100*(exp(statistic)-1). Shares were computed on log changes."},
    {"issue": "Cost-weighted change",
     "choice": "Defined as 100*sum(end cost - start cost)/sum(start cost), equivalently a starting-cost-weighted arithmetic percentage change."},
    {"issue": "Bootstrap unit and interval",
     "choice": "The project was the cluster: all of a sampled project's eligible pairs were retained. The 95% interval is the percentile interval from 499 deterministic draws."},
    {"issue": "Out-of-sample target attrition",
     "choice": "The 2019 cohort count includes every linked 2019 project, but a score requires a matched 2022 observation and the relevant numeric value. No value was imputed for leavers or withheld data."},
    {"issue": "Out-of-sample score intervals",
     "choice": "Score intervals resample evaluable target projects while holding the historical empirical forecast quantiles fixed; they are conditional test-set intervals rather than a refit bootstrap."},
    {"issue": "Forecast distribution and pinball score",
     "choice": "Group empirical 10th, 25th, 50th, 75th and 90th percentiles from eligible historical k=3 pairs were forecast. Pinball loss is the equal-weight mean over those five quantiles. No-change sets all five forecast quantiles to zero."},
    {"issue": "Pass rule across outcomes",
     "choice": "Cost and slip were tested separately; numerical 2026 forecasts are usable only if both outcomes pass both coverage tolerances and beat no-change pinball loss."},
    {"issue": "Common yearly shock",
     "choice": "If forecasting is allowed, historical k=1 changes are decomposed into a forecast-group mean, an end-snapshot common mean residual, and a project residual. Five independently resampled historical common shocks and group residuals are summed."},
    {"issue": "Meaning of portfolio slippage forecast",
     "choice": "Reported as both the simulation distribution of the mean five-year slip across 2026 projects and the pooled project-level simulated distribution."},
    {"issue": "Cost of delay cohort and formula",
     "choice": "Used numeric published benefits for infrastructure projects in the 2026 release. A one-year delay reduces present value by Benefits*(1-1/1.035). Numeric negative benefits remain signed; no appraisal timing profile was invented."},
    {"issue": "Recommendation 11.3 horizon",
     "choice": "The pre-registered zero-interval rule was evaluated separately at each requested k=1,3,5 horizon and also reported as an all-horizons conjunction."},
]


def self_test() -> dict[str, Any]:
    assert norm_name("  A&B—Plan! ") == "a and b plan"
    assert norm_id("CO_001-AB") == "co001ab"
    assert parse_amount("£1,234.50m") == 1234.5
    assert parse_amount("ÿœ9,941.96") == 9941.96
    assert parse_amount("(12.5)") == -12.5
    assert parse_amount("Mid: 10.0, High: 11.0") == 10.0
    assert parse_amount("Exempt under section 43") is None
    assert parse_date("12/21/2017", "MDY") == pd.Timestamp("2017-12-21")
    assert parse_date("21/12/2017", "DMY") == pd.Timestamp("2017-12-21")
    assert parse_date("Low: 31/03/2027, Mid: 30/06/2027, High: 31/12/2027", "DMY") == pd.Timestamp("2027-06-30")
    assert gap_to_k(2.5) == 3 and gap_to_k(3.49) == 3 and gap_to_k(3.5) == 4
    synthetic = [
        Observation(0, "", 2018, "Project X", "D", "", "", "", None, 100.0, pd.Timestamp("2020-01-01"), None, "a"),
        Observation(1, "", 2019, "Project X", "D", "D_1", "d1", "Infrastructure", "infrastructure", 110.0, pd.Timestamp("2021-01-01"), None, "b"),
        Observation(2, "", 2021, "Renamed", "D", "D_1", "d1", "Infrastructure", "infrastructure", 2200.0, pd.Timestamp("2023-01-01"), None, "c"),
    ]
    comps = componentise(synthetic)
    assert len(comps) == 1
    pairs, diag = build_pairs(comps)
    assert any(x["start_year"] == 2018 and x["end_year"] == 2019 and
               abs(x["cost_log"] - math.log(1.1)) < 1e-12 for x in pairs)
    assert diag["factor_of_10_cost_pairs_excluded_main"] >= 1
    hand = [{"project": "a", "cost_log": math.log(1.1), "cost_start": 100.0, "cost_end": 110.0},
            {"project": "b", "cost_log": math.log(0.8), "cost_start": 200.0, "cost_end": 160.0}]
    stats = cost_stat_values(hand)
    assert abs(stats["cost_weighted_percent"] + 10.0) < 1e-12
    synthetic_history = [
        {"forecast_group": "infrastructure", "cost_log": 0.10, "end_year": 2018},
        {"forecast_group": "infrastructure", "cost_log": 0.20, "end_year": 2019},
        {"forecast_group": "other", "cost_log": 0.00, "end_year": 2018},
        {"forecast_group": "other", "cost_log": -0.10, "end_year": 2019},
    ]
    synthetic_current = [
        Observation(0, "a", 2026, "A", "D", "", "", "Infrastructure", "infrastructure", 1.0, None, None, "x"),
        Observation(1, "b", 2026, "B", "D", "", "", "ICT", "ict", 1.0, None, None, "x"),
    ]
    simulation = simulate_measure(synthetic_history, synthetic_current, "cost_log", np.random.default_rng(1))
    assert simulation["status"] == "estimated" and simulation["totals"].shape == (N_BOOT, 2)
    assert abs(pinball(2.0, 1.0, 0.5) - 0.5) < 1e-12
    return {"status": "passed", "checks": 18,
            "scope": "normalisation, numeric parsing, date parsing, gap bins, ID/name graph linkage, factor-10 flag, hand-calculated weighted change, pinball loss, and synthetic common-shock simulation"}


def value(result: dict[str, Any], key: str) -> tuple[float | None, list[float | None]]:
    item = result.get("estimates", {}).get(key, {})
    return item.get("estimate"), item.get("ci95", [None, None])


def fmt_number(x: float | None, digits: int = 1) -> str:
    return "NA" if x is None else f"{x:,.{digits}f}"


def fmt_est(item: dict[str, Any], key: str, scale: float = 1.0,
            suffix: str = "", digits: int = 1) -> str:
    est, ci = value(item, key)
    if est is None:
        return "NA"
    return (f"{fmt_number(est * scale, digits)}{suffix} "
            f"[{fmt_number(ci[0] * scale, digits)}, {fmt_number(ci[1] * scale, digits)}]")


def render_markdown(results: dict[str, Any]) -> str:
    lines = [
        "# Blind replication results: major-project cost change and slippage",
        "",
        f"The rebuild completed from the supplied files only. All 95% intervals below are project-cluster percentile bootstrap intervals from {N_BOOT} draws unless stated otherwise.",
        "",
        "## Headline descriptive results",
        "",
        "Cost entries are percent changes; slip entries are years. Brackets give 95% intervals.",
        "",
        "| k | Group | Cost pairs | Median cost | Mean log cost | Cost-weighted cost | Share cost >10% | Time pairs | Median slip | Mean slip | Share later | Share >=1 year later |",
        "|---:|:---|---:|:---|:---|:---|:---|---:|:---|:---|:---|:---|",
    ]
    for k in (1, 3, 5):
        for group in ("all", "infrastructure"):
            cell = results["descriptive"][str(k)][group]
            cost, time = cell["cost"], cell["time"]
            lines.append(
                f"| {k} | {group} | {cost['n_pairs']} | {fmt_est(cost, 'median_percent', suffix='%')} | "
                f"{fmt_est(cost, 'mean_log_as_percent', suffix='%')} | {fmt_est(cost, 'cost_weighted_percent', suffix='%')} | "
                f"{fmt_est(cost, 'share_up_more_than_10_percent', scale=100, suffix='%')} | {time['n_pairs']} | "
                f"{fmt_est(time, 'median_years')} | {fmt_est(time, 'mean_years')} | "
                f"{fmt_est(time, 'share_later', scale=100, suffix='%')} | "
                f"{fmt_est(time, 'share_at_least_one_year_later', scale=100, suffix='%')} |"
            )
    lines += ["", "## Full distributions by category", ""]
    detail_groups = ("all", "infrastructure", "military", "transformation", "ict", "other")
    for k in (1, 3, 5):
        lines += [
            f"### k = {k}: cost change",
            "",
            "| Group | Pairs | P10 | P25 | Median | Mean log | P75 | P90 | Cost-weighted | Share >10% |",
            "|:---|---:|:---|:---|:---|:---|:---|:---|:---|:---|",
        ]
        for group in detail_groups:
            block = results["descriptive"][str(k)][group]["cost"]
            lines.append(
                f"| {group} | {block['n_pairs']} | {fmt_est(block, 'p10_percent', suffix='%')} | "
                f"{fmt_est(block, 'p25_percent', suffix='%')} | {fmt_est(block, 'median_percent', suffix='%')} | "
                f"{fmt_est(block, 'mean_log_as_percent', suffix='%')} | {fmt_est(block, 'p75_percent', suffix='%')} | "
                f"{fmt_est(block, 'p90_percent', suffix='%')} | {fmt_est(block, 'cost_weighted_percent', suffix='%')} | "
                f"{fmt_est(block, 'share_up_more_than_10_percent', scale=100, suffix='%')} |"
            )
        lines += [
            "",
            f"### k = {k}: end-date change",
            "",
            "| Group | Pairs | P10 | P25 | Median | Mean | P75 | P90 | Share later | Share >=1 year later |",
            "|:---|---:|:---|:---|:---|:---|:---|:---|:---|:---|",
        ]
        for group in detail_groups:
            block = results["descriptive"][str(k)][group]["time"]
            lines.append(
                f"| {group} | {block['n_pairs']} | {fmt_est(block, 'p10_years', digits=2)} | "
                f"{fmt_est(block, 'p25_years', digits=2)} | {fmt_est(block, 'median_years', digits=2)} | "
                f"{fmt_est(block, 'mean_years', digits=2)} | {fmt_est(block, 'p75_years', digits=2)} | "
                f"{fmt_est(block, 'p90_years', digits=2)} | {fmt_est(block, 'share_later', scale=100, suffix='%')} | "
                f"{fmt_est(block, 'share_at_least_one_year_later', scale=100, suffix='%')} |"
            )
        lines.append("")
    lines += ["## Out-of-sample test", ""]
    oos = results["out_of_sample"]
    for label in ("cost", "slip"):
        block = oos[label]
        lines.append(f"### {label.capitalize()}")
        lines.append("")
        if block["status"] != "evaluated":
            lines.append("Not evaluable.")
            lines.append("")
            continue
        m = block["metrics"]
        med = m["median_error_native"]
        med_text = (f"{fmt_number(med.get('estimate_as_percent'), 1)}% "
                    f"[{fmt_number(med.get('ci95_as_percent', [None, None])[0], 1)}, "
                    f"{fmt_number(med.get('ci95_as_percent', [None, None])[1], 1)}]") if label == "cost" else (
                    f"{fmt_number(med['estimate'], 2)} years [{fmt_number(med['ci95'][0], 2)}, {fmt_number(med['ci95'][1], 2)}]")
        lines += [
            f"There were {block['n_training_pairs']} training pairs and {block['n_evaluable']} evaluable projects from {block['n_2019_projects']} projects in the 2019 cohort.",
            "",
            f"- 50% interval coverage: {fmt_number(100*m['coverage_50']['estimate'], 1)}% [{fmt_number(100*m['coverage_50']['ci95'][0], 1)}, {fmt_number(100*m['coverage_50']['ci95'][1], 1)}].",
            f"- 80% interval coverage: {fmt_number(100*m['coverage_80']['estimate'], 1)}% [{fmt_number(100*m['coverage_80']['ci95'][0], 1)}, {fmt_number(100*m['coverage_80']['ci95'][1], 1)}].",
            f"- Median actual-minus-forecast error: {med_text}.",
            f"- Mean five-quantile pinball loss, model: {fmt_number(m['pinball_model']['estimate'], 4)} [{fmt_number(m['pinball_model']['ci95'][0], 4)}, {fmt_number(m['pinball_model']['ci95'][1], 4)}].",
            f"- Mean five-quantile pinball loss, no change: {fmt_number(m['pinball_no_change']['estimate'], 4)} [{fmt_number(m['pinball_no_change']['ci95'][0], 4)}, {fmt_number(m['pinball_no_change']['ci95'][1], 4)}].",
            f"- Coverage pass: **{'yes' if block['coverage_pass'] else 'no'}**. Pinball pass: **{'yes' if block['pinball_pass'] else 'no'}**. Outcome pass: **{'yes' if block['pass'] else 'no'}**.",
            "",
        ]
    lines += [
        f"Overall publication gate: **{'PASS' if oos['overall_pass_for_publication'] else 'FAIL'}**.",
        "",
        "## Five-year forecast for the 2026 portfolio",
        "",
    ]
    forecast = results["forecast"]
    if forecast["status"] != "usable":
        lines += [f"**Not usable.** {forecast['reason']}", ""]
    else:
        c = forecast["total_portfolio_cost_change_percent"]
        s = forecast["portfolio_mean_slippage_years"]
        lines += [
            f"Simulated total portfolio cost change: median {fmt_number(c['median'])}% (95% predictive interval {fmt_number(c['p2_5'])}% to {fmt_number(c['p97_5'])}%).",
            "",
            f"Simulated mean project slippage: median {fmt_number(s['median'], 2)} years (95% predictive interval {fmt_number(s['p2_5'], 2)} to {fmt_number(s['p97_5'], 2)} years).",
            "",
        ]
    delay = results["cost_of_delay"]
    lines += [
        "## Cost of one year of delay",
        "",
        f"Among {delay['n_infrastructure_projects_with_numeric_published_benefits']} infrastructure projects in 2026 with numeric published monetised benefits, published benefits totalled £{fmt_number(delay['total_published_benefits_gbp_m']['estimate'])} million. Delaying that benefit value by one year at 3.5% reduces present value by £{fmt_number(delay['total_one_year_delay_pv_fall_gbp_m']['estimate'])} million.",
        "",
        f"The fixed-roster totals are accounting identities. For a project-composition resampling check, their 95% project-bootstrap intervals are £{fmt_number(delay['total_published_benefits_gbp_m']['ci95'][0])} million to £{fmt_number(delay['total_published_benefits_gbp_m']['ci95'][1])} million for benefits and £{fmt_number(delay['total_one_year_delay_pv_fall_gbp_m']['ci95'][0])} million to £{fmt_number(delay['total_one_year_delay_pv_fall_gbp_m']['ci95'][1])} million for the one-year present-value fall.",
        "",
        f"The mean per project was £{fmt_number(delay['mean_one_year_delay_pv_fall_gbp_m']['estimate'])} million, with a project bootstrap 95% interval of £{fmt_number(delay['mean_one_year_delay_pv_fall_gbp_m']['ci95'][0])} million to £{fmt_number(delay['mean_one_year_delay_pv_fall_gbp_m']['ci95'][1])} million.",
        "",
        "Project-level values are in `RESULTS.json`.",
        "",
        "## Recommendation 11.3 check",
        "",
    ]
    rec = results["recommendation_11_3"]
    for k, item in rec["by_horizon"].items():
        lines.append(f"- k={k}: both infrastructure intervals include zero — **{'yes' if item['criterion_triggered'] else 'no'}**.")
    lines += [
        "",
        f"The criterion was triggered at all three requested horizons: **{'yes' if rec['criterion_triggered_at_all_reported_horizons'] else 'no'}**.",
        "",
        "## Data and sensitivity checks",
        "",
        f"The input contained {results['diagnostics']['candidate_csv_files']} CSV files representing {results['diagnostics']['unique_source_files']} byte-distinct sources. After exact duplicate observations were removed, there were {results['diagnostics']['deduplicated_observations']} snapshot observations linked into {results['diagnostics']['linked_projects']} projects. The main cost analysis excluded {results['diagnostics']['factor_of_10_cost_pairs_excluded_main']} pair(s) with a cost ratio above 10 or below 0.1.",
        "",
        "The requested check that retains factor-of-10 changes is below; entries are percent changes with 95% project-bootstrap intervals.",
        "",
        "| k | Group | Pairs | Median | Mean log | Cost-weighted | Share >10% |",
        "|---:|:---|---:|:---|:---|:---|:---|",
    ]
    sensitivity = results["sensitivity_including_factor_of_10_cost_changes"]
    for k in (1, 3, 5):
        for group in ("all", "infrastructure"):
            block = sensitivity[str(k)][group]["cost_including_factor_of_10_outliers"]
            lines.append(
                f"| {k} | {group} | {block['n_pairs']} | {fmt_est(block, 'median_percent', suffix='%')} | "
                f"{fmt_est(block, 'mean_log_as_percent', suffix='%')} | {fmt_est(block, 'cost_weighted_percent', suffix='%')} | "
                f"{fmt_est(block, 'share_up_more_than_10_percent', scale=100, suffix='%')} |"
            )
    lines += ["", "## Ambiguities and choices", ""]
    for i, item in enumerate(results["ambiguities"], 1):
        lines.append(f"{i}. **{item['issue']}.** {item['choice']}")
        lines.append("")
    lines += [
        "## Reproducibility",
        "",
        f"Run: `python3 -I rebuild.py`. The script first runs {results['self_test']['checks']} hand/simulation checks and uses seed {SEED}. No result-dependent adjustment is made.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    tests = self_test()
    observations, load_diagnostics = load_observations()
    components = componentise(observations)
    pairs, pair_diagnostics = build_pairs(components)
    descriptive, sensitivity = descriptive_results(pairs)
    oos = out_of_sample_results(pairs, components)
    forecast = forecast_results(pairs, components, oos)
    delay = cost_of_delay_results(components)
    diagnostics = {**load_diagnostics, **pair_diagnostics}
    results = {
        "model": "M12 blind replication",
        "generated_from": ["SPEC.md", "data/"],
        "bootstrap_draws": N_BOOT,
        "random_seed": SEED,
        "self_test": tests,
        "diagnostics": diagnostics,
        "descriptive": descriptive,
        "sensitivity_including_factor_of_10_cost_changes": sensitivity,
        "out_of_sample": oos,
        "forecast": forecast,
        "cost_of_delay": delay,
        "recommendation_11_3": recommendation_result(descriptive),
        "ambiguities": AMBIGUITIES,
    }
    (ROOT / "RESULTS.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    (ROOT / "RESULTS.md").write_text(render_markdown(results), encoding="utf-8")
    print(json.dumps({
        "status": "complete",
        "self_test": tests["status"],
        "observations": len(observations),
        "projects": len(components),
        "pairs": len(pairs),
        "oos_pass": oos["overall_pass_for_publication"],
        "outputs": ["RESULTS.json", "RESULTS.md"],
    }, indent=2))


if __name__ == "__main__":
    main()
