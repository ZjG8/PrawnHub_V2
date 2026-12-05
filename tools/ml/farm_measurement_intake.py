"""Versioned, append-only intake for farm-verified prawn-weight observations.

This tool is a local data-quality boundary. It never reads Firebase telemetry,
derives weights from sensors, trains models, or edits the six legacy rows.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "tools" / "data"
REGISTRY_PATH = DATA_DIR / "verified_culture_registry_v1.csv"
MEASUREMENT_TEMPLATE_PATH = DATA_DIR / "farm_measurement_intake_template_v1.csv"
MEASUREMENT_LEDGER_PATH = DATA_DIR / "farm_measurement_ledger_v1.csv"
CORRECTION_TEMPLATE_PATH = DATA_DIR / "farm_measurement_correction_template_v1.csv"
CORRECTION_LEDGER_PATH = DATA_DIR / "farm_measurement_correction_ledger_v1.csv"
HARVEST_TEMPLATE_PATH = DATA_DIR / "farm_harvest_intake_template_v1.csv"
HARVEST_LEDGER_PATH = DATA_DIR / "farm_harvest_outcome_ledger_v1.csv"
MODEL_READY_PATH = DATA_DIR / "prawnhub_verified_growth_dataset_v1.csv"

REGISTRY_FIELDS = ["culture_id", "culture_start_date_ph", "confirmation_status",
                   "confirmed_by", "confirmed_at_ph", "source_reference"]
MEASUREMENT_FIELDS = [
    "sampling_event_id", "culture_id", "culture_start_date_ph", "sampling_date_ph",
    "culture_day", "sample_size_prawns", "reported_min_weight", "reported_max_weight",
    "reported_mean_weight", "reported_weight_unit", "individual_weights_reported_json", "weight_target_semantics",
    "weight_target_provenance", "source_reference", "supplied_by", "verified_by",
    "verification_status", "scale_resolution_g", "scale_id", "sampling_method",
    "operator_note", "recorded_at_ph", "supersedes_event_id", "record_status",
]
MEASUREMENT_LEDGER_FIELDS = [*MEASUREMENT_FIELDS, "min_weight_g", "max_weight_g", "mean_weight_g"]
CORRECTION_FIELDS = ["correction_id", "sampling_event_id", "field_name", "old_value",
                     "corrected_value", "reason", "source_reference", "verified_by", "recorded_at_ph"]
HARVEST_FIELDS = [
    "harvest_event_id", "culture_id", "culture_start_date_ph", "harvest_date_ph",
    "culture_day", "harvest_type", "harvest_fraction", "harvested_count",
    "harvested_biomass_kg", "sample_size_prawns", "reported_min_weight",
    "reported_max_weight", "reported_mean_weight", "reported_weight_unit",
    "individual_weights_reported_json", "weight_target_semantics", "weight_target_provenance",
    "source_reference", "supplied_by", "verified_by", "verification_status", "recorded_at_ph",
    "record_status",
]
HARVEST_LEDGER_FIELDS = [*HARVEST_FIELDS, "min_weight_g", "max_weight_g", "mean_weight_g"]
MODEL_READY_FIELDS = [
    "sampling_event_id", "culture_id", "culture_start_date_ph", "sampling_date_ph",
    "culture_day", "sample_size_prawns", "min_weight_g", "max_weight_g", "mean_weight_g",
    "weight_target_semantics", "weight_target_provenance", "source_reference", "verified_by",
]
MAX_PRAWN_WEIGHT_G = Decimal("1000")  # deliberately generous unit-error guard, not a species target
PROHIBITED_LABEL_TOKENS = ("synthetic", "simulated", "reconstructed", "estimated", "predicted", "literature", "rrl")
ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{2,127}$")


def _clean(value: object, field: str) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    if "\n" in text or "\r" in text or "\x00" in text:
        raise ValueError(f"{field} contains an invalid control character.")
    return text


def _required(row: dict[str, object], field: str) -> str:
    value = _clean(row.get(field), field)
    if not value:
        raise ValueError(f"{field} is required.")
    return value


def _identifier(row: dict[str, object], field: str) -> str:
    value = _required(row, field)
    if not ID_PATTERN.fullmatch(value):
        raise ValueError(f"{field} must be a stable 3-128 character identifier.")
    return value


def _date(value: object, field: str) -> date:
    text = _clean(value, field)
    try:
        parsed = date.fromisoformat(text)
    except ValueError as error:
        raise ValueError(f"{field} must be a real ISO YYYY-MM-DD date.") from error
    if parsed.isoformat() != text:
        raise ValueError(f"{field} must be a real ISO YYYY-MM-DD date.")
    return parsed


def _timestamp(value: object, field: str) -> str:
    text = _required({field: value}, field)
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(f"{field} must be an ISO timestamp with timezone.") from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone offset.")
    return text


def _number(value: object, field: str, minimum: Decimal, maximum: Decimal) -> Decimal:
    text = _clean(value, field)
    try:
        result = Decimal(text)
    except InvalidOperation as error:
        raise ValueError(f"{field} must be a finite number.") from error
    if not result.is_finite() or result < minimum or result > maximum:
        raise ValueError(f"{field} must be a finite value within allowed bounds.")
    return result


def _decimal_text(value: Decimal | None) -> str:
    if value is None:
        return ""
    result = format(value.normalize(), "f")
    return result.rstrip("0").rstrip(".") if "." in result else result


def _unit_factor(row: dict[str, object]) -> Decimal:
    unit = _required(row, "reported_weight_unit").lower()
    if unit == "g":
        return Decimal("1")
    if unit == "mg":
        return Decimal("0.001")
    raise ValueError("reported_weight_unit unit must be g or mg.")


def _to_grams(value: object, field: str, factor: Decimal) -> Decimal:
    try:
        raw = Decimal(_clean(value, field))
    except InvalidOperation as error:
        raise ValueError(f"{field} must be a positive finite weight.") from error
    if not raw.is_finite() or raw <= 0 or raw > Decimal("1000000000"):
        raise ValueError(f"{field} must be a positive finite weight.")
    converted = raw * factor
    if converted <= 0 or converted > MAX_PRAWN_WEIGHT_G:
        raise ValueError(f"{field} must be a positive finite physical weight after unit conversion.")
    return converted


def _validate_headers(fieldnames: list[str] | None, expected: list[str], label: str) -> None:
    if fieldnames is None or list(fieldnames) != expected:
        raise ValueError(f"{label} has missing, reordered, or unexpected input fields; use the v1 template.")


def load_csv(path: Path, expected: list[str], label: str) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        _validate_headers(reader.fieldnames, expected, label)
        return list(reader)


def validate_registry(rows: list[dict[str, object]], fieldnames: list[str] | None = REGISTRY_FIELDS) -> dict[str, dict[str, str]]:
    _validate_headers(fieldnames, REGISTRY_FIELDS, "Culture registry")
    registry: dict[str, dict[str, str]] = {}
    for row in rows:
        culture_id = _identifier(row, "culture_id")
        start = _date(_required(row, "culture_start_date_ph"), "culture_start_date_ph").isoformat()
        if _required(row, "confirmation_status") != "confirmed":
            raise ValueError(f"culture_id {culture_id} must be farm-confirmed in the registry.")
        if culture_id in registry:
            raise ValueError(f"Duplicate culture_id in confirmed culture registry: {culture_id}.")
        registry[culture_id] = {
            "culture_id": culture_id, "culture_start_date_ph": start,
            "confirmed_by": _required(row, "confirmed_by"),
            "confirmed_at_ph": _timestamp(row.get("confirmed_at_ph"), "confirmed_at_ph"),
            "source_reference": _required(row, "source_reference"),
        }
    return registry


def _validate_record_status(row: dict[str, object],
                            allowed_semantics: tuple[str, ...] = ("sample_range_endpoints",)) -> None:
    status = _required(row, "record_status")
    if status != "verified_farm_measurement":
        raise ValueError("Only record_status=verified_farm_measurement may enter the training ledger; examples are excluded.")
    provenance = _required(row, "weight_target_provenance").lower()
    if not provenance.startswith("farm_") or any(token in provenance for token in PROHIBITED_LABEL_TOKENS):
        raise ValueError("weight_target_provenance must be genuine farm measurement provenance.")
    if _required(row, "weight_target_semantics") not in allowed_semantics:
        raise ValueError("weight_target_semantics is not supported by this intake schema.")
    if _required(row, "verification_status") != "verified_farm_measurement":
        raise ValueError("verification_status must be verified_farm_measurement.")
    _required(row, "source_reference")
    _required(row, "supplied_by")
    _required(row, "verified_by")


def _normalize_measurement(row: dict[str, object], registry: dict[str, dict[str, str]]) -> dict[str, str]:
    _validate_record_status(row, ("sample_range_endpoints", "documented_mean_and_sample_range"))
    event_id = _identifier(row, "sampling_event_id")
    culture_id = _identifier(row, "culture_id")
    culture = registry.get(culture_id)
    if culture is None:
        raise ValueError(f"A confirmed culture_id is required; {culture_id} is unknown or unconfirmed.")
    start = _date(_required(row, "culture_start_date_ph"), "culture_start_date_ph")
    if start.isoformat() != culture["culture_start_date_ph"]:
        raise ValueError("culture_start_date_ph does not match the farm-confirmed culture registry.")
    sampled = _date(_required(row, "sampling_date_ph"), "sampling_date_ph")
    days = (sampled - start).days
    if days < 0:
        raise ValueError("sampling_date_ph cannot precede the confirmed culture start date.")
    try:
        reported_day = int(_required(row, "culture_day"))
    except ValueError as error:
        raise ValueError("culture_day must be a non-negative whole number.") from error
    if reported_day < 0 or str(reported_day) != _clean(row.get("culture_day"), "culture_day"):
        raise ValueError("culture_day must be a non-negative whole number.")
    if reported_day != days:
        raise ValueError(f"culture_day does not match confirmed dates: expected {days}, received {reported_day}.")
    try:
        sample_size = int(_required(row, "sample_size_prawns"))
    except ValueError as error:
        raise ValueError("sample_size_prawns must be a positive whole number.") from error
    if sample_size < 1 or str(sample_size) != _clean(row.get("sample_size_prawns"), "sample_size_prawns"):
        raise ValueError("sample_size_prawns must be a positive whole number.")
    factor = _unit_factor(row)
    minimum = _to_grams(row.get("reported_min_weight"), "reported_min_weight", factor)
    maximum = _to_grams(row.get("reported_max_weight"), "reported_max_weight", factor)
    if minimum > maximum:
        raise ValueError("min_weight_g must not exceed max_weight_g.")
    individual_text = _clean(row.get("individual_weights_reported_json"), "individual_weights_reported_json")
    mean: Decimal | None = None
    if individual_text:
        try:
            individual_values = json.loads(individual_text, parse_float=Decimal, parse_int=Decimal)
        except (json.JSONDecodeError, TypeError) as error:
            raise ValueError("individual_weights_reported_json must be a JSON list of actual weights.") from error
        if (not isinstance(individual_values, list) or len(individual_values) != sample_size
                or any(isinstance(item, bool) or not isinstance(item, Decimal) for item in individual_values)):
            raise ValueError("individual weights must be supplied for every sampled prawn and match sample_size_prawns.")
        converted = [_to_grams(item, "individual weight", factor) for item in individual_values]
        if min(converted) != minimum or max(converted) != maximum:
            raise ValueError("reported range endpoints must match the supplied individual measurements.")
        mean = sum(converted, Decimal("0")) / Decimal(sample_size)
    reported_mean = _clean(row.get("reported_mean_weight"), "reported_mean_weight")
    if reported_mean:
        supplied_mean = _to_grams(reported_mean, "reported_mean_weight", factor)
        if mean is not None and supplied_mean != mean:
            raise ValueError("reported_mean_weight must match the mean calculated from individual measurements.")
        if mean is None and _required(row, "weight_target_semantics") != "documented_mean_and_sample_range":
            raise ValueError("A mean without individual weights requires documented_mean_and_sample_range semantics.")
        mean = supplied_mean
    scale_resolution = _clean(row.get("scale_resolution_g"), "scale_resolution_g")
    if scale_resolution:
        _number(scale_resolution, "scale_resolution_g", Decimal("0"), Decimal("100"))
    recorded_at = _timestamp(row.get("recorded_at_ph"), "recorded_at_ph")
    normalized = {field: _clean(row.get(field), field) for field in MEASUREMENT_FIELDS}
    normalized.update({
        "sampling_event_id": event_id, "culture_id": culture_id,
        "culture_start_date_ph": start.isoformat(), "sampling_date_ph": sampled.isoformat(),
        "culture_day": str(days), "sample_size_prawns": str(sample_size),
        "reported_weight_unit": _required(row, "reported_weight_unit").lower(),
        "recorded_at_ph": recorded_at,
        "min_weight_g": _decimal_text(minimum), "max_weight_g": _decimal_text(maximum),
        "mean_weight_g": _decimal_text(mean),
    })
    normalized["supersedes_event_id"] = _clean(row.get("supersedes_event_id"), "supersedes_event_id")
    return normalized


def validate_measurement_rows(rows: list[dict[str, object]], fieldnames: list[str] | None,
                              registry_rows: list[dict[str, object]],
                              existing_rows: list[dict[str, object]] | None = None) -> list[dict[str, str]]:
    _validate_headers(fieldnames, MEASUREMENT_FIELDS, "Measurement intake")
    registry = validate_registry(registry_rows)
    existing = list(existing_rows or [])
    parsed = [_normalize_measurement(row, registry) for row in rows]
    all_rows = [*existing, *parsed]
    by_id: dict[str, dict[str, object]] = {}
    superseded: set[str] = set()
    for event in all_rows:
        event_id = _identifier(event, "sampling_event_id")
        if event_id in by_id:
            raise ValueError(f"duplicate sampling_event_id: {event_id}.")
        by_id[event_id] = event
        prior_id = _clean(event.get("supersedes_event_id"), "supersedes_event_id")
        if prior_id:
            if prior_id == event_id or prior_id not in by_id and prior_id not in {str(item.get("sampling_event_id")) for item in all_rows}:
                raise ValueError("supersedes_event_id must reference an existing accepted event.")
            superseded.add(prior_id)
    for event in all_rows:
        prior_id = _clean(event.get("supersedes_event_id"), "supersedes_event_id")
        if prior_id and str(by_id[prior_id].get("culture_id")) != str(event.get("culture_id")):
            raise ValueError("A superseding event must retain the same confirmed culture_id.")
    active_keys: set[tuple[str, str]] = set()
    for event in all_rows:
        if str(event.get("sampling_event_id")) in superseded:
            continue
        key = (str(event.get("culture_id")), str(event.get("sampling_date_ph")))
        if key in active_keys:
            raise ValueError("duplicate culture/date event; one verified sample-range event per culture and date is allowed.")
        active_keys.add(key)
    return parsed


def _read_csv(path: Path, fields: list[str], label: str) -> list[dict[str, str]]:
    return load_csv(path, fields, label)


def _append_rows(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="raise", lineterminator="\n")
        writer.writerows(rows)
        handle.flush()


def append_measurements(candidate_path: Path, ledger_path: Path = MEASUREMENT_LEDGER_PATH,
                        registry_path: Path = REGISTRY_PATH) -> list[dict[str, str]]:
    fields = MEASUREMENT_FIELDS
    candidate_rows = _read_csv(candidate_path, fields, "Measurement intake")
    existing = _read_csv(ledger_path, MEASUREMENT_LEDGER_FIELDS, "Measurement ledger")
    registry = _read_csv(registry_path, REGISTRY_FIELDS, "Culture registry")
    normalized = validate_measurement_rows(candidate_rows, fields, registry, existing)
    _append_rows(ledger_path, MEASUREMENT_LEDGER_FIELDS, normalized)
    return normalized


def validate_correction_rows(rows: list[dict[str, object]], fieldnames: list[str] | None,
                             ledger_rows: list[dict[str, object]],
                             prior_corrections: list[dict[str, object]] | None = None) -> list[dict[str, str]]:
    _validate_headers(fieldnames, CORRECTION_FIELDS, "Correction intake")
    events = {str(row.get("sampling_event_id")): row for row in ledger_rows}
    existing = list(prior_corrections or [])
    used_ids = {str(item.get("correction_id")) for item in existing}
    result = []
    allowed_fields = {"min_weight_g", "max_weight_g", "sample_size_prawns"}
    latest: dict[tuple[str, str], str] = {}
    for item in existing:
        latest[(str(item.get("sampling_event_id")), str(item.get("field_name")))] = str(item.get("corrected_value"))
    for row in rows:
        correction_id = _identifier(row, "correction_id")
        event_id = _identifier(row, "sampling_event_id")
        if correction_id in used_ids:
            raise ValueError(f"duplicate correction_id: {correction_id}.")
        event = events.get(event_id)
        if event is None:
            raise ValueError("correction sampling_event_id must exist in the append-only measurement ledger.")
        field = _required(row, "field_name")
        if field not in allowed_fields:
            raise ValueError("field_name is not an auditable measurement value.")
        old_value = _required(row, "old_value")
        expected_old = latest.get((event_id, field), str(event.get(field, "")))
        if old_value != expected_old:
            raise ValueError("old_value must match the last accepted value; original ledger rows are immutable.")
        correction_max = Decimal("1000000") if field == "sample_size_prawns" else MAX_PRAWN_WEIGHT_G
        corrected = _number(row.get("corrected_value"), "corrected_value", Decimal("0"), correction_max)
        if field == "sample_size_prawns" and (corrected != corrected.to_integral_value() or corrected < 1):
            raise ValueError("corrected_value for sample_size_prawns must be a positive whole number.")
        if field in {"min_weight_g", "max_weight_g"} and corrected <= 0:
            raise ValueError("corrected weight values must be positive.")
        current_low = Decimal(latest.get((event_id, "min_weight_g"), str(event["min_weight_g"])))
        current_high = Decimal(latest.get((event_id, "max_weight_g"), str(event["max_weight_g"])))
        candidate_low = corrected if field == "min_weight_g" else current_low
        candidate_high = corrected if field == "max_weight_g" else current_high
        if candidate_low > candidate_high:
            raise ValueError("correction would reverse the minimum/maximum weight order.")
        normalized = {key: _required(row, key) for key in CORRECTION_FIELDS}
        _required(row, "reason")
        _timestamp(row.get("recorded_at_ph"), "recorded_at_ph")
        if not _required(row, "source_reference") or not _required(row, "verified_by"):
            raise ValueError("Correction provenance and verifier are required.")
        normalized["corrected_value"] = _decimal_text(corrected)
        result.append(normalized)
        latest[(event_id, field)] = normalized["corrected_value"]
        used_ids.add(correction_id)
    return result


def append_corrections(candidate_path: Path, ledger_path: Path = CORRECTION_LEDGER_PATH,
                       measurement_ledger_path: Path = MEASUREMENT_LEDGER_PATH) -> list[dict[str, str]]:
    candidate = _read_csv(candidate_path, CORRECTION_FIELDS, "Correction intake")
    existing = _read_csv(ledger_path, CORRECTION_FIELDS, "Correction ledger")
    measurements = _read_csv(measurement_ledger_path, MEASUREMENT_LEDGER_FIELDS, "Measurement ledger")
    normalized = validate_correction_rows(candidate, CORRECTION_FIELDS, measurements, existing)
    _append_rows(ledger_path, CORRECTION_FIELDS, normalized)
    return normalized


def deterministic_model_export(ledger_rows: list[dict[str, object]],
                               correction_rows: list[dict[str, object]] | None = None) -> list[dict[str, str]]:
    corrections = list(correction_rows or [])
    corrected_ids = {str(row.get("sampling_event_id")) for row in corrections}
    superseded_ids = {str(row.get("supersedes_event_id")) for row in ledger_rows
                      if _clean(row.get("supersedes_event_id"), "supersedes_event_id")}
    active = [row for row in ledger_rows
              if str(row.get("sampling_event_id")) not in corrected_ids | superseded_ids
              and str(row.get("record_status")) == "verified_farm_measurement"]
    result = [{field: str(row.get(field, "")) for field in MODEL_READY_FIELDS} for row in active]
    result.sort(key=lambda row: (row["culture_id"], row["sampling_date_ph"], row["sampling_event_id"]))
    keys: set[tuple[str, str]] = set()
    for row in result:
        key = (row["culture_id"], row["sampling_date_ph"])
        if key in keys:
            raise ValueError("model-ready export contains duplicate culture/date events.")
        keys.add(key)
    return result


def validate_harvest_rows(rows: list[dict[str, object]], fieldnames: list[str] | None,
                          registry_rows: list[dict[str, object]]) -> list[dict[str, str]]:
    _validate_headers(fieldnames, HARVEST_FIELDS, "Harvest outcome intake")
    registry = validate_registry(registry_rows)
    result = []
    event_ids: set[str] = set()
    for row in rows:
        if all(not _clean(value, "harvest field") for value in row.values()):
            raise ValueError("A verified actual harvest outcome is required; blank templates are not records.")
        event_id = _identifier(row, "harvest_event_id")
        if event_id in event_ids:
            raise ValueError(f"duplicate harvest_event_id: {event_id}.")
        event_ids.add(event_id)
        _validate_record_status({**row, "sampling_event_id": event_id}, (
            "sample_range_endpoints", "documented_measured_mean_and_sample_range",
            "actual_individual_weight_distribution",
        ))
        culture_id = _identifier(row, "culture_id")
        culture = registry.get(culture_id)
        if culture is None:
            raise ValueError("A confirmed culture_id is required for a verified actual harvest outcome.")
        start = _date(row.get("culture_start_date_ph"), "culture_start_date_ph")
        harvested = _date(row.get("harvest_date_ph"), "harvest_date_ph")
        if start.isoformat() != culture["culture_start_date_ph"] or harvested < start:
            raise ValueError("Harvest dates must agree with the confirmed culture start date.")
        day_text = _required(row, "culture_day")
        try:
            culture_day = int(day_text)
        except ValueError as error:
            raise ValueError("culture_day must be a non-negative whole number.") from error
        if culture_day < 0 or str(culture_day) != day_text or culture_day != (harvested - start).days:
            raise ValueError("Harvest culture_day does not match confirmed dates.")
        if _required(row, "harvest_type") not in {"partial", "final"}:
            raise ValueError("harvest_type must be partial or final.")
        portion = _clean(row.get("harvest_fraction"), "harvest_fraction")
        count = _clean(row.get("harvested_count"), "harvested_count")
        biomass = _clean(row.get("harvested_biomass_kg"), "harvested_biomass_kg")
        if not (portion or count or biomass):
            raise ValueError("A verified actual harvest outcome must include fraction, count, or biomass.")
        if portion and not Decimal("0") < _number(portion, "harvest_fraction", Decimal("0"), Decimal("1")) <= Decimal("1"):
            raise ValueError("harvest_fraction must be greater than 0 and at most 1.")
        for name, value in (("harvested_count", count), ("sample_size_prawns", _required(row, "sample_size_prawns"))):
            try:
                parsed_count = int(value)
            except ValueError as error:
                raise ValueError(f"{name} must be a positive whole number.") from error
            if parsed_count < 1 or str(parsed_count) != value:
                raise ValueError(f"{name} must be a positive whole number.")
        if biomass:
            _number(biomass, "harvested_biomass_kg", Decimal("0"), Decimal("1000000"))
        factor = _unit_factor(row)
        minimum = _to_grams(row.get("reported_min_weight"), "reported_min_weight", factor)
        maximum = _to_grams(row.get("reported_max_weight"), "reported_max_weight", factor)
        if minimum > maximum:
            raise ValueError("min_weight_g must not exceed max_weight_g.")
        sample = _normalize_harvest_individuals(row, factor, minimum, maximum)
        normalized = {field: _clean(row.get(field), field) for field in HARVEST_FIELDS}
        normalized.update({"culture_day": str(culture_day), "min_weight_g": _decimal_text(minimum),
                           "max_weight_g": _decimal_text(maximum), "mean_weight_g": sample or ""})
        result.append(normalized)
    return result


def _normalize_harvest_individuals(row: dict[str, object], factor: Decimal,
                                   minimum: Decimal, maximum: Decimal) -> str:
    text = _clean(row.get("individual_weights_reported_json"), "individual_weights_reported_json")
    sample_size = int(_required(row, "sample_size_prawns"))
    mean_text = _clean(row.get("reported_mean_weight"), "reported_mean_weight")
    mean: Decimal | None = None
    if text:
        try:
            values = json.loads(text, parse_float=Decimal, parse_int=Decimal)
        except json.JSONDecodeError as error:
            raise ValueError("individual_weights_reported_json must be a JSON list of actual weights.") from error
        if not isinstance(values, list) or len(values) != sample_size or any(isinstance(v, bool) or not isinstance(v, Decimal) for v in values):
            raise ValueError("Harvest individual weights must be actual complete sample measurements.")
        converted = [_to_grams(value, "individual weight", factor) for value in values]
        if min(converted) != minimum or max(converted) != maximum:
            raise ValueError("Harvest range must agree with individual measurements.")
        mean = sum(converted, Decimal("0")) / Decimal(sample_size)
    if mean_text:
        reported_mean = _to_grams(mean_text, "reported_mean_weight", factor)
        if mean is not None and mean != reported_mean:
            raise ValueError("reported mean must match the supplied individual measurements.")
        if mean is None and _required(row, "weight_target_semantics") != "documented_measured_mean_and_sample_range":
            raise ValueError("A reported mean without individual records requires documented measured-mean semantics.")
        mean = reported_mean
    return _decimal_text(mean)


def _write_header_once(path: Path, fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return
    with path.open("x", newline="", encoding="utf-8") as handle:
        csv.writer(handle, lineterminator="\n").writerow(fields)


def initialize_templates() -> list[Path]:
    files = [
        (REGISTRY_PATH, REGISTRY_FIELDS), (MEASUREMENT_TEMPLATE_PATH, MEASUREMENT_FIELDS),
        (MEASUREMENT_LEDGER_PATH, MEASUREMENT_LEDGER_FIELDS),
        (CORRECTION_TEMPLATE_PATH, CORRECTION_FIELDS), (CORRECTION_LEDGER_PATH, CORRECTION_FIELDS),
        (HARVEST_TEMPLATE_PATH, HARVEST_FIELDS), (HARVEST_LEDGER_PATH, HARVEST_LEDGER_FIELDS),
        (MODEL_READY_PATH, MODEL_READY_FIELDS),
    ]
    for path, fields in files:
        _write_header_once(path, fields)
    return [path for path, _ in files]


def export_model_ready(output_path: Path = MODEL_READY_PATH,
                       ledger_path: Path = MEASUREMENT_LEDGER_PATH,
                       correction_path: Path = CORRECTION_LEDGER_PATH,
                       registry_path: Path = REGISTRY_PATH) -> list[dict[str, str]]:
    ledger = _read_csv(ledger_path, MEASUREMENT_LEDGER_FIELDS, "Measurement ledger")
    corrections = _read_csv(correction_path, CORRECTION_FIELDS, "Correction ledger")
    registry = _read_csv(registry_path, REGISTRY_FIELDS, "Culture registry")
    validated = validate_measurement_rows(
        [{field: row[field] for field in MEASUREMENT_FIELDS} for row in ledger],
        MEASUREMENT_FIELDS, registry,
    )
    for original, normalized in zip(ledger, validated, strict=True):
        for field in ("min_weight_g", "max_weight_g", "mean_weight_g"):
            if original[field] != normalized[field]:
                raise ValueError(f"Measurement ledger normalized field {field} failed revalidation.")
    validated_corrections = validate_correction_rows(
        corrections, CORRECTION_FIELDS, ledger,
    )
    # A correction log is an append-only chain. Validate its prior values too,
    # not merely each row's syntax, before it can suppress a source event.
    latest: dict[tuple[str, str], str] = {}
    for correction in validated_corrections:
        key = (correction["sampling_event_id"], correction["field_name"])
        if key in latest and correction["old_value"] != latest[key]:
            raise ValueError("Correction audit chain has a broken old_value link.")
        latest[key] = correction["corrected_value"]
    rows = deterministic_model_export(ledger, validated_corrections)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=MODEL_READY_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Append-only, verified farm weight and harvest intake; never trains a model.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("init", help="Create header-only registry, intake, ledger, and export files without overwriting existing files.")
    validate = subparsers.add_parser("validate", help="Validate a measurement intake CSV without writing it.")
    validate.add_argument("candidate", type=Path)
    append = subparsers.add_parser("append", help="Validate and append a measurement intake CSV to the raw ledger.")
    append.add_argument("candidate", type=Path)
    correct = subparsers.add_parser("append-corrections", help="Append auditable correction records; never mutate measurements.")
    correct.add_argument("candidate", type=Path)
    harvest = subparsers.add_parser("append-harvest", help="Append only verified actual harvest outcomes.")
    harvest.add_argument("candidate", type=Path)
    subparsers.add_parser("export", help="Regenerate the deterministic model-ready dataset from active verified ledger events.")
    args = parser.parse_args()
    if args.command == "init":
        for path in initialize_templates():
            print(path.relative_to(PROJECT_ROOT))
        return 0
    if args.command in {"validate", "append"}:
        candidate = _read_csv(args.candidate, MEASUREMENT_FIELDS, "Measurement intake")
        registry = _read_csv(REGISTRY_PATH, REGISTRY_FIELDS, "Culture registry")
        existing = _read_csv(MEASUREMENT_LEDGER_PATH, MEASUREMENT_LEDGER_FIELDS, "Measurement ledger")
        normalized = validate_measurement_rows(candidate, MEASUREMENT_FIELDS, registry, existing)
        if args.command == "append":
            _append_rows(MEASUREMENT_LEDGER_PATH, MEASUREMENT_LEDGER_FIELDS, normalized)
        print(f"Validated {len(normalized)} verified measurement event(s); no weights were inferred.")
        return 0
    if args.command == "append-corrections":
        normalized = append_corrections(args.candidate)
        print(f"Appended {len(normalized)} correction audit record(s); prior ledger values were not changed.")
        return 0
    if args.command == "append-harvest":
        candidate = _read_csv(args.candidate, HARVEST_FIELDS, "Harvest outcome intake")
        registry = _read_csv(REGISTRY_PATH, REGISTRY_FIELDS, "Culture registry")
        existing = _read_csv(HARVEST_LEDGER_PATH, HARVEST_LEDGER_FIELDS, "Harvest ledger")
        normalized = validate_harvest_rows(candidate, HARVEST_FIELDS, registry)
        old_ids = {row["harvest_event_id"] for row in existing}
        if any(row["harvest_event_id"] in old_ids for row in normalized):
            raise ValueError("duplicate harvest_event_id; harvest ledger is append-only.")
        old_keys = {(row["culture_id"], row["harvest_date_ph"]) for row in existing}
        new_keys = [(row["culture_id"], row["harvest_date_ph"]) for row in normalized]
        if len(new_keys) != len(set(new_keys)) or any(key in old_keys for key in new_keys):
            raise ValueError("duplicate actual harvest event for this culture/date.")
        _append_rows(HARVEST_LEDGER_PATH, HARVEST_LEDGER_FIELDS, normalized)
        print(f"Appended {len(normalized)} verified actual harvest outcome(s).")
        return 0
    rows = export_model_ready()
    print(f"Exported {len(rows)} active verified event(s) to {MODEL_READY_PATH.relative_to(PROJECT_ROOT)}.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as error:
        print(f"Intake failed safely: {error}", file=sys.stderr)
        raise SystemExit(2)
