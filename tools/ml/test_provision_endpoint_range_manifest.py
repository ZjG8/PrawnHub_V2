import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from provision_endpoint_range_manifest import (
    DATASET_PATH,
    MANIFEST_PATH,
    METRICS_PATH,
    MODEL_PATH,
    MODEL_ID,
    build_manifest,
    provision,
)


class EndpointManifestProvisioningTest(unittest.TestCase):
    def test_manifest_provisions_identity_hashes_evaluation_and_limitations(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "manifest.json"
            manifest_hash = provision(output)
            manifest = json.loads(output.read_text(encoding="utf-8"))
            actual_hash = hashlib.sha256(output.read_bytes()).hexdigest()
        self.assertEqual(actual_hash, manifest_hash)
        self.assertEqual(MODEL_ID, manifest["model_id"])
        self.assertEqual("1", manifest["model_version"])
        self.assertEqual(hashlib.sha256(DATASET_PATH.read_bytes()).hexdigest(), manifest["dataset"]["sha256"])
        self.assertEqual(hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest(), manifest["model_artifact"]["sha256"])
        self.assertEqual(6, manifest["dataset"]["observation_count"])
        self.assertEqual(1, manifest["dataset"]["culture_count"])
        self.assertIn("random_forest_log", manifest["evaluation"]["metrics_by_model"])
        self.assertIn("median_baseline", manifest["evaluation"]["metrics_by_model"])
        self.assertEqual(0, manifest["evaluation"]["metrics_by_model"]["random_forest_log"]["loo"]["endpoint_ordering_violations"])
        self.assertTrue(any("independent-culture" in item for item in manifest["limitations"]))

    def test_manifest_is_deterministic_and_offline_path_is_outside_android(self):
        first = build_manifest()
        second = build_manifest()
        self.assertEqual(first, second)
        self.assertTrue(MANIFEST_PATH.is_relative_to(Path(__file__).resolve().parents[2] / "tools"))
        self.assertNotIn("app", MANIFEST_PATH.parts)
        self.assertEqual(64, len(first["dataset"]["sha256"]))
        self.assertEqual(64, len(first["model_artifact"]["sha256"]))
        self.assertTrue(METRICS_PATH.is_file())


if __name__ == "__main__":
    unittest.main()
