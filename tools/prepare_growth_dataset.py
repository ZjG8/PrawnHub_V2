
import csv
import math
from pathlib import Path
from datetime import datetime
from collections import Counter


# ============================================================
# PRAWNHUB GROWTH DATASET PREPARATION
# Version: 1.0
#
# Purpose:
# 1. Load the initial growth dataset.
# 2. Validate weight and sensor data.
# 3. Identify simulated and unverified sensor records.
# 4. Convert weight measurements into mg and grams.
# 5. Generate a cleaned dataset and validation report.
#
# NOTE:
# This script prepares data only.
# It does NOT train a machine learning model.
# ============================================================


# ----------------------------
# 1. FILE LOCATIONS
# ----------------------------

PROJECT_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "prawnhub_growth_dataset_v1.csv"
)

OUTPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "prawnhub_growth_dataset_prepared_v1.csv"
)

REPORT_FILE = (
    PROJECT_DIR
    / "data"
    / "growth_dataset_validation_report.txt"
)


# ----------------------------
# 2. REQUIRED CSV COLUMNS
# ----------------------------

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
]


SENSOR_COLUMNS = [
    "temperature_daily_mean",
    "tds_daily_mean",
    "turbidity_daily_mean",
    "water_level_daily_mean",
]


# ----------------------------
# 3. HELPER FUNCTIONS
# ----------------------------

def parse_number(value, column_name, row_number):
    """Convert a CSV value into a number."""

    if value is None or str(value).strip() == "":
        return None

    try:
        number = float(value)

        if not math.isfinite(number):
            raise ValueError

        return number

    except (ValueError, TypeError):
        raise ValueError(
            f"Invalid number in row {row_number}, "
            f"column '{column_name}': {value}"
        )


def format_number(value, decimals=6):
    """Format numeric values for CSV output."""

    if value is None:
        return ""

    return round(value, decimals)



def classify_sensor_data(row):
    """
    Classify sensor records based on their recorded source.
    Missing metadata does not prove physical readings.
    """

    count = row["sensor_record_count"]
    status = row["sensor_status_summary"].strip().lower()
    quality_note = row["data_quality_note"].lower()

    if count == 0:
        return "no_sensor_data"

    # The explicit user-confirmed classification takes precedence
    # over the metadata caveat in the quality note.
    if status == "user_confirmed_physical":
        return "user_confirmed_physical"

    if "verified_physical" in status:
        return "verified_physical"

    if (
        "simulated" in status
        or "reconstruction" in status
        or "simulated" in quality_note
    ):
        return "simulated_reconstruction"

    if "provisional_physical_user_reported" in status:
        return "provisional_physical_user_reported"

    if "status field absent" in status:
        if "physical esp32" in quality_note:
            return "provisional_physical_user_reported"

        return "source_unverified"

    return "review_required"



def validate_date(date_value, row_number):
    try:
        return datetime.strptime(
            date_value,
            "%Y-%m-%d"
        ).date()

    except ValueError:
        raise ValueError(
            f"Invalid sampling date in row {row_number}: "
            f"{date_value}"
        )


# ----------------------------
# 4. LOAD DATASET
# ----------------------------

def load_dataset():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"\nDataset not found:\n{INPUT_FILE}\n\n"
            "Make sure the CSV is inside tools/data/."
        )

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError("The CSV file has no header.")

        missing_columns = [
            column
            for column in REQUIRED_COLUMNS
            if column not in reader.fieldnames
        ]

        if missing_columns:
            raise ValueError(
                "Missing required CSV columns: "
                + ", ".join(missing_columns)
            )

        return list(reader)


# ----------------------------
# 5. VALIDATE AND PREPARE
# ----------------------------

