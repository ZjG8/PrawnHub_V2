"""Safety and behavior tests for the separately versioned continuous curve experiment."""
from __future__ import annotations

import sys
import unittest
import hashlib
import json
import csv
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from continuous_growth_experiment import (  # noqa: E402
    GrowthObservation,
    compare_candidate_curves,
    estimate_harvest_crossing,
    fit_candidate_curves,
    predict_growth,
    predict_request,
    read_legacy_observations,
    read_verified_observations,
)


class ContinuousGrowthExperimentTest(unittest.TestCase):
    def test_fits_logistic_and_gompertz_on_synthetic_curve_for_math_validation_only(self):
        docs = np.array([0, 20, 40, 60, 80, 100], dtype=float)
        logistic = 20.0 / (1.0 + np.exp(-0.06 * (docs - 50.0)))
        rows = [GrowthObservation(f"cycle_{cycle}", int(doc), float(value * .9 * (1 + cycle / 100)),
                                  float(value * 1.1 * (1 + cycle / 100)))
                for cycle in range(5) for doc, value in zip(docs, logistic, strict=True)]

        candidates = fit_candidate_curves(rows)

        self.assertEqual({"logistic", "gompertz"}, set(candidates))
        for result in candidates.values():
            self.assertTrue(np.isfinite(result.rmse_min_g))
            self.assertTrue(np.isfinite(result.rmse_max_g))
            self.assertGreaterEqual(result.parameter_count, 3)
            self.assertTrue(result.parameters_min)
            self.assertTrue(result.parameters_max)

    def test_current_six_observations_are_single_chronology_and_not_prediction_ready(self):
        rows = read_legacy_observations()

        self.assertEqual([0, 7, 14, 21, 30, 45], [row.culture_day for row in rows])
        self.assertEqual({"legacy_single_chronology"}, {row.culture_id for row in rows})
        result = predict_growth(rows, 49)
        self.assertFalse(result.available)
        self.assertEqual(49, result.culture_day)
        self.assertEqual("unsupported_extrapolation", result.range_status)
        insufficient = predict_growth(rows, 21)
        self.assertFalse(insufficient.available)
        self.assertIn("independent", insufficient.message)

    def test_negative_doc_is_rejected_and_large_doc_is_never_clamped(self):
        rows = [GrowthObservation(f"cycle_{cycle}", day, .2 + day / 100, .3 + day / 100)
                for cycle in range(5) for day in (0, 20, 40)]
        with self.assertRaisesRegex(ValueError, "non-negative"):
            predict_growth(rows, -1)
        result = predict_growth(rows, 2_000_000_000)
        self.assertEqual(2_000_000_000, result.culture_day)
        self.assertFalse(result.available)

    def test_v2_request_contract_accepts_any_nonnegative_integer_doc_but_validates_shape(self):
        rows = read_legacy_observations()
        request = {"culture_day": 90, "weight_unit": "g"}
        result = predict_request(rows, request)
        self.assertEqual(90, result.culture_day)
        self.assertFalse(result.available)
        for invalid in ({"culture_day": 45}, {"culture_day": True, "weight_unit": "g"},
                        {"culture_day": 49, "weight_unit": "kg"},
                        {"culture_day": 49, "weight_unit": "g", "extra": 1}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                predict_request(rows, invalid)

    def test_insufficient_data_allows_diagnostic_fit_but_withholds_predictions(self):
        rows = read_legacy_observations()
        assessment = compare_candidate_curves(rows)
        self.assertTrue(assessment["fit_performed"])
        self.assertFalse(assessment["ready_for_prediction"])
        self.assertEqual({"logistic", "gompertz"}, set(assessment["candidates"]))
        self.assertGreaterEqual(len(assessment["limitations"]), 3)

    def test_count_gates_alone_never_approve_predictor(self):
        docs = np.array([0, 20, 40, 60, 80, 100], dtype=float)
        curve = 20.0 / (1.0 + np.exp(-0.06 * (docs - 50.0)))
        rows = [GrowthObservation(f"cycle_{cycle}", int(doc), float(value * .9), float(value * 1.1))
                for cycle in range(5) for doc, value in zip(docs, curve, strict=True)]
        assessment = compare_candidate_curves(rows)
        self.assertTrue(assessment["data_gates_pass"])
        self.assertFalse(assessment["model_review_approved"])
        self.assertFalse(assessment["ready_for_prediction"])
        prediction = predict_growth(rows, 40)
        self.assertFalse(prediction.available)
        self.assertEqual("model_not_approved", prediction.range_status)

    def test_harvest_crossing_is_unavailable_without_supported_curve_and_outcome_data(self):
        rows = read_legacy_observations()
        growth = predict_growth(rows, 49)
        harvest = estimate_harvest_crossing(growth, 20.0, "2026-11-19")
        self.assertFalse(harvest.available)
        self.assertIsNone(harvest.estimated_date)
        self.assertIsNone(harvest.days_remaining)

    def test_input_validation_rejects_malformed_or_duplicate_culture_events(self):
        with self.assertRaisesRegex(ValueError, "non-negative whole number"):
            GrowthObservation("cycle_a", 1.5, .2, .3)
        with self.assertRaisesRegex(ValueError, "ordered and finite"):
            GrowthObservation("cycle_a", 1, .4, .3)
        duplicate_days = [GrowthObservation("cycle_a", 7, .2, .3),
                          GrowthObservation("cycle_a", 7, .21, .31)]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            fit_candidate_curves(duplicate_days)

    def test_android_diagnostics_asset_matches_manifest_fingerprint(self):
        root = Path(__file__).resolve().parents[2]
        manifest = json.loads((root / "tools/ml/artifacts/continuous_growth_v2_manifest.json").read_text(encoding="utf-8"))
        asset = root / "app/src/main/assets/ml/continuous_growth_v2_diagnostics.properties"
        digest = hashlib.sha256(asset.read_bytes()).hexdigest()
        self.assertEqual("prawnhub-continuous-sample-range-growth", manifest["model_id"])
        self.assertEqual("2.0.0-research", manifest["model_version"])
        self.assertEqual(digest, manifest["diagnostics_asset_sha256"])
        self.assertFalse(manifest["prediction_ready"])

    def test_research_pipeline_reads_only_verified_model_ready_events_and_excludes_sensor_features(self):
        fields = ["sampling_event_id", "culture_id", "culture_start_date_ph", "sampling_date_ph",
                  "culture_day", "sample_size_prawns", "min_weight_g", "max_weight_g", "mean_weight_g",
                  "weight_target_semantics", "weight_target_provenance", "source_reference", "verified_by"]
        row = {field: "" for field in fields}
        row.update({"sampling_event_id": "event_001", "culture_id": "pond_cycle_a",
                    "culture_start_date_ph": "2026-10-01", "sampling_date_ph": "2026-10-08",
                    "culture_day": "7", "sample_size_prawns": "4", "min_weight_g": "0.1",
                    "max_weight_g": "0.2", "weight_target_semantics": "sample_range_endpoints",
                    "weight_target_provenance": "farm_manual_sample_range",
                    "source_reference": "farm-log-1", "verified_by": "operator_b"})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "verified.csv"
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerow(row)
            observations = read_verified_observations(path)
            self.assertEqual([7], [item.culture_day for item in observations])
            # Environmental columns are not accepted as an extension to model input.
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=[*fields, "temperature_c"])
                writer.writeheader()
                writer.writerow({**row, "temperature_c": "29"})
            with self.assertRaisesRegex(ValueError, "missing required event identity"):
                read_verified_observations(path)


if __name__ == "__main__":
    unittest.main()
