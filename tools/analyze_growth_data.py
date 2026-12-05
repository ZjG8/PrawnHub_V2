
import csv
import math
from pathlib import Path
from datetime import datetime

try:
    import matplotlib.pyplot as plt
except ImportError:
    raise SystemExit(
        "Matplotlib is not installed.\n"
        "Install it using: py -m pip install matplotlib"
    )


# ============================================================
# PRAWNHUB GROWTH DATA ANALYSIS
# Version: 1.0
#
# Purpose:
# 1. Analyze prepared growth observations.
# 2. Visualize average prawn weight by culture day.
# 3. Visualize available sensor averages.
# 4. Identify missing and unverified sensor data.
# 5. Generate an analysis report.
#
# This script does NOT train a machine learning model.
# ============================================================


# ----------------------------
# 1. FILE LOCATIONS
# ----------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

INPUT_FILE = (
    DATA_DIR / "prawnhub_growth_dataset_prepared_v1.csv"
)

OUTPUT_REPORT = (
    DATA_DIR / "growth_data_analysis_report.txt"
)

GROWTH_CHART = (
    DATA_DIR / "growth_weight_analysis.png"
)

SENSOR_CHART = (
    DATA_DIR / "sensor_analysis.png"
)


# ----------------------------
# 2. CONFIGURATION
# ----------------------------

SENSOR_COLUMNS = {
    "temperature_daily_mean": "Temperature",
    "tds_daily_mean": "TDS / Salinity",
    "turbidity_daily_mean": "Turbidity",
    "water_level_daily_mean": "Water Level",
}


# ----------------------------
# 3. HELPER FUNCTIONS
# ----------------------------

def parse_number(value):
    if value is None or str(value).strip() == "":
        return None

    try:
        number = float(value)

        if not math.isfinite(number):
            return None

        return number

    except (ValueError, TypeError):
        return None


def load_dataset():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Prepared dataset not found:\n{INPUT_FILE}\n\n"
            "Run prepare_growth_dataset.py first."
        )

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        required = [
            "sampling_date_ph",
            "culture_day",
            "weight_min_mg",
            "weight_max_mg",
            "estimated_midpoint_mg_not_exact",
            "sensor_record_count",
            "sensor_source_classification",
            *SENSOR_COLUMNS.keys(),
        ]

        missing = [
            column
            for column in required
            if column not in (reader.fieldnames or [])
        ]

        if missing:
            raise ValueError(
                "Missing required columns: "
                + ", ".join(missing)
            )

        rows = list(reader)

    if not rows:
        raise ValueError("The prepared dataset is empty.")

    return rows


# ----------------------------
# 4. VALIDATE DATA
# ----------------------------

def analyze_records(rows):

    growth_records = []
    sensor_records = []
    missing_sensor_dates = []
    source_counts = {}

    errors = []

    for index, row in enumerate(rows, start=2):

        try:

            sampling_date = datetime.strptime(
                row["sampling_date_ph"],
                "%Y-%m-%d"
            )

            culture_day = parse_number(
                row["culture_day"]
            )

            weight_min = parse_number(
                row["weight_min_mg"]
            )

            weight_max = parse_number(
                row["weight_max_mg"]
            )

            midpoint = parse_number(
                row["estimated_midpoint_mg_not_exact"]
            )

            sensor_count = parse_number(
                row["sensor_record_count"]
            )

            if (
                culture_day is None
                or weight_min is None
                or weight_max is None
                or midpoint is None
                or sensor_count is None
            ):
                raise ValueError(
                    "Missing or invalid growth information."
                )

            if (
                culture_day < 0
                or weight_min <= 0
                or weight_max < weight_min
                or sensor_count < 0
            ):
                raise ValueError(
                    "Invalid negative or inconsistent values."
                )

            source = (
                row["sensor_source_classification"].strip()
                or "unknown"
            )

            source_counts[source] = (
                source_counts.get(source, 0) + 1
            )

            growth_records.append({
                "date": sampling_date,
                "culture_day": culture_day,
                "weight_min_mg": weight_min,
                "weight_max_mg": weight_max,
                "midpoint_mg": midpoint,
                "source": source,
            })

            sensor_values = {}

            for column, label in SENSOR_COLUMNS.items():

                sensor_values[label] = parse_number(
                    row[column]
                )

            has_sensor_values = any(
                value is not None
                for value in sensor_values.values()
            )

            if (
    sensor_count > 0
    and has_sensor_values
    and source != "simulated_reconstruction"
):

                sensor_records.append({
                    "date": sampling_date,
                    "culture_day": culture_day,
                    "source": source,
                    "values": sensor_values,
                })

            else:

                missing_sensor_dates.append(
                    sampling_date.strftime("%Y-%m-%d")
                )

        except Exception as error:

            errors.append(
                f"Row {index}: {error}"
            )

    growth_records.sort(
        key=lambda record: record["culture_day"]
    )

    sensor_records.sort(
        key=lambda record: record["culture_day"]
    )

    return (
        growth_records,
        sensor_records,
        missing_sensor_dates,
        source_counts,
        errors,
    )


