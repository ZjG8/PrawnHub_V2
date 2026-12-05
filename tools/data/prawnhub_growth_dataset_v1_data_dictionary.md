# PrawnHub Growth Dataset v1 — Data Dictionary

## Purpose
This is an initial, transparent dataset aligning the user's five reported prawn average-weight ranges with daily Firebase sensor summaries on the corresponding sampling dates.

## Important limitations
- The weight values are reported ranges. The midpoint column is an estimate calculated from each range, not an exact measured mean.
- Five prawns were sampled on each date (sample size = 5), but individual weights are unavailable.
- Sensor summaries are daily averages for the sampling date, not readings captured at the exact time the prawns were weighed.
- October 1 sensor records are marked simulated/reconstructed and must not be treated as genuine physical sensor data.
- October 22 and October 31 records have no `dataStatus`/`status` metadata. The user recalls these were recorded by the physical ESP32; source is therefore provisional and should be confirmed against device/log records.
- October 8 and October 15 have no sensor history records.
- This dataset is suitable for organizing observations and exploratory plotting. It is not sufficient to train or validate a dependable growth-prediction model.

## Columns
- `sampling_date_ph`: Sampling date in Philippine time.
- `culture_day`: Day of culture, relative to October 1, 2026.
- `sample_size_prawns`: Number of prawns sampled.
- `reported_average_weight_range`: Original reported average-weight range, preserving original units.
- `weight_min_mg`, `weight_max_mg`: Range endpoints converted to milligrams.
- `estimated_midpoint_mg_not_exact`: Midpoint estimate of the reported range, in milligrams.
- `sensor_record_count`: Number of Firebase history records on that date.
- `sensor_status_summary`: Available status metadata, or note that status is absent.
- `temperature_daily_mean`, `tds_daily_mean`, `turbidity_daily_mean`, `water_level_daily_mean`: Daily means from sensor history. Blank means no usable readings.
- `data_quality_note`: Caution about source quality and training eligibility.

## Training recommendation
Do not train a Random Forest growth model from these five observations. Continue collecting dated average-weight ranges and matching sensor data. Preserve the original range and record the weighing time, sample size, and whether the weight is an individual average or a batch average.
