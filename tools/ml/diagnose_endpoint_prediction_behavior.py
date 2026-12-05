"""Describe, without validating, DOC-only experimental endpoint-model behavior."""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import joblib
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ml.endpoint_range_experiment import (  # noqa: E402
    DEFAULT_DATASET,
    DEFAULT_OUTPUT,
    PROJECT_ROOT,
    load_dataset,
    ordered_pair,
)

DEFAULT_CSV = DEFAULT_OUTPUT / "endpoint_prediction_behavior.csv"
DEFAULT_REPORT = PROJECT_ROOT / "tools" / "data" / "prawnhub_ml_behavior_diagnostic.md"
EPSILON = 1e-12


def predict_all_docs(bundle: dict[str, object]) -> dict[str, list[dict[str, float]]]:
    """Predict every in-range whole DOC for every stored experimental candidate."""
    start, end = bundle["observed_doc_range"]
    docs = np.arange(int(start), int(end) + 1, dtype=float).reshape(-1, 1)
    predictions: dict[str, list[dict[str, float]]] = {}
    for name, candidate in bundle["candidate_models"].items():
        low_values = candidate["lower_model"].predict(docs)
        high_values = candidate["upper_model"].predict(docs)
        rows = []
        for doc, raw_low, raw_high in zip(docs[:, 0], low_values, high_values, strict=True):
            low, high = ordered_pair(float(raw_low), float(raw_high))
            rows.append({"culture_day": int(doc), "predicted_min_weight_g": low, "predicted_max_weight_g": high})
        predictions[name] = rows
    return predictions


def contiguous_docs(docs: list[int]) -> str:
    if not docs:
        return "none"
    groups: list[tuple[int, int]] = []
    start = previous = docs[0]
    for value in docs[1:]:
        if value == previous + 1:
            previous = value
        else:
            groups.append((start, previous))
            start = previous = value
    groups.append((start, previous))
    return ", ".join(str(first) if first == last else f"{first}-{last}" for first, last in groups)


def behavior_summary(rows: list[dict[str, float]]) -> dict[str, object]:
    min_deltas = [rows[index]["predicted_min_weight_g"] - rows[index - 1]["predicted_min_weight_g"] for index in range(1, len(rows))]
    max_deltas = [rows[index]["predicted_max_weight_g"] - rows[index - 1]["predicted_max_weight_g"] for index in range(1, len(rows))]
    flat_steps = [rows[index]["culture_day"] for index, (low, high) in enumerate(zip(min_deltas, max_deltas), start=1) if abs(low) <= EPSILON and abs(high) <= EPSILON]
    decreases = [rows[index]["culture_day"] for index, (low, high) in enumerate(zip(min_deltas, max_deltas), start=1) if low < -EPSILON or high < -EPSILON]
    positive_steps = [abs(value) for value in min_deltas + max_deltas if abs(value) > EPSILON]
    jump_cutoff = 3 * float(np.median(positive_steps)) if positive_steps else math.inf
    sudden_jumps = [rows[index]["culture_day"] for index, (low, high) in enumerate(zip(min_deltas, max_deltas), start=1) if max(abs(low), abs(high)) > jump_cutoff]
    return {
        "min_non_decreasing": not any(value < -EPSILON for value in min_deltas),
        "max_non_decreasing": not any(value < -EPSILON for value in max_deltas),
        "endpoints_ordered": all(row["predicted_min_weight_g"] <= row["predicted_max_weight_g"] + EPSILON for row in rows),
        "flat_step_docs": flat_steps,
        "decreasing_step_docs": decreases,
        "sudden_jump_docs": sudden_jumps,
        "largest_min_daily_change_g": max((abs(value) for value in min_deltas), default=0.0),
        "largest_max_daily_change_g": max((abs(value) for value in max_deltas), default=0.0),
        "jump_definition": "daily endpoint change greater than three times the median non-zero absolute daily endpoint change",
    }


