"""
PrawnHub DOC-only growth baseline.

This is a small prototype using culture day (DOC) to estimate prawn weight.
It is NOT a validated production model. The six target weights are midpoints
of reported ranges, not exact measured means.

Run from the project root:
    py tools\train_growth_baseline.py
"""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import LeaveOneOut, cross_val_predict


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / "tools" / "data" / "prawnhub_growth_dataset_prepared_v1.csv"
OUTPUT_DIR = PROJECT_ROOT / "tools" / "data"
MODEL_FILE = OUTPUT_DIR / "growth_baseline_model.joblib"
PREDICTIONS_FILE = OUTPUT_DIR / "growth_baseline_predictions.csv"
REPORT_FILE = OUTPUT_DIR / "growth_baseline_report.txt"

DOC_COLUMN = "culture_day"
TARGET_COLUMN = "estimated_midpoint_g_not_exact"


def main():
    print("=" * 60)
    print("PRAWNHUB DOC-ONLY GROWTH BASELINE")
    print("=" * 60)

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Prepared dataset not found:\n{DATA_FILE}\n"
            "Run tools\\prepare_growth_dataset.py first."
        )

    data = pd.read_csv(DATA_FILE)

    required = [DOC_COLUMN, TARGET_COLUMN, "sampling_date_ph",
                "reported_average_weight_range"]
    missing = [column for column in required if column not in data.columns]
    if missing:
        raise ValueError(f"Missing required CSV columns: {missing}")

    data[DOC_COLUMN] = pd.to_numeric(data[DOC_COLUMN], errors="coerce")
    data[TARGET_COLUMN] = pd.to_numeric(data[TARGET_COLUMN], errors="coerce")
    clean = data.dropna(subset=[DOC_COLUMN, TARGET_COLUMN]).copy()
    clean = clean[(clean[DOC_COLUMN] >= 0) & (clean[TARGET_COLUMN] > 0)]
    clean = clean.sort_values(DOC_COLUMN).reset_index(drop=True)

    if len(clean) < 3:
        raise ValueError(
            f"Only {len(clean)} usable observations. At least 3 are required "
            "for this demonstration baseline."
        )
    if clean[DOC_COLUMN].duplicated().any():
        raise ValueError("Duplicate culture_day values found. Review the dataset.")

    X = clean[[DOC_COLUMN]].to_numpy(dtype=float)
    y = clean[TARGET_COLUMN].to_numpy(dtype=float)

    # Leave-one-out is used because the dataset is very small.
    # These scores are highly uncertain with only six observations.
    loo = LeaveOneOut()
    cv_raw = cross_val_predict(LinearRegression(), X, y, cv=loo)
    cv_clipped = np.maximum(cv_raw, 0.0)

    cv_mae = mean_absolute_error(y, cv_clipped)
    cv_rmse = np.sqrt(mean_squared_error(y, cv_clipped))

    # Fit the final prototype on all available growth observations.
    model = LinearRegression()
    model.fit(X, y)

    # Show fitted values on the training observations for inspection only.
    fitted_raw = model.predict(X)
    fitted_clipped = np.maximum(fitted_raw, 0.0)

    results = clean[
        ["sampling_date_ph", DOC_COLUMN, "reported_average_weight_range",
         TARGET_COLUMN]
    ].copy()
    results["baseline_fitted_weight_g"] = fitted_clipped
    results["leave_one_out_estimate_g"] = cv_clipped
    results["leave_one_out_absolute_error_g"] = np.abs(y - cv_clipped)
    results.to_csv(PREDICTIONS_FILE, index=False)

    # Save model using joblib, supplied by scikit-learn.
    import joblib
    joblib.dump(model, MODEL_FILE)

    min_doc = int(clean[DOC_COLUMN].min())
    max_doc = int(clean[DOC_COLUMN].max())
    report_lines = [
        "PRAWNHUB DOC-ONLY GROWTH BASELINE REPORT",
        "=" * 55,
        f"Observations used: {len(clean)}",
        f"Culture day range: DOC {min_doc} to DOC {max_doc}",
        f"Target: {TARGET_COLUMN} (grams)",
        "Input: culture_day (DOC) only",
        "",
        "MODEL",
        "-" * 55,
        "Algorithm: Linear Regression",
        f"Formula: estimated_weight_g = {model.intercept_:.8f} "
        f"+ ({model.coef_[0]:.8f} * DOC)",
        "Negative predictions are clipped to 0 g when displayed.",
        "",
        "LEAVE-ONE-OUT CROSS-VALIDATION (exploratory only)",
        "-" * 55,
        f"MAE: {cv_mae:.6f} g",
        f"RMSE: {cv_rmse:.6f} g",
        "",
        "LIMITATIONS",
        "-" * 55,
        "- Only six growth observations are available.",
        "- Target values are midpoints of reported weight ranges, not exact means.",
        "- Leave-one-out results are unstable with this very small dataset.",
        "- The model uses DOC only; it does not learn sensor or feeding effects.",
        "- Do not describe these metrics as proof of reliable predictive accuracy.",
        "- Do not use this prototype for farm operation or harvest decisions.",
        f"- Predictions are intended only within the observed DOC range "
        f"({min_doc} to {max_doc}).",
        "",
        "OUTPUT FILES",
        "-" * 55,
        str(MODEL_FILE),
        str(PREDICTIONS_FILE),
        str(REPORT_FILE),
    ]
    REPORT_FILE.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    print(f"Loaded observations: {len(clean)}")
    print(f"DOC range: {min_doc} to {max_doc}")
    print(f"LOOCV MAE:  {cv_mae:.6f} g")
    print(f"LOOCV RMSE: {cv_rmse:.6f} g")
    print("\nSaved:")
    print(f"- {MODEL_FILE}")
    print(f"- {PREDICTIONS_FILE}")
    print(f"- {REPORT_FILE}")
    print("\nWARNING: This is an exploratory prototype, not a validated model.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        sys.exit(1)
