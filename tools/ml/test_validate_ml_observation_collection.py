import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_ml_observation_collection import validate_rows


FIELDS = ["culture_id", "sampling_event_id", "sampling_datetime_ph", "culture_day", "observation_type", "sample_size_prawns", "min_weight_g", "max_weight_g", "individual_prawn_id", "individual_weight_g", "weight_unit", "weight_provenance", "verification_status", "sensor_timestamp_ph", "temperature_c", "salinity_ppt", "turbidity_ntu", "water_level_cm", "sensor_provenance", "notes"]


def range_row(**changes):
    row = {field: "" for field in FIELDS}
    row.update({"culture_id": "pond_a_cycle_01", "sampling_event_id": "event_001", "sampling_datetime_ph": "2026-11-17T09:00:00+08:00", "culture_day": "7", "observation_type": "sample_range", "sample_size_prawns": "5", "min_weight_g": "0.01", "max_weight_g": "0.02", "weight_unit": "g", "weight_provenance": "farm_manual_representative_sample_range", "verification_status": "verified_farm_measurement"})
    row.update(changes)
    return row


class ObservationCollectionValidationTest(unittest.TestCase):
    def test_accepts_range_and_measured_individual_with_timestamp_matched_sensor(self):
        individual = range_row(observation_type="individual_weight", individual_prawn_id="prawn_01", individual_weight_g="0.014", min_weight_g="", max_weight_g="")
        individual.update({"temperature_c": "29.1", "sensor_timestamp_ph": "2026-11-17T09:00:00+08:00", "sensor_provenance": "farm_sensor_timestamp_matched"})
        validate_rows([range_row(), individual], FIELDS)

    def test_rejects_rrl_duplicate_and_inconsistent_event(self):
        with self.assertRaisesRegex(ValueError, "RRL"):
            validate_rows([range_row(weight_provenance="rrl_reference")], FIELDS)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate_rows([range_row(), range_row()], FIELDS)
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            validate_rows([range_row(), range_row(observation_type="individual_weight", individual_prawn_id="prawn_02", individual_weight_g="0.014", min_weight_g="", max_weight_g="", culture_day="8")], FIELDS)

    def test_rejects_bad_doc_range_and_unmatched_sensor(self):
        with self.assertRaisesRegex(ValueError, "culture_day"):
            validate_rows([range_row(culture_day="7.5")], FIELDS)
        with self.assertRaisesRegex(ValueError, "sensor features"):
            validate_rows([range_row(temperature_c="29", sensor_timestamp_ph="2026-11-17T08:59:00+08:00", sensor_provenance="farm_sensor_timestamp_matched")], FIELDS)

    def test_rejects_missing_culture_invalid_date_sample_range_and_unverified_provenance(self):
        for row, message in ((range_row(culture_id=""), "culture_id"), (range_row(sampling_datetime_ph="17-11-2026"), "ISO-8601"), (range_row(sample_size_prawns="0"), "sample_size_prawns"), (range_row(min_weight_g="0.03", max_weight_g="0.02"), "range weights"), (range_row(weight_provenance="farm_simulated_measurement"), "synthetic"), (range_row(verification_status="pending_verification"), "verification_status")):
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    validate_rows([row], FIELDS)

    def test_empty_file_is_only_allowed_for_a_template(self):
        with self.assertRaisesRegex(ValueError, "At least one"):
            validate_rows([], FIELDS)
        validate_rows([], FIELDS, allow_empty_template=True)


if __name__ == "__main__":
    unittest.main()
