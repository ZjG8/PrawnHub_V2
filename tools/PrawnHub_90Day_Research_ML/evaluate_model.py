"""Chronological holdout evaluation, grouped by DOC across all treatments."""
from __future__ import annotations

import json
from pathlib import Path

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from train_model import FEATURES, TARGET, TEST_DOCS, TRAIN_DOCS, create_pipeline, load_dataset

ROOT = Path(__file__).resolve().parent
RESULTS_PATH = ROOT / "evaluation.json"


def evaluate() -> dict[str, object]:
    data = load_dataset()
    train = data[data["doc"].isin(TRAIN_DOCS)].copy()
    test = data[data["doc"].isin(TEST_DOCS)].copy()
    if set(train["doc"]) != TRAIN_DOCS or set(test["doc"]) != TEST_DOCS:
        raise ValueError("Chronological train/test split is incomplete.")
    if set(train["doc"]) & set(test["doc"]):
        raise ValueError("A DOC value occurs in both train and test partitions.")
    model = create_pipeline().fit(train[FEATURES], train[TARGET])
    prediction = model.predict(test[FEATURES])
    actual = test[TARGET].to_numpy()
    result = {
        "protocol": "chronological holdout; all four treatment groups at a DOC stay in the same split",
        "train_docs": sorted(TRAIN_DOCS),
        "test_docs": sorted(TEST_DOCS),
        "train_observations": int(len(train)),
        "test_observations": int(len(test)),
        "mae_g": float(mean_absolute_error(actual, prediction)),
        "rmse_g": float(mean_squared_error(actual, prediction) ** 0.5),
        "r2": float(r2_score(actual, prediction)) if len(actual) >= 2 else None,
        "predictions": [
            {
                "doc": int(row.doc),
                "stocking_density_pcs_m2": int(row.stocking_density_pcs_m2),
                "probiotic_treatment": row.probiotic_treatment,
                "actual_mean_weight_g": float(row.mean_weight_g),
                "predicted_mean_weight_g": float(float(value)),
            }
            for row, value in zip(test.itertuples(index=False), prediction)
        ],
        "interpretation": (
            "Descriptive holdout metrics only: eight group means from two DOC dates and four ponds in one study."
        ),
    }
    RESULTS_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
