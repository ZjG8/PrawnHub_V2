# Growth Model Training Readiness Report

Validator version: `machine12-2026-11-15`
Validator source SHA-256: `af2ba1647be35f89e21dbdb0b77e7bab3339993995b044d3f924b61f59747947`
Dataset: `prawnhub_growth_dataset_prepared_v1.csv`
Rows read: 0
Rows passing row validation: 0

## Status

**TRAINING BLOCKED**

## Blocking issues

- Missing required columns: culture_id, measured_weight_g, measurement_method, sampling_datetime_ph, target_provenance.

## Deterministic culture split

- Unavailable until all validation checks pass.

## Data required before training

- `culture_id`, `sampling_datetime_ph`, and `sample_size_prawns` for culture-level splitting and timing traceability.
- Positive `measured_weight_g`, a non-empty documented measurement method, and one approved `target_provenance`: `scale_measured`, `lab_measured`, or `measured_sample_mean`.
- At least three independent cultures with at least ten valid observations each.
- For temperature: a finite verified physical value and documented measurement time. Future salinity/TDS and turbidity must likewise be verified physical records.

## Allowed features

None until all blocking checks pass.

## Safety rules applied

- Every selected feature must be finite for every valid row; incomplete features are excluded without imputation.
- Reconstructed, simulated, randomized, midpoint-labelled, and prediction-derived values are rejected.
- TDS/salinity and turbidity require future `verified_physical` provenance; water level is excluded.
- Splits are culture-level only; individual records are never randomly split across train, validation, and test.
