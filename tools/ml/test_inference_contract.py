import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import joblib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import inference_contract
from inference_contract import (InferenceRejected, MODEL_ID, MODEL_VERSION, sha256, predict,
                                load_endpoint_range_model, predict_endpoint_range,
                                validate_endpoint_manifest, validate_endpoint_pair)


class FixedModel:
    def __init__(self, value: float):
        self.value = value

    def predict(self, features: np.ndarray) -> np.ndarray:
        return np.full(len(features), self.value)


class RawOutputModel:
    def __init__(self, output: object):
        self.output = output

    def predict(self, features: np.ndarray) -> np.ndarray:
        return np.asarray(self.output)


def bundle() -> dict[str, object]:
    return {
        "status": "experimental_not_validated_not_for_farm_decisions",
        "model_id": MODEL_ID, "model_version": MODEL_VERSION,
        "feature_definitions": ["culture_day"],
        "workflows": {
            "range_endpoints": {
                "targets": ["min_weight_g", "max_weight_g"],
                "selected_by_validation_only": "selected",
                "candidate_models": {"selected": {"models": {"min_weight_g": FixedModel(1.2), "max_weight_g": FixedModel(2.4)}}},
            },
            "individual_weight": {
                "targets": ["individual_weight_g"],
                "selected_by_validation_only": "selected",
                "candidate_models": {"selected": {"models": {"individual_weight_g": FixedModel(1.8)}}},
            },
        },
    }


def metadata() -> dict[str, object]:
    return {
        "status": "experimental_not_validated_not_for_farm_decisions",
        "model_id": MODEL_ID, "model_version": MODEL_VERSION,
        "feature_definitions": ["culture_day"],
        "supported_culture_day_range": [0, 45],
        "workflows": {"range_endpoints": {"targets": ["min_weight_g", "max_weight_g"]}, "individual_weight": {"targets": ["individual_weight_g"]}},
    }


