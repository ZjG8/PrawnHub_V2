"""Train/export one-hour sensor forecasts from a Firebase history JSON export.

The input is a Firebase export containing /ShrimpHub/history records. This script is
offline-only: it never writes to Firebase or changes source data.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

TARGETS = ("temperature", "tds", "turbidity", "waterLevel")
LAGS = (1, 2, 4)
HORIZON_MINUTES = 60
TOLERANCE_MINUTES = 15
MIN_SAMPLES = 80


def millis(value: object) -> int | None:
    try:
        number = int(float(str(value)))
        return number * 1000 if 1_000_000_000 <= number < 10_000_000_000 else number
    except (TypeError, ValueError):
        return None


def number(value: object) -> float | None:
    try:
        answer = float(value)
        return answer if math.isfinite(answer) else None
    except (TypeError, ValueError):
        return None


def records(history: object) -> pd.DataFrame:
    rows = history.values() if isinstance(history, dict) else history if isinstance(history, list) else []
    output = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        marker = str(row.get("dataStatus", row.get("status", ""))).lower()
        if "simulated" in marker or "reconstruction" in marker:
            continue
        timestamp = millis(row.get("timestamp", row.get("time")))
        if timestamp is None:
            continue
        values = {name: number(row.get(name)) for name in TARGETS}
        if any(value is not None for value in values.values()):
            output.append({"timestamp": timestamp, **values})
    frame = pd.DataFrame(output)
    if frame.empty:
        return frame
    frame = frame.sort_values("timestamp").drop_duplicates("timestamp", keep="last")
    frame["time"] = pd.to_datetime(frame["timestamp"], unit="ms", utc=True)
    return frame.set_index("time")[list(TARGETS)].sort_index()


def feature_frame(frame: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    # A regular index avoids treating irregular rows as equally spaced samples.
    regular = frame.resample("15min").mean()
    features = pd.DataFrame(index=regular.index)
    for target in TARGETS:
        for lag in LAGS:
            features[f"{target}_lag_{lag}"] = regular[target].shift(lag)
        features[f"{target}_mean_4"] = regular[target].shift(1).rolling(4).mean()
    minute = features.index.hour * 60 + features.index.minute
    features["hour_sin"] = np.sin(2 * np.pi * minute / 1440)
    features["hour_cos"] = np.cos(2 * np.pi * minute / 1440)
    features["day_of_week"] = features.index.dayofweek
    names = list(features.columns)
    return features, names


def export_tree(tree: RandomForestRegressor) -> dict:
    t = tree.tree_
    return {"left": t.children_left.tolist(), "right": t.children_right.tolist(),
            "feature": t.feature.tolist(), "threshold": t.threshold.tolist(),
            "value": [float(v[0][0]) for v in t.value]}


def score(actual: np.ndarray, predicted: np.ndarray, baseline: np.ndarray) -> dict:
    return {"mae": float(mean_absolute_error(actual, predicted)),
            "rmse": float(mean_squared_error(actual, predicted) ** .5),
            "r2": float(r2_score(actual, predicted)),
            "baseline_mae": float(mean_absolute_error(actual, baseline)),
            "beats_baseline": bool(mean_absolute_error(actual, predicted) < mean_absolute_error(actual, baseline))}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("history_json", type=Path, help="Firebase history export or full database export")
    parser.add_argument("--output", type=Path, default=Path("app/src/main/assets/sensor_forecast_model.json"))
    parser.add_argument("--metrics", type=Path, default=Path("docs/sensor-forecast-metrics.json"))
    args = parser.parse_args()
    raw = json.loads(args.history_json.read_text(encoding="utf-8"))
    history = raw.get("ShrimpHub", {}).get("history", raw) if isinstance(raw, dict) else raw
    frame = records(history)
    if frame.empty:
        raise SystemExit("No valid, non-simulated sensor records were found.")
    features, names = feature_frame(frame)
    labels = frame.resample("15min").mean().shift(-4)  # exactly one hour in the regular timeline
    complete = features.notna().all(axis=1)
    models, metrics = {}, {}
    for target in TARGETS:
        usable = complete & labels[target].notna()
        x, y = features.loc[usable], labels.loc[usable, target]
        if len(x) < MIN_SAMPLES:
            metrics[target] = {"status": "unavailable", "reason": f"Need {MIN_SAMPLES} valid rows; found {len(x)}."}
            continue
        train_end, validation_end = int(len(x) * .6), int(len(x) * .8)
        train_x, train_y = x.iloc[:train_end], y.iloc[:train_end]
        validation_x, validation_y = x.iloc[train_end:validation_end], y.iloc[train_end:validation_end]
        test_x, test_y = x.iloc[validation_end:], y.iloc[validation_end:]
        candidates = []
        for leaf_size in (1, 2, 4):
            candidate = RandomForestRegressor(n_estimators=80, min_samples_leaf=leaf_size, random_state=2026, n_jobs=-1)
            candidate.fit(train_x, train_y)
            candidates.append((mean_absolute_error(validation_y, candidate.predict(validation_x)), leaf_size))
        _, leaf_size = min(candidates, key=lambda item: item[0])
        model = RandomForestRegressor(n_estimators=80, min_samples_leaf=leaf_size, random_state=2026, n_jobs=-1)
        model.fit(x.iloc[:validation_end], y.iloc[:validation_end])
        prediction = model.predict(test_x)
        baseline = test_x[f"{target}_lag_4"].to_numpy()
        metrics[target] = {"status": "available", "train_rows": len(train_x), "validation_rows": len(validation_x), "test_rows": len(test_x), "selected_min_samples_leaf": leaf_size, **score(test_y.to_numpy(), prediction, baseline)}
        if metrics[target]["beats_baseline"]:
            models[target] = {"trees": [export_tree(tree) for tree in model.estimators_]}
        else:
            metrics[target]["status"] = "not_deployed_beats_baseline_false"
    artifact = {"format": 1, "created_utc": pd.Timestamp.now(tz="UTC").isoformat(), "horizon_minutes": HORIZON_MINUTES,
                "interval_minutes": 15, "feature_names": names, "targets": models, "metrics": metrics}
    args.metrics.parent.mkdir(parents=True, exist_ok=True); args.output.parent.mkdir(parents=True, exist_ok=True)
    args.metrics.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    args.output.write_text(json.dumps(artifact, separators=(",", ":")), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
