"""Validate future farm observations without training or altering existing datasets."""
from __future__ import annotations

import argparse
import csv
import math
import re
from datetime import datetime
from pathlib import Path

REQUIRED = {"culture_id", "sampling_event_id", "sampling_datetime_ph", "culture_day", "observation_type", "weight_unit", "weight_provenance", "verification_status"}
SENSOR_COLUMNS = ("temperature_c", "salinity_ppt", "turbidity_ntu", "water_level_cm")
CULTURE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{1,63}$")
NON_FARM_PROVENANCE_TERMS = ("rrl", "literature", "reference", "estimate", "midpoint", "predict", "synthetic", "simulat", "reconstruct", "random")


def text(row: dict[str, str], name: str) -> str:
    return (row.get(name) or "").strip()


def finite_number(row: dict[str, str], name: str, line: int, required: bool = True) -> float | None:
    raw = text(row, name)
    if not raw and not required:
        return None
    if not raw:
        raise ValueError(f"Row {line}: {name} is required.")
    try:
        value = float(raw)
    except ValueError as error:
        raise ValueError(f"Row {line}: {name} must be numeric.") from error
    if not math.isfinite(value):
        raise ValueError(f"Row {line}: {name} must be finite.")
    return value


def timestamp(row: dict[str, str], name: str, line: int, required: bool = True) -> datetime | None:
    raw = text(row, name)
    if not raw and not required:
        return None
    if not raw:
        raise ValueError(f"Row {line}: {name} is required.")
    try:
        value = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(f"Row {line}: {name} must be ISO-8601.") from error
    if value.tzinfo is None:
        raise ValueError(f"Row {line}: {name} must include an explicit timezone offset.")
    return value


def validate_rows(rows: list[dict[str, str]], fieldnames: list[str] | None = None, allow_empty_template: bool = False) -> None:
    columns = set(fieldnames or (rows[0].keys() if rows else []))
    missing = REQUIRED - columns
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))
    if not rows and allow_empty_template:
        return
    if not rows:
        raise ValueError("At least one farm observation is required.")
    seen: set[tuple[str, str, str]] = set()
    event_metadata: dict[tuple[str, str], tuple[datetime, int]] = {}
    for line, row in enumerate(rows, start=2):
        culture = text(row, "culture_id")
        event = text(row, "sampling_event_id")
        if not CULTURE_ID.fullmatch(culture):
            raise ValueError(f"Row {line}: culture_id must be 2-64 letters, digits, hyphens, or underscores.")
        if not event:
            raise ValueError(f"Row {line}: sampling_event_id is required.")
        sampled_at = timestamp(row, "sampling_datetime_ph", line)
        doc = finite_number(row, "culture_day", line)
        if doc < 0 or doc > 365 or doc != int(doc):
            raise ValueError(f"Row {line}: culture_day must be a whole number from 0 through 365.")
        kind = text(row, "observation_type")
        if kind not in {"sample_range", "individual_weight"}:
            raise ValueError(f"Row {line}: observation_type must be sample_range or individual_weight.")
        if text(row, "weight_unit") != "g":
            raise ValueError(f"Row {line}: weight_unit must be g; convert and document weights before entry.")
        provenance = text(row, "weight_provenance").lower()
        if not provenance.startswith("farm_") or any(word in provenance for word in NON_FARM_PROVENANCE_TERMS):
            raise ValueError(f"Row {line}: weight_provenance must identify an actual verified farm measurement, never RRL, literature, estimated, synthetic, simulated, or reconstructed data.")
        if text(row, "verification_status") != "verified_farm_measurement":
            raise ValueError(f"Row {line}: verification_status must be verified_farm_measurement before this file can be accepted for ML collection.")
        event_key = (culture, event)
        metadata = (sampled_at, int(doc))
        if event_key in event_metadata and event_metadata[event_key] != metadata:
            raise ValueError(f"Row {line}: sampling event has inconsistent date/time or DOC.")
        event_metadata[event_key] = metadata
        if kind == "sample_range":
            count = finite_number(row, "sample_size_prawns", line)
            low = finite_number(row, "min_weight_g", line)
            high = finite_number(row, "max_weight_g", line)
            if count < 1 or count != int(count):
                raise ValueError(f"Row {line}: sample_size_prawns must be a positive whole number.")
            if low <= 0 or high < low:
                raise ValueError(f"Row {line}: range weights must be positive and ordered.")
            if text(row, "individual_prawn_id") or text(row, "individual_weight_g"):
                raise ValueError(f"Row {line}: sample_range must not fabricate individual weights.")
            duplicate_key = (culture, event, "sample_range")
        else:
            prawn = text(row, "individual_prawn_id")
            weight = finite_number(row, "individual_weight_g", line)
            if not prawn or weight <= 0:
                raise ValueError(f"Row {line}: individual_weight requires individual_prawn_id and a positive individual_weight_g.")
            if text(row, "min_weight_g") or text(row, "max_weight_g"):
                raise ValueError(f"Row {line}: individual_weight must not also claim a range endpoint.")
            duplicate_key = (culture, event, f"individual:{prawn}")
        if duplicate_key in seen:
            raise ValueError(f"Row {line}: duplicate observation record.")
        seen.add(duplicate_key)
        sensor_values = [finite_number(row, column, line, required=False) for column in SENSOR_COLUMNS]
        if any(value is not None for value in sensor_values):
            sensor_time = timestamp(row, "sensor_timestamp_ph", line)
            if sensor_time != sampled_at or text(row, "sensor_provenance") != "farm_sensor_timestamp_matched":
                raise ValueError(f"Row {line}: sensor features require the exact sampling timestamp and farm_sensor_timestamp_matched provenance.")
        elif text(row, "sensor_timestamp_ph") or text(row, "sensor_provenance"):
            raise ValueError(f"Row {line}: sensor timestamp/provenance requires at least one sensor value.")


def validate_file(path: Path, allow_empty_template: bool = False) -> None:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        validate_rows(list(reader), reader.fieldnames, allow_empty_template)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate future PrawnHub farm ML observation records; does not train models.")
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--allow-empty-template", action="store_true", help="Accept a header-only template; do not use for a submitted observation file.")
    args = parser.parse_args()
    validate_file(args.csv_path, args.allow_empty_template)
    print("Valid farm observation collection file. No model training performed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
