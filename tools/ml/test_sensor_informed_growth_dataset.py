import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ml.sensor_informed_growth_dataset import DEFAULT_DATASET, DEFAULT_REPORT, WEIGHTS, build_rows_from_data, export_records, write_outputs


class SensorInformedGrowthDatasetTest(unittest.TestCase):
    def test_parses_grouped_history_and_skips_simulated_records(self):
        payload = {"ShrimpHub": {"history": {
            "1790784000": {"timestamp": "2026-10-01T12:00:00+08:00", "temperature": 28, "tds": 18, "turbidity": 1},
            "1790784015": {"timestamp": "2026-10-01T12:00:15+08:00", "temperature": 29, "tds": 20, "turbidity": 3},
            "1790784030": {"timestamp": "2026-10-01T12:00:30+08:00", "temperature": 30, "tds": 22, "turbidity": 5, "dataStatus": "simulated_reconstruction"},
        }}}
        records = export_records(payload)
        self.assertEqual(2, len(records))
        self.assertEqual(datetime(2026, 10, 1, 4, 0, tzinfo=timezone.utc), records[0]["timestamp"])

    def test_features_use_strict_pre_sample_seven_day_window_and_leave_gaps_blank(self):
        weights = [{"sampling_date_ph": "2026-10-08", "culture_day": "7", "sample_size_prawns": "5", "reported_average_weight_range": "10-15 mg", "weight_min_mg": "10", "weight_max_mg": "15"}]
        records = export_records({
            "a": {"timestamp": "2026-10-01T00:00:00+08:00", "temperature": 28, "tds": 18, "turbidity": 1},
            "b": {"timestamp": "2026-10-07T23:59:59+08:00", "temperature": 30, "tds": 20, "turbidity": 3},
            "c": {"timestamp": "2026-10-08T00:00:00+08:00", "temperature": 99, "tds": 99, "turbidity": 99},
        })
        row = build_rows_from_data(weights, records)[0]
        self.assertEqual("2", row["sensor_record_count"])
        self.assertEqual("29.000000", row["temperature_mean"])
        self.assertEqual("28.000000", row["temperature_min"])
        self.assertEqual("30.000000", row["temperature_max"])
        self.assertEqual("matched_all_three_sensors", row["feature_match_status"])
        self.assertEqual("2026-10-01", row["window_start_ph_inclusive"])
        self.assertEqual("2026-10-08", row["window_end_ph_exclusive"])

    def test_write_outputs_emits_six_unmatched_rows_without_export(self):
        counts = write_outputs(WEIGHTS, None, DEFAULT_DATASET, DEFAULT_REPORT)
        self.assertEqual({"sensor_records": 0, "summarized_sensor_records": 17533, "weight_samples": 6, "matched_samples": 0, "partial_summary_matches": 1}, counts)
        self.assertIn("no model was trained", DEFAULT_REPORT.read_text(encoding="utf-8"))

    def test_rejects_unexpected_export_shape(self):
        with self.assertRaisesRegex(ValueError, "history object"):
            export_records([1, 2, 3])


if __name__ == "__main__":
    unittest.main()
