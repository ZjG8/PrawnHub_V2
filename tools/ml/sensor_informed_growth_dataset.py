"""Build pre-sampling sensor features from a Firebase RTDB history export.

The tool is offline and read-only. It never connects to Firebase and never
uses reconstructed sensor values. Windows contain the seven complete local
calendar days before each weight sample (sample date excluded).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
WEIGHTS = ROOT / "data" / "prawnhub_growth_dataset_v1.csv"
DEFAULT_DATASET = ROOT / "data" / "prawnhub_sensor_informed_growth_dataset_v1.csv"
DEFAULT_REPORT = ROOT / "data" / "prawnhub_sensor_informed_growth_report.md"
LOCAL_TZ = ZoneInfo("Asia/Manila")
SENSORS = ("temperature", "salinity_tds", "turbidity")


def finite_number(value: object) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def parse_timestamp(value: object, fallback_key: str = "") -> datetime | None:
    """Parse Firebase seconds/milliseconds or ISO timestamps as aware UTC."""
    candidate = value if value not in (None, "") else fallback_key
    if isinstance(candidate, (int, float)) or str(candidate).isdigit():
        try:
            number = float(candidate)
            if number > 100_000_000_000:
                number /= 1000
            return datetime.fromtimestamp(number, timezone.utc)
        except (ValueError, OverflowError, OSError):
            return None
    try:
        parsed = datetime.fromisoformat(str(candidate).replace("Z", "+00:00"))
        return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def export_records(payload: object) -> list[dict[str, object]]:
    """Accept either a direct history map or an export containing ShrimpHub/history."""
    node = payload
    if isinstance(node, dict) and isinstance(node.get("ShrimpHub"), dict):
        node = node["ShrimpHub"].get("history", {})
    elif isinstance(node, dict) and isinstance(node.get("history"), dict):
        node = node["history"]
    if not isinstance(node, dict):
        raise ValueError("Firebase export must contain a history object keyed by record ID.")
    records: list[dict[str, object]] = []
    for key, raw in node.items():
        if not isinstance(raw, dict):
            continue
        status = str(raw.get("dataStatus", raw.get("status", ""))).strip().lower()
        if "simulat" in status or "reconstruct" in status:
            continue
        stamp = parse_timestamp(raw.get("timestamp", raw.get("time")), str(key))
        if stamp is None:
            continue
        values = {
            "temperature": finite_number(raw.get("temperature")),
            "salinity_tds": finite_number(raw.get("tds")),
            "turbidity": finite_number(raw.get("turbidity")),
        }
        if any(value is not None for value in values.values()):
            records.append({"timestamp": stamp, "local_date": stamp.astimezone(LOCAL_TZ).date(), **values})
    return sorted(records, key=lambda item: item["timestamp"])


def load_export(path: Path | None) -> list[dict[str, object]]:
    if path is None:
        return []
    with path.open("r", encoding="utf-8-sig") as handle:
        return export_records(json.load(handle))


def build_rows_from_data(weights: list[dict[str, str]], records: list[dict[str, object]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for weight in weights:
        sample_date = date.fromisoformat(weight["sampling_date_ph"])
        start_date = sample_date - timedelta(days=7)
        window = [record for record in records if start_date <= record["local_date"] < sample_date]
        result = {
            "sampling_date_ph": sample_date.isoformat(),
            "culture_day": weight["culture_day"],
            "sample_size_prawns": weight["sample_size_prawns"],
            "reported_average_weight_range": weight["reported_average_weight_range"],
            "weight_min_mg": weight["weight_min_mg"],
            "weight_max_mg": weight["weight_max_mg"],
            "window_start_ph_inclusive": start_date.isoformat(),
            "window_end_ph_exclusive": sample_date.isoformat(),
            "window_rule": "7 complete Asia/Manila calendar days before sample date; sample date excluded",
            "sensor_record_count": str(len(window)),
            "raw_days_covered": str(len({record["local_date"] for record in window})),
        }
        # Existing daily aggregates are a separate, incomplete signal. Keep
        # them distinct from raw-record features and never infer daily extrema.
        summary_days = [
            item for item in weights
            if start_date <= date.fromisoformat(item["sampling_date_ph"]) < sample_date
            and int(item.get("sensor_record_count") or 0) > 0
        ]
        summary_count = sum(int(item["sensor_record_count"]) for item in summary_days)
        result["summary_days_covered"] = str(len(summary_days))
        result["summary_record_count"] = str(summary_count)
        for sensor, source_column in (
            ("temperature", "temperature_daily_mean"),
            ("salinity_tds", "tds_daily_mean"),
            ("turbidity", "turbidity_daily_mean"),
        ):
            daily = [(finite_number(item.get(source_column)), int(item.get("sensor_record_count") or 0)) for item in summary_days]
            daily = [(value, count) for value, count in daily if value is not None and count > 0]
            weighted = sum(value * count for value, count in daily) / sum(count for _, count in daily) if daily else None
            result[f"summary_{sensor}_weighted_mean"] = f"{weighted:.6f}" if weighted is not None else ""
        result["summary_window_status"] = (
            f"partial_daily_aggregate_{len(summary_days)}_of_7_days"
            if summary_days else "no_daily_aggregate_coverage"
        )
        complete = True
        for sensor in SENSORS:
            values = [float(record[sensor]) for record in window if record[sensor] is not None]
            if not values:
                complete = False
            result[f"{sensor}_count"] = str(len(values))
            result[f"{sensor}_mean"] = f"{mean(values):.6f}" if values else ""
            result[f"{sensor}_min"] = f"{min(values):.6f}" if values else ""
            result[f"{sensor}_max"] = f"{max(values):.6f}" if values else ""
        result["feature_match_status"] = "matched_all_three_sensors" if complete else "incomplete_missing_sensor_features"
        rows.append(result)
    return rows


def build_rows(weight_path: Path, records: list[dict[str, object]]) -> list[dict[str, str]]:
    with weight_path.open("r", newline="", encoding="utf-8-sig") as handle:
        weights = list(csv.DictReader(handle))
    return build_rows_from_data(weights, records)


def write_outputs(weight_path: Path, export_path: Path | None, dataset_path: Path, report_path: Path) -> dict[str, int]:
    records = load_export(export_path)
    rows = build_rows(weight_path, records)
    with weight_path.open("r", newline="", encoding="utf-8-sig") as handle:
        weights = list(csv.DictReader(handle))
    summarized_records = sum(int(row.get("sensor_record_count") or 0) for row in weights)
    dataset_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with dataset_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else [])
        writer.writeheader()
        writer.writerows(rows)
    matched = sum(row["feature_match_status"] == "matched_all_three_sensors" for row in rows)
    partial = sum(int(row["summary_days_covered"]) > 0 for row in rows)
    report = [
        "# Sensor Informed Growth Dataset Report", "",
        "Status: exploratory dataset preparation only; no model was trained or validated.", "",
        f"- Sensor history records read from the supplied export after excluding explicitly simulated/reconstructed records: {len(records)}.",
        f"- Existing weight-date summary CSV reports {summarized_records} sensor records across sample dates; these are aggregate counts, not a raw timestamped history export.",
        f"- Weight sampling events: {len(rows)}.",
        f"- Events with temperature, TDS salinity, and turbidity features: {matched}.",
        f"- Events with at least one existing summary day in the prior window: {partial}.",
        f"- Dataset: `{dataset_path.name}`.",
        f"- Sensor export: `{export_path}`." if export_path else "- Sensor export: none supplied; raw feature columns remain blank and available daily summaries are retained separately.",
        "- Feature window: seven complete Asia/Manila calendar days before each sampling date; sampling date excluded.",
        "- TDS salinity uses the Firebase `tds` value, which firmware computes as voltage × 1000 × TDS_FACTOR (currently 0.5); no extra conversion is applied.",
        "- Missing feature values remain blank. No imputation or reconstructed values are used.",
        "- Raw record features require the supplied Firebase JSON export. Existing daily summaries are included separately as count-weighted partial-window means; within-day min/max and full-window coverage cannot be recovered from them.",
        "- Six samples from one chronology cannot support independent validation or a claim that sensors improve accuracy. Existing DOC-only Random Forest artifacts are unchanged.",
        "",
        "## Per-sample window coverage", "",
        "| DOC | Sample date | Window (PH) | Raw records | Raw days | Summary days | Summary records | Summary coverage |",
        "|---:|---|---|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        report.append("| {culture_day} | {sampling_date_ph} | [{window_start_ph_inclusive}, {window_end_ph_exclusive}) | {sensor_record_count} | {raw_days_covered} | {summary_days_covered} | {summary_record_count} | {summary_window_status} |".format(**row))
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")
    return {"sensor_records": len(records), "summarized_sensor_records": summarized_records, "weight_samples": len(rows), "matched_samples": matched, "partial_summary_matches": partial}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sensor-export", type=Path, help="Read-only Firebase RTDB JSON export containing /ShrimpHub/history")
    parser.add_argument("--weights", type=Path, default=WEIGHTS)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()
    counts = write_outputs(args.weights, args.sensor_export, args.dataset, args.report)
    print(f"Historical records: {counts['sensor_records']}")
    print(f"Records represented in existing same-day aggregates (not raw export): {counts['summarized_sensor_records']}")
    print(f"Weight samples: {counts['weight_samples']}")
    print(f"Samples matched to all sensor features: {counts['matched_samples']}")
    print(f"Samples with partial daily-summary coverage: {counts['partial_summary_matches']}")
    print(f"Dataset: {args.dataset}")
    print(f"Report: {args.report}")


if __name__ == "__main__":
    main()
