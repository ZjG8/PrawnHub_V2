"""Fail-closed readiness and split tests for harvest outcome research."""
from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from farm_measurement_intake import (  # noqa: E402
    CORRECTION_FIELDS, HARVEST_FIELDS, HARVEST_LEDGER_FIELDS, MEASUREMENT_LEDGER_FIELDS,
    MODEL_READY_FIELDS, REGISTRY_FIELDS,
)
from harvest_readiness import (  # noqa: E402
    evaluate_readiness, grouped_holdout, verify_source_fingerprints,
)


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def registry() -> dict[str, str]:
    return {"culture_id": "cycle_001", "culture_start_date_ph": "2026-10-01",
            "confirmation_status": "confirmed", "confirmed_by": "operator_a",
            "confirmed_at_ph": "2026-11-20T10:00:00+08:00", "source_reference": "cycle-log"}


def harvest(kind: str = "partial") -> dict[str, str]:
    row = {field: "" for field in HARVEST_FIELDS}
    row.update({"harvest_event_id": f"harvest_{kind}_001", "culture_id": "cycle_001",
                "culture_start_date_ph": "2026-10-01", "harvest_date_ph": "2026-11-20",
                "culture_day": "50", "harvest_type": kind, "harvest_fraction": "0.25",
                "harvested_count": "10", "sample_size_prawns": "5", "reported_min_weight": "10",
                "reported_max_weight": "20", "reported_weight_unit": "g",
                "weight_target_semantics": "sample_range_endpoints",
                "weight_target_provenance": "farm_harvest_record", "source_reference": "harvest-log",
                "supplied_by": "operator_a", "verified_by": "operator_b",
                "verification_status": "verified_farm_measurement",
                "recorded_at_ph": "2026-11-20T11:00:00+08:00",
                "record_status": "verified_farm_measurement"})
    return row


class HarvestReadinessTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.paths = {"registry_path": self.root / "registry.csv",
                      "measurement_path": self.root / "measurement.csv",
                      "harvest_path": self.root / "harvest.csv",
                      "correction_path": self.root / "corrections.csv",
                      "growth_path": self.root / "growth.csv"}
        write_csv(self.paths["registry_path"], REGISTRY_FIELDS, [])
        write_csv(self.paths["measurement_path"], MEASUREMENT_LEDGER_FIELDS, [])
        write_csv(self.paths["harvest_path"], HARVEST_LEDGER_FIELDS, [])
        write_csv(self.paths["correction_path"], CORRECTION_FIELDS, [])
        write_csv(self.paths["growth_path"], MODEL_READY_FIELDS, [])

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_no_actual_harvest_outcomes_blocks_predictor_and_artifact(self):
        result = evaluate_readiness(**self.paths)
        self.assertEqual("unavailable", result["status"])
        self.assertFalse(result["prediction_ready"])
        self.assertFalse(result["artifact_provisioned"])
        self.assertIsNone(result["artifact_sha256"])
        self.assertTrue(any("No actual verified" in item for item in result["readiness_blockers"]))

    def test_grouped_holdout_never_splits_a_culture_and_needs_two_each(self):
        split = grouped_holdout([f"cycle_{index}" for index in range(6)])
        self.assertEqual(4, len(split["train_cultures"]))
        self.assertEqual(2, len(split["held_out_cultures"]))
        self.assertFalse(set(split["train_cultures"]) & set(split["held_out_cultures"]))
        with self.assertRaisesRegex(ValueError, "two independent cultures"):
            grouped_holdout(["cycle_a", "cycle_b", "cycle_c"])

    def test_duplicate_harvest_event_is_rejected(self):
        write_csv(self.paths["registry_path"], REGISTRY_FIELDS, [registry()])
        first = harvest()
        duplicate = {**first, "harvest_event_id": "harvest_partial_002"}
        write_csv(self.paths["harvest_path"], HARVEST_LEDGER_FIELDS,
                  [{**row, "min_weight_g": "10", "max_weight_g": "20", "mean_weight_g": ""}
                   for row in (first, duplicate)])
        with self.assertRaisesRegex(ValueError, "Duplicate harvest outcome"):
            evaluate_readiness(**self.paths)

    def test_partial_and_final_outcomes_are_counted_separately(self):
        write_csv(self.paths["registry_path"], REGISTRY_FIELDS, [registry()])
        records = []
        for kind in ("partial", "final"):
            row = harvest(kind)
            records.append({**row, "min_weight_g": "10", "max_weight_g": "20", "mean_weight_g": ""})
        write_csv(self.paths["harvest_path"], HARVEST_LEDGER_FIELDS, records)
        result = evaluate_readiness(**self.paths)
        self.assertEqual(2, result["harvest_outcome_count"])
        self.assertEqual(1, result["partial_harvest_outcome_count"])
        self.assertEqual(1, result["final_harvest_outcome_count"])
        self.assertFalse(result["prediction_ready"])
        self.assertTrue(any("lack verified pre-outcome growth" in item
                            for item in result["readiness_blockers"]))

    def test_growth_contract_rejects_future_or_post_harvest_fields(self):
        write_csv(self.paths["growth_path"], [*MODEL_READY_FIELDS, "harvested_at"], [])
        with self.assertRaisesRegex(ValueError, "schema mismatch"):
            evaluate_readiness(**self.paths)

    def test_unconfirmed_culture_registry_blocks_outcome_validation(self):
        row = registry()
        row["confirmation_status"] = "pending"
        write_csv(self.paths["registry_path"], REGISTRY_FIELDS, [row])
        with self.assertRaisesRegex(ValueError, "farm-confirmed"):
            evaluate_readiness(**self.paths)

    def test_source_fingerprint_mismatch_fails_closed(self):
        contract = evaluate_readiness(**self.paths)
        self.assertTrue(verify_source_fingerprints(
            contract, self.paths["growth_path"], self.paths["harvest_path"]))
        contract["growth_export_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "fingerprint mismatch"):
            verify_source_fingerprints(contract, self.paths["growth_path"], self.paths["harvest_path"])


if __name__ == "__main__":
    unittest.main()
