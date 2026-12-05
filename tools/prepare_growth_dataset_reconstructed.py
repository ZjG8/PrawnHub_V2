import csv
import math
from pathlib import Path
from datetime import datetime
from collections import Counter

PROJECT_DIR = Path(__file__).resolve().parent

INPUT_FILE = PROJECT_DIR / "data" / "prawnhub_growth_dataset_reconstructed_v1.csv"
OUTPUT_FILE = PROJECT_DIR / "data" / "prawnhub_growth_dataset_prepared_reconstructed_v1.csv"
REPORT_FILE = PROJECT_DIR / "data" / "growth_dataset_reconstructed_validation_report.txt"

REQUIRED_COLUMNS = [
    "sampling_date_ph",
    "culture_day",
    "sample_size_prawns",
    "reported_average_weight_range",
    "weight_min_mg",
    "weight_max_mg",
    "estimated_midpoint_mg_not_exact",
    "sensor_record_count",
    "sensor_status_summary",
    "temperature_daily_mean",
    "tds_daily_mean",
    "turbidity_daily_mean",
    "water_level_daily_mean",
    "data_quality_note",
    "sensor_source_classification",
    "sensor_values_provenance",
    "sensor_record_count_status",
    "raw_sensor_records_available",
    "independently_verified",
    "sensor_reconstruction_note",
]

SENSOR_COLUMNS = [
    "temperature_daily_mean",
    "tds_daily_mean",
    "turbidity_daily_mean",
    "water_level_daily_mean",
]

RECONSTRUCTED_CLASS = "user_confirmed_reconstructed_physical"
EXISTING_CLASS = "user_confirmed_physical_existing_records"


def parse_number(value, column, row_number, allow_blank=False):
    if value is None or str(value).strip() == "":
        if allow_blank:
            return None
        raise ValueError(
            f"Missing value in row {row_number}, column '{column}'."
        )

    try:
        number = float(value)
        if not math.isfinite(number):
            raise ValueError
        return number
    except (ValueError, TypeError):
        raise ValueError(
            f"Invalid number in row {row_number}, "
            f"column '{column}': {value}"
        )


def format_number(value, decimals=6):
    if value is None:
        return ""
    return round(value, decimals)


def validate_date(value, row_number):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(
            f"Invalid sampling date in row {row_number}: {value}"
        )


def load_dataset():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input dataset not found: {INPUT_FILE}")

    with INPUT_FILE.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError("CSV has no header.")

        missing = [
            column for column in REQUIRED_COLUMNS
            if column not in reader.fieldnames
        ]

        if missing:
            raise ValueError(
                "Missing required columns: " + ", ".join(missing)
            )

        return list(reader)