def prepare_dataset(raw_rows):

    prepared_rows = []
    errors = []
    warnings = []

    seen_dates = set()

    for index, original in enumerate(raw_rows, start=2):

        try:

            date_value = original["sampling_date_ph"].strip()

            sampling_date = validate_date(
                date_value,
                index
            )

            culture_day = parse_number(
                original["culture_day"],
                "culture_day",
                index
            )

            sample_size = parse_number(
                original["sample_size_prawns"],
                "sample_size_prawns",
                index
            )

            weight_min = parse_number(
                original["weight_min_mg"],
                "weight_min_mg",
                index
            )

            weight_max = parse_number(
                original["weight_max_mg"],
                "weight_max_mg",
                index
            )

            midpoint = parse_number(
                original["estimated_midpoint_mg_not_exact"],
                "estimated_midpoint_mg_not_exact",
                index
            )

            sensor_count = parse_number(
                original["sensor_record_count"],
                "sensor_record_count",
                index
            )

            if culture_day is None or culture_day < 0:
                raise ValueError(
                    f"Invalid culture day in row {index}."
                )

            if sample_size is None or sample_size < 1:
                raise ValueError(
                    f"Invalid sample size in row {index}."
                )

            if weight_min is None or weight_max is None:
                raise ValueError(
                    f"Missing weight range in row {index}."
                )

            if weight_min <= 0 or weight_max < weight_min:
                raise ValueError(
                    f"Invalid weight range in row {index}."
                )

            if midpoint is None:
                raise ValueError(
                    f"Missing midpoint estimate in row {index}."
                )

            if not math.isclose(
                midpoint,
                (weight_min + weight_max) / 2,
                rel_tol=1e-5,
                abs_tol=1e-5
            ):
                warnings.append(
                    f"Row {index}: midpoint does not match "
                    "the midpoint of the reported range."
                )

            if sensor_count is None or sensor_count < 0:
                raise ValueError(
                    f"Invalid sensor record count in row {index}."
                )

            if not culture_day.is_integer():
                raise ValueError(
                    f"Culture day must be a whole number in row {index}."
                )

            if not sample_size.is_integer():
                raise ValueError(
                    f"Sample size must be a whole number in row {index}."
                )

            if not sensor_count.is_integer():
                raise ValueError(
                    f"Sensor record count must be a whole number in row {index}."
                )

            if date_value in seen_dates:
                warnings.append(
                    f"Duplicate sampling date: {date_value}"
                )

            seen_dates.add(date_value)

            # Read sensor averages.
            sensor_values = {}

            for column in SENSOR_COLUMNS:

                value = parse_number(
                    original[column],
                    column,
                    index
                )

                sensor_values[column] = value

            has_sensor_values = any(
                value is not None
                for value in sensor_values.values()
            )

            if sensor_count == 0 and has_sensor_values:
                warnings.append(
                    f"Row {index}: sensor values exist "
                    "despite zero sensor records."
                )

            if sensor_count > 0 and not has_sensor_values:
                warnings.append(
                    f"Row {index}: sensor records exist "
                    "but all sensor averages are missing."
                )

            # Preserve the original reported range.
            original_range = (
                original["reported_average_weight_range"].strip()
            )

            if not original_range:
                raise ValueError(
                    f"Missing reported weight range in row {index}."
                )

            # Identify the source quality.
            source_classification = classify_sensor_data(
                original
            )

            # Sensor data can be used for exploratory analysis
            # only when it has actual sensor values and is not
            # explicitly marked as simulated.
            exploratory_eligible = (
                has_sensor_values
                and sensor_count > 0
                and source_classification
                in (
                    "user_confirmed_physical",
                    "provisional_physical_user_reported",
                    "verified_physical",
                )
            )

            # Do not enable model training automatically.
            # More growth labels and validation are required.
            training_eligible = False

            prepared = {
                "sampling_date_ph": date_value,
                "culture_day": int(culture_day),
                "sample_size_prawns": int(sample_size),

                "reported_average_weight_range": original_range,

                "weight_min_mg": format_number(weight_min),
                "weight_max_mg": format_number(weight_max),

                "estimated_midpoint_mg_not_exact": format_number(
                    midpoint
                ),

                "weight_min_g": format_number(
                    weight_min / 1000
                ),

                "weight_max_g": format_number(
                    weight_max / 1000
                ),

                "estimated_midpoint_g_not_exact": format_number(
                    midpoint / 1000
                ),

                "sensor_record_count": int(sensor_count),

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

                "sensor_source_classification": source_classification,

                "sensor_exploratory_eligible": (
                    "yes" if exploratory_eligible else "no"
                ),

                "growth_model_training_eligible": (
                    "yes" if training_eligible else "no"
                ),

                "data_quality_note": original[
                    "data_quality_note"
                ].strip(),
            }

            prepared_rows.append(prepared)

        except Exception as error:

            errors.append(
                f"Row {index}: {error}"
            )

    return prepared_rows, errors, warnings


# ----------------------------
# 6. SAVE PREPARED CSV
# ----------------------------

def save_prepared_dataset(rows):

    if not rows:
        print(
            "\nNo valid rows were found. "
            "Prepared CSV was not created."
        )
        return

    fieldnames = list(rows[0].keys())

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"\nPrepared dataset saved:\n{OUTPUT_FILE}")


# ----------------------------
# 7. GENERATE VALIDATION REPORT
# ----------------------------

