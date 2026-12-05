"""Fail-closed local inference for trusted experimental multi-culture artifacts only."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any
import joblib, numpy as np
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TRUSTED_ARTIFACT_ROOT = PROJECT_ROOT / "tools" / "ml" / "artifacts" / "multiculture_training"
TRUSTED_ARTIFACT_DIGESTS: dict[str, str] = {}
STATUS = "experimental_not_validated_not_for_farm_decisions"; MODEL_ID = "prawnhub-multiculture-experimental"; MODEL_VERSION = "1"
FEATURES = ["culture_day"]
WORKFLOW_TARGETS = {"range_endpoints": ("min_weight_g", "max_weight_g"), "individual_weight": ("individual_weight_g",)}
LIMITATIONS = ["Experimental only; not validated for farm, feeding, or harvest decisions.", "No biological-accuracy claim or confidence interval is provided.", "Range endpoints and individual weights are separate targets and are never converted."]
ENDPOINT_ARTIFACT_PATH = PROJECT_ROOT / "tools" / "ml" / "artifacts" / "endpoint_experiment_models.joblib"
ENDPOINT_MANIFEST_PATH = PROJECT_ROOT / "tools" / "ml" / "artifacts" / "endpoint_range_experiment_manifest.json"
ENDPOINT_MODEL_ID = "prawnhub-growth-sample-range-rf"
ENDPOINT_MODEL_VERSION = "1"
ENDPOINT_ARTIFACT_SHA256 = "32fdfad916580c4777c6fab45e120e1b6d79b22ecb218585b6d477262c773ed0"
ENDPOINT_DATASET_SHA256 = "48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3"
ENDPOINT_MANIFEST_SHA256 = "a6b9a5cc9ea5fe621f5931748398d705a33096018ebdf11632ee54c473f7e2a0"
class InferenceRejected(ValueError): pass
def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1048576), b""): digest.update(chunk)
    return digest.hexdigest()
def validate_request(request: dict[str, Any]) -> tuple[str, int]:
    if not isinstance(request, dict) or set(request) != {"workflow", "culture_day", "weight_unit"}: raise InferenceRejected("Request must contain only workflow, culture_day, and weight_unit.")
    workflow, day = request["workflow"], request["culture_day"]
    if not isinstance(workflow, str) or workflow not in WORKFLOW_TARGETS: raise InferenceRejected("Unsupported workflow.")
    if isinstance(day, bool) or not isinstance(day, int) or day < 0: raise InferenceRejected("culture_day must be a non-negative whole number.")
    if request["weight_unit"] != "g": raise InferenceRejected("weight_unit must be g.")
    return workflow, day
def trusted_path(path: Path, root: Path) -> Path:
    try: resolved, trusted = path.resolve(strict=True), root.resolve(strict=True)
    except OSError as error: raise InferenceRejected("A trusted artifact or metadata file is unavailable.") from error
    if not resolved.is_file() or not resolved.is_relative_to(trusted): raise InferenceRejected("Artifact and metadata must be inside the trusted artifact directory.")
    return resolved
def validate_metadata(value: Any) -> dict[str, Any]:
    fields = {"status", "model_id", "model_version", "feature_definitions", "supported_culture_day_range", "workflows", "artifact_sha256"}
    if not isinstance(value, dict) or set(value) != fields: raise InferenceRejected("Metadata fields are invalid.")
    if value["status"] != STATUS or value["model_id"] != MODEL_ID or value["model_version"] != MODEL_VERSION or value["feature_definitions"] != FEATURES: raise InferenceRejected("Metadata identity is incompatible.")
    bounds, workflows = value["supported_culture_day_range"], value["workflows"]
    if not isinstance(value["artifact_sha256"], str) or len(value["artifact_sha256"]) != 64 or not isinstance(bounds, list) or len(bounds) != 2 or any(isinstance(x,bool) or not isinstance(x,int) for x in bounds) or bounds[0] < 0 or bounds[0] > bounds[1]: raise InferenceRejected("Metadata hash or DOC range is invalid.")
    if not isinstance(workflows, dict) or not workflows or set(workflows) - set(WORKFLOW_TARGETS): raise InferenceRejected("Metadata workflows are invalid.")
    for workflow, manifest in workflows.items():
        if not isinstance(manifest, dict) or set(manifest) != {"targets"} or manifest["targets"] != list(WORKFLOW_TARGETS[workflow]): raise InferenceRejected("Metadata target manifest is invalid.")
    return value
def load_compatible_model(artifact_path: Path, metadata_path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    artifact_path, metadata_path = trusted_path(artifact_path, TRUSTED_ARTIFACT_ROOT), trusted_path(metadata_path, TRUSTED_ARTIFACT_ROOT)
    try: metadata = validate_metadata(json.loads(metadata_path.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, TypeError, InferenceRejected) as error: raise InferenceRejected("Metadata could not be validated.") from error
    expected_digest = TRUSTED_ARTIFACT_DIGESTS.get(artifact_path.name)
    if not expected_digest or sha256(artifact_path) != expected_digest: raise InferenceRejected("Artifact hash does not match the pinned trust anchor.")
    try: artifact = joblib.load(artifact_path)
    except Exception as error: raise InferenceRejected("Trusted artifact could not be loaded.") from error
    if not isinstance(artifact, dict) or any(artifact.get(k) != metadata[k] for k in ("status","model_id","model_version","feature_definitions")): raise InferenceRejected("Artifact identity is incompatible with metadata.")
    return artifact, metadata
def predict(request: dict[str, Any], artifact_path: Path, metadata_path: Path) -> dict[str, Any]:
    workflow, day = validate_request(request); artifact, metadata = load_compatible_model(artifact_path, metadata_path); low, high = metadata["supported_culture_day_range"]
    if not low <= day <= high: raise InferenceRejected(f"culture_day {day} is outside the supported range {low}-{high}.")
    try:
        record = artifact["workflows"][workflow]; models = record["candidate_models"][record["selected_by_validation_only"]]["models"]; targets = WORKFLOW_TARGETS[workflow]
        if list(record.get("targets", ())) != list(targets) or metadata["workflows"][workflow]["targets"] != list(targets) or set(models) != set(targets): raise InferenceRejected("Artifact target manifest is incompatible.")
        values = {}
        for target in targets:
            output = np.asarray(models[target].predict(np.array([[day]], dtype=float)))
            if output.size != 1 or not np.issubdtype(output.dtype, np.number) or not np.isfinite(output.reshape(-1)[0]): raise InferenceRejected("Model prediction must be one finite numeric value per target.")
            values[target] = float(output.reshape(-1)[0])
            if values[target] < 0: raise InferenceRejected("Model prediction weights must be non-negative.")
    except InferenceRejected: raise
    except Exception as error: raise InferenceRejected("Prediction failed safely; no fallback was used.") from error
    if workflow == "range_endpoints" and values["min_weight_g"] > values["max_weight_g"]: raise InferenceRejected("Range endpoints are reversed.")
    return {"prediction_status":"experimental_prediction_not_for_farm_decisions","workflow":workflow,"model_id":MODEL_ID,"model_version":MODEL_VERSION,"supported_culture_day_range":[low,high],"prediction":values,"limitations":list(LIMITATIONS)}


def validate_endpoint_manifest(value: Any) -> dict[str, Any]:
    fields = {"schema_version", "model_id", "model_version", "algorithm", "status", "targets", "input_features", "dataset", "model_artifact", "evaluation", "limitations"}
    if not isinstance(value, dict) or set(value) != fields: raise InferenceRejected("Endpoint manifest fields are invalid.")
    if value["schema_version"] != 1 or value["model_id"] != ENDPOINT_MODEL_ID or value["model_version"] != ENDPOINT_MODEL_VERSION or value["status"] != STATUS: raise InferenceRejected("Endpoint model identity is incompatible.")
    if value["targets"] != [
        {"name": "min_weight_g", "unit": "g", "meaning": "observed lower endpoint of a five-prawn representative sample range"},
        {"name": "max_weight_g", "unit": "g", "meaning": "observed upper endpoint of a five-prawn representative sample range"},
    ]: raise InferenceRejected("Endpoint targets are incompatible.")
    features = value["input_features"]
    if features != [{"name": "culture_day", "unit": "DOC days", "type": "non-negative whole number", "supported_range": [0, 45]}]: raise InferenceRejected("Endpoint feature contract is incompatible.")
    dataset, artifact = value["dataset"], value["model_artifact"]
    if not isinstance(dataset, dict) or dataset.get("sha256") != ENDPOINT_DATASET_SHA256 or dataset.get("observation_count") != 6 or dataset.get("culture_count") != 1: raise InferenceRejected("Endpoint dataset provenance is incompatible.")
    if not isinstance(artifact, dict) or artifact.get("filename") != ENDPOINT_ARTIFACT_PATH.name or artifact.get("sha256") != ENDPOINT_ARTIFACT_SHA256: raise InferenceRejected("Endpoint artifact manifest is incompatible.")
    if not isinstance(value["evaluation"], dict) or not isinstance(value["limitations"], list) or not value["limitations"]: raise InferenceRejected("Endpoint evaluation or limitations are missing.")
    return value


def validate_endpoint_pair(min_output: Any, max_output: Any) -> dict[str, float]:
    values: dict[str, float] = {}
    for name, output in (("min_weight_g", min_output), ("max_weight_g", max_output)):
        array = np.asarray(output)
        if array.size != 1 or not np.issubdtype(array.dtype, np.number): raise InferenceRejected("Endpoint prediction must be one finite numeric value per target.")
        number = float(array.reshape(-1)[0])
        if not np.isfinite(number): raise InferenceRejected("Endpoint prediction must be finite.")
        if number < 0: raise InferenceRejected("Endpoint prediction weights must be non-negative.")
        values[name] = number
    if values["min_weight_g"] > values["max_weight_g"]: raise InferenceRejected("Range endpoints are reversed.")
    return values


def load_endpoint_range_model() -> tuple[dict[str, Any], dict[str, Any]]:
    """Load only the provisioned endpoint artifact after checking both trust anchors."""
    try:
        manifest_bytes = ENDPOINT_MANIFEST_PATH.read_bytes()
        if not ENDPOINT_MANIFEST_SHA256 or hashlib.sha256(manifest_bytes).hexdigest() != ENDPOINT_MANIFEST_SHA256:
            raise InferenceRejected("Endpoint manifest hash does not match the pinned trust anchor.")
        manifest = validate_endpoint_manifest(json.loads(manifest_bytes.decode("utf-8")))
        if sha256(ENDPOINT_ARTIFACT_PATH) != ENDPOINT_ARTIFACT_SHA256:
            raise InferenceRejected("Endpoint artifact hash does not match the pinned trust anchor.")
    except InferenceRejected: raise
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError) as error: raise InferenceRejected("Endpoint manifest or artifact is unavailable or malformed.") from error
    try: bundle = joblib.load(ENDPOINT_ARTIFACT_PATH)
    except Exception as error: raise InferenceRejected("Pinned endpoint artifact could not be loaded.") from error
    if not isinstance(bundle, dict) or bundle.get("status") != STATUS or bundle.get("feature") != "culture_day" or bundle.get("target_semantics") != "observed_lower_and_upper_endpoints_of_five_representative_prawn_sample_range_not_means" or bundle.get("observed_doc_range") != [0, 45] or bundle.get("reproducibility", {}).get("input_sha256") != ENDPOINT_DATASET_SHA256:
        raise InferenceRejected("Pinned endpoint artifact identity is incompatible.")
    models = bundle.get("candidate_models", {}).get("random_forest_log")
    if not isinstance(models, dict): raise InferenceRejected("Pinned endpoint Random Forest candidate is missing.")
    for key in ("lower_model", "upper_model"):
        model = models.get(key)
        forest = getattr(model, "regressor_", None)
        if not isinstance(model, TransformedTargetRegressor) or getattr(model.func, "__name__", "") != "log" or getattr(model.inverse_func, "__name__", "") != "exp" or not isinstance(forest, RandomForestRegressor) or len(forest.estimators_) != 300 or forest.n_features_in_ != 1 or forest.random_state != 20261117:
            raise InferenceRejected("Pinned endpoint model structure is incompatible.")
    return bundle, manifest


def predict_endpoint_range(request: dict[str, Any]) -> dict[str, Any]:
    workflow, day = validate_request(request)
    if workflow != "range_endpoints": raise InferenceRejected("Endpoint manifest supports only range_endpoints.")
    if not 0 <= day <= 45: raise InferenceRejected("culture_day is outside the supported range 0-45.")
    bundle, manifest = load_endpoint_range_model()
    model_pair = bundle["candidate_models"]["random_forest_log"]
    features = np.array([[day]], dtype=float)
    try:
        minimum = model_pair["lower_model"].predict(features)
        maximum = model_pair["upper_model"].predict(features)
        values = validate_endpoint_pair(minimum, maximum)
    except InferenceRejected: raise
    except Exception as error: raise InferenceRejected("Endpoint prediction failed safely; no fallback was used.") from error
    return {"prediction_status": "experimental_prediction_not_for_farm_decisions", "workflow": workflow, "model_id": manifest["model_id"], "model_version": manifest["model_version"], "supported_culture_day_range": [0, 45], "prediction": values, "limitations": list(manifest["limitations"])}
