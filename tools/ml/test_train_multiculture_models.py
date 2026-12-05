import sys
import tempfile
import unittest
import hashlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assess_multiculture_readiness import ReadinessCriteria
from train_multiculture_models import STATUS, TrainingRefused, _run_validated_rows, culture_partitions, factories, metrics, target_rows, train_workflow


def rows():
    values = []
    for culture_index, culture in enumerate(("cycle_a", "cycle_b", "cycle_c", "cycle_d", "cycle_e")):
        for event in range(3):
            common = {"culture_id": culture, "sampling_event_id": f"event_{event}", "culture_day": str(event * 7)}
            values.append({**common, "observation_type": "sample_range", "min_weight_g": str(0.01 + culture_index * .01 + event * .02), "max_weight_g": str(0.02 + culture_index * .01 + event * .02), "individual_weight_g": ""})
            values.append({**common, "observation_type": "individual_weight", "min_weight_g": "", "max_weight_g": "", "individual_weight_g": str(0.015 + culture_index * .01 + event * .02)})
    return values


class MultiCultureTrainingTest(unittest.TestCase):
    criteria = ReadinessCriteria(min_independent_cultures=5, min_training_cultures=3, min_validation_cultures=1, min_test_cultures=1, min_events_per_culture=3, min_range_events=15, min_individual_weights=15)

    def test_refuses_training_when_readiness_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "refused-output"
            with self.assertRaises(TrainingRefused):
                _run_validated_rows(rows()[:4], output, self.criteria)
            self.assertFalse(output.exists())

    def test_targets_and_culture_partitions_remain_separate(self):
        result = train_workflow(rows(), "range_endpoints", self.criteria)
        self.assertEqual(15, len(target_rows(rows(), "range_endpoints")))
        self.assertEqual(15, len(target_rows(rows(), "individual_weight")))
        groups = [set(values) for values in result["partition_cultures"].values()]
        self.assertFalse(groups[0] & groups[1] or groups[0] & groups[2] or groups[1] & groups[2])
        self.assertEqual(("min_weight_g", "max_weight_g"), result["targets"])
        self.assertEqual(0.0, result["candidate_models"]["median_baseline"]["test_vs_median_baseline"]["min_weight_g"]["mae_difference_g"])

    def test_partitions_and_metrics_are_reproducible_and_guard_degenerate_r2(self):
        first = [{row["culture_id"] for row in partition} for partition in culture_partitions(rows(), self.criteria)]
        second = [{row["culture_id"] for row in partition} for partition in culture_partitions(list(reversed(rows())), self.criteria)]
        self.assertEqual(first, second)
        scored = metrics(__import__("numpy").array([1.0, 3.0]), __import__("numpy").array([1.0, 2.0]))
        self.assertEqual(0.5, scored["mae_g"])
        self.assertAlmostEqual(2 ** -0.5, scored["rmse_g"])
        self.assertEqual(0.5, scored["r2"])
        self.assertIsNone(metrics(__import__("numpy").array([1.0, 1.0]), __import__("numpy").array([1.0, 1.0]))["r2"])

    def test_reproducible_random_forest_and_experimental_artifact_status(self):
        first = factories()["random_forest"]().get_params()["random_state"]
        second = factories()["random_forest"]().get_params()["random_state"]
        self.assertEqual(20261117, first)
        self.assertEqual(first, second)
        legacy = [Path("tools/data/prawnhub_ml_training_dataset.csv"), *sorted(Path("tools/ml/artifacts").glob("endpoint_*") )]
        before = {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in legacy}
        with tempfile.TemporaryDirectory() as directory:
            result = _run_validated_rows(rows(), Path(directory), self.criteria)
            self.assertTrue(result["artifact"].exists())
            bundle = __import__("joblib").load(result["artifact"])
            self.assertEqual(STATUS, bundle["status"])
            self.assertIn("python_version", bundle["reproducibility"])
            self.assertIn("scikit_learn_version", bundle["reproducibility"])
            self.assertEqual(20261117, bundle["reproducibility"]["random_forest_random_state"])
            self.assertIn("model_configuration", bundle["reproducibility"])
        self.assertEqual(before, {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in legacy})


if __name__ == "__main__":
    unittest.main()