def generate_report(
    original_count,
    prepared_rows,
    errors,
    warnings
):

    classifications = Counter(
        row["sensor_source_classification"]
        for row in prepared_rows
    )

    report = []

    report.append("PRAWNHUB GROWTH DATASET VALIDATION REPORT")
    report.append("=" * 55)

    report.append(f"Original rows: {original_count}")
    report.append(f"Valid rows: {len(prepared_rows)}")
    report.append(f"Rejected rows: {len(errors)}")

    report.append("")
    report.append("SENSOR SOURCE CLASSIFICATION")
    report.append("-" * 55)

    for classification, count in sorted(
        classifications.items()
    ):
        report.append(
            f"{classification}: {count}"
        )

    report.append("")
    report.append("GROWTH OBSERVATIONS")
    report.append("-" * 55)

    for row in prepared_rows:

        report.append(
            f"Date: {row['sampling_date_ph']} | "
            f"Day: {row['culture_day']} | "
            f"Weight range: "
            f"{row['reported_average_weight_range']} | "
            f"Midpoint estimate: "
            f"{row['estimated_midpoint_mg_not_exact']} mg"
        )

    report.append("")
    report.append("WARNINGS")
    report.append("-" * 55)

    if warnings:
        report.extend(warnings)
    else:
        report.append("No warnings.")

    report.append("")
    report.append("REJECTED ROWS")
    report.append("-" * 55)

    if errors:
        report.extend(errors)
    else:
        report.append("No rejected rows.")

    report.append("")
    report.append("MACHINE LEARNING READINESS")
    report.append("-" * 55)

    total_observations = len(prepared_rows)

    user_confirmed_count = classifications.get(
        "user_confirmed_physical", 0
    )

    provisional_count = classifications.get(
        "provisional_physical_user_reported", 0
    )

    verified_count = classifications.get(
        "verified_physical", 0
    )

    simulated_count = classifications.get(
        "simulated_reconstruction", 0
    )

    exploratory_count = sum(
        row["sensor_exploratory_eligible"] == "yes"
        for row in prepared_rows
    )

    report.append(
        f"Total growth observations: {total_observations}"
    )

    report.append(
        f"User-confirmed physical sensor observations: {user_confirmed_count}"
    )

    report.append(
        f"Independently verified physical sensor observations: {verified_count}"
    )

    report.append(
        f"Provisional physical sensor observations: {provisional_count}"
    )

    report.append(
        f"Simulated observations: {simulated_count}"
    )

    report.append(
        f"Sensor observations eligible for exploratory analysis: "
        f"{exploratory_count}"
    )

    report.append(
        "Growth model training: NOT READY"
    )

    report.append(
        "Reason: The available growth dataset is still too small "
        "for reliable model training and evaluation."
    )

    report.append(
        "Sensor source classifications must be verified before "
        "using them as confirmed physical measurements."
    )

    report.append(
        "Daily sensor averages are not necessarily readings "
        "taken at the exact time of prawn weighing."
    )

    report.append(
        "Do not interpret estimated weight midpoints as "
        "exact measured averages."
    )

    report.append("")
    report.append(
        "This script validates and prepares data only. "
        "It does not train a machine learning model."
    )

    with open(
        REPORT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        file.write("\n".join(report))

    print(f"\nValidation report saved:\n{REPORT_FILE}")


# ----------------------------
# 8. MAIN PROGRAM
# ----------------------------

def main():

    print("=" * 55)
    print("PRAWNHUB GROWTH DATASET PREPARATION")
    print("=" * 55)

    try:

        print("\n[1/4] Loading original dataset...")

        raw_rows = load_dataset()

        print(
            f"Loaded {len(raw_rows)} original observations."
        )

        print("\n[2/4] Validating and preparing records...")

        prepared_rows, errors, warnings = prepare_dataset(
            raw_rows
        )

        print(
            f"Valid observations: {len(prepared_rows)}"
        )

        print(
            f"Rejected observations: {len(errors)}"
        )

        print("\n[3/4] Saving prepared dataset...")

        save_prepared_dataset(prepared_rows)

        print("\n[4/4] Generating validation report...")

        generate_report(
            len(raw_rows),
            prepared_rows,
            errors,
            warnings
        )

        print("\n" + "=" * 55)
        print("DATA PREPARATION COMPLETED")
        print("=" * 55)

        print("\nNext steps:")

        print("1. Inspect the prepared CSV.")
        print("2. Review the validation report.")
        print("3. Collect additional growth measurements.")
        print("4. Prepare and evaluate the ML training pipeline.")

    except Exception as error:

        print("\nDATA PREPARATION FAILED")
        print(f"Reason: {error}")

        raise


if __name__ == "__main__":
    main()