class InferenceContractTest(unittest.TestCase):
    def write_compatible_files(self, directory: str, model_bundle: dict[str, object] | None = None,
                               metadata_value: dict[str, object] | None = None) -> tuple[Path, Path]:
        artifact = Path(directory) / "model.joblib"
        metadata_path = Path(directory) / "metadata.json"
        joblib.dump(model_bundle or bundle(), artifact)
        value = {**metadata(), **(metadata_value or {}), "artifact_sha256": sha256(artifact)}
        metadata_path.write_text(json.dumps(value), encoding="utf-8")
        inference_contract.TRUSTED_ARTIFACT_ROOT = Path(directory)
        inference_contract.TRUSTED_ARTIFACT_DIGESTS = {artifact.name: sha256(artifact)}
        return artifact, metadata_path

    def test_valid_range_prediction_returns_endpoints_and_limitations(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact, metadata_path = self.write_compatible_files(directory)
            result = predict({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}, artifact, metadata_path)
        self.assertEqual("experimental_prediction_not_for_farm_decisions", result["prediction_status"])
        self.assertEqual({"min_weight_g": 1.2, "max_weight_g": 2.4}, result["prediction"])
        self.assertEqual(MODEL_ID, result["model_id"])
        self.assertTrue(result["limitations"])

    def test_valid_individual_prediction_remains_a_separate_target(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact, metadata_path = self.write_compatible_files(directory)
            result = predict({"workflow": "individual_weight", "culture_day": 21, "weight_unit": "g"}, artifact, metadata_path)
        self.assertEqual({"individual_weight_g": 1.8}, result["prediction"])
        self.assertNotIn("min_weight_g", result["prediction"])

    def test_rejects_invalid_request_and_unsupported_doc(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact, metadata_path = self.write_compatible_files(directory)
            with self.assertRaisesRegex(InferenceRejected, "weight_unit"):
                predict({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "kg"}, artifact, metadata_path)
            with self.assertRaisesRegex(InferenceRejected, "supported range"):
                predict({"workflow": "range_endpoints", "culture_day": 46, "weight_unit": "g"}, artifact, metadata_path)

    def test_rejects_negative_boolean_and_fractional_doc(self):
        for day in (-1, True, 1.5):
            with self.subTest(day=day), self.assertRaisesRegex(InferenceRejected, "culture_day"):
                inference_contract.validate_request({"workflow": "range_endpoints", "culture_day": day, "weight_unit": "g"})

    def test_rejects_missing_unexpected_and_unhashable_workflow_requests(self):
        requests = [
            {"workflow": "range_endpoints", "culture_day": 21},
            {"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g", "extra": 1},
            {"workflow": [], "culture_day": 21, "weight_unit": "g"},
        ]
        for request in requests:
            with self.subTest(request=request), self.assertRaises(InferenceRejected):
                inference_contract.validate_request(request)

    def test_rejects_missing_artifact_and_incompatible_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact, metadata_path = self.write_compatible_files(directory)
            with self.assertRaisesRegex(InferenceRejected, "unavailable"):
                predict({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}, artifact.with_name("missing.joblib"), metadata_path)
            incompatible = {**metadata(), "artifact_sha256": sha256(artifact), "feature_definitions": ["temperature_c"]}
            metadata_path.write_text(json.dumps(incompatible), encoding="utf-8")
            with self.assertRaisesRegex(InferenceRejected, "Metadata"):
                predict({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}, artifact, metadata_path)

    def test_rejects_hash_mismatch_corruption_and_path_escape(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            artifact, metadata_path = self.write_compatible_files(directory)
            artifact.write_bytes(b"corrupted")
            with self.assertRaisesRegex(InferenceRejected, "hash"):
                predict({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}, artifact, metadata_path)
            outside_artifact = Path(outside) / "outside.joblib"
            joblib.dump(bundle(), outside_artifact)
            with self.assertRaisesRegex(InferenceRejected, "trusted artifact directory"):
                predict({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}, outside_artifact, metadata_path)

    def test_rejects_malformed_metadata_and_missing_model_component(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact, metadata_path = self.write_compatible_files(directory)
            metadata_path.write_text("{", encoding="utf-8")
            with self.assertRaises(InferenceRejected):
                predict({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}, artifact, metadata_path)

    def test_rejects_model_identity_mismatch(self):
        request = {"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}
        for field, value in (("model_id", "other-model"), ("model_version", "2")):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as directory:
                artifact, metadata_path = self.write_compatible_files(directory, metadata_value={field: value})
                with self.assertRaisesRegex(InferenceRejected, "Metadata"):
                    predict(request, artifact, metadata_path)
                mismatched = bundle()
                mismatched[field] = value
                artifact, metadata_path = self.write_compatible_files(directory, model_bundle=mismatched)
                inference_contract.TRUSTED_ARTIFACT_DIGESTS[artifact.name] = sha256(artifact)
                with self.assertRaisesRegex(InferenceRejected, "identity"):
                    predict(request, artifact, metadata_path)

    def test_rejects_malformed_workflow_manifests(self):
        request = {"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}
        invalid_manifests = [
            {"targets": ["min_weight_g"]},
            {"targets": ["min_weight_g", "max_weight_g"], "unexpected": True},
            None,
        ]
        for manifest in invalid_manifests:
            with self.subTest(manifest=manifest), tempfile.TemporaryDirectory() as directory:
                workflows = metadata()["workflows"]
                workflows["range_endpoints"] = manifest
                artifact, metadata_path = self.write_compatible_files(directory, metadata_value={"workflows": workflows})
                with self.assertRaisesRegex(InferenceRejected, "Metadata"):
                    predict(request, artifact, metadata_path)

    def test_rejects_missing_and_unexpected_target_models(self):
        request = {"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}
        for extra in (False, True):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as directory:
                model_bundle = bundle()
                models = model_bundle["workflows"]["range_endpoints"]["candidate_models"]["selected"]["models"]
                if extra:
                    models["unexpected_target"] = FixedModel(3.0)
                else:
                    del models["max_weight_g"]
                artifact, metadata_path = self.write_compatible_files(directory, model_bundle=model_bundle)
                with self.assertRaisesRegex(InferenceRejected, "target manifest"):
                    predict(request, artifact, metadata_path)

    def test_rejects_empty_multiple_nonnumeric_and_nonfinite_model_outputs(self):
        request = {"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}
        outputs = ([], [1.0, 2.0], ["not-a-number"], [float("nan")], [float("inf")], [float("-inf")])
        for output in outputs:
            with self.subTest(output=output), tempfile.TemporaryDirectory() as directory:
                model_bundle = bundle()
                model_bundle["workflows"]["range_endpoints"]["candidate_models"]["selected"]["models"]["min_weight_g"] = RawOutputModel(output)
                artifact, metadata_path = self.write_compatible_files(directory, model_bundle=model_bundle)
                with self.assertRaisesRegex(InferenceRejected, "finite numeric value"):
                    predict(request, artifact, metadata_path)

    def test_rejects_negative_endpoint_and_individual_weight_predictions(self):
        request = {"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}
        with tempfile.TemporaryDirectory() as directory:
            model_bundle = bundle()
            models = model_bundle["workflows"]["range_endpoints"]["candidate_models"]["selected"]["models"]
            models["min_weight_g"] = FixedModel(-0.1)
            artifact, metadata_path = self.write_compatible_files(directory, model_bundle=model_bundle)
            with self.assertRaisesRegex(InferenceRejected, "non-negative"):
                predict(request, artifact, metadata_path)
        with tempfile.TemporaryDirectory() as directory:
            model_bundle = bundle()
            models = model_bundle["workflows"]["individual_weight"]["candidate_models"]["selected"]["models"]
            models["individual_weight_g"] = FixedModel(-0.1)
            artifact, metadata_path = self.write_compatible_files(directory, model_bundle=model_bundle)
            with self.assertRaisesRegex(InferenceRejected, "non-negative"):
                predict({"workflow": "individual_weight", "culture_day": 21, "weight_unit": "g"}, artifact, metadata_path)

    def test_rejects_reversed_range_endpoint_predictions(self):
        with tempfile.TemporaryDirectory() as directory:
            model_bundle = bundle()
            models = model_bundle["workflows"]["range_endpoints"]["candidate_models"]["selected"]["models"]
            models["min_weight_g"], models["max_weight_g"] = FixedModel(2.4), FixedModel(1.2)
            artifact, metadata_path = self.write_compatible_files(directory, model_bundle=model_bundle)
            with self.assertRaisesRegex(InferenceRejected, "reversed"):
                predict({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}, artifact, metadata_path)

    def test_provisioned_endpoint_model_is_reproducible_for_fixed_inputs(self):
        request = {"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"}
        first, second = predict_endpoint_range(request), predict_endpoint_range(request)
        self.assertEqual(first, second)
        self.assertEqual("prawnhub-growth-sample-range-rf", first["model_id"])
        self.assertAlmostEqual(0.3401909840689894, first["prediction"]["min_weight_g"], places=12)
        self.assertAlmostEqual(0.5623378750438546, first["prediction"]["max_weight_g"], places=12)

    def test_fitted_endpoint_model_is_ordered_for_every_supported_whole_doc(self):
        bundle, _ = load_endpoint_range_model()
        models = bundle["candidate_models"]["random_forest_log"]
        days = np.arange(46, dtype=float).reshape(-1, 1)
        predicted_min = models["lower_model"].predict(days)
        predicted_max = models["upper_model"].predict(days)
        self.assertTrue(np.all(np.isfinite(predicted_min)))
        self.assertTrue(np.all(np.isfinite(predicted_max)))
        self.assertTrue(np.all(predicted_min >= 0))
        self.assertTrue(np.all(predicted_min <= predicted_max))

    def test_endpoint_inference_rejects_bad_requests_and_outputs(self):
        for request in (
            {"workflow": "individual_weight", "culture_day": 21, "weight_unit": "g"},
            {"workflow": "range_endpoints", "culture_day": True, "weight_unit": "g"},
            {"workflow": "range_endpoints", "culture_day": 46, "weight_unit": "g"},
        ):
            with self.subTest(request=request), self.assertRaises(InferenceRejected):
                predict_endpoint_range(request)
        for low, high in ((-0.1, 1.0), (float("nan"), 1.0), (1.0, float("inf")), (2.0, 1.0), ([], [1.0, 2.0])):
            with self.subTest(low=low, high=high), self.assertRaises(InferenceRejected):
                validate_endpoint_pair(low, high)

    def test_endpoint_manifest_identity_and_artifact_tampering_fail_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            source_artifact = inference_contract.ENDPOINT_ARTIFACT_PATH
            source_manifest = inference_contract.ENDPOINT_MANIFEST_PATH
            artifact = Path(directory) / source_artifact.name
            manifest_path = Path(directory) / source_manifest.name
            artifact.write_bytes(source_artifact.read_bytes())
            manifest_path.write_bytes(source_manifest.read_bytes())
            with mock.patch.object(inference_contract, "ENDPOINT_ARTIFACT_PATH", artifact):
                with mock.patch.object(inference_contract, "ENDPOINT_MANIFEST_PATH", manifest_path):
                    self.assertEqual(0.3401909840689894, predict_endpoint_range({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"})["prediction"]["min_weight_g"])
                    original_manifest = manifest_path.read_bytes()
                    manifest_path.write_bytes(original_manifest + b" ")
                    with self.assertRaisesRegex(InferenceRejected, "manifest hash"):
                        predict_endpoint_range({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"})
                    manifest_path.write_bytes(original_manifest)
                    artifact.write_bytes(b"modified artifact")
                    with self.assertRaisesRegex(InferenceRejected, "artifact hash"):
                        predict_endpoint_range({"workflow": "range_endpoints", "culture_day": 21, "weight_unit": "g"})
        with inference_contract.ENDPOINT_MANIFEST_PATH.open(encoding="utf-8") as handle:
            bad_identity = json.load(handle)
        bad_identity["model_id"] = "unexpected"
        with self.assertRaisesRegex(InferenceRejected, "identity"):
            validate_endpoint_manifest(bad_identity)


if __name__ == "__main__":
    unittest.main()
