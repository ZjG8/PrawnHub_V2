"""Export the existing endpoint Random Forest to a verifiable Android JSON model.

This only serializes an already-fitted artifact. It does not fit or tune a model.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.compose import TransformedTargetRegressor

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SOURCE_MODEL = PROJECT_ROOT / "tools/ml/artifacts/endpoint_experiment_models.joblib"
SOURCE_DATA = PROJECT_ROOT / "tools/data/prawnhub_ml_training_dataset.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "app/src/main/assets/ml"
MODEL_ID = "prawnhub-growth-sample-range-rf"
MODEL_VERSION = "1"
STATUS = "experimental_not_validated_not_for_farm_decisions"
CREATION_DATE = "2026-11-18"
EXPECTED_SOURCE_MODEL_SHA256 = "32fdfad916580c4777c6fab45e120e1b6d79b22ecb218585b6d477262c773ed0"
EXPECTED_DATASET_SHA256 = "48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3"
TARGET_KEYS = {"min_weight_g": "lower_model", "max_weight_g": "upper_model"}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def validate_source(model_path: Path, dataset_path: Path) -> tuple[dict, int, str, str]:
    model_path = model_path.resolve(strict=True)
    dataset_path = dataset_path.resolve(strict=True)
    if not model_path.is_relative_to(PROJECT_ROOT) or not dataset_path.is_relative_to(PROJECT_ROOT):
        raise ValueError("Source model and dataset must be repository files.")
    model_bytes = model_path.read_bytes()
    dataset_bytes = dataset_path.read_bytes()
    model_digest = sha256_bytes(model_bytes)
    dataset_digest = sha256_bytes(dataset_bytes)
    if model_digest != EXPECTED_SOURCE_MODEL_SHA256 or dataset_digest != EXPECTED_DATASET_SHA256:
        raise ValueError("Source model or dataset digest does not match the reviewed input.")
    bundle = joblib.load(model_path)
    expected_status = "experimental_not_validated_not_for_farm_decisions"
    if bundle.get("status") != expected_status or bundle.get("feature") != "culture_day":
        raise ValueError("Source artifact status or feature is incompatible.")
    if bundle.get("target_semantics") != "observed_lower_and_upper_endpoints_of_five_representative_prawn_sample_range_not_means":
        raise ValueError("Source artifact target semantics are incompatible.")
    candidate = bundle.get("candidate_models", {}).get("random_forest_log")
    if not isinstance(candidate, dict):
        raise ValueError("The existing random_forest_log candidate is missing.")
    for target, model_key in TARGET_KEYS.items():
        model = candidate.get(model_key)
        if not isinstance(model, TransformedTargetRegressor):
            raise ValueError(f"{target} model is not a fitted transformed-target regressor.")
        if getattr(model.func, "__name__", "") != "log" or getattr(model.inverse_func, "__name__", "") != "exp":
            raise ValueError(f"{target} transform is not log/exp.")
        forest = getattr(model, "regressor_", None)
        if not isinstance(forest, RandomForestRegressor) or len(forest.estimators_) != 300 or forest.n_features_in_ != 1:
            raise ValueError(f"{target} forest configuration is incompatible.")
        if forest.random_state != 20261117 or forest.n_jobs != 1:
            raise ValueError(f"{target} forest reproducibility settings are incompatible.")
    with dataset_path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 6 or any(row.get("weight_target_provenance") != "farm_manual_representative_sample_range" for row in rows):
        raise ValueError("Expected the preserved six verified representative sample-range observations.")
    if any(row.get("weight_target_semantics") != "observed_low_high_range_of_five_representative_prawns_not_mean" for row in rows):
        raise ValueError("Dataset target semantics are incompatible.")
    if bundle.get("observed_doc_range") != [0, 45]:
        raise ValueError("Observed DOC range is incompatible.")
    return bundle, len(rows), dataset_digest, model_digest


def export_tree(estimator) -> dict[str, list[float] | list[int]]:
    tree = estimator.tree_
    features = tree.feature.astype(int).tolist()
    if any(feature not in (-2, 0) for feature in features):
        raise ValueError("Tree uses unsupported feature columns.")
    return {
        "feature": features,
        "threshold": tree.threshold.astype(float).tolist(),
        "left": tree.children_left.astype(int).tolist(),
        "right": tree.children_right.astype(int).tolist(),
        "value": tree.value[:, 0, 0].astype(float).tolist(),
    }


def export_model(bundle: dict, observation_count: int, dataset_sha256: str, source_sha256: str) -> dict:
    candidate = bundle["candidate_models"]["random_forest_log"]
    forests = {}
    for target, model_key in TARGET_KEYS.items():
        forests[target] = [export_tree(estimator) for estimator in candidate[model_key].regressor_.estimators_]
    return {
        "model_id": MODEL_ID,
        "model_version": MODEL_VERSION,
        "status": STATUS,
        "algorithm": "RandomForestRegressor with log target transform and exp inverse",
        "feature": "culture_day",
        "supported_doc_range": [0, 45],
        "target_names": ["min_weight_g", "max_weight_g"],
        "target_transform": "natural_log; average tree outputs; natural_exp",
        "endpoint_ordering": "ascending pair, matching tools/ml/endpoint_range_experiment.py:ordered_pair",
        "training_observation_count": observation_count,
        "culture_count": 1,
        "forest": forests,
        "source_dataset_sha256": dataset_sha256,
        "source_model_artifact_sha256": source_sha256,
    }


def serialize_model(model: dict) -> bytes:
    lines = [
        "PRAWNHUB_ENDPOINT_RF\t1",
        "MODEL\t" + "\t".join((model["model_id"], model["model_version"], model["status"], model["algorithm"])),
        "FEATURE\tculture_day\t0\t45",
        "TARGETS\tmin_weight_g\tmax_weight_g",
        "TRANSFORM\tnatural_log_mean_then_exp",
        "PROVENANCE\t6\t1\t" + model["source_dataset_sha256"] + "\t" + model["source_model_artifact_sha256"],
    ]
    for target in ("min_weight_g", "max_weight_g"):
        lines.append(f"TARGET\t{target}")
        for tree_index, tree in enumerate(model["forest"][target]):
            lines.append(f"TREE\t{tree_index}")
            for feature, threshold, left, right, value in zip(
                    tree["feature"], tree["threshold"], tree["left"], tree["right"], tree["value"], strict=True):
                lines.append("NODE\t{}\t{}\t{}\t{}\t{}".format(
                    feature, format(threshold, ".17g"), left, right, format(value, ".17g")))
            lines.append("ENDTREE")
        lines.append("ENDTARGET")
    lines.append("END")
    return ("\n".join(lines) + "\n").encode("utf-8")


def provision(output_dir: Path = DEFAULT_OUTPUT, model_path: Path = SOURCE_MODEL, dataset_path: Path = SOURCE_DATA) -> tuple[Path, Path]:
    bundle, count, dataset_digest, source_digest = validate_source(model_path, dataset_path)
    model = export_model(bundle, count, dataset_digest, source_digest)
    output_dir.mkdir(parents=True, exist_ok=True)
    artifact_path = output_dir / "endpoint_range_rf_v1.tsv"
    manifest_path = output_dir / "endpoint_range_rf_v1.manifest.properties"
    artifact_bytes = serialize_model(model)
    artifact_digest = sha256_bytes(artifact_bytes)
    manifest = {
        "schema_version": "1",
        "model_id": MODEL_ID,
        "model_version": MODEL_VERSION,
        "model_type": "experimental_sample_range_endpoint_regressor",
        "algorithm": model["algorithm"],
        "status": STATUS,
        "target_names": "min_weight_g,max_weight_g",
        "input_feature_name": "culture_day",
        "input_feature_unit": "DOC days",
        "input_feature_type": "whole number",
        "output_unit": "g",
        "dataset_filename": dataset_path.name,
        "dataset_sha256": dataset_digest,
        "original_model_artifact_filename": model_path.name,
        "original_model_artifact_sha256": source_digest,
        "exported_inference_artifact_filename": artifact_path.name,
        "exported_inference_artifact_sha256": artifact_digest,
        "training_observation_count": str(count),
        "culture_count": "1",
        "training_and_evaluation_limitations_count": "4",
        "training_and_evaluation_limitation_1": "Six weekly range events belong to one experimental culture; no independent-culture validation is available.",
        "training_and_evaluation_limitation_2": "LOO includes later observations in some folds; chronological evaluation has only three predictions.",
        "training_and_evaluation_limitation_3": "Metrics are descriptive only and do not establish generalization, biological accuracy, or farm readiness.",
        "training_and_evaluation_limitation_4": "No individual weights, traditional-pond weights, or verified event-matched sensor features are available.",
        "creation_date": CREATION_DATE,
    }
    manifest_bytes = "".join(f"{key}={manifest[key]}\n" for key in sorted(manifest)).encode("ascii")
    artifact_path.write_bytes(artifact_bytes)
    manifest_path.write_bytes(manifest_bytes)
    return artifact_path, manifest_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Provision an Android JSON export of the existing fitted endpoint Random Forest; does not train.")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--model", type=Path, default=SOURCE_MODEL)
    parser.add_argument("--dataset", type=Path, default=SOURCE_DATA)
    args = parser.parse_args()
    artifact, manifest = provision(args.output_dir, args.model, args.dataset)
    print(f"Exported model: {artifact.relative_to(PROJECT_ROOT)}")
    print(f"Manifest: {manifest.relative_to(PROJECT_ROOT)}")
    print(f"Artifact SHA-256: {sha256_bytes(artifact.read_bytes())}")
    print(f"Manifest SHA-256: {sha256_bytes(manifest.read_bytes())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
