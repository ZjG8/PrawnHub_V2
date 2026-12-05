"""Create an offline-only, integrity-pinned manifest for the existing endpoint model."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "tools/ml/artifacts/endpoint_experiment_models.joblib"
DATASET_PATH = PROJECT_ROOT / "tools/data/prawnhub_ml_training_dataset.csv"
METRICS_PATH = PROJECT_ROOT / "tools/ml/artifacts/endpoint_experiment_metrics.json"
MANIFEST_PATH = PROJECT_ROOT / "tools/ml/artifacts/endpoint_range_experiment_manifest.json"
EXPECTED_MODEL_SHA256 = "32fdfad916580c4777c6fab45e120e1b6d79b22ecb218585b6d477262c773ed0"
EXPECTED_DATASET_SHA256 = "48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3"
MODEL_ID = "prawnhub-growth-sample-range-rf"
MODEL_VERSION = "1"
STATUS = "experimental_not_validated_not_for_farm_decisions"
TARGETS = ("min_weight_g", "max_weight_g")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _validate_metrics(metrics: dict[str, Any], dataset_hash: str) -> dict[str, Any]:
    _require(metrics.get("status") == "experimental_not_validated", "Evaluation status is incompatible.")
    _require(metrics.get("candidate_selection") == "none; metrics are descriptive only", "Candidate selection must remain descriptive.")
    reproducibility = metrics.get("reproducibility", {})
    _require(reproducibility.get("input_sha256") == dataset_hash, "Evaluation metrics do not match the dataset digest.")
    models = metrics.get("models")
    _require(isinstance(models, dict) and {"median_baseline", "random_forest_log"}.issubset(models), "Required baseline or forest evaluation is missing.")
    selected: dict[str, Any] = {}
    for name in ("median_baseline", "random_forest_log"):
        protocols = models[name]
        _require(isinstance(protocols, dict) and set(protocols) == {"loo_metrics", "chronological_metrics"}, "Evaluation protocols are malformed.")
        selected[name] = {}
        for protocol in ("loo_metrics", "chronological_metrics"):
            result = protocols[protocol]
            required = {"min_mae_g", "max_mae_g", "combined_mae_g", "min_rmse_g", "max_rmse_g", "combined_rmse_g", "min_r2", "max_r2", "combined_r2", "endpoint_ordering_violations"}
            _require(isinstance(result, dict) and required.issubset(result), f"{name} {protocol} metrics are incomplete.")
            _require(result["endpoint_ordering_violations"] == 0, f"{name} {protocol} endpoint ordering failed.")
            for key in required - {"min_r2", "max_r2", "combined_r2", "endpoint_ordering_violations"}:
                _require(isinstance(result[key], (int, float)) and np.isfinite(result[key]), f"{name} {protocol} {key} is invalid.")
            for key in ("min_r2", "max_r2", "combined_r2"):
                _require(result[key] is None or (isinstance(result[key], (int, float)) and np.isfinite(result[key])), f"{name} {protocol} {key} is invalid.")
            selected[name][protocol.removesuffix("_metrics")] = result
    return selected


def _validate_source(model_path: Path, dataset_path: Path, metrics_path: Path) -> tuple[dict[str, Any], dict[str, Any], str, str]:
    for path in (model_path, dataset_path, metrics_path):
        _require(path.resolve(strict=True).is_relative_to(PROJECT_ROOT), "Source inputs must be repository files.")
    model_hash, dataset_hash = sha256(model_path), sha256(dataset_path)
    _require(model_hash == EXPECTED_MODEL_SHA256, "Model artifact hash does not match the reviewed artifact.")
    _require(dataset_hash == EXPECTED_DATASET_SHA256, "Dataset hash does not match the preserved six-observation dataset.")
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    evaluation = _validate_metrics(metrics, dataset_hash)
    with dataset_path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    _require(len(rows) == 6, "Expected exactly six original observations.")
    _require(all(row.get("weight_target_provenance") == "farm_manual_representative_sample_range" for row in rows), "Dataset provenance is incompatible.")
    _require(all(row.get("weight_target_semantics") == "observed_low_high_range_of_five_representative_prawns_not_mean" for row in rows), "Dataset range semantics are incompatible.")
    _require([int(row["culture_day"]) for row in rows] == [0, 7, 14, 21, 30, 45], "Unexpected DOC observations.")

    # Deserialize only after the expected artifact digest has been checked.
    bundle = joblib.load(model_path)
    _require(bundle.get("status") == STATUS, "Model status is incompatible.")
    _require(bundle.get("feature") == "culture_day", "Model feature is incompatible.")
    _require(bundle.get("target_semantics") == "observed_lower_and_upper_endpoints_of_five_representative_prawn_sample_range_not_means", "Model target semantics are incompatible.")
    _require(bundle.get("observed_doc_range") == [0, 45], "Model DOC range is incompatible.")
    _require(bundle.get("reproducibility", {}).get("input_sha256") == dataset_hash, "Model training input does not match the dataset.")
    forest = bundle.get("candidate_models", {}).get("random_forest_log")
    _require(isinstance(forest, dict), "Fitted random_forest_log candidate is missing.")
    for model_key in ("lower_model", "upper_model"):
        model = forest.get(model_key)
        _require(isinstance(model, TransformedTargetRegressor), f"{model_key} is not a transformed-target regressor.")
        _require(getattr(model.func, "__name__", "") == "log" and getattr(model.inverse_func, "__name__", "") == "exp", f"{model_key} transform is incompatible.")
        estimator = getattr(model, "regressor_", None)
        _require(isinstance(estimator, RandomForestRegressor) and len(estimator.estimators_) == 300 and estimator.n_features_in_ == 1, f"{model_key} forest structure is incompatible.")
        _require(estimator.random_state == 20261117 and estimator.n_jobs == 1, f"{model_key} reproducibility configuration is incompatible.")
    return bundle, {"observation_count": len(rows), "culture_count": 1, "evaluation": evaluation}, dataset_hash, model_hash


def build_manifest(model_path: Path = MODEL_PATH, dataset_path: Path = DATASET_PATH, metrics_path: Path = METRICS_PATH) -> dict[str, Any]:
    _, details, dataset_hash, model_hash = _validate_source(model_path, dataset_path, metrics_path)
    return {
        "schema_version": 1,
        "model_id": MODEL_ID,
        "model_version": MODEL_VERSION,
        "algorithm": "Two 300-tree RandomForestRegressor models with natural-log targets and natural-exponential inverse transform",
        "status": STATUS,
        "targets": [
            {"name": "min_weight_g", "unit": "g", "meaning": "observed lower endpoint of a five-prawn representative sample range"},
            {"name": "max_weight_g", "unit": "g", "meaning": "observed upper endpoint of a five-prawn representative sample range"},
        ],
        "input_features": [{"name": "culture_day", "unit": "DOC days", "type": "non-negative whole number", "supported_range": [0, 45]}],
        "dataset": {"filename": dataset_path.name, "sha256": dataset_hash, **{key: details[key] for key in ("observation_count", "culture_count")}},
        "model_artifact": {"filename": model_path.name, "sha256": model_hash},
        "evaluation": {
            "protocols": {
                "leave_one_out": {"held_out_events": 6, "description": "Six leave-one-out folds; training folds include later chronology and are descriptive only."},
                "chronological": {"initial_training_events": 3, "held_out_events": 3, "description": "Expanding-window evaluation over the final three events; descriptive only."},
            },
            "metrics_by_model": details["evaluation"],
            "metric_units": "MAE/RMSE in grams; guarded R-squared is dimensionless; endpoint ordering violations are counts.",
            "candidate_selection": "No candidate is selected as validated or best; Random Forest is provisioned as an experimental candidate only.",
        },
        "limitations": [
            "Six weekly observations represent one documented experimental chronology; no independent-culture validation is available.",
            "The dataset has no culture_id field; culture_count reflects the documented single chronology, not a partitionable culture sample.",
            "LOO includes future observations in some folds and chronological evaluation has only three held-out events.",
            "Metrics are descriptive only and do not establish biological accuracy, generalization, or farm readiness.",
            "No individual-prawn weights, traditional-pond weight observations, or verified event-matched sensor features are available.",
            "Outputs are sample-range endpoints, not individual weights, population bounds, feeding guidance, or harvest recommendations.",
        ],
    }


def provision(output_path: Path = MANIFEST_PATH, model_path: Path = MODEL_PATH, dataset_path: Path = DATASET_PATH, metrics_path: Path = METRICS_PATH) -> str:
    manifest = build_manifest(model_path, dataset_path, metrics_path)
    payload = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Provision a hash-verified offline experimental endpoint-model manifest; does not modify Android.")
    parser.add_argument("--output", type=Path, default=MANIFEST_PATH)
    args = parser.parse_args()
    manifest_hash = provision(args.output)
    print(f"Manifest: {args.output}")
    print(f"Manifest SHA-256: {manifest_hash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
