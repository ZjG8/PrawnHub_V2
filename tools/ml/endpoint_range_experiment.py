"""Experimental DOC-only interval-endpoint regressions for PrawnHub.

This module is deliberately isolated from Android and Firebase. It models the
recorded lower and upper endpoints of five-prawn sample ranges; it never
converts them into an average-weight target or a farm recommendation.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import joblib
import numpy as np
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import LeaveOneOut
from sklearn.compose import TransformedTargetRegressor


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATASET = PROJECT_ROOT / "tools" / "data" / "prawnhub_ml_training_dataset.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "tools" / "ml" / "artifacts"
DEFAULT_REPORT = PROJECT_ROOT / "tools" / "data" / "prawnhub_ml_experiment_report.md"


@dataclass(frozen=True)
class Observation:
    sampling_date_ph: str
    culture_day: int
    sample_size_prawns: int
    min_weight_g: float
    max_weight_g: float
    reported_range: str


class MedianRegressor:
    """Simple training-fold median baseline with a scikit-learn-like API."""

    def fit(self, _features: np.ndarray, targets: np.ndarray) -> "MedianRegressor":
        self.value_ = float(np.median(targets))
        return self

    def predict(self, features: np.ndarray) -> np.ndarray:
        return np.full(len(features), self.value_, dtype=float)


def ordered_pair(lower: float, upper: float) -> tuple[float, float]:
    """Return finite endpoint predictions in nondecreasing order."""
    if not math.isfinite(lower) or not math.isfinite(upper):
        raise ValueError("Endpoint model produced a non-finite prediction.")
    return min(lower, upper), max(lower, upper)


def number(row: dict[str, str], column: str) -> float:
    try:
        value = float((row.get(column) or "").strip())
    except ValueError as error:
        raise ValueError(f"{column} must be numeric.") from error
    if not math.isfinite(value):
        raise ValueError(f"{column} must be finite.")
    return value


def parse_rows(rows: list[dict[str, str]], fieldnames: list[str] | None = None) -> list[Observation]:
    required = {"sampling_date_ph", "culture_day", "sample_size_prawns", "minWeightG", "maxWeightG"}
    columns = set(fieldnames or (rows[0].keys() if rows else []))
    missing = required - columns
    if missing:
        raise ValueError("Dataset is missing required columns: " + ", ".join(sorted(missing)))
    observations: list[Observation] = []
    seen: set[tuple[str, int]] = set()
    for line, row in enumerate(rows, start=2):
        doc_value = number(row, "culture_day")
        count_value = number(row, "sample_size_prawns")
        low = number(row, "minWeightG")
        high = number(row, "maxWeightG")
        if doc_value < 0 or doc_value != int(doc_value):
            raise ValueError(f"Row {line}: culture_day must be a non-negative whole number.")
        if count_value < 1 or count_value != int(count_value):
            raise ValueError(f"Row {line}: sample_size_prawns must be a positive whole number.")
        if low <= 0 or high < low:
            raise ValueError(f"Row {line}: minWeightG/maxWeightG must be positive and ordered.")
        date = (row.get("sampling_date_ph") or "").strip()
        if not date:
            raise ValueError(f"Row {line}: sampling_date_ph is required.")
        key = (date, int(doc_value))
        if key in seen:
            raise ValueError(f"Row {line}: duplicate sampling_date_ph/culture_day observation.")
        seen.add(key)
        observations.append(Observation(date, int(doc_value), int(count_value), low, high, (row.get("reported_range") or "").strip()))
    if len(observations) < 4:
        raise ValueError("At least four actual sampling observations are needed for this experiment.")
    return sorted(observations, key=lambda item: (item.culture_day, item.sampling_date_ph))


def load_dataset(path: Path) -> list[Observation]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return parse_rows(list(reader), reader.fieldnames)


def model_factories() -> dict[str, Callable[[], object]]:
    return {
        "median_baseline": lambda: DummyRegressor(strategy="median"),
        "linear_log": lambda: TransformedTargetRegressor(regressor=LinearRegression(), func=np.log, inverse_func=np.exp),
        "random_forest_log": lambda: TransformedTargetRegressor(
            regressor=RandomForestRegressor(n_estimators=300, min_samples_leaf=1, random_state=20261117, n_jobs=1),
            func=np.log,
            inverse_func=np.exp,
        ),
    }


def json_safe_configuration(value: object) -> object:
    """Return a deterministic, JSON-serializable model configuration."""
    return json.loads(json.dumps(value, default=lambda item: getattr(item, "__name__", repr(item)), sort_keys=True))


def make_arrays(rows: list[Observation]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    features = np.array([[row.culture_day] for row in rows], dtype=float)
    lower = np.array([row.min_weight_g for row in rows], dtype=float)
    upper = np.array([row.max_weight_g for row in rows], dtype=float)
    return features, lower, upper


def fit_pair(factory: Callable[[], object], features: np.ndarray, lower: np.ndarray, upper: np.ndarray) -> tuple[object, object]:
    low_model, high_model = factory(), factory()
    low_model.fit(features, lower)
    high_model.fit(features, upper)
    return low_model, high_model


def predict_pair(low_model: object, high_model: object, features: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    raw_low = np.asarray(low_model.predict(features), dtype=float)
    raw_high = np.asarray(high_model.predict(features), dtype=float)
    pairs = [ordered_pair(low, high) for low, high in zip(raw_low, raw_high, strict=True)]
    return np.array([pair[0] for pair in pairs]), np.array([pair[1] for pair in pairs])


def guarded_r2(actual: np.ndarray, predicted: np.ndarray) -> float | None:
    """Return R² only when it is defined for at least two non-constant targets."""
    if len(actual) == 0 or len(actual) < 2 or len(predicted) != len(actual) or np.all(actual == actual[0]):
        return None
    return float(r2_score(actual, predicted))


def metrics(actual_low: np.ndarray, actual_high: np.ndarray, predicted_low: np.ndarray, predicted_high: np.ndarray) -> dict[str, float | None]:
    errors_low = predicted_low - actual_low
    errors_high = predicted_high - actual_high
    return {
        "min_mae_g": float(mean_absolute_error(actual_low, predicted_low)),
        "max_mae_g": float(mean_absolute_error(actual_high, predicted_high)),
        "combined_mae_g": float(np.mean(np.abs(np.concatenate((errors_low, errors_high))))),
        "min_rmse_g": float(np.sqrt(np.mean(np.square(errors_low)))),
        "max_rmse_g": float(np.sqrt(np.mean(np.square(errors_high)))),
        "combined_rmse_g": float(np.sqrt(np.mean(np.square(np.concatenate((errors_low, errors_high)))))),
        "min_mean_signed_error_g": float(np.mean(errors_low)),
        "max_mean_signed_error_g": float(np.mean(errors_high)),
        "min_r2": guarded_r2(actual_low, predicted_low),
        "max_r2": guarded_r2(actual_high, predicted_high),
        "combined_r2": guarded_r2(np.concatenate((actual_low, actual_high)), np.concatenate((predicted_low, predicted_high))),
        "endpoint_ordering_violations": int(np.count_nonzero(predicted_low > predicted_high)),
    }


def leave_one_out(factory: Callable[[], object], features: np.ndarray, lower: np.ndarray, upper: np.ndarray) -> tuple[np.ndarray, np.ndarray, dict[str, float]]:
    predicted_low = np.zeros(len(features), dtype=float)
    predicted_high = np.zeros(len(features), dtype=float)
    for train_index, held_index in LeaveOneOut().split(features):
        low_model, high_model = fit_pair(factory, features[train_index], lower[train_index], upper[train_index])
        low, high = predict_pair(low_model, high_model, features[held_index])
        predicted_low[held_index[0]], predicted_high[held_index[0]] = low[0], high[0]
    return predicted_low, predicted_high, metrics(lower, upper, predicted_low, predicted_high)


def chronological(factory: Callable[[], object], features: np.ndarray, lower: np.ndarray, upper: np.ndarray, minimum_train_rows: int = 3) -> tuple[np.ndarray, np.ndarray, np.ndarray, dict[str, float]]:
    held = np.arange(minimum_train_rows, len(features))
    predictions_low, predictions_high = [], []
    for index in held:
        low_model, high_model = fit_pair(factory, features[:index], lower[:index], upper[:index])
        low, high = predict_pair(low_model, high_model, features[index:index + 1])
        predictions_low.append(low[0])
        predictions_high.append(high[0])
    low_array, high_array = np.array(predictions_low), np.array(predictions_high)
    return held, low_array, high_array, metrics(lower[held], upper[held], low_array, high_array)


def write_predictions(path: Path, rows: list[Observation], models: dict[str, dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        fields = ["sampling_date_ph", "culture_day", "sample_size_prawns", "actual_min_weight_g", "actual_max_weight_g", "reported_range", "candidate_model", "loocv_predicted_min_weight_g", "loocv_predicted_max_weight_g", "loocv_min_prediction_error_g", "loocv_max_prediction_error_g", "chronological_predicted_min_weight_g", "chronological_predicted_max_weight_g", "chronological_min_prediction_error_g", "chronological_max_prediction_error_g"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for model_name, summary in models.items():
            chrono_map = {int(index): (summary["chronological_low"][position], summary["chronological_high"][position]) for position, index in enumerate(summary["chronological_indices"])}
            for index, row in enumerate(rows):
                low, high = summary["loo_low"][index], summary["loo_high"][index]
                chrono = chrono_map.get(index)
                writer.writerow({
                    "sampling_date_ph": row.sampling_date_ph, "culture_day": row.culture_day, "sample_size_prawns": row.sample_size_prawns,
                    "actual_min_weight_g": f"{row.min_weight_g:.9g}", "actual_max_weight_g": f"{row.max_weight_g:.9g}", "reported_range": row.reported_range,
                    "candidate_model": model_name, "loocv_predicted_min_weight_g": f"{low:.9g}", "loocv_predicted_max_weight_g": f"{high:.9g}",
                    "loocv_min_prediction_error_g": f"{low - row.min_weight_g:.9g}", "loocv_max_prediction_error_g": f"{high - row.max_weight_g:.9g}",
                    "chronological_predicted_min_weight_g": "" if chrono is None else f"{chrono[0]:.9g}", "chronological_predicted_max_weight_g": "" if chrono is None else f"{chrono[1]:.9g}",
                    "chronological_min_prediction_error_g": "" if chrono is None else f"{chrono[0] - row.min_weight_g:.9g}", "chronological_max_prediction_error_g": "" if chrono is None else f"{chrono[1] - row.max_weight_g:.9g}",
                })


def write_report(path: Path, result: dict[str, object]) -> None:
    rows = result["rows"]
    lines = [
        "# PrawnHub Experimental Range-Endpoint ML Report", "",
        "**Status: EXPERIMENTAL ONLY — NOT VALIDATED FOR FARM, FEEDING, OR HARVEST DECISIONS.**", "",
        "## Dataset and method", "",
        f"- Input: `{result['dataset']}`", f"- Actual weekly sampling events: {len(rows)}", "- Feature: `culture_day` (DOC) only.",
        "- Separate regressors predict recorded `minWeightG` and `maxWeightG`; these are five-prawn representative-sample range endpoints, not average weights.",
        "- No RRL references, sensor features, synthetic data, duplicated rows, midpoint targets, or individual-prawn labels were used.",
        "- Positive targets were log-transformed for the linear and Random Forest regressors because the observed endpoints span milligrams to grams. The median baseline is evaluated in grams without a target transform.",
        "- Each predicted pair is ordered after prediction: `predicted_min_weight_g = min(raw lower, raw upper)` and `predicted_max_weight_g = max(raw lower, raw upper)`.", "",
        "## Evaluation", "",
        "Leave-one-out (LOO) fits each endpoint model on five observations and predicts the held-out event. Because its training folds include observations later than the held-out date, LOO is not reliable time-series validation here. Chronological evaluation uses the first three events for the first prediction, then expanding prior history for each later event. It has only three held-out predictions.", "",
        "| Model | LOO combined MAE / RMSE (g) | LOO guarded R² (min / max / combined) | Chronological combined MAE / RMSE (g) | Chronological guarded R² (min / max / combined) | Ordering violations |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, summary in result["models"].items():
        loo = summary["loo_metrics"]
        chrono = summary["chronological_metrics"]
        loo_r2 = " / ".join("n/a" if loo[key] is None else f"{loo[key]:.6f}" for key in ("min_r2", "max_r2", "combined_r2"))
        chrono_r2 = " / ".join("n/a" if chrono[key] is None else f"{chrono[key]:.6f}" for key in ("min_r2", "max_r2", "combined_r2"))
        order_violations = loo["endpoint_ordering_violations"] + chrono["endpoint_ordering_violations"]
        lines.append(f"| {name} | {loo['combined_mae_g']:.6f} / {loo['combined_rmse_g']:.6f} | {loo_r2} | {chrono['combined_mae_g']:.6f} / {chrono['combined_rmse_g']:.6f} | {chrono_r2} | {order_violations} |")
    baseline_loo = result["models"]["median_baseline"]["loo_metrics"]["combined_mae_g"]
    baseline_chrono = result["models"]["median_baseline"]["chronological_metrics"]["combined_mae_g"]
    lines.extend(["", "## Comparison with the median baseline", "",
        "| Candidate | LOO combined MAE difference vs median (g) | Chronological combined MAE difference vs median (g) |",
        "|---|---:|---:|",
    ])
    for name, candidate in result["models"].items():
        lines.append(f"| {name} | {candidate['loo_metrics']['combined_mae_g'] - baseline_loo:+.6f} | {candidate['chronological_metrics']['combined_mae_g'] - baseline_chrono:+.6f} |")
    selected = "median_baseline"
    lines.extend(["", "No candidate is declared best: selecting one based on these same tiny-sample scores would be circular. The artifact preserves all candidates for experimental inspection.", "",
        "## Prediction errors for the median reference", "", "The generated CSV records signed errors as prediction minus recorded endpoint, in grams. Positive errors over-predict; negative errors under-predict.", "",
        "| DOC | Actual min–max (g) | LOO predicted min–max (g) | Min error (g) | Max error (g) |",
        "|---:|---:|---:|---:|---:|",
    ])
    summary = result["models"][selected]
    for index, row in enumerate(rows):
        low, high = summary["loo_low"][index], summary["loo_high"][index]
        lines.append(f"| {row.culture_day} | {row.min_weight_g:.6f}–{row.max_weight_g:.6f} | {low:.6f}–{high:.6f} | {low - row.min_weight_g:+.6f} | {high - row.max_weight_g:+.6f} |")
    reproducibility = result["reproducibility"]
    lines.extend(["", "RMSE is shown because it highlights large errors that MAE can mask; neither metric estimates future performance with this dataset.", "", "## Artifacts and reproducibility", "", f"- Model bundle: `{result['model_artifact']}`", f"- Prediction detail: `{result['predictions_file']}`", f"- Input SHA-256: `{reproducibility['input_sha256']}`", f"- Python: `{reproducibility['python_version']}`; scikit-learn: `{reproducibility['scikit_learn_version']}`.", f"- Candidate configuration: `{json.dumps(reproducibility['model_configuration'], sort_keys=True)}`", "- Reproduce from repository root: `python tools/ml/endpoint_range_experiment.py`", "- Query a candidate bundle: `python tools/ml/predict_endpoint_range.py --culture-day 21 --candidate-model median_baseline`", "- Compare regenerated input hash and configuration before interpreting a rerun.", "",
        "## Limitations", "", "- Six chronological observations are not an independent training/validation/test dataset; no culture/batch identifiers establish independent cycles.", "- Range endpoints describe a small representative sample. They are not a population mean, an individual-prawn measurement, or a harvest-readiness target.", "- LOO and the three-point chronological scores are highly unstable and are not estimates of reliable generalization.", "- DOC is the only feature. No verified time-matched sensor summaries are available in the input dataset.", "- Predictions outside DOC 0–45 are extrapolation and the supplied prediction script rejects them unless explicitly overridden for inspection.", "- Do not integrate this artifact into Android or use it for farm decisions.", ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def run_experiment(dataset: Path, output_directory: Path, report: Path | None = None) -> dict[str, object]:
    rows = load_dataset(dataset)
    features, lower, upper = make_arrays(rows)
    output_directory.mkdir(parents=True, exist_ok=True)
    model_configuration = {name: json_safe_configuration(factory().get_params(deep=True)) for name, factory in model_factories().items()}
    reproducibility = {"input_sha256": hashlib.sha256(dataset.read_bytes()).hexdigest(), "python_version": platform.python_version(), "scikit_learn_version": sklearn.__version__, "model_configuration": model_configuration, "evaluation": {"loo": "LeaveOneOut on six events; descriptive only", "chronological": "expanding window; first 3 events train and 3 events held out; descriptive only"}}
    results: dict[str, object] = {"dataset": str(dataset.relative_to(PROJECT_ROOT) if dataset.is_relative_to(PROJECT_ROOT) else dataset), "rows": rows, "models": {}, "reproducibility": reproducibility}
    for name, factory in model_factories().items():
        loo_low, loo_high, loo_metrics = leave_one_out(factory, features, lower, upper)
        chrono_indices, chrono_low, chrono_high, chrono_metrics = chronological(factory, features, lower, upper)
        results["models"][name] = {"loo_low": loo_low, "loo_high": loo_high, "loo_metrics": loo_metrics, "chronological_indices": chrono_indices, "chronological_low": chrono_low, "chronological_high": chrono_high, "chronological_metrics": chrono_metrics}
    fitted_candidates = {}
    for name, factory in model_factories().items():
        low_model, high_model = fit_pair(factory, features, lower, upper)
        fitted_candidates[name] = {"lower_model": low_model, "upper_model": high_model}
    artifact = output_directory / "endpoint_experiment_models.joblib"
    joblib.dump({"status": "experimental_not_validated_not_for_farm_decisions", "feature": "culture_day", "target_semantics": "observed_lower_and_upper_endpoints_of_five_representative_prawn_sample_range_not_means", "observed_doc_range": [int(features.min()), int(features.max())], "reproducibility": reproducibility, "candidate_models": fitted_candidates}, artifact)
    predictions = output_directory / "endpoint_experiment_predictions.csv"
    write_predictions(predictions, rows, results["models"])
    metrics_file = output_directory / "endpoint_experiment_metrics.json"
    serializable = {name: {"loo_metrics": value["loo_metrics"], "chronological_metrics": value["chronological_metrics"]} for name, value in results["models"].items()}
    metrics_file.write_text(json.dumps({"status": "experimental_not_validated", "candidate_selection": "none; metrics are descriptive only", "reproducibility": reproducibility, "models": serializable}, indent=2) + "\n", encoding="utf-8")
    artifact_label = str(artifact.relative_to(PROJECT_ROOT)) if artifact.is_relative_to(PROJECT_ROOT) else str(artifact)
    predictions_label = str(predictions.relative_to(PROJECT_ROOT)) if predictions.is_relative_to(PROJECT_ROOT) else str(predictions)
    results.update({"model_artifact": artifact_label, "predictions_file": predictions_label})
    if report is not None:
        write_report(report, results)
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Run an experimental PrawnHub range-endpoint regression comparison.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--output-directory", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    result = run_experiment(args.dataset, args.output_directory, args.report)
    print("EXPERIMENTAL ONLY; not validated for farm decisions.")
    print("Candidate models retained without selecting a best model.")
    print("Report: " + str(args.report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
