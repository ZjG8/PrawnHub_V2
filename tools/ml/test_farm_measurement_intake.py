"""Tests for the append-only verified farm-measurement intake contract."""
from __future__ import annotations

import csv
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from farm_measurement_intake import (  # noqa: E402
    CORRECTION_FIELDS,
    HARVEST_FIELDS,
    MEASUREMENT_FIELDS,
    REGISTRY_FIELDS,
    append_corrections,
    append_measurements,
    deterministic_model_export,
    validate_harvest_rows,
    validate_measurement_rows,
)


def registry_row(culture: str = "cycle_2026_a") -> dict[str, str]:
    return {
        "culture_id": culture,
        "culture_start_date_ph": "2026-10-01",
        "confirmation_status": "confirmed",
        "confirmed_by": "farm_operator",
        "confirmed_at_ph": "2026-11-20T08:00:00+08:00",
        "source_reference": "farm-cycle-log-2026-a",
    }


def measurement_row(**updates: str) -> dict[str, str]:
    row = {key: "" for key in MEASUREMENT_FIELDS}
    row.update({
        "sampling_event_id": "event_20261120_01",
        "culture_id": "cycle_2026_a",
        "culture_start_date_ph": "2026-10-01",
        "sampling_date_ph": "2026-11-20",
        "culture_day": "50",
        "sample_size_prawns": "5",
        "reported_min_weight": "150",
        "reported_max_weight": "250",
        "reported_mean_weight": "",
        "reported_weight_unit": "mg",
        "weight_target_semantics": "sample_range_endpoints",
        "weight_target_provenance": "farm_manual_scale_measurement",
        "source_reference": "paper-log-page-12",
        "supplied_by": "operator_a",
        "verified_by": "operator_b",
        "verification_status": "verified_farm_measurement",
        "scale_resolution_g": "0.001",
        "scale_id": "scale_03",
        "sampling_method": "random representative net sample",
        "operator_note": "Actual sample count recorded.",
        "recorded_at_ph": "2026-11-20T10:30:00+08:00",
        "supersedes_event_id": "",
        "record_status": "verified_farm_measurement",
    })
    row.update(updates)
    return row


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