def write_csv(path: Path, predictions: dict[str, list[dict[str, float]]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["status", "candidate_model", "culture_day", "predicted_min_weight_g", "predicted_max_weight_g", "min_daily_change_g", "max_daily_change_g", "endpoints_ordered"])
        writer.writeheader()
        for name, rows in predictions.items():
            previous = None
            for row in rows:
                writer.writerow({"status": "experimental_not_validated_not_for_farm_decisions", "candidate_model": name, **row, "min_daily_change_g": "" if previous is None else f"{row['predicted_min_weight_g'] - previous['predicted_min_weight_g']:.9g}", "max_daily_change_g": "" if previous is None else f"{row['predicted_max_weight_g'] - previous['predicted_max_weight_g']:.9g}", "endpoints_ordered": str(row["predicted_min_weight_g"] <= row["predicted_max_weight_g"]).lower()})
                previous = row


def write_report(path: Path, rows: list[object], predictions: dict[str, list[dict[str, float]]], summaries: dict[str, dict[str, object]], csv_path: Path) -> None:
    reference_docs = [0, 7, 14, 21, 30, 45]
    actual = {row.culture_day: row for row in rows}
    lines = ["# PrawnHub Experimental Endpoint Prediction Behavior Diagnostic", "", "**Status: EXPERIMENTAL ONLY — NOT VALIDATED FOR FARM, FEEDING, OR HARVEST DECISIONS.**", "", "This diagnostic describes the behavior of the existing DOC-only candidate models. It does not add observations, tune any candidate, or establish predictive accuracy.", "", "## Scope", "", "- Predictions were generated for every whole DOC from 0 through 45 for `median_baseline`, `linear_log`, and `random_forest_log`.", "- Each result is an estimated lower/upper endpoint for a five-prawn representative-sample range, not an average weight or individual-prawn prediction.", f"- Detailed results: `{csv_path.relative_to(PROJECT_ROOT)}`.", "", "## Behavior checks", "", "| Candidate | Min non-decreasing | Max non-decreasing | Min ≤ max at every DOC | Flat step endpoints | Decreasing step endpoints | Sudden-jump endpoints |", "|---|---|---|---|---|---|---|"]
    for name, summary in summaries.items():
        lines.append(f"| {name} | {summary['min_non_decreasing']} | {summary['max_non_decreasing']} | {summary['endpoints_ordered']} | {contiguous_docs(summary['flat_step_docs'])} | {contiguous_docs(summary['decreasing_step_docs'])} | {contiguous_docs(summary['sudden_jump_docs'])} |")
    lines.extend(["", "A step endpoint is the DOC reached after a daily change. Flat and decreasing values are reported mechanically; a sudden jump uses the documented within-candidate rule: daily endpoint change greater than three times the median non-zero absolute daily endpoint change.", "", "## Recorded-range comparison", "", "The following compares candidate estimates at the six recorded DOC values against the original recorded ranges. It is descriptive only; these are not independent validation data.", "", "| DOC | Actual recorded min–max (g) | Candidate | Predicted min–max (g) |", "|---:|---:|---|---:|"])
    for doc in reference_docs:
        actual_row = actual[doc]
        for name, values in predictions.items():
            predicted = values[doc]
            lines.append(f"| {doc} | {actual_row.min_weight_g:.6f}–{actual_row.max_weight_g:.6f} | {name} | {predicted['predicted_min_weight_g']:.6f}–{predicted['predicted_max_weight_g']:.6f} |")
    final_actual = actual[45]
    median_final = predictions["median_baseline"][45]
    linear_final = predictions["linear_log"][45]
    forest_final = predictions["random_forest_log"][45]
    lines.extend(["", "## Findings and limitations", "", f"- The median baseline is completely flat at DOC 1–45 and remains {median_final['predicted_min_weight_g']:.6f}–{median_final['predicted_max_weight_g']:.6f} g at DOC 45; this is a reference behavior, not biological growth.", f"- `linear_log` has sudden jumps at DOC {contiguous_docs(summaries['linear_log']['sudden_jump_docs'])} and reaches {linear_final['predicted_min_weight_g']:.6f}–{linear_final['predicted_max_weight_g']:.6f} g at DOC 45, versus the recorded {final_actual.min_weight_g:.6f}–{final_actual.max_weight_g:.6f} g range. This large mismatch is implausible behavior for this tiny experiment, not a result to tune away.", f"- `random_forest_log` has the reported plateaus and reaches {forest_final['predicted_min_weight_g']:.6f}–{forest_final['predicted_max_weight_g']:.6f} g at DOC 45, still below the recorded lower endpoint. Its stepwise behavior is reported rather than corrected.", "- Six observations from one chronology cannot validate candidate behavior, establish biological plausibility, or support farm decisions.", "- LOO mixes later observations into training folds and is not reliable time-series validation. The existing chronological evaluation has only three held-out events.", "- DOC is the only feature. No RRL values, synthetic data, or unverified sensor features were used.", "- Do not integrate these artifacts into Android or use them for farm, feeding, or harvest decisions.", ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def run_diagnostic(artifact: Path, dataset: Path, csv_path: Path, report_path: Path) -> dict[str, object]:
    bundle = joblib.load(artifact)
    if bundle.get("status") != "experimental_not_validated_not_for_farm_decisions":
        raise ValueError("Artifact does not have the required experimental status.")
    predictions = predict_all_docs(bundle)
    summaries = {name: behavior_summary(values) for name, values in predictions.items()}
    rows = load_dataset(dataset)
    write_csv(csv_path, predictions)
    write_report(report_path, rows, predictions, summaries, csv_path)
    return {"predictions": predictions, "summaries": summaries}


def main() -> int:
    parser = argparse.ArgumentParser(description="Describe experimental endpoint-model behavior without validating or tuning it.")
    parser.add_argument("--artifact", type=Path, default=DEFAULT_OUTPUT / "endpoint_experiment_models.joblib")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--output-csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    result = run_diagnostic(args.artifact, args.dataset, args.output_csv, args.report)
    print(json.dumps({"status": "experimental_not_validated_not_for_farm_decisions", "candidates": sorted(result["summaries"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
