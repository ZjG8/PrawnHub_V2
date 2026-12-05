"""Assess multi-culture farm-data readiness without training or tuning a model."""
from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from validate_ml_observation_collection import validate_rows

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REPORT = PROJECT_ROOT / "tools" / "data" / "prawnhub_ml_readiness_report.md"
OPTIONAL_FIELDS = ("temperature_c", "salinity_ppt", "turbidity_ntu", "water_level_cm")


@dataclass(frozen=True)
class ReadinessCriteria:
    # Engineering safeguards for partition integrity, not scientific sufficiency claims.
    min_independent_cultures: int = 5
    min_training_cultures: int = 3
    min_validation_cultures: int = 1
    min_test_cultures: int = 1
    min_events_per_culture: int = 3
    min_range_events: int = 9
    min_individual_weights: int = 30


class TrainingRefused(RuntimeError):
    """Raised instead of allowing training on insufficient independent cultures."""


def load_observation_files(paths: Iterable[Path]) -> list[dict[str, str]]:
    """Load and validate future collection files, then validate their combined records."""
    combined: list[dict[str, str]] = []
    for path in paths:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            validate_rows(rows, reader.fieldnames)
            combined.extend(rows)
    if combined:
        validate_rows(combined, list(combined[0]))
    return combined


def group_events(rows: list[dict[str, str]]) -> dict[tuple[str, str], list[dict[str, str]]]:
    events: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        events[(row["culture_id"].strip(), row["sampling_event_id"].strip())].append(row)
    return dict(events)


def culture_partitions(rows: list[dict[str, str]], criteria: ReadinessCriteria = ReadinessCriteria()) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    """Create deterministic culture-disjoint train/validation/test partitions; never split rows."""
    cultures = sorted({row["culture_id"].strip() for row in rows})
    required = criteria.min_training_cultures + criteria.min_validation_cultures + criteria.min_test_cultures
    if len(cultures) < required:
        raise ValueError(f"At least {required} independent cultures are required for culture-level partitions: {criteria.min_training_cultures} train, {criteria.min_validation_cultures} validation, and {criteria.min_test_cultures} test.")
    train_count = criteria.min_training_cultures
    validation_count = criteria.min_validation_cultures
    groups = (set(cultures[:train_count]), set(cultures[train_count:train_count + validation_count]), set(cultures[train_count + validation_count:]))
    return tuple([row for row in rows if row["culture_id"].strip() in group] for group in groups)  # type: ignore[return-value]


def assess_readiness(rows: list[dict[str, str]], criteria: ReadinessCriteria = ReadinessCriteria()) -> dict[str, object]:
    events = group_events(rows)
    cultures = sorted({row["culture_id"].strip() for row in rows})
    events_per_culture = Counter(culture for culture, _ in events)
    range_events = sum(any(row["observation_type"].strip() == "sample_range" for row in event_rows) for event_rows in events.values())
    individual_weight_rows = [row for row in rows if row["observation_type"].strip() == "individual_weight"]
    individual_weights = len(individual_weight_rows)
    individual_weight_cultures = sorted({row["culture_id"].strip() for row in individual_weight_rows})
    doc_by_culture: dict[str, set[int]] = defaultdict(set)
    for row in rows:
        doc_by_culture[row["culture_id"].strip()].add(int(row["culture_day"]))
    missing_optional = {field: sum(not (row.get(field) or "").strip() for row in rows) for field in OPTIONAL_FIELDS}
    issues = []
    if len(cultures) < criteria.min_independent_cultures:
        issues.append(f"Need at least {criteria.min_independent_cultures} independent cultures; found {len(cultures)}.")
    required_partitions = criteria.min_training_cultures + criteria.min_validation_cultures + criteria.min_test_cultures
    if criteria.min_independent_cultures < required_partitions:
        issues.append(f"Partition safeguard requires at least {required_partitions} cultures for {criteria.min_training_cultures} train, {criteria.min_validation_cultures} validation, and {criteria.min_test_cultures} test cultures.")
    sparse = [culture for culture in cultures if events_per_culture[culture] < criteria.min_events_per_culture]
    if sparse:
        issues.append(f"Each culture needs at least {criteria.min_events_per_culture} events; insufficient: {', '.join(sparse)}.")
    if range_events < criteria.min_range_events:
        issues.append(f"Need at least {criteria.min_range_events} sample-range events for endpoint regression; found {range_events}.")
    if individual_weights < criteria.min_individual_weights:
        issues.append(f"Need at least {criteria.min_individual_weights} genuinely measured individual weights for individual-weight modeling; found {individual_weights}.")
    if criteria.min_individual_weights and len(individual_weight_cultures) < required_partitions:
        issues.append(f"Need individual-weight records from at least {required_partitions} independent cultures; found {len(individual_weight_cultures)}.")
    return {"ready": not issues, "issues": issues, "criteria": criteria, "cultures": cultures, "events": events, "events_per_culture": dict(events_per_culture), "range_events": range_events, "individual_weights": individual_weights, "individual_weight_cultures": individual_weight_cultures, "individual_weight_ready": individual_weights >= criteria.min_individual_weights and len(individual_weight_cultures) >= required_partitions, "doc_by_culture": dict(doc_by_culture), "missing_optional": missing_optional, "observation_count": len(rows)}