# ----------------------------
# 5. CREATE GROWTH CHART
# ----------------------------

def create_growth_chart(records):

    days = [
        record["culture_day"]
        for record in records
    ]

    midpoints = [
        record["midpoint_mg"]
        for record in records
    ]

    lower_errors = [
        record["midpoint_mg"] - record["weight_min_mg"]
        for record in records
    ]

    upper_errors = [
        record["weight_max_mg"] - record["midpoint_mg"]
        for record in records
    ]

    plt.figure(figsize=(10, 6))

    plt.errorbar(
        days,
        midpoints,
        yerr=[lower_errors, upper_errors],
        fmt="o-",
        capsize=6,
        linewidth=2,
        markersize=7,
        label="Estimated midpoint and reported range"
    )

    # Log scale helps display both milligram and gram values.
    plt.yscale("log")

    plt.title(
        "PrawnHub: Observed Prawn Growth"
    )

    plt.xlabel("Culture Age (Days of Culture)")
    plt.ylabel("Average Weight (mg, logarithmic scale)")

    plt.xticks(days)
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.legend()

    plt.tight_layout()
    plt.savefig(GROWTH_CHART, dpi=300)
    plt.close()

    print(f"Growth chart saved: {GROWTH_CHART}")


# ----------------------------
# 6. CREATE SENSOR CHART
# ----------------------------

def create_sensor_chart(records):

    fig, axes = plt.subplots(
        2,
        2,
        figsize=(12, 8)
    )

    axes = axes.flatten()

    for axis, (column, label) in zip(
        axes,
        SENSOR_COLUMNS.items()
    ):

        valid_records = [
            record
            for record in records
            if record["values"][label] is not None
        ]

        if not valid_records:

            axis.text(
                0.5,
                0.5,
                "No available readings",
                ha="center",
                va="center",
                transform=axis.transAxes
            )

            axis.set_title(label)
            continue

        days = [
            record["culture_day"]
            for record in valid_records
        ]

        values = [
            record["values"][label]
            for record in valid_records
        ]

        axis.plot(
            days,
            values,
            marker="o",
            linewidth=2
        )

        axis.set_title(label)
        axis.set_xlabel("Culture Day")
        axis.set_ylabel("Daily Mean")
        axis.grid(True, linestyle="--", alpha=0.5)

    fig.suptitle(
        "PrawnHub: Available Daily Sensor Averages",
        fontsize=14
    )

    fig.tight_layout()
    fig.savefig(SENSOR_CHART, dpi=300)
    plt.close(fig)

    print(f"Sensor chart saved: {SENSOR_CHART}")


# ----------------------------
# 7. GENERATE REPORT
# ----------------------------

