"""
PrawnHub growth baseline evaluation and visualization.

Inputs:
    tools/data/growth_baseline_predictions.csv

Outputs:
    tools/data/growth_baseline_actual_vs_loo.png
    tools/data/growth_baseline_prediction_errors.png
    tools/data/growth_baseline_evaluation_report.txt

This script evaluates the exploratory DOC-only baseline. It does not train a
new model, modify Firebase, or make harvest recommendations.
"""

from pathlib import Path
import re
import sys

import pandas as pd
import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "tools" / "data"
INPUT_CSV = DATA_DIR / "growth_baseline_predictions.csv"

ACTUAL_VS_LOO_PNG = DATA_DIR / "growth_baseline_actual_vs_loo.png"
ERROR_PNG = DATA_DIR / "growth_baseline_prediction_errors.png"
REPORT_TXT = DATA_DIR / "growth_baseline_evaluation_report.txt"


def parse_weight_range(value):
    """Convert ranges such as '0.7–1 mg' or '0.6–0.8 g' to grams."""
    if pd.isna(value):
        raise ValueError("A reported weight range is blank.")

    text = str(value).strip().lower().replace(",", "")
    numbers = re.findall(r"\d+(?:\.\d+)?", text)

    if len(numbers) != 2:
        raise ValueError(f"Cannot read weight range: {value!r}")

    low, high = map(float, numbers)

    if "mg" in text:
        low /= 1000.0
        high /= 1000.0
    elif "g" not in text:
        raise ValueError(
            f"Weight unit is missing or unsupported in range: {value!r}"
        )

    if low < 0 or high < low:
        raise ValueError(f"Invalid weight range: {value!r}")

    return low, high


def main():
    print("=" * 60)
    print("PRAWNHUB GROWTH BASELINE EVALUATION")
    print("=" * 60)

    if not INPUT_CSV.exists():
        print(f"\nERROR: Input file not found:\n{INPUT_CSV}")
        print("Run tools/train_growth_baseline.py first.")
        return 1

    df = pd.read_csv(INPUT_CSV)

    required = [
        "sampling_date_ph",
        "culture_day",
        "reported_average_weight_range",
        "estimated_midpoint_g_not_exact",
        "leave_one_out_estimate_g",
        "leave_one_out_absolute_error_g",
    ]
    missing = [column for column in required if column not in df.columns]
    if missing:
        print("\nERROR: Required columns are missing:")
        for column in missing:
            print(f"- {column}")
        return 1

    if df.empty:
        print("\nERROR: The prediction CSV contains no rows.")
        return 1

    numeric_columns = [
        "culture_day",
        "estimated_midpoint_g_not_exact",
        "leave_one_out_estimate_g",
        "leave_one_out_absolute_error_g",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    if df[numeric_columns].isna().any().any():
        print("\nERROR: One or more required numeric values are invalid.")
        return 1

    parsed_ranges = df["reported_average_weight_range"].apply(parse_weight_range)
    df["range_min_g"] = parsed_ranges.apply(lambda pair: pair[0])
    df["range_max_g"] = parsed_ranges.apply(lambda pair: pair[1])

    df = df.sort_values("culture_day").reset_index(drop=True)

    doc = df["culture_day"]
    actual = df["estimated_midpoint_g_not_exact"]
    loo = df["leave_one_out_estimate_g"]
    errors = loo - actual
    abs_errors = errors.abs()

    mae = abs_errors.mean()
    rmse = (errors.pow(2).mean()) ** 0.5
    mean_error = errors.mean()

    # Chart 1: recorded ranges/midpoints versus leave-one-out predictions.
    fig, ax = plt.subplots(figsize=(10, 6))
    lower_error = actual - df["range_min_g"]
    upper_error = df["range_max_g"] - actual

    ax.errorbar(
        doc,
        actual,
        yerr=[lower_error, upper_error],
        fmt="o",
        capsize=5,
        markersize=7,
        label="Recorded weight range and midpoint",
    )
    ax.plot(
        doc,
        loo,
        marker="s",
        linestyle="--",
        linewidth=1.8,
        label="Leave-one-out estimate",
    )
    ax.set_title("PrawnHub: Recorded Growth vs. Baseline Estimates")
    ax.set_xlabel("Culture Day (DOC)")
    ax.set_ylabel("Average weight (g)")
    ax.set_xlim(left=min(0, doc.min() - 2))
    ax.set_ylim(bottom=0)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(ACTUAL_VS_LOO_PNG, dpi=160)
    plt.close(fig)

    # Chart 2: signed error for each held-out observation.
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.axhline(0, linewidth=1)
    ax.bar(doc.astype(str), errors)
    ax.set_title("PrawnHub: Leave-One-Out Prediction Errors")
    ax.set_xlabel("Culture Day (DOC)")
    ax.set_ylabel("Prediction error (estimate - recorded midpoint, g)")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(ERROR_PNG, dpi=160)
    plt.close(fig)

    lines = [
        "PRAWNHUB GROWTH BASELINE EVALUATION REPORT",
        "=" * 60,
        f"Observations evaluated: {len(df)}",
        f"Culture day range: DOC {doc.min()} to DOC {doc.max()}",
        "Model input: culture_day (DOC) only",
        "Evaluation estimates: leave-one-out cross-validation",
        "",
        "METRICS",
        "-" * 60,
        f"MAE: {mae:.6f} g",
        f"RMSE: {rmse:.6f} g",
        f"Mean signed error: {mean_error:.6f} g",
        "",
        "OBSERVATION DETAILS",
        "-" * 60,
    ]

    for _, row in df.iterrows():
        lines.append(
            f"DOC {int(row['culture_day'])}: "
            f"recorded range {row['reported_average_weight_range']}; "
            f"midpoint {row['estimated_midpoint_g_not_exact']:.6f} g; "
            f"LOOCV estimate {row['leave_one_out_estimate_g']:.6f} g; "
            f"absolute error {row['leave_one_out_absolute_error_g']:.6f} g"
        )

    lines.extend([
        "",
        "LIMITATIONS",
        "-" * 60,
        "- Only six growth observations are available.",
        "- Recorded targets are midpoints of reported ranges, not exact means.",
        "- Leave-one-out metrics are unstable with this very small dataset.",
        "- The model uses DOC only and does not learn sensor or feeding effects.",
        "- These results do not establish reliable predictive accuracy.",
        "- Do not use this prototype for farm operation or harvest decisions.",
        "- Interpret estimates only within the observed DOC range.",
        "",
        "GENERATED FILES",
        "-" * 60,
        str(ACTUAL_VS_LOO_PNG),
        str(ERROR_PNG),
        str(REPORT_TXT),
    ])

    REPORT_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"\nObservations evaluated: {len(df)}")
    print(f"MAE:  {mae:.6f} g")
    print(f"RMSE: {rmse:.6f} g")
    print("\nGenerated:")
    print(f"- {ACTUAL_VS_LOO_PNG}")
    print(f"- {ERROR_PNG}")
    print(f"- {REPORT_TXT}")
    print("\nWARNING: Exploratory evaluation only; not a validated growth model.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
