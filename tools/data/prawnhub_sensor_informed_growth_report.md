# Sensor Informed Growth Dataset Report

Status: exploratory dataset preparation only; no model was trained or validated.

- Sensor history records read from the supplied export after excluding explicitly simulated/reconstructed records: 0.
- Existing weight-date summary CSV reports 17533 sensor records across sample dates; these are aggregate counts, not a raw timestamped history export.
- Weight sampling events: 6.
- Events with temperature, TDS salinity, and turbidity features: 0.
- Events with at least one existing summary day in the prior window: 1.
- Dataset: `prawnhub_sensor_informed_growth_dataset_v1.csv`.
- Sensor export: none supplied; raw feature columns remain blank and available daily summaries are retained separately.
- Feature window: seven complete Asia/Manila calendar days before each sampling date; sampling date excluded.
- TDS salinity uses the Firebase `tds` value, which firmware computes as voltage × 1000 × TDS_FACTOR (currently 0.5); no extra conversion is applied.
- Missing feature values remain blank. No imputation or reconstructed values are used.
- Raw record features require the supplied Firebase JSON export. Existing daily summaries are included separately as count-weighted partial-window means; within-day min/max and full-window coverage cannot be recovered from them.
- Six samples from one chronology cannot support independent validation or a claim that sensors improve accuracy. Existing DOC-only Random Forest artifacts are unchanged.

## Per-sample window coverage

| DOC | Sample date | Window (PH) | Raw records | Raw days | Summary days | Summary records | Summary coverage |
|---:|---|---|---:|---:|---:|---:|---|
| 0 | 2026-10-01 | [2026-09-24, 2026-10-01) | 0 | 0 | 0 | 0 | no_daily_aggregate_coverage |
| 7 | 2026-10-08 | [2026-10-01, 2026-10-08) | 0 | 0 | 1 | 10 | partial_daily_aggregate_1_of_7_days |
| 14 | 2026-10-15 | [2026-10-08, 2026-10-15) | 0 | 0 | 0 | 0 | no_daily_aggregate_coverage |
| 21 | 2026-10-22 | [2026-10-15, 2026-10-22) | 0 | 0 | 0 | 0 | no_daily_aggregate_coverage |
| 30 | 2026-10-31 | [2026-10-24, 2026-10-31) | 0 | 0 | 0 | 0 | no_daily_aggregate_coverage |
| 45 | 2026-11-15 | [2026-11-08, 2026-11-15) | 0 | 0 | 0 | 0 | no_daily_aggregate_coverage |
