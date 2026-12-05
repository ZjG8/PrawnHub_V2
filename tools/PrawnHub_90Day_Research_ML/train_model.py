"""Train a small research Random Forest from the published Table 1 means."""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parent
DATASET = ROOT / "dataset.csv"
MODEL_DIR = ROOT / "model"
MODEL_PATH = MODEL_DIR / "growth_rf.joblib"
METADATA_PATH = MODEL_DIR / "metadata.json"
FEATURES = ["doc", "stocking_density_pcs_m2", "probiotic_treatment"]
TARGET = "mean_weight_g"
TRAIN_DOCS = {0, 30, 45, 60}
TEST_DOCS = {75, 90}


def load_dataset() -> pd.DataFrame:
    data = pd.read_csv(DATASET)
    required = set(FEATURES + [TARGET, "sd_g", "treatment_group"])
    if set(data.columns) != required:
        raise ValueError("Dataset columns do not match the expected published-data schema.")
    if len(data) != 24 or data.duplicated(FEATURES).any():
        raise ValueError("Expected 24 unique treatment-by-DOC observations.")
    if set(data["doc"]) != {0, 30, 45, 60, 75, 90}:
        raise ValueError("Unexpected DOC values in published dataset.")
    if set(data["stocking_density_pcs_m2"]) != {20, 40}:
        raise ValueError("Unexpected stocking density in published dataset.")
    if set(data["probiotic_treatment"]) != {"No", "Yes"}:
        raise ValueError("Unexpected probiotic treatment values.")
    if data[TARGET].isna().any() or (data[TARGET] <= 0).any():
        raise ValueError("Published mean weights must be positive numeric values.")
    return data


def create_pipeline() -> Pipeline:
    preprocess = ColumnTransformer(
        transformers=[
            ("density", OneHotEncoder(handle_unknown="ignore"), ["stocking_density_pcs_m2"]),
            ("probiotic", OneHotEncoder(handle_unknown="ignore"), ["probiotic_treatment"]),
            ("doc", "passthrough", ["doc"]),
        ],
        remainder="drop",
    )
    return Pipeline([
        ("features", preprocess),
        ("random_forest", RandomForestRegressor(
            n_estimators=300,
            min_samples_leaf=1,
            random_state=2026,
            n_jobs=1,
        )),
    ])


def train_final_model() -> dict[str, object]:
    data = load_dataset()
    model = create_pipeline()
    model.fit(data[FEATURES], data[TARGET])
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    metadata = {
        "model_type": "RandomForestRegressor",
        "model_file": MODEL_PATH.name,
        "training_rows": int(len(data)),
        "features": FEATURES,
        "target": TARGET,
        "training_doc_range": [int(data["doc"].min()), int(data["doc"].max())],
        "training_docs": sorted(int(value) for value in data["doc"].unique()),
        "source": "Kumari, Naik, and Reddy (2018), Table 1, p. 7682",
        "source_is_prawnhub_farm_data": False,
        "random_state": 2026,
        "n_estimators": 300,
        "validation_status": "research demonstration; single study and four ponds; not farm validated",
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


if __name__ == "__main__":
    info = train_final_model()
    print(json.dumps(info, indent=2))
