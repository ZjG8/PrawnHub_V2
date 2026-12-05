import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

from validate_growth_training_data import validate_rows
from train_growth_models import culture_splits


class GrowthTrainingValidatorTest(unittest.TestCase):
    def validate(self, rows):
        return validate_rows(rows, sorted({key for row in rows for key in row}), Path("test-measurements.csv"))

    def measured_rows(self):
        rows = []
        for culture in ("culture-a", "culture-b", "culture-c"):
            for day in range(10):
                rows.append({"culture_id": culture, "sampling_datetime_ph": f"2026-01-{day + 1:02d}T08:00:00+08:00", "culture_day": str(day), "measured_weight_g": str(0.1 + day / 10), "target_provenance": "scale_measured", "measurement_method": "digital scale measured sample mean", "sample_size_prawns": "5"})
        return rows

    def test_accepts_three_cultures_with_measured_targets(self):
        result = self.validate(self.measured_rows())
        self.assertTrue(result.ready)
        self.assertEqual(["culture_day"], result.feature_names)

    def test_rejects_midpoint_targets_and_insufficient_cultures(self):
        rows = self.measured_rows()[:2]
        rows[0]["target_provenance"] = "estimated midpoint"
        result = self.validate(rows)
        self.assertFalse(result.ready)
        joined = " ".join(result.blocking_issues)
        self.assertIn("midpoint", joined)
        self.assertIn("independent cultures", joined)

    def test_rejects_unverified_tds_and_reconstructed_sensor_provenance(self):
        rows = self.measured_rows()
        rows[0].update({"tds_daily_mean": "18.2", "tds_provenance": "randomized", "sensor_values_provenance": "reconstructed"})
        result = self.validate(rows)
        self.assertFalse(result.ready)
        self.assertIn("sensor provenance", " ".join(result.blocking_issues))
        self.assertIn("tds requires", " ".join(result.blocking_issues))

    def test_rejects_blank_and_unknown_target_provenance_and_method(self):
        for provenance, method in (("", "digital scale"), ("unknown", "digital scale"), ("scale_measured", "undocumented")):
            rows = self.measured_rows()
            rows[0]["target_provenance"] = provenance
            rows[0]["measurement_method"] = method
            self.assertFalse(self.validate(rows).ready)

    def test_excludes_incomplete_temperature_without_imputing_it(self):
        rows = self.measured_rows()
        rows[0].update({"temperature_daily_mean": "28.5", "temperature_provenance": "verified_physical", "temperature_measurement_time_ph": "2026-01-01T08:00:00+08:00"})
        result = self.validate(rows)
        self.assertTrue(result.ready)
        self.assertEqual(["culture_day"], result.feature_names)

    def test_rejects_duplicate_records_and_inconsistent_culture_day(self):
        rows = self.measured_rows()
        rows[0]["culture_start_datetime_ph"] = "2026-01-01T00:00:00+08:00"
        rows[1]["sampling_datetime_ph"] = rows[0]["sampling_datetime_ph"]
        rows[1]["culture_start_datetime_ph"] = "2026-01-01T00:00:00+08:00"
        result = self.validate(rows)
        joined = " ".join(result.blocking_issues)
        self.assertIn("duplicate", joined)
        self.assertIn("does not match", joined)

    def test_rejects_equivalent_timestamp_duplicates(self):
        rows = self.measured_rows()
        rows[1]["sampling_datetime_ph"] = "2026-01-01T00:00:00Z"
        rows[0]["sampling_datetime_ph"] = "2026-01-01T00:00:00+00:00"
        result = self.validate(rows)
        self.assertIn("duplicate", " ".join(result.blocking_issues))

    def test_culture_split_is_disjoint_and_rejects_insufficient_cultures(self):
        train, validation, test = culture_splits(self.measured_rows())
        groups = [{row["culture_id"] for row in partition} for partition in (train, validation, test)]
        self.assertFalse(groups[0] & groups[1] or groups[0] & groups[2] or groups[1] & groups[2])
        with self.assertRaises(ValueError):
            culture_splits(self.measured_rows()[:20])


if __name__ == "__main__":
    unittest.main()
