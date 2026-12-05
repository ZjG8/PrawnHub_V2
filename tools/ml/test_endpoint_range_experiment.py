import csv
import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path
import tempfile

import joblib
import numpy as np

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

from ml.endpoint_range_experiment import (  # noqa: E402
    DEFAULT_DATASET,
    DEFAULT_OUTPUT,
    guarded_r2,
    ordered_pair,
    parse_rows,
    run_experiment,
)

PREDICTOR = TOOLS_DIR / "ml" / "predict_endpoint_range.py"


class EndpointRangeExperimentTest(unittest.TestCase):
    def sample_rows(self) -> list[dict[str, str]]:
        return [
            {"sampling_date_ph": f"2026-10-{day:02d}", "culture_day": str(index * 7), "sample_size_prawns": "5", "minWeightG": str(low), "maxWeightG": str(high)}
            for index, (day, low, high) in enumerate(((1, 0.001, 0.002), (8, 0.01, 0.02), (15, 0.05, 0.1), (22, 0.2, 0.3), (29, 0.5, 0.7), (31, 0.9, 1.2)))
        ]

    def test_load_rejects_unordered_or_duplicate_observations(self):
        rows = self.sample_rows()
        rows[1]["minWeightG"] = "2"
        with self.assertRaisesRegex(ValueError, "minWeightG"):
            parse_rows(rows)

    def test_load_rejects_invalid_doc_and_non_finite_values(self):
        negative_doc = self.sample_rows()
        negative_doc[0]["culture_day"] = "-1"
        with self.assertRaisesRegex(ValueError, "culture_day"):
            parse_rows(negative_doc)
        non_finite = self.sample_rows()
        non_finite[0]["maxWeightG"] = "nan"
        with self.assertRaisesRegex(ValueError, "finite"):
            parse_rows(non_finite)

    def test_ordered_pair_never_returns_reversed_endpoints(self):
        self.assertEqual((0.5, 2.0), ordered_pair(2.0, 0.5))

    def test_guarded_r2_withholds_undefined_small_or_constant_cases(self):
        self.assertIsNone(guarded_r2(np.array([1.0]), np.array([1.0])))
        self.assertIsNone(guarded_r2(np.array([1.0, 1.0]), np.array([1.0, 1.0])))
        self.assertAlmostEqual(1.0, guarded_r2(np.array([1.0, 2.0]), np.array([1.0, 2.0])))

    def test_experiment_writes_ordered_predictions_and_experimental_artifact(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            result = run_experiment(DEFAULT_DATASET, output, output / "report.md")
            predictions = output / "endpoint_experiment_predictions.csv"
            artifact = output / "endpoint_experiment_models.joblib"
            self.assertTrue(predictions.exists())
            self.assertTrue(artifact.exists())
            self.assertIn("linear_log", result["models"])
            self.assertNotIn("selected_model", result)
            bundle = joblib.load(artifact)
            self.assertEqual("experimental_not_validated_not_for_farm_decisions", bundle["status"])
            self.assertIn("median_baseline", bundle["candidate_models"])
            self.assertEqual(hashlib.sha256(DEFAULT_DATASET.read_bytes()).hexdigest(), bundle["reproducibility"]["input_sha256"])
            self.assertEqual(20261117, bundle["reproducibility"]["model_configuration"]["random_forest_log"]["regressor__random_state"])
            metrics = json.loads((output / "endpoint_experiment_metrics.json").read_text(encoding="utf-8"))
            self.assertIn("combined_rmse_g", metrics["models"]["median_baseline"]["loo_metrics"])
            self.assertIn("combined_r2", metrics["models"]["median_baseline"]["loo_metrics"])
            self.assertEqual(0, metrics["models"]["random_forest_log"]["chronological_metrics"]["endpoint_ordering_violations"])
            self.assertIn("input_sha256", metrics["reproducibility"])
            with predictions.open(newline="", encoding="utf-8") as handle:
                for row in csv.DictReader(handle):
                    self.assertLessEqual(float(row["loocv_predicted_min_weight_g"]), float(row["loocv_predicted_max_weight_g"]))

    def test_prediction_rejects_doc_outside_observed_boundaries(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            run_experiment(DEFAULT_DATASET, output)
            artifact = output / "endpoint_experiment_models.joblib"
            below = subprocess.run([sys.executable, str(PREDICTOR), "--artifact", str(artifact), "--culture-day", "-1"], capture_output=True, text=True)
            above = subprocess.run([sys.executable, str(PREDICTOR), "--artifact", str(artifact), "--culture-day", "46"], capture_output=True, text=True)
            boundary = subprocess.run([sys.executable, str(PREDICTOR), "--artifact", str(artifact), "--culture-day", "45"], capture_output=True, text=True, check=True)
            self.assertNotEqual(0, below.returncode)
            self.assertNotEqual(0, above.returncode)
            payload = json.loads(boundary.stdout)
            self.assertEqual("experimental_not_validated_not_for_farm_decisions", payload["status"])
            self.assertIn("five-prawn", payload["result_semantics"])
            self.assertLessEqual(payload["predicted_min_weight_g"], payload["predicted_max_weight_g"])


if __name__ == "__main__":
    unittest.main()
