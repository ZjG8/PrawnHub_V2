"""Culture-disjoint experimental training for future PrawnHub farm observations."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
from pathlib import Path

import joblib
import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import sklearn

from assess_multiculture_readiness import ReadinessCriteria, assess_readiness, culture_partitions, load_observation_files

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = PROJECT_ROOT / "tools" / "ml" / "artifacts" / "multiculture_training"
STATUS = "experimental_not_validated_not_for_farm_decisions"
MODEL_ID = "prawnhub-multiculture-experimental"
MODEL_VERSION = "1"


class TrainingRefused(RuntimeError):
    pass


def factories() -> dict[str, object]:
    return {"median_baseline": lambda: DummyRegressor(strategy="median"), "linear_regression": LinearRegression, "random_forest": lambda: RandomForestRegressor(n_estimators=200, random_state=20261117, n_jobs=1)}


def assert_disjoint_partitions(partitions: dict[str, list[str]]) -> None:
    groups = [set(cultures) for cultures in partitions.values()]
    if any(first & second for index, first in enumerate(groups) for second in groups[index + 1:]):
        raise TrainingRefused("Culture-level partition overlap detected; artifact creation refused.")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def target_rows(rows: list[dict[str, str]], workflow: str) -> list[dict[str, str]]:
    kind = "sample_range" if workflow == "range_endpoints" else "individual_weight"
    return [row for row in rows if row["observation_type"].strip() == kind]


def workflow_issues(rows: list[dict[str, str]], workflow: str, criteria: ReadinessCriteria) -> list[str]:
    cultures = {row["culture_id"].strip() for row in rows}
    events = {(row["culture_id"].strip(), row["sampling_event_id"].strip()) for row in rows}
    per_culture = {culture: sum(1 for event_culture, _ in events if event_culture == culture) for culture in cultures}
    minimum = criteria.min_range_events if workflow == "range_endpoints" else criteria.min_individual_weights
    noun = "sample-range events" if workflow == "range_endpoints" else "measured individual weights"
    issues = []
    if not rows:
        issues.append(f"No {workflow} target records are available.")
    if len(cultures) < criteria.min_independent_cultures:
        issues.append(f"Need {criteria.min_independent_cultures} independent cultures for {workflow}; found {len(cultures)}.")
    if any(count < criteria.min_events_per_culture for count in per_culture.values()):
        issues.append(f"Each {workflow} culture needs {criteria.min_events_per_culture} events.")
    if len(rows) < minimum:
        issues.append(f"Need {minimum} {noun}; found {len(rows)}.")
    return issues


def metrics(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float | None]:
    """Return descriptive regression metrics; R² is withheld for degenerate targets."""
    result: dict[str, float | None] = {"mae_g": float(mean_absolute_error(actual, predicted)), "rmse_g": float(mean_squared_error(actual, predicted) ** 0.5), "r2": None}
    if len(actual) >= 2 and len(set(actual.tolist())) > 1:
        result["r2"] = float(r2_score(actual, predicted))
    return result


def doc_range_metrics(rows: list[dict[str, str]], actual: np.ndarray, predicted: np.ndarray) -> dict[str, dict[str, float | None]]:
    """Describe error by DOC range without silently scoring empty ranges."""
    ranges = {"doc_0_14": (0, 14), "doc_15_30": (15, 30), "doc_31_plus": (31, float("inf"))}
    return {name: metrics(actual[indexes], predicted[indexes]) for name, (low, high) in ranges.items() if (indexes := [index for index, row in enumerate(rows) if low <= int(row["culture_day"]) <= high])}


def fit_and_score(model_factory: object, train: list[dict[str, str]], evaluation: list[dict[str, str]], target: str) -> tuple[object, dict[str, object]]:
    model = model_factory()
    x_train = np.array([[float(row["culture_day"])] for row in train])
    y_train = np.array([float(row[target]) for row in train])
    x_eval = np.array([[float(row["culture_day"])] for row in evaluation])
    y_eval = np.array([float(row[target]) for row in evaluation])
    model.fit(x_train, y_train)
    predicted = np.asarray(model.predict(x_eval), dtype=float)
    by_culture = {}
    for culture in sorted({row["culture_id"] for row in evaluation}):
        indexes = [index for index, row in enumerate(evaluation) if row["culture_id"] == culture]
        by_culture[culture] = metrics(y_eval[indexes], predicted[indexes])
    return model, {"overall": metrics(y_eval, predicted), "per_culture": by_culture, "per_doc_range": doc_range_metrics(evaluation, y_eval, predicted)}


def train_workflow(rows: list[dict[str, str]], workflow: str, criteria: ReadinessCriteria) -> dict[str, object]:
    eligible_rows = target_rows(rows, workflow)
    issues = workflow_issues(eligible_rows, workflow, criteria)
    if issues:
        raise TrainingRefused(" ".join(issues))
    train, validation, test = culture_partitions(eligible_rows, criteria)
    targets = ("min_weight_g", "max_weight_g") if workflow == "range_endpoints" else ("individual_weight_g",)
    candidates = {}
    for name, factory in factories().items():
        validation_scores, test_scores, fitted = {}, {}, {}
        for target in targets:
            validation_model, validation_score = fit_and_score(factory, train, validation, target)
            final_model, test_score = fit_and_score(factory, train + validation, test, target)
            validation_scores[target] = validation_score
            test_scores[target] = test_score
            fitted[target] = final_model
        candidates[name] = {"validation": validation_scores, "test": test_scores, "models": fitted}
    selected = min(candidates, key=lambda name: np.mean([candidates[name]["validation"][target]["overall"]["mae_g"] for target in targets]))
    for name, candidate in candidates.items():
        candidate["test_vs_median_baseline"] = {target: {"mae_difference_g": candidate["test"][target]["overall"]["mae_g"] - candidates["median_baseline"]["test"][target]["overall"]["mae_g"], "rmse_difference_g": candidate["test"][target]["overall"]["rmse_g"] - candidates["median_baseline"]["test"][target]["overall"]["rmse_g"]} for target in targets}
    partitions = {"train": sorted({r["culture_id"] for r in train}), "validation": sorted({r["culture_id"] for r in validation}), "test": sorted({r["culture_id"] for r in test})}
    assert_disjoint_partitions(partitions)
    return {"workflow": workflow, "targets": targets, "candidate_models": candidates, "selected_by_validation_only": selected, "partition_cultures": partitions, "sample_counts": {"train": len(train), "validation": len(validation), "test": len(test)}, "culture_count": len({r["culture_id"] for r in eligible_rows})}


def _run_validated_rows(rows: list[dict[str, str]], output: Path, criteria: ReadinessCriteria = ReadinessCriteria(), input_paths: list[Path] | None = None) -> dict[str, object]:
    assessment = assess_readiness(rows, criteria)
    if not assessment["ready"]:
        raise TrainingRefused("Training refused by readiness assessment. " + " ".join(assessment["issues"]))
    workflows, refusals = {}, {}
    for workflow in ("range_endpoints", "individual_weight"):
        try:
            workflows[workflow] = train_workflow(rows, workflow, criteria)
        except TrainingRefused as error:
            refusals[workflow] = str(error)
    if not workflows:
        raise TrainingRefused("Training refused. " + " ".join(refusals.values()))
    for workflow in workflows.values():
        assert_disjoint_partitions(workflow["partition_cultures"])
    output.mkdir(parents=True, exist_ok=True)
    artifact = output / "multiculture_experimental_models.joblib"
    serializable = {}
    for name, workflow in workflows.items():
        serializable[name] = {key: value for key, value in workflow.items() if key != "candidate_models"}
        serializable[name]["candidate_metrics"] = {candidate: {"validation": data["validation"], "test": data["test"]} for candidate, data in workflow["candidate_models"].items()}
    model_configuration = {name: factory().get_params() for name, factory in factories().items()}
    reproducibility = {"python_version": platform.python_version(), "scikit_learn_version": sklearn.__version__, "random_forest_random_state": 20261117, "model_configuration": model_configuration, "input_csv_sha256": {str(path): sha256(path) for path in input_paths or []}, "split_unit": "culture_id", "selection": "validation MAE only; test scores are not used for selection"}
    target_manifest = {name: {"targets": list(workflow["targets"])} for name, workflow in workflows.items()}
    supported_doc_range = [min(int(row["culture_day"]) for row in rows), max(int(row["culture_day"]) for row in rows)]
    bundle = {"status": STATUS, "model_id": MODEL_ID, "model_version": MODEL_VERSION, "feature_definitions": ["culture_day"], "reproducibility": reproducibility, "workflows": workflows, "refused_workflows": refusals}
    joblib.dump(bundle, artifact)
    metadata = output / "multiculture_training_metadata.json"
    metadata.write_text(json.dumps({"status": STATUS, "model_id": MODEL_ID, "model_version": MODEL_VERSION, "feature_definitions": ["culture_day"], "supported_culture_day_range": supported_doc_range, "workflows": target_manifest, "artifact_sha256": sha256(artifact)}, indent=2) + "\n", encoding="utf-8")
    return {"artifact": artifact, "metadata": metadata, "assessment": assessment, "workflows": workflows, "refusals": refusals}


def run_training(input_paths: list[Path], output: Path, criteria: ReadinessCriteria = ReadinessCriteria()) -> dict[str, object]:
    """Public training entry point: all externally supplied rows are validator-loaded."""
    return _run_validated_rows(load_observation_files(input_paths), output, criteria, input_paths)


def write_report(path: Path, result: dict[str, object] | None, refusal: str | None, input_paths: list[Path]) -> None:
    lines = ["# PrawnHub Experimental Multi-Culture Training Pipeline", "", "**Status: EXPERIMENTAL ONLY — NOT VALIDATED FOR FARM, FEEDING, OR HARVEST DECISIONS.**", "", "This pipeline uses only future farm collection records validated by the collection validator. It keeps `sample_range` endpoint targets separate from actual `individual_weight` targets, and uses `culture_id` as the only split unit.", "", "## Commands", "", "```powershell", "python tools/ml/train_multiculture_models.py --input-glob 'tools/data/future_observations/*.csv'", "python -m unittest tools/ml/test_train_multiculture_models.py tools/ml/test_assess_multiculture_readiness.py tools/ml/test_validate_ml_observation_collection.py tools/ml/test_endpoint_range_experiment.py", "```", "", f"Input files found: {len(input_paths)}.", ""]
    if refusal:
        lines.extend(["## Current result", "", "Training was refused; no model artifacts were written.", "", f"- {refusal}", ""])
    else:
        lines.extend(["## Experimental outputs", "", f"- Artifact: `{result['artifact'].relative_to(PROJECT_ROOT)}`", f"- Metadata: `{result['metadata'].relative_to(PROJECT_ROOT)}`", "- Candidate selection uses validation MAE only; untouched culture-disjoint test results are reported in metadata.", "- Passing configured collection thresholds does not establish scientific validity, accuracy, or farm applicability.", ""])
    lines.extend(["## Safeguards and limitations", "", "- No rows from one culture can occur in more than one train, validation, or test partition.", "- Range endpoints are never converted into individual-prawn weights.", "- RRL/literature labels and unverified sensor features are rejected by the upstream validator.", "- This does not modify original observations, Android, Firebase, or ESP32 code.", "- Independent cultures meeting a minimum count are still not proof of scientific validity; review design, provenance, and held-out results before any future use.", ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run culture-disjoint experimental training only when future collection data is eligible.")
    parser.add_argument("--input-glob", default="tools/data/future_observations/*.csv")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=PROJECT_ROOT / "tools" / "data" / "prawnhub_ml_training_pipeline_report.md")
    args = parser.parse_args()
    paths = sorted(PROJECT_ROOT.glob(args.input_glob))
    try:
        result = run_training(paths, args.output)
    except TrainingRefused as error:
        write_report(args.report, None, str(error), paths)
        print("Training refused: " + str(error))
        return 0
    write_report(args.report, result, None, paths)
    print("Experimental artifacts written: " + str(result["artifact"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