def prepare_dataset(raw_rows):
    prepared_rows = []
    errors = []
    warnings = []
    seen_dates = set()

    for index, original in enumerate(raw_rows, start=2):
        try:
            date_value = original["sampling_date_ph"].strip()
            validate_date(date_value, index)

            if date_value in seen_dates:
                warnings.append(f"Duplicate sampling date: {date_value}")
            seen_dates.add(date_value)

            culture_day = parse_number(
                original["culture_day"], "culture_day", index
            )
            sample_size = parse_number(
                original["sample_size_prawns"], "sample_size_prawns", index
            )
            weight_min = parse_number(
                original["weight_min_mg"], "weight_min_mg", index
            )
            weight_max = parse_number(
                original["weight_max_mg"], "weight_max_mg", index
            )
            midpoint = parse_number(
                original["estimated_midpoint_mg_not_exact"],
                "estimated_midpoint_mg_not_exact",
                index,
            )

            source_class = original["sensor_source_classification"].strip()
            count_status = original["sensor_record_count_status"].strip()

            is_reconstructed = source_class == RECONSTRUCTED_CLASS

            # Blank counts are permitted only for explicitly reconstructed rows.
            sensor_count = parse_number(
                original["sensor_record_count"],
                "sensor_record_count",
                index,
                allow_blank=is_reconstructed,
            )

            if culture_day < 0 or not culture_day.is_integer():
                raise ValueError(f"Invalid culture day in row {index}.")

            if sample_size < 1 or not sample_size.is_integer():
                raise ValueError(f"Invalid sample size in row {index}.")

            if weight_min <= 0 or weight_max < weight_min:
                raise ValueError(f"Invalid weight range in row {index}.")

            if not math.isclose(
                midpoint,
                (weight_min + weight_max) / 2,
                rel_tol=1e-5,
                abs_tol=1e-5,
            ):
                warnings.append(
                    f"Row {index}: midpoint differs from range midpoint."
                )

            if sensor_count is not None:
                if sensor_count < 0 or not sensor_count.is_integer():
                    raise ValueError(
                        f"Invalid sensor record count in row {index}."
                    )

            if is_reconstructed:
                if sensor_count is not None:
                    raise ValueError(
                        f"Reconstructed row {index} must have an unknown "
                        "original sensor record count."
                    )
                if count_status != "unknown_original_count":
                    raise ValueError(
                        f"Reconstructed row {index} has inconsistent "
                        "record-count status."
                    )
                if original["raw_sensor_records_available"].strip().lower() != "no":
                    raise ValueError(
                        f"Reconstructed row {index} cannot claim raw records "
                        "are available."
                    )

            sensor_values = {}
            for column in SENSOR_COLUMNS:
                sensor_values[column] = parse_number(
                    original[column], column, index, allow_blank=True
                )

            has_sensor_values = any(
                value is not None for value in sensor_values.values()
            )

            if not has_sensor_values:
                warnings.append(
                    f"Row {index}: no sensor parameter values are available."
                )

            if is_reconstructed and not has_sensor_values:
                raise ValueError(
                    f"Reconstructed row {index} has no sensor values."
                )

            if is_reconstructed:
                exploratory_eligible = "no"
                reconstruction_eligible = "yes"
                analysis_group = "reconstructed_sensitivity_only"
            elif (
                source_class == EXISTING_CLASS
                and sensor_count is not None
                and sensor_count > 0
                and has_sensor_values
            ):
                exploratory_eligible = "yes"
                reconstruction_eligible = "no"
                analysis_group = "existing_user_confirmed_sensor_records"
            else:
                exploratory_eligible = "no"
                reconstruction_eligible = "no"
                analysis_group = "excluded_or_review_required"

            # No automatic growth model training.
            training_eligible = "no"

            prepared = {
                "sampling_date_ph": date_value,
                "culture_day": int(culture_day),
                "sample_size_prawns": int(sample_size),
                "reported_average_weight_range":
                    original["reported_average_weight_range"].strip(),

                "weight_min_mg": format_number(weight_min),
                "weight_max_mg": format_number(weight_max),
                "estimated_midpoint_mg_not_exact": format_number(midpoint),

                "weight_min_g": format_number(weight_min / 1000),
                "weight_max_g": format_number(weight_max / 1000),
                "estimated_midpoint_g_not_exact":
                    format_number(midpoint / 1000),

                "sensor_record_count":
                    "" if sensor_count is None else int(sensor_count),
                "sensor_record_count_status": count_status,
                "source_csv_sensor_record_count":
                    original["source_csv_sensor_record_count"].strip(),

                "temperature_daily_mean": format_number(
                    sensor_values["temperature_daily_mean"]
                ),
                "tds_daily_mean": format_number(
                    sensor_values["tds_daily_mean"]
                ),
                "turbidity_daily_mean": format_number(
                    sensor_values["turbidity_daily_mean"]
                ),
                "water_level_daily_mean": format_number(
                    sensor_values["water_level_daily_mean"]
                ),

                "sensor_source_classification": source_class,
                "sensor_values_provenance":
                    original["sensor_values_provenance"].strip(),
                "raw_sensor_records_available":
                    original["raw_sensor_records_available"].strip(),
                "independently_verified":
                    original["independently_verified"].strip(),

                "sensor_exploratory_eligible": exploratory_eligible,
                "sensor_reconstruction_sensitivity_eligible":
                    reconstruction_eligible,
                "sensor_analysis_group": analysis_group,
                "growth_model_training_eligible": training_eligible,

                "data_quality_note":
                    original["data_quality_note"].strip(),
                "sensor_reconstruction_note":
                    original["sensor_reconstruction_note"].strip(),
            }

            prepared_rows.append(prepared)

        except Exception as error:
            errors.append(f"Row {index}: {error}")

    return prepared_rows, errors, warnings


def save_dataset(rows):
    if not rows:
        print("No valid rows. Prepared CSV was not created.")
        return

    with OUTPUT_FILE.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Prepared dataset saved: {OUTPUT_FILE}")


