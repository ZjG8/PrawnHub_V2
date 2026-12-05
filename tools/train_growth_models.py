"""Train experimental growth models only after safety validation succeeds."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from validate_growth_training_data import culture_partition_ids, validate_csv, write_report


def feature_value(row: dict[str, str], feature: str) -> float:
    if feature == "culture_day":
        return float(row[feature])
    return float(row.get(feature) or row.get(feature + "_daily_mean"))


def culture_splits(rows: list[dict[str, str]]) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    # Deterministic whole-culture partition; no row is shared across sets.
    train_ids, validation_ids, test_ids = culture_partition_ids(rows)
    train = [row for row in rows if row["culture_id"] in train_ids]
    validation = [row for row in rows if row["culture_id"] in validation_ids]
    test = [row for row in rows if row["culture_id"] in test_ids]
    if not train or not validation or not test:
        raise ValueError("Culture-level split produced an empty training, validation, or test partition.")
    groups = (set(row["culture_id"] for row in train), set(row["culture_id"] for row in validation), set(row["culture_id"] for row in test))
    if groups[0] & groups[1] or groups[0] & groups[2] or groups[1] & groups[2]:
        raise ValueError("Culture leakage detected between training, validation, and test partitions.")
    return train, validation, test


def score(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    return {"mae_g": float(mean_absolute_error(actual, predicted)), "rmse_g": float(mean_squared_error(actual, predicted) ** 0.5), "r2": float(r2_score(actual, predicted))}


def main() -> int:
    parser = argparse.ArgumentParser(description="Train guarded experimental growth models.")
    parser.add_argument("dataset", nargs="?", type=Path, default=Path("tools/data/prawnhub_growth_dataset_prepared_v1.csv"))
    parser.add_argument("--report", type=Path, default=Path("tools/data/growth_model_readiness_report.md"))
    parser.add_argument("--metrics", type=Path, default=Path("tools/data/growth_model_metrics.json"))
    args = parser.parse_args()
    validation = validate_csv(args.dataset)
    write_report(validation, args.report)
    if not validation.ready:
        print("Training blocked. See readiness report: " + str(args.report))
        return 2
    try:
        train, validation_rows, test = culture_splits(validation.valid_rows)
    except ValueError as error:
        print("Training blocked: " + str(error))
        return 2
    names = validation.feature_names
    x_train = np.array([[feature_value(row, name) for name in names] for row in train])
    y_train = np.array([float(row["measured_weight_g"]) for row in train])
    metrics: dict[str, object] = {"status": "experimental_not_deployed", "features": names, "split": {"train_cultures": sorted({r['culture_id'] for r in train}), "validation_cultures": sorted({r['culture_id'] for r in validation_rows}), "test_cultures": sorted({r['culture_id'] for r in test})}, "models": {}}
    x_validation = np.array([[feature_value(row, feature) for feature in names] for row in validation_rows])
    y_validation = np.array([float(row["measured_weight_g"]) for row in validation_rows])
    candidates = (("linear_regression", LinearRegression()), ("random_forest", RandomForestRegressor(n_estimators=200, min_samples_leaf=2, random_state=2026, n_jobs=-1)))
    fitted: dict[str, object] = {}
    for name, model in candidates:
        model.fit(x_train, y_train)
        fitted[name] = model
        metrics["models"][name] = {"validation": score(y_validation, model.predict(x_validation))}
    selected_name = min(fitted, key=lambda name: metrics["models"][name]["validation"]["mae_g"])
    x_test = np.array([[feature_value(row, feature) for feature in names] for row in test])
    y_test = np.array([float(row["measured_weight_g"]) for row in test])
    metrics["selected_by_validation"] = selected_name
    metrics["final_test"] = {"model": selected_name, **score(y_test, fitted[selected_name].predict(x_test))}
    args.metrics.parent.mkdir(parents=True, exist_ok=True)
    args.metrics.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    print("Experimental metrics written to " + str(args.metrics) + "; no Android model was created or deployed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