def refuse_training_if_not_ready(assessment: dict[str, object]) -> None:
    if not assessment["ready"]:
        raise TrainingRefused("Training refused: " + " ".join(assessment["issues"]))


def write_report(path: Path, assessment: dict[str, object], input_paths: list[Path]) -> None:
    criteria: ReadinessCriteria = assessment["criteria"]  # type: ignore[assignment]
    lines = ["# PrawnHub Multi-Culture ML Readiness Report", "", "**Status: DATA COLLECTION / READINESS ONLY — NO MODEL TRAINING OR TUNING WAS RUN.**", "", "## Inputs", "", f"- Future observation files loaded: {len(input_paths)}", f"- Observations: {assessment['observation_count']}", f"- Independent cultures: {len(assessment['cultures'])}", f"- Sampling events: {len(assessment['events'])}", "", "## Target availability", "", f"- Sample-range events (range-endpoint target only): {assessment['range_events']}", f"- Individually measured weights (individual-weight target only): {assessment['individual_weights']}", "- No individual weights are derived from sample ranges.", "", "## Coverage and completeness", "", "| Culture | Event count | DOC values |", "|---|---:|---|"]
    lines.insert(lines.index("- No individual weights are derived from sample ranges."), f"- Cultures represented by individual-weight records: {len(assessment['individual_weight_cultures'])} ({', '.join(assessment['individual_weight_cultures']) or 'none'}).")
    for culture in assessment["cultures"]:
        lines.append(f"| {culture} | {assessment['events_per_culture'].get(culture, 0)} | {', '.join(map(str, sorted(assessment['doc_by_culture'].get(culture, set())))) or 'none'} |")
    lines.extend(["", "Optional sensor fields missing (not imputed and not accepted as ML features without timestamp-matched provenance):", ""])
    lines.extend(f"- `{field}` missing in {count} observation(s)." for field, count in assessment["missing_optional"].items())
    lines.extend(["", "## Configured readiness criteria", "", f"- At least {criteria.min_independent_cultures} independent cultures.", f"- Partition engineering safeguard: at least {criteria.min_training_cultures} train cultures, {criteria.min_validation_cultures} validation culture, and {criteria.min_test_cultures} test culture.", "- These are engineering safeguards for leakage control, **not** scientifically established sufficiency thresholds.", f"- At least {criteria.min_events_per_culture} events per culture.", f"- At least {criteria.min_range_events} sample-range events before endpoint-regression consideration.", f"- At least {criteria.min_individual_weights} actual individual measurements before individual-weight-model consideration.", "- Any future evaluation must partition by `culture_id`; no rows from one culture may appear in different train, validation, or test partitions.", "", "## Assessment", ""])
    if assessment["ready"]:
        lines.append("The configured collection thresholds are met, but this report still does not train, validate, or approve a model.")
    else:
        lines.append("Training is refused because the configured independent-culture criteria are not met:")
        lines.extend(f"- {issue}" for issue in assessment["issues"])
    lines.extend(["", "## Commands", "", "```powershell", "python tools/ml/assess_multiculture_readiness.py --input-glob 'tools/data/future_observations/*.csv'", "python -m unittest tools/ml/test_validate_ml_observation_collection.py tools/ml/test_assess_multiculture_readiness.py tools/ml/test_endpoint_range_experiment.py", "```", "", "The loader validates every input with `validate_ml_observation_collection.py`, rejects RRL/literature labels and duplicate/inconsistent records, and does not alter existing datasets or artifacts.", ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Assess multi-culture PrawnHub data readiness; never trains a model.")
    parser.add_argument("--input-glob", default="tools/data/future_observations/*.csv")
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--min-cultures", type=int, default=5)
    parser.add_argument("--min-training-cultures", type=int, default=3)
    parser.add_argument("--min-validation-cultures", type=int, default=1)
    parser.add_argument("--min-test-cultures", type=int, default=1)
    parser.add_argument("--min-events-per-culture", type=int, default=3)
    parser.add_argument("--min-range-events", type=int, default=9)
    parser.add_argument("--min-individual-weights", type=int, default=30)
    args = parser.parse_args()
    paths = sorted(PROJECT_ROOT.glob(args.input_glob))
    criteria = ReadinessCriteria(args.min_cultures, args.min_training_cultures, args.min_validation_cultures, args.min_test_cultures, args.min_events_per_culture, args.min_range_events, args.min_individual_weights)
    assessment = assess_readiness(load_observation_files(paths), criteria)
    write_report(args.report, assessment, paths)
    print("Training readiness: " + ("criteria met (no training run)" if assessment["ready"] else "insufficient; training refused"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
