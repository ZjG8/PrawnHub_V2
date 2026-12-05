import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from assess_multiculture_readiness import ReadinessCriteria, TrainingRefused, assess_readiness, culture_partitions, group_events, refuse_training_if_not_ready


def record(culture: str, event: int, kind: str = "sample_range") -> dict[str, str]:
    row = {"culture_id": culture, "sampling_event_id": f"event_{event}", "sampling_datetime_ph": f"2026-11-{event + 1:02d}T09:00:00+08:00", "culture_day": str(event * 7), "observation_type": kind, "sample_size_prawns": "5", "min_weight_g": "0.01", "max_weight_g": "0.02", "individual_prawn_id": "", "individual_weight_g": "", "weight_unit": "g", "weight_provenance": "farm_manual_representative_sample_range", "verification_status": "verified_farm_measurement", "sensor_timestamp_ph": "", "temperature_c": "", "salinity_ppt": "", "turbidity_ntu": "", "water_level_cm": "", "sensor_provenance": "", "notes": ""}
    if kind == "individual_weight":
        row.update({"min_weight_g": "", "max_weight_g": "", "individual_prawn_id": f"prawn_{event}", "individual_weight_g": "0.015", "weight_provenance": "farm_scale_individual_measurement"})
    return row


class MultiCultureReadinessTest(unittest.TestCase):
    def rows(self):
        return [record(culture, event) for culture in ("cycle_a", "cycle_b", "cycle_c", "cycle_d", "cycle_e") for event in range(3)]

    def test_multiple_cultures_are_ready_only_when_configured_thresholds_are_met(self):
        assessment = assess_readiness(self.rows(), ReadinessCriteria(min_independent_cultures=5, min_training_cultures=3, min_validation_cultures=1, min_test_cultures=1, min_events_per_culture=3, min_range_events=15, min_individual_weights=0))
        self.assertTrue(assessment["ready"])
        self.assertEqual(5, len(assessment["cultures"]))
        self.assertEqual(15, len(group_events(self.rows())))

    def test_insufficient_data_refuses_training(self):
        assessment = assess_readiness(self.rows()[:3], ReadinessCriteria(min_independent_cultures=5, min_training_cultures=3, min_validation_cultures=1, min_test_cultures=1, min_events_per_culture=3, min_range_events=15, min_individual_weights=0))
        self.assertFalse(assessment["ready"])
        with self.assertRaises(TrainingRefused):
            refuse_training_if_not_ready(assessment)

    def test_individual_weight_readiness_requires_culture_distribution(self):
        rows = [record("cycle_a", event, "individual_weight") for event in range(15)]
        criteria = ReadinessCriteria(
            min_independent_cultures=5,
            min_training_cultures=3,
            min_validation_cultures=1,
            min_test_cultures=1,
            min_events_per_culture=3,
            min_range_events=0,
            min_individual_weights=15,
        )
        assessment = assess_readiness(rows, criteria)
        self.assertFalse(assessment["individual_weight_ready"])
        self.assertIn("Need individual-weight records from at least 5 independent cultures; found 1.", assessment["issues"])

    def test_culture_level_split_isolation_and_duplicate_event_grouping(self):
        train, validation, test = culture_partitions(self.rows())
        groups = [{row["culture_id"] for row in partition} for partition in (train, validation, test)]
        self.assertFalse(groups[0] & groups[1] or groups[0] & groups[2] or groups[1] & groups[2])
        duplicate = self.rows() + [record("cycle_a", 0)]
        self.assertEqual(15, len(group_events(duplicate)))


if __name__ == "__main__":
    unittest.main()
