
import csv
from datetime import datetime
from pathlib import Path

DATA_FILE = (
    Path(__file__).resolve().parent
    / "data"
    / "prawnhub_growth_dataset_v1.csv"
)

COLUMNS = [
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


def ask_number(prompt, minimum=None):
    while True:
        try:
            value = float(input(prompt).strip())
            if minimum is not None and value < minimum:
                print(f"Value must be at least {minimum}.")
                continue
            return value
        except ValueError:
            print("Enter a valid number.")


def ask_optional_number(prompt):
    while True:
        value = input(prompt).strip()
        if not value:
            return ""

        try:
            return float(value)
        except ValueError:
            print("Enter a valid number or leave blank.")


def main():
    print("=" * 55)
    print("PRAWNHUB GROWTH OBSERVATION COLLECTOR")
    print("=" * 55)

    if not DATA_FILE.exists():
        print(f"\nDataset not found: {DATA_FILE}")
        print("Make sure the original CSV is inside tools/data/.")
        return

    # Sampling information
    while True:
        date_text = input("Sampling date (YYYY-MM-DD): ").strip()
        try:
            sampling_date = datetime.strptime(
                date_text, "%Y-%m-%d"
            ).date()
            break
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD.")

    culture_day = int(
        ask_number("Culture day (DOC): ", minimum=0)
    )

    sample_size = int(
        ask_number("Number of prawns sampled: ", minimum=1)
    )

    # Weight information
    print("\nWeight unit:")
    print("1. Milligrams (mg)")
    print("2. Grams (g)")

    while True:
        unit = input("Choose unit (1 or 2): ").strip()
        if unit in ("1", "2"):
            break
        print("Choose 1 or 2.")

    minimum = ask_number("Minimum average weight: ", minimum=0)
    maximum = ask_number("Maximum average weight: ", minimum=0)

    if maximum < minimum:
        print("Maximum weight cannot be lower than minimum.")
        return

    multiplier = 1 if unit == "1" else 1000

    minimum_mg = minimum * multiplier
    maximum_mg = maximum * multiplier
    midpoint_mg = (minimum_mg + maximum_mg) / 2

    unit_label = "mg" if unit == "1" else "g"
    weight_range = f"{minimum:g}–{maximum:g} {unit_label}"

    # Sensor information
    print("\nSensor source:")
    print("1. Verified physical ESP32")
    print("2. Provisional physical (user-reported)")
    print("3. Simulated/reconstructed")
    print("4. No sensor records")
    print("5. Status field absent / unknown")

    statuses = {
        "1": "verified_physical",
        "2": "provisional_physical_user_reported",
        "3": "simulated_reconstruction",
        "4": "no sensor records",
        "5": "status field absent",
    }

    while True:
        status_choice = input("Choose source (1-5): ").strip()
        if status_choice in statuses:
            status = statuses[status_choice]
            break
        print("Choose a number from 1 to 5.")

    if status_choice == "4":
        sensor_count = 0
        temperature = ""
        tds = ""
        turbidity = ""
        water_level = ""
    else:
        sensor_count = int(
            ask_number("Number of sensor records: ", minimum=0)
        )

        temperature = ask_optional_number(
            "Daily mean temperature (blank if unavailable): "
        )
        tds = ask_optional_number(
            "Daily mean TDS (blank if unavailable): "
        )
        turbidity = ask_optional_number(
            "Daily mean turbidity (blank if unavailable): "
        )
        water_level = ask_optional_number(
            "Daily mean water level (blank if unavailable): "
        )

    note = input("\nData quality note: ").strip()

    if not note:
        note = "No additional notes provided."

    row = {
        "sampling_date_ph": sampling_date.isoformat(),
        "culture_day": culture_day,
        "sample_size_prawns": sample_size,
        "reported_average_weight_range": weight_range,
        "weight_min_mg": minimum_mg,
        "weight_max_mg": maximum_mg,
        "estimated_midpoint_mg_not_exact": midpoint_mg,
        "sensor_record_count": sensor_count,
        "sensor_status_summary": status,
        "temperature_daily_mean": temperature,
        "tds_daily_mean": tds,
        "turbidity_daily_mean": turbidity,
        "water_level_daily_mean": water_level,
        "data_quality_note": note,
    }

    print("\nOBSERVATION PREVIEW")
    print("-" * 55)

    for key, value in row.items():
        print(f"{key}: {value}")

    confirm = input("\nAppend this observation? (y/n): ").strip().lower()

    if confirm != "y":
        print("\nCancelled. No changes made.")
        return

    with DATA_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writerow(row)

    print("\nObservation successfully appended.")
    print(f"Dataset: {DATA_FILE}")
    print("Existing observations were preserved.")


if __name__ == "__main__":
    main()
