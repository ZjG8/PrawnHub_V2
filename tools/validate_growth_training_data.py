"""Validate prawn-growth data before any model training.

This validator deliberately blocks midpoint labels, predictions, reconstructed
records, randomized historical TDS/turbidity, and row-level random splitting.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

MIN_CULTURES = 3
MIN_ROWS_PER_CULTURE = 10
VALIDATOR_VERSION = "machine12-2026-11-15"
REQUIRED_COLUMNS = {
    "culture_id", "sampling_datetime_ph", "culture_day", "measured_weight_g",
    "target_provenance", "measurement_method", "sample_size_prawns",
}
BLOCKED_TERMS = ("midpoint", "estimate", "estimated", "prediction", "predicted", "literature", "reconstruct", "simulat", "random")
APPROVED_TARGET_PROVENANCE = {"scale_measured", "lab_measured", "measured_sample_mean"}
UNKNOWN_TERMS = ("", "unknown", "undocumented", "not documented", "n/a", "na")


@dataclass
class ValidationResult:
    dataset: Path
    rows_read: int = 0
    valid_rows: list[dict[str, str]] = field(default_factory=list)
    blocking_issues: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    feature_names: list[str] = field(default_factory=list)

    @property
    def ready(self) -> bool:
        return not self.blocking_issues


def numeric(value: str | None) -> float | None:
    try:
        number = float((value or "").strip())
        return number if math.isfinite(number) else None
    except ValueError:
        return None


def contains_blocked(value: str | None) -> bool:
    text = (value or "").lower()
    return any(term in text for term in BLOCKED_TERMS)


def parse_timestamp(value: str | None) -> datetime | None:
    text = (value or "").strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None


def timestamp_key(value: datetime) -> str:
    """Return a canonical instant so equivalent ISO timestamps cannot bypass duplicate checks."""
    if value.tzinfo is None:
        return value.isoformat()
    return value.astimezone(timezone.utc).isoformat()


def culture_partition_ids(rows: list[dict[str, str]]) -> tuple[list[str], list[str], list[str]]:
    """Create deterministic, whole-culture train/validation/test partitions."""
    cultures = sorted({row["culture_id"] for row in rows})
    if len(cultures) < MIN_CULTURES:
        raise ValueError("Need at least three cultures to create non-empty train, validation, and test partitions.")
    partitions = (cultures[:1], cultures[1:2], cultures[2:])
    if any(not partition for partition in partitions):
        raise ValueError("Culture-level split produced an empty training, validation, or test partition.")
    return partitions


def feature_columns(rows: list[dict[str, str]]) -> list[str]:
    names = ["culture_day"]
    candidates = (("temperature", "temperature_daily_mean"), ("salinity", "salinity_daily_mean"), ("tds", "tds_daily_mean"), ("turbidity", "turbidity_daily_mean"))
    for name, alternate in candidates:
        values = [row.get(name) or row.get(alternate) for row in rows]
        if any(value not in (None, "") for value in values) and all(numeric(value) is not None for value in values):
            names.append(name)
    return names


def validate_rows(rows: Iterable[dict[str, str]], fieldnames: Iterable[str], dataset: Path) -> ValidationResult:
    result = ValidationResult(dataset=dataset)
    columns = set(fieldnames)
    missing_columns = sorted(REQUIRED_COLUMNS - columns)
    if missing_columns:
        result.blocking_issues.append("Missing required columns: " + ", ".join(missing_columns) + ".")
        return result
    forbidden_columns = sorted(column for column in columns if "midpoint" in column.lower() or "prediction" in column.lower())
    if forbidden_columns:
        result.blocking_issues.append("Dataset contains forbidden midpoint/prediction columns: " + ", ".join(forbidden_columns) + ".")

    seen: set[tuple[str, str]] = set()
    for line, row in enumerate(rows, start=2):
        result.rows_read += 1
        culture_id = (row.get("culture_id") or "").strip()
        timestamp = (row.get("sampling_datetime_ph") or "").strip()
        doc = numeric(row.get("culture_day"))
        target = numeric(row.get("measured_weight_g"))
        sample_size = numeric(row.get("sample_size_prawns"))
        provenance = row.get("target_provenance") or ""
        method = row.get("measurement_method") or ""
        row_errors: list[str] = []
        measured_at = parse_timestamp(timestamp)
        if not culture_id or measured_at is None:
            row_errors.append("culture_id is required and sampling_datetime_ph must be a valid ISO-8601 timestamp")
        if doc is None or doc < 0 or doc != int(doc):
            row_errors.append("culture_day must be a non-negative whole number")
        if target is None or target <= 0:
            row_errors.append("measured_weight_g must be a positive finite value in grams")
        if sample_size is None or sample_size < 1 or sample_size != int(sample_size):
            row_errors.append("sample_size_prawns must be a positive whole number")
        normalized_provenance = provenance.strip().lower()
        if normalized_provenance not in APPROVED_TARGET_PROVENANCE:
            if contains_blocked(provenance) or normalized_provenance in UNKNOWN_TERMS:
                row_errors.append("target_provenance is blank, unknown, or a prohibited non-measured value (including midpoint, estimated, predicted, literature-derived, reconstructed, or simulated)")
            else:
                row_errors.append("target_provenance must be one of: " + ", ".join(sorted(APPROVED_TARGET_PROVENANCE)))
        if method.strip().lower() in UNKNOWN_TERMS or contains_blocked(method):
            row_errors.append("measurement_method must be documented and cannot be unknown, estimated, predicted, reconstructed, simulated, or randomized")
        start_at = parse_timestamp(row.get("culture_start_datetime_ph"))
        if row.get("culture_start_datetime_ph") not in (None, "") and start_at is None:
            row_errors.append("culture_start_datetime_ph must be a valid ISO-8601 timestamp when supplied")
        elif start_at is not None and measured_at is not None:
            expected_doc = (measured_at.date() - start_at.date()).days
            if expected_doc != doc:
                row_errors.append(f"culture_day {int(doc) if doc is not None else '?'} does not match the {expected_doc}-day difference from culture_start_datetime_ph")
        key = (culture_id, timestamp_key(measured_at)) if measured_at is not None else (culture_id, timestamp)
        if key in seen:
            row_errors.append("duplicate culture_id and sampling_datetime_ph")
        seen.add(key)
        if (row.get("sensor_values_provenance") and contains_blocked(row.get("sensor_values_provenance"))) or contains_blocked(row.get("sensor_source_classification")):
            row_errors.append("sensor provenance indicates reconstructed, simulated, or randomized values")
        # Historical randomized TDS/turbidity are never accepted. Future values need explicit verification.
        for feature, provenance_column in (("salinity", "salinity_provenance"), ("tds", "tds_provenance"), ("turbidity", "turbidity_provenance")):
            value = row.get(feature) or row.get(feature + "_daily_mean")
            if value not in (None, "") and (numeric(value) is None or (row.get(provenance_column) or "").strip().lower() != "verified_physical"):
                row_errors.append(f"{feature} requires a finite value and {provenance_column}=verified_physical")
        water = row.get("water_level") or row.get("water_level_daily_mean")
        if water not in (None, ""):
            row_errors.append("water level is excluded pending anomaly review")
        temperature = row.get("temperature") or row.get("temperature_daily_mean")
        if temperature not in (None, ""):
            temperature_time = parse_timestamp(row.get("temperature_measurement_time_ph"))
            if numeric(temperature) is None or (row.get("temperature_provenance") or "").strip().lower() != "verified_physical" or temperature_time is None:
                row_errors.append("temperature requires a finite verified_physical value and a valid ISO-8601 measurement time")
        if row_errors:
            result.blocking_issues.append(f"Row {line}: " + "; ".join(row_errors) + ".")
        else:
            clean = dict(row)
            clean["culture_day"] = str(int(doc))
            clean["measured_weight_g"] = str(target)
            result.valid_rows.append(clean)

    if not result.rows_read:
        result.blocking_issues.append("Dataset has no observations.")
    counts = Counter(row["culture_id"] for row in result.valid_rows)
    if len(counts) < MIN_CULTURES:
        result.blocking_issues.append(f"Need at least {MIN_CULTURES} independent cultures for culture-level train/validation/test splitting; found {len(counts)}.")
    underfilled = sorted(culture for culture, count in counts.items() if count < MIN_ROWS_PER_CULTURE)
    if underfilled:
        result.blocking_issues.append(f"Each culture needs at least {MIN_ROWS_PER_CULTURE} valid measured observations; underfilled cultures: " + ", ".join(underfilled) + ".")
    if not result.blocking_issues:
        result.feature_names = feature_columns(result.valid_rows)
    return result


def validate_csv(dataset: Path) -> ValidationResult:
    if not dataset.exists():
        return ValidationResult(dataset=dataset, blocking_issues=["Dataset file does not exist."])
    with dataset.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return validate_rows(reader, reader.fieldnames or [], dataset)


def write_report(result: ValidationResult, report: Path) -> None:
    report.parent.mkdir(parents=True, exist_ok=True)
    validator_digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    lines = ["# Growth Model Training Readiness Report", "", f"Validator version: `{VALIDATOR_VERSION}`", f"Validator source SHA-256: `{validator_digest}`", f"Dataset: `{result.dataset.name}`", f"Rows read: {result.rows_read}", f"Rows passing row validation: {len(result.valid_rows)}", "", "## Status", "", "**READY FOR TRAINING**" if result.ready else "**TRAINING BLOCKED**", "", "## Blocking issues", ""]
    lines.extend([f"- {issue}" for issue in result.blocking_issues] or ["- None."])
    lines += ["", "## Deterministic culture split", ""]
    if result.ready:
        train_ids, validation_ids, test_ids = culture_partition_ids(result.valid_rows)
        lines.extend([f"- Training cultures: {', '.join(train_ids)}", f"- Validation cultures: {', '.join(validation_ids)}", f"- Test cultures: {', '.join(test_ids)}"])
    else:
        lines.append("- Unavailable until all validation checks pass.")
    lines += ["", "## Data required before training", "", "- `culture_id`, `sampling_datetime_ph`, and `sample_size_prawns` for culture-level splitting and timing traceability.", "- Positive `measured_weight_g`, a non-empty documented measurement method, and one approved `target_provenance`: `scale_measured`, `lab_measured`, or `measured_sample_mean`.", "- At least three independent cultures with at least ten valid observations each.", "- For temperature: a finite verified physical value and documented measurement time. Future salinity/TDS and turbidity must likewise be verified physical records.", "", "## Allowed features", "", ", ".join(result.feature_names) if result.feature_names else "None until all blocking checks pass.", "", "## Safety rules applied", "", "- Every selected feature must be finite for every valid row; incomplete features are excluded without imputation.", "- Reconstructed, simulated, randomized, midpoint-labelled, and prediction-derived values are rejected.", "- TDS/salinity and turbidity require future `verified_physical` provenance; water level is excluded.", "- Splits are culture-level only; individual records are never randomly split across train, validation, and test.", ""]
    report.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate growth-model training data without training a model.")
    parser.add_argument("dataset", nargs="?", type=Path, default=Path("tools/data/prawnhub_growth_dataset_prepared_v1.csv"))
    parser.add_argument("--report", type=Path, default=Path("tools/data/growth_model_readiness_report.md"))
    args = parser.parse_args()
    result = validate_csv(args.dataset)
    write_report(result, args.report)
    print(f"Training {'allowed' if result.ready else 'blocked'}: {len(result.blocking_issues)} blocking issue(s).")
    print(f"Readiness report: {args.report}")
    return 0 if result.ready else 2


if __name__ == "__main__":
    raise SystemExit(main())
