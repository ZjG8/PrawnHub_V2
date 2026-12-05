import hashlib
import math
import sys
import tempfile
import unittest
from pathlib import Path

import joblib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from endpoint_range_experiment import ordered_pair
from export_android_endpoint_model import SOURCE_DATA, SOURCE_MODEL, provision


def predict_export(tree_list: list[dict], culture_day: int) -> float:
    transformed = 0.0
    for tree in tree_list:
        node = 0
        while tree["feature"][node] != -2:
            child_key = "left" if culture_day <= tree["threshold"][node] else "right"
            node = tree[child_key][node]
        transformed += tree["value"][node]
    return math.exp(transformed / len(tree_list))


def parse_export(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines[0] != "PRAWNHUB_ENDPOINT_RF\t1" or lines[-1] != "END":
        raise AssertionError("Unexpected exported model envelope.")
    result = {"forest": {}}
    target = None
    tree = None
    for line in lines[1:-1]:
        fields = line.split("\t")
        if fields[0] == "MODEL":
            result.update(model_id=fields[1], model_version=fields[2], status=fields[3])
        elif fields[0] == "TARGET":
            target = fields[1]
            result["forest"][target] = []
        elif fields[0] == "TREE":
            tree = {"feature": [], "threshold": [], "left": [], "right": [], "value": []}
            result["forest"][target].append(tree)
        elif fields[0] == "NODE":
            for key, value in zip(("feature", "threshold", "left", "right", "value"), fields[1:], strict=True):
                tree[key].append(float(value) if key in ("threshold", "value") else int(value))
        elif fields[0] == "ENDTARGET":
            target = None
    return result


def read_properties(path: Path) -> dict[str, str]:
    return dict(line.split("=", 1) for line in path.read_text(encoding="ascii").splitlines())


class AndroidEndpointExportTest(unittest.TestCase):
    def export_to_temp(self, directory: str) -> tuple[Path, Path]:
        return provision(Path(directory), SOURCE_MODEL, SOURCE_DATA)

    def test_export_preserves_random_forest_predictions_at_fixed_docs(self):
        bundle = joblib.load(SOURCE_MODEL)
        models = bundle["candidate_models"]["random_forest_log"]
        days = [0, 1, 7, 14, 21, 30, 37, 45]
        with tempfile.TemporaryDirectory() as directory:
            artifact_path, _ = self.export_to_temp(directory)
            exported = parse_export(artifact_path)
        for day in days:
            expected = ordered_pair(
                float(models["lower_model"].predict(np.array([[day]], dtype=float))[0]),
                float(models["upper_model"].predict(np.array([[day]], dtype=float))[0]),
            )
            actual = ordered_pair(
                predict_export(exported["forest"]["min_weight_g"], day),
                predict_export(exported["forest"]["max_weight_g"], day),
            )
            self.assertAlmostEqual(expected[0], actual[0], delta=1e-12)
            self.assertAlmostEqual(expected[1], actual[1], delta=1e-12)

    def test_manifest_records_provenance_limits_and_export_integrity(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact_path, manifest_path = self.export_to_temp(directory)
            manifest = read_properties(manifest_path)
            artifact_hash = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
        self.assertEqual(artifact_hash, manifest["exported_inference_artifact_sha256"])
        self.assertEqual("prawnhub_ml_training_dataset.csv", manifest["dataset_filename"])
        self.assertEqual("6", manifest["training_observation_count"])
        self.assertEqual("1", manifest["culture_count"])
        self.assertEqual("min_weight_g,max_weight_g", manifest["target_names"])
        self.assertIn("no independent-culture validation", " ".join(
            value for key, value in manifest.items() if key.startswith("training_and_evaluation_limitation_")))
        self.assertEqual("experimental_not_validated_not_for_farm_decisions", manifest["status"])

    def test_exports_are_deterministic_and_preserve_original_artifact(self):
        source_before = hashlib.sha256(SOURCE_MODEL.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            first_artifact, first_manifest = self.export_to_temp(first)
            second_artifact, second_manifest = self.export_to_temp(second)
            self.assertEqual(first_artifact.read_bytes(), second_artifact.read_bytes())
            self.assertEqual(first_manifest.read_bytes(), second_manifest.read_bytes())
        self.assertEqual(source_before, hashlib.sha256(SOURCE_MODEL.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