def generate_report(
    growth_records,
    sensor_records,
    missing_sensor_dates,
    source_counts,
    errors
):

    report = []

    report.append(
        "PRAWNHUB GROWTH DATA ANALYSIS REPORT"
    )

    report.append("=" * 60)

    report.append(
        f"Total growth observations: {len(growth_records)}"
    )

    report.append(
        f"Dates with available sensor averages: "
        f"{len(sensor_records)}"
    )

    report.append(
        f"Dates without sensor averages: "
        f"{len(missing_sensor_dates)}"
    )

    report.append("")

    report.append("GROWTH OBSERVATIONS")
    report.append("-" * 60)

    for record in growth_records:

        report.append(
            f"Day {record['culture_day']:g} | "
            f"{record['date'].strftime('%Y-%m-%d')} | "
            f"Range: {record['weight_min_mg']:g}-"
            f"{record['weight_max_mg']:g} mg | "
            f"Midpoint estimate: "
            f"{record['midpoint_mg']:g} mg"
        )

    report.append("")

    report.append("SENSOR DATA SOURCE CLASSIFICATION")
    report.append("-" * 60)

    for source, count in sorted(source_counts.items()):

        report.append(
            f"{source}: {count}"
        )

    report.append("")

    report.append("DATES WITHOUT SENSOR AVERAGES")
    report.append("-" * 60)

    if missing_sensor_dates:

        report.extend(missing_sensor_dates)

    else:

        report.append("None.")

    report.append("")

    report.append("AVAILABLE SENSOR OBSERVATIONS")
    report.append("-" * 60)

    for record in sensor_records:

        values = record["values"]

        report.append(
            f"Day {record['culture_day']:g} | "
            f"{record['date'].strftime('%Y-%m-%d')} | "
            f"Temperature: {values['Temperature']} | "
            f"TDS: {values['TDS / Salinity']} | "
            f"Turbidity: {values['Turbidity']} | "
            f"Water level: {values['Water Level']} | "
            f"Source: {record['source']}"
        )

    report.append("")

    report.append("DATA VALIDATION")
    report.append("-" * 60)

    if errors:
        report.extend(errors)
    else:
        report.append("No validation errors.")

    report.append("")

    report.append("ANALYSIS LIMITATIONS")
    report.append("-" * 60)

    provisional_sensor_dates = sorted({
        record["date"].strftime("%Y-%m-%d")
        for record in sensor_records
        if record["source"] == "provisional_physical_user_reported"
    })

    report.append(
        f"1. The dataset contains {len(growth_records)} "
        "growth observations."
    )

    report.append(
        "2. Estimated midpoints are not exact measured averages."
    )

    report.append(
        "3. October 1 sensor records are simulated/reconstructed."
    )

    report.append(
        "4. The following sensor dates are classified as "
        "provisional physical readings based on user-reported source:"
    )

    if provisional_sensor_dates:
        for date_value in provisional_sensor_dates:
            report.append(f"   - {date_value}")
    else:
        report.append("   - No provisional physical sensor dates.")

    report.append(
        "5. Daily sensor averages may not match the exact "
        "time of prawn weighing."
    )

    report.append(
        "6. Sensor and growth relationships cannot be "
        "reliably established with the current sample size."
    )

    report.append("")

    report.append("MACHINE LEARNING STATUS")
    report.append("-" * 60)

    report.append(
        "Growth model training: NOT READY"
    )

    report.append(
        "This script performs exploratory data analysis only."
    )

    report.append(
        "No predictions or model accuracy claims are generated."
    )

    with open(
        OUTPUT_REPORT,
        "w",
        encoding="utf-8"
    ) as file:

        file.write("\n".join(report))

    print(f"Analysis report saved: {OUTPUT_REPORT}")


# ----------------------------
# 8. MAIN PROGRAM
# ----------------------------

def main():

    print("=" * 60)
    print("PRAWNHUB GROWTH DATA ANALYSIS")
    print("=" * 60)

    print("\n[1/5] Loading prepared dataset...")

    rows = load_dataset()

    print(f"Loaded {len(rows)} observations.")

    print("\n[2/5] Analyzing growth and sensor data...")

    (
        growth_records,
        sensor_records,
        missing_sensor_dates,
        source_counts,
        errors,
    ) = analyze_records(rows)

    print(
        f"Growth observations: {len(growth_records)}"
    )

    print(
        f"Available sensor dates: {len(sensor_records)}"
    )

    print("\n[3/5] Creating growth chart...")

    if growth_records:
        create_growth_chart(growth_records)

    print("\n[4/5] Creating sensor chart...")

    if sensor_records:
        create_sensor_chart(sensor_records)
    else:
        print("No sensor records available for charting.")

    print("\n[5/5] Generating analysis report...")

    generate_report(
        growth_records,
        sensor_records,
        missing_sensor_dates,
        source_counts,
        errors,
    )

    print("\n" + "=" * 60)
    print("GROWTH DATA ANALYSIS COMPLETED")
    print("=" * 60)

    print("\nCheck tools/data/ for:")
    print("- growth_weight_analysis.png")
    print("- sensor_analysis.png")
    print("- growth_data_analysis_report.txt")


if __name__ == "__main__":
    main()