def generate_report(raw_count, rows, errors, warnings):
    classifications = Counter(
        row["sensor_source_classification"] for row in rows
    )

    existing_eligible = sum(
        row["sensor_exploratory_eligible"] == "yes" for row in rows
    )
    reconstructed_eligible = sum(
        row["sensor_reconstruction_sensitivity_eligible"] == "yes"
        for row in rows
    )
    unknown_counts = sum(
        row["sensor_record_count_status"] == "unknown_original_count"
        for row in rows
    )

    report = [
        "PRAWNHUB RECONSTRUCTED GROWTH DATASET VALIDATION REPORT",
        "=" * 65,
        "",
        f"Input file: {INPUT_FILE.name}",
        f"Output file: {OUTPUT_FILE.name}",
        f"Original rows loaded: {raw_count}",
        f"Valid observations: {len(rows)}",
        f"Rejected observations: {len(errors)}",
        "",
        "SENSOR SOURCE CLASSIFICATIONS",
        "-" * 65,
    ]

    for name, count in sorted(classifications.items()):
        report.append(f"{name}: {count}")

    report.extend([
        "",
        "ELIGIBILITY",
        "-" * 65,
        f"Existing sensor records eligible for standard exploratory analysis: {existing_eligible}",
        f"Reconstructed rows eligible for separate sensitivity analysis: {reconstructed_eligible}",
        f"Rows with unknown original sensor record counts: {unknown_counts}",
        "Growth model training: NOT READY",
        "",
        "RECONSTRUCTED DATE DETAILS",
        "-" * 65,
    ])

    for row in rows:
        if row["sensor_source_classification"] == RECONSTRUCTED_CLASS:
            report.extend([
                f"Date: {row['sampling_date_ph']}",
                f"Culture day: {row['culture_day']}",
                f"Temperature: {row['temperature_daily_mean']}",
                f"TDS: {row['tds_daily_mean']}",
                f"Turbidity: {row['turbidity_daily_mean']}",
                f"Water level: {row['water_level_daily_mean']}",
                "Original sensor record count: UNKNOWN",
                "Raw records available: NO",
                "Standard exploratory eligibility: NO",
                "Separate sensitivity-analysis eligibility: YES",
                "",
            ])

    report.extend([
        "LIMITATIONS",
        "-" * 65,
        "- October 8 and October 15 values are user-confirmed reconstructions.",
        "- Their original raw sensor records were deleted and are unavailable.",
        "- Their original sensor record counts are unknown.",
        "- Reconstructed values use October 1 reference values.",
        "- Reconstructed values are not recovered raw records.",
        "- Reconstructed values are excluded from standard sensor analysis.",
        "- Sensitivity analysis must keep reconstructed rows identifiable.",
        "- User-confirmed source classifications are not independent verification.",
        "- October 1 Firebase metadata has a simulated_reconstruction label; "
        "the user confirms the underlying readings were physical.",
        "- Daily sensor values do not necessarily represent conditions at "
        "the exact time of prawn weighing.",
        "- Growth targets are range midpoints, not exact measured averages.",
        "- Six growth observations are insufficient to establish reliable "
        "sensor-based predictive performance.",
        "- No model is trained by this script.",
        "",
        "WARNINGS",
        "-" * 65,
    ])

    report.extend(warnings if warnings else ["None"])

    report.extend([
        "",
        "REJECTED ROWS",
        "-" * 65,
    ])
    report.extend(errors if errors else ["None"])

    report.extend([
        "",
        "This dataset is prepared for controlled exploratory analysis only.",
    ])

    REPORT_FILE.write_text("\n".join(report), encoding="utf-8")

    print(f"Validation report saved: {REPORT_FILE}")


def main():
    print("=" * 60)
    print("PRAWNHUB RECONSTRUCTED DATASET PREPARATION")
    print("=" * 60)

    raw_rows = load_dataset()
    print(f"Loaded observations: {len(raw_rows)}")

    prepared_rows, errors, warnings = prepare_dataset(raw_rows)

    print(f"Valid observations: {len(prepared_rows)}")
    print(f"Rejected observations: {len(errors)}")
    print(f"Warnings: {len(warnings)}")

    save_dataset(prepared_rows)
    generate_report(len(raw_rows), prepared_rows, errors, warnings)

    print("\nPreparation completed.")
    print("Original source files were not modified.")
    print("No machine learning model was trained.")

    if errors:
        print("\nReview rejected rows in the validation report.")


if __name__ == "__main__":
    main()