class FarmMeasurementIntakeTest(unittest.TestCase):
    def test_valid_range_only_event_preserves_semantics_and_original_units(self):
        normalized = validate_measurement_rows(
            [measurement_row()], MEASUREMENT_FIELDS, [registry_row()])

        self.assertEqual(1, len(normalized))
        event = normalized[0]
        self.assertEqual("sample_range_endpoints", event["weight_target_semantics"])
        self.assertEqual("150", event["reported_min_weight"])
        self.assertEqual("mg", event["reported_weight_unit"])
        self.assertEqual("0.15", event["min_weight_g"])
        self.assertEqual("0.25", event["max_weight_g"])
        self.assertEqual("", event["mean_weight_g"])

    def test_individual_weights_must_be_real_complete_and_mean_is_computed_only_from_them(self):
        event = measurement_row(individual_weights_reported_json="[150,200,250,175,225]")
        normalized = validate_measurement_rows([event], MEASUREMENT_FIELDS, [registry_row()])[0]
        self.assertEqual("0.2", normalized["mean_weight_g"])
        self.assertEqual("[150,200,250,175,225]", normalized["individual_weights_reported_json"])
        event["individual_weights_reported_json"] = "[150,200]"
        with self.assertRaisesRegex(ValueError, "sample_size_prawns"):
            validate_measurement_rows([event], MEASUREMENT_FIELDS, [registry_row()])

    def test_documented_mean_requires_explicit_semantics_and_is_not_inferred(self):
        row = measurement_row(reported_mean_weight="200")
        with self.assertRaisesRegex(ValueError, "documented_mean_and_sample_range"):
            validate_measurement_rows([row], MEASUREMENT_FIELDS, [registry_row()])
        row["weight_target_semantics"] = "documented_mean_and_sample_range"
        normalized = validate_measurement_rows([row], MEASUREMENT_FIELDS, [registry_row()])[0]
        self.assertEqual("0.2", normalized["mean_weight_g"])
        self.assertEqual("200", normalized["reported_mean_weight"])

    def test_requires_confirmed_culture_and_date_doc_consistency(self):
        with self.assertRaisesRegex(ValueError, "confirmed culture_id"):
            validate_measurement_rows([measurement_row()], MEASUREMENT_FIELDS, [])
        unconfirmed = registry_row()
        unconfirmed["confirmation_status"] = "pending"
        with self.assertRaisesRegex(ValueError, "farm-confirmed"):
            validate_measurement_rows([measurement_row()], MEASUREMENT_FIELDS, [unconfirmed])
        with self.assertRaisesRegex(ValueError, "culture_day does not match"):
            validate_measurement_rows([measurement_row(culture_day="49")], MEASUREMENT_FIELDS, [registry_row()])
        with self.assertRaisesRegex(ValueError, "does not match the farm-confirmed"):
            validate_measurement_rows([measurement_row(culture_start_date_ph="2026-10-02")], MEASUREMENT_FIELDS, [registry_row()])

    def test_validates_size_order_units_dates_and_provenance(self):
        bad_values = (
            (measurement_row(sample_size_prawns="0"), "positive whole number"),
            (measurement_row(sample_size_prawns="2.5"), "positive whole number"),
            (measurement_row(reported_min_weight="300"), "min_weight_g must not exceed"),
            (measurement_row(reported_min_weight="0"), "positive finite"),
            (measurement_row(reported_min_weight="-1"), "positive finite"),
            (measurement_row(reported_min_weight="NaN"), "positive finite"),
            (measurement_row(reported_min_weight="Infinity"), "positive finite"),
            (measurement_row(reported_weight_unit="lb"), "unit must be g or mg"),
            (measurement_row(sampling_date_ph="2026-02-30"), "ISO YYYY-MM-DD"),
            (measurement_row(weight_target_provenance="estimated_range"), "farm measurement provenance"),
            (measurement_row(record_status="example"), "verified_farm_measurement"),
        )
        for row, message in bad_values:
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, message):
                validate_measurement_rows([row], MEASUREMENT_FIELDS, [registry_row()])

    def test_rejects_duplicate_event_ids_duplicate_events_and_unknown_fields(self):
        first = measurement_row()
        duplicate_id = measurement_row(sampling_date_ph="2026-11-21", culture_day="51")
        with self.assertRaisesRegex(ValueError, "duplicate sampling_event_id"):
            validate_measurement_rows([first, duplicate_id], MEASUREMENT_FIELDS, [registry_row()])
        duplicate_event = measurement_row(sampling_event_id="event_other")
        with self.assertRaisesRegex(ValueError, "duplicate culture/date event"):
            validate_measurement_rows([first, duplicate_event], MEASUREMENT_FIELDS, [registry_row()])
        with self.assertRaisesRegex(ValueError, "unexpected input fields"):
            validate_measurement_rows([first], [*MEASUREMENT_FIELDS, "temperature_c"], [registry_row()])

    def test_append_only_ledger_export_is_deterministic_and_examples_never_train(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            registry_path = root / "registry.csv"
            ledger_path = root / "ledger.csv"
            candidate_path = root / "candidate.csv"
            write_csv(registry_path, REGISTRY_FIELDS, [registry_row()])
            write_csv(ledger_path, [*MEASUREMENT_FIELDS, "min_weight_g", "max_weight_g", "mean_weight_g"], [])
            write_csv(candidate_path, MEASUREMENT_FIELDS, [measurement_row()])
            append_measurements(candidate_path, ledger_path, registry_path)
            original = ledger_path.read_bytes()
            with self.assertRaisesRegex(ValueError, "duplicate sampling_event_id"):
                append_measurements(candidate_path, ledger_path, registry_path)
            self.assertEqual(original, ledger_path.read_bytes())
            with ledger_path.open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            first = deterministic_model_export(rows)
            second = deterministic_model_export(list(reversed(rows)))
            self.assertEqual(first, second)
            self.assertEqual(1, len(first))
            self.assertNotIn("temperature_c", first[0])
            example = measurement_row(record_status="example")
            with self.assertRaisesRegex(ValueError, "verified_farm_measurement"):
                validate_measurement_rows([example], MEASUREMENT_FIELDS, [registry_row()])

    def test_corrections_are_separate_audit_records_and_exclude_uncorrected_event_from_training(self):
        event = validate_measurement_rows([measurement_row()], MEASUREMENT_FIELDS, [registry_row()])[0]
        correction = {
            "correction_id": "correction_001", "sampling_event_id": event["sampling_event_id"],
            "field_name": "min_weight_g", "old_value": "0.15", "corrected_value": "0.14",
            "reason": "Scale transcription checked against source slip.",
            "source_reference": "paper-log-page-12", "verified_by": "operator_b",
            "recorded_at_ph": "2026-11-21T09:00:00+08:00",
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ledger = root / "ledger.csv"
            correction_file = root / "corrections.csv"
            write_csv(ledger, [*MEASUREMENT_FIELDS, "min_weight_g", "max_weight_g", "mean_weight_g"], [event])
            write_csv(correction_file, CORRECTION_FIELDS, [])
            write_csv(root / "correction_candidate.csv", CORRECTION_FIELDS, [correction])
            append_corrections(root / "correction_candidate.csv", correction_file, ledger)
            with correction_file.open(encoding="utf-8") as handle:
                self.assertEqual(1, len(list(csv.DictReader(handle))))
            self.assertEqual([], deterministic_model_export([event], [correction]))
            self.assertEqual("0.15", event["min_weight_g"], "correction must not mutate accepted history")

    def test_harvest_schema_requires_real_verified_outcome_and_keeps_template_empty(self):
        row = {field: "" for field in HARVEST_FIELDS}
        self.assertEqual([], validate_harvest_rows([], HARVEST_FIELDS, [registry_row()]))
        with self.assertRaisesRegex(ValueError, "verified actual harvest outcome"):
            validate_harvest_rows([row], HARVEST_FIELDS, [registry_row()])

    def test_valid_actual_partial_harvest_is_separate_and_checks_dates_and_measurements(self):
        row = {field: "" for field in HARVEST_FIELDS}
        row.update({
            "harvest_event_id": "harvest_20261120_01", "culture_id": "cycle_2026_a",
            "culture_start_date_ph": "2026-10-01", "harvest_date_ph": "2026-11-20",
            "culture_day": "50", "harvest_type": "partial", "harvest_fraction": "0.25",
            "harvested_count": "100", "harvested_biomass_kg": "12.5", "sample_size_prawns": "5",
            "reported_min_weight": "150", "reported_max_weight": "250", "reported_mean_weight": "200",
            "reported_weight_unit": "mg", "weight_target_semantics": "documented_measured_mean_and_sample_range",
            "weight_target_provenance": "farm_harvest_measurement", "source_reference": "farm-harvest-log-1",
            "supplied_by": "operator_a", "verified_by": "operator_b",
            "verification_status": "verified_farm_measurement", "recorded_at_ph": "2026-11-20T11:00:00+08:00",
            "record_status": "verified_farm_measurement",
        })
        normalized = validate_harvest_rows([row], HARVEST_FIELDS, [registry_row()])[0]
        self.assertEqual("0.15", normalized["min_weight_g"])
        self.assertEqual("0.2", normalized["mean_weight_g"])

        row["harvest_date_ph"] = "2026-11-19"
        with self.assertRaisesRegex(ValueError, "culture_day does not match"):
            validate_harvest_rows([row], HARVEST_FIELDS, [registry_row()])

    def test_ledger_rejects_synthetic_provenance_and_harvest_semantics_typos(self):
        with self.assertRaisesRegex(ValueError, "farm measurement provenance"):
            validate_measurement_rows(
                [measurement_row(weight_target_provenance="farm_synthetic_example")],
                MEASUREMENT_FIELDS, [registry_row()])
        row = {field: "" for field in HARVEST_FIELDS}
        row.update({
            "harvest_event_id": "harvest_20261120_01", "culture_id": "cycle_2026_a",
            "culture_start_date_ph": "2026-10-01", "harvest_date_ph": "2026-11-20",
            "culture_day": "50", "harvest_type": "final", "harvested_count": "100",
            "sample_size_prawns": "5", "reported_min_weight": "150", "reported_max_weight": "250",
            "reported_weight_unit": "mg", "weight_target_semantics": "sample_range_endpoints",
            "weight_target_provenance": "farm_harvest_measurement", "source_reference": "log-1",
            "supplied_by": "operator_a", "verified_by": "operator_b",
            "verification_status": "verified_farm_measurement", "recorded_at_ph": "2026-11-20T11:00:00+08:00",
            "record_status": "verified_farm_measurement",
        })
        validate_harvest_rows([row], HARVEST_FIELDS, [registry_row()])

    def test_original_six_rows_and_fingerprint_are_unchanged(self):
        root = Path(__file__).resolve().parents[2]
        source = root / "tools/data/prawnhub_ml_training_dataset.csv"
        with source.open(newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(6, len(rows))
        self.assertEqual(["0", "7", "14", "21", "30", "45"], [row["culture_day"] for row in rows])
        self.assertEqual("48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3",
                         hashlib.sha256(source.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
