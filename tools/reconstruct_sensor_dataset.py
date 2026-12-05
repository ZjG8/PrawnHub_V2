import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
INPUT_FILE = BASE / "data" / "prawnhub_growth_dataset_v1.csv"
OUTPUT_FILE = BASE / "data" / "prawnhub_growth_dataset_reconstructed_v1.csv"
REPORT_FILE = BASE / "data" / "growth_dataset_reconstruction_report.txt"

DATE_COLUMN = "sampling_date_ph"

SENSOR_COLUMNS = [
    "temperature_daily_mean",
    "tds_daily_mean",
    "turbidity_daily_mean",
    "water_level_daily_mean",
]

TARGET_DATES = ["2026-10-08", "2026-10-15"]

def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Source dataset not found: {INPUT_FILE}")

    with INPUT_FILE.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)

    if DATE_COLUMN not in fieldnames:
        raise ValueError(f"Missing required column: {DATE_COLUMN}")

    by_date = {row[DATE_COLUMN]: row for row in rows}

    if "2026-10-01" not in by_date:
        raise ValueError("October 1 reference row was not found.")

    reference = by_date["2026-10-01"]

    for column in SENSOR_COLUMNS:
        if not reference.get(column):
            raise ValueError(f"October 1 reference value is missing: {column}")

    for date in TARGET_DATES:
        if date not in by_date:
            raise ValueError(f"Target date not found: {date}")

    extra_columns = [
        "source_csv_sensor_record_count",
        "sensor_source_classification",
        "sensor_values_provenance",
        "sensor_record_count_status",
        "raw_sensor_records_available",
        "independently_verified",
        "sensor_reconstruction_note",
    ]

    output_fields = fieldnames.copy()
    for column in extra_columns:
        if column not in output_fields:
            output_fields.append(column)

    for row in rows:
        original_count = row.get("sensor_record_count", "")

        row["source_csv_sensor_record_count"] = original_count
        row["raw_sensor_records_available"] = (
            "yes" if original_count.strip() not in ("", "0") else "no"
        )
        row["independently_verified"] = "no"
        row["sensor_reconstruction_note"] = ""

        if row[DATE_COLUMN] == "2026-10-01":
            row["sensor_source_classification"] = (
                "user_confirmed_physical_existing_records"
            )
            row["sensor_values_provenance"] = (
                "existing_source_csv_values; user-confirmed physical readings"
            )
            row["sensor_record_count_status"] = "known_source_count"

            row["sensor_reconstruction_note"] = (
                "October 1 values are retained from the original dataset. "
                "The user confirms these were physical farm sensor readings. "
                "Firebase metadata has a simulated_reconstruction label; "
                "this metadata conflict is documented separately."
            )

        elif row[DATE_COLUMN] in TARGET_DATES:
            for column in SENSOR_COLUMNS:
                row[column] = reference[column]

            # The original raw record count is unknown.
            # Do not copy October 1's count of 10.
            row["sensor_record_count"] = ""
            row["sensor_status_summary"] = (
                "user_confirmed_reconstructed_physical"
            )
            row["sensor_source_classification"] = (
                "user_confirmed_reconstructed_physical"
            )
            row["sensor_values_provenance"] = (
                "reconstructed_from_user_confirmation_using_october_1_values"
            )
            row["sensor_record_count_status"] = "unknown_original_count"
            row["raw_sensor_records_available"] = "no"

            row["sensor_reconstruction_note"] = (
                "The user confirms physical sensor readings existed on this "
                "date and had the same values as October 1. Original Firebase "
                "records were deleted. Values are reconstructed from the "
                "October 1 reference values, not recovered raw records. "
                "Original record count is unknown. These values are not "
                "independently verified."
            )

        elif original_count.strip() not in ("", "0"):
            row["sensor_source_classification"] = (
                "user_confirmed_physical_existing_records"
            )
            row["sensor_values_provenance"] = (
                "existing_source_csv_values"
            )
            row["sensor_record_count_status"] = "known_source_count"

        else:
            row["sensor_source_classification"] = "no_sensor_values_in_source"
            row["sensor_values_provenance"] = "not_available"
            row["sensor_record_count_status"] = "no_records_in_source"

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(rows)

    reconstructed = [by_date[date] for date in TARGET_DATES]

    report = [
        "PRAWNHUB SENSOR DATA RECONSTRUCTION REPORT",
        "=" * 55,
        "",
        f"Original dataset: {INPUT_FILE.name}",
        f"Reconstructed dataset: {OUTPUT_FILE.name}",
        "",
        "RECONSTRUCTED DATES",
        "-" * 55,
    ]

    for date in TARGET_DATES:
        row = next(r for r in rows if r[DATE_COLUMN] == date)
        report.extend([
            f"Date: {date}",
            f"Culture day: {row.get('culture_day', '')}",
            f"Temperature: {row.get('temperature_daily_mean', '')}",
            f"TDS: {row.get('tds_daily_mean', '')}",
            f"Turbidity: {row.get('turbidity_daily_mean', '')}",
            f"Water level: {row.get('water_level_daily_mean', '')}",
            "Original record count: UNKNOWN",
            "Raw records available: NO",
            "Provenance: User-confirmed reconstruction",
            "",
        ])

    report.extend([
        "IMPORTANT DATA LIMITATIONS",
        "-" * 55,
        "- The original dataset was not modified.",
        "- October 8 and October 15 values were reconstructed using "
        "the October 1 reference values.",
        "- The user confirms that physical readings existed on both dates "
        "and had the same values as October 1.",
        "- Original record counts for those dates are unknown.",
        "- Original raw records are unavailable and were not recovered.",
        "- Reconstructed values are not independently verified.",
        "- Do not treat reconstructed values as recovered raw measurements.",
        "- This reconstruction does not establish sensor effects on growth.",
        "",
        "The reconstructed dataset is for exploratory analysis only.",
    ])

    REPORT_FILE.write_text("\n".join(report), encoding="utf-8")

    print("RECONSTRUCTION COMPLETED")
    print(f"Original dataset preserved: {INPUT_FILE}")
    print(f"New dataset: {OUTPUT_FILE}")
    print(f"Report: {REPORT_FILE}")
    print("Reconstructed dates: 2026-10-08 and 2026-10-15")
    print("Original record counts: unknown")
    print("Raw records recovered: no")

if __name__ == "__main__":
    main()
