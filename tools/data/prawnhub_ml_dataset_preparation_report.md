# PrawnHub ML Training Dataset Preparation Report

Prepared: 2026-11-16  
Scope: local ML dataset preparation only. Android, Firebase, ESP32 firmware, authentication, database rules, source datasets, and ML models were not changed. No model was trained.

## Result

Created `tools/data/prawnhub_ml_training_dataset.csv` with **six rows**: exactly one row for each actual weekly farm prawn-sampling event in the authoritative source. It preserves each five-prawn representative sample's lower and upper observed weights as separate interval targets, in grams.

No temperature, salinity/TDS, or turbidity columns were included. The repository does not provide sensor summaries that meet the existing strict `verified_physical` provenance requirement with a documented measurement time. Including user-confirmed, simulated-labelled, provisional, reconstructed, randomized, or otherwise unverified sensor values would violate this preparation's evidence boundary.

## Source and row selection

### Authoritative source

`tools/data/prawnhub_growth_dataset_v1.csv`, rows 2–7, is the source for all six records. Its farm observation fields are corroborated by:

* `tools/data/growth_weight_traceability_report.md`
* `tools/data/range_based_growth_audit.md`
* `tools/data/prawnhub_growth_dataset_prepared_v1.csv` (derived copy only; not a new source)

The source contains six unique sampling dates and no duplicate event signatures:

| Date | DOC | Sample size | Preserved source range | `minWeightG` | `maxWeightG` |
|---|---:|---:|---|---:|---:|
| 2026-10-01 | 0 | 5 | 0.7–1 mg | 0.0007 | 0.001 |
| 2026-10-08 | 7 | 5 | 10–15 mg | 0.010 | 0.015 |
| 2026-10-15 | 14 | 5 | 80–250 mg | 0.080 | 0.250 |
| 2026-10-22 | 21 | 5 | 0.6–0.8 g | 0.6 | 0.8 |
| 2026-10-31 | 30 | 5 | 0.8–1 g | 0.8 | 1.0 |
| 2026-11-15 | 45 | 5 | 1.2–1.5 g | 1.2 | 1.5 |

The seven rows in `tools/data/prawnhub_rrl_harvest_references.csv` were not read into or joined with this dataset. They are literature/reference material, not farm training labels.

## Dataset schema

| Column | Role | Definition |
|---|---|---|
| `sampling_date_ph` | Traceability | Original Philippine sampling date, retained as a date only; no sampling time was invented. |
| `culture_day` | Feature | Original recorded DOC for the sampling event. |
| `sample_size_prawns` | Context | Original count of representative prawns sampled: five. It is not a population size and does not expand a row into five labels. |
| `minWeightG` | Target | Recorded low endpoint converted from the original mg/g range to grams. |
| `maxWeightG` | Target | Recorded high endpoint converted from the original mg/g range to grams. |
| `reported_range` | Traceability | Original source text and unit, preserved verbatim in meaning. |
| `weight_target_provenance` | Provenance | `farm_manual_representative_sample_range`; this is not a literature value or prediction. |
| `weight_target_semantics` | Safety metadata | Explicitly identifies an observed min–max interval from five representative prawns, not an average/mean. |

No midpoint, estimated average, prediction, individual-prawn value, water level, culture ID, or fabricated sampling timestamp appears in the output.

## Sensor provenance assessment

### Candidate source

The original CSV contains date-matched daily summaries for temperature, TDS, turbidity, and water level on 2026-10-01, 2026-10-22, 2026-10-31, and 2026-11-15. It has no sensor records on 2026-10-08 or 2026-10-15.

`tools/data/prawnhub_growth_dataset_prepared_v1.csv` classifies the four populated dates as `user_confirmed_physical` and the two empty dates as `review_required`. The source notes that summaries are daily aggregates by sampling date rather than measurements captured at the actual weighing time.

### Exclusion decision

All candidate sensor features were excluded from `prawnhub_ml_training_dataset.csv`:

| Feature | Decision | Evidence/reason |
|---|---|---|
| Temperature | Excluded | Existing strict validator requires finite `verified_physical` provenance plus a valid ISO measurement time. The source supplies only daily summaries and no weighing-time/matched sensor timestamp. |
| Salinity/TDS | Excluded | Existing strict validator requires `verified_physical` provenance. The source only has `user_confirmed_physical`; it also identifies historical provenance concerns. |
| Turbidity | Excluded | Existing strict validator requires `verified_physical` provenance. The source only has `user_confirmed_physical`; it also identifies historical provenance concerns. |
| Water level | Excluded | Not requested as a feature and already flagged for anomalies on 2026-10-31 and 2026-11-15. |
| 2026-10-08 and 2026-10-15 sensor summaries | Not imputed | The authoritative source reports zero sensor records; no values were invented, copied, reconstructed, or randomized. |

This is deliberately more conservative than treating a user confirmation as independently verified sensor provenance. It follows `tools/validate_growth_training_data.py`, which rejects non-`verified_physical` TDS/turbidity and requires a documented timestamp/provenance for temperature. It also avoids the conflicting historical interpretation of October 1's `simulated_reconstruction` metadata.

## Excluded records and values

* **No farm weight event was excluded:** all six have a valid date, nonnegative DOC, sample size of five, and positive ordered range endpoints.
* **Two sampling events have no usable sensor feature data:** 2026-10-08 and 2026-10-15. Their valid range targets remain in the dataset because a missing sensor feature does not invalidate a real farm observation.
* **All candidate sensor summaries were excluded as features** for the provenance/matching reasons above. Individual sensor-history rows were never transformed into separate weight-labelled rows.
* **All midpoint columns were excluded:** `estimated_midpoint_mg_not_exact` and derived midpoint fields are arithmetic values, not measured target values.
* **All reconstructed-sensor variants were excluded:** `prawnhub_growth_dataset_reconstructed_v1.csv` and `prawnhub_growth_dataset_prepared_reconstructed_v1.csv` change sensor provenance rather than recover measurement evidence.
* **Legacy baseline predictions were excluded:** `growth_baseline_predictions.csv` contains prediction output, not farm observations.
* **RRL entries were excluded:** they are separate literature context and cannot become observed farm labels.

## Row count and suitability

| Measure | Count |
|---|---:|
| Actual farm sampling events in source | 6 |
| Output dataset rows | 6 |
| Unique sampling dates | 6 |
| Rows with independently verified, time-matched temperature/TDS/turbidity features | 0 |
| Literature rows used | 0 |
| Individual prawns represented as rows | 0 |

**Suitable for experimental model training: No.** The file is a transparent interval-target inventory and can support descriptive interval plotting or future pipeline development. It is not suitable for training, validation, or evaluating an ML model because it has only six dependent chronological observations; no culture/batch ID; no sampling time; no exact measured mean/individual weights; no complete independently verified sensor feature matrix; and range targets whose statistical semantics must remain interval endpoints, not scalar targets.

The existing guarded validator would also block this file by design: it expects an exact `measured_weight_g`, culture ID, measurement method, approved scalar-target provenance, and at least three independent cultures with ten valid observations each. This output does not attempt to bypass those safeguards.

## Required future collection

For a future interval-aware ML study, retain each sampling event as one record and collect: culture/batch ID; full Philippine sampling timestamp; documented scale/method; raw individual weights or an explicitly measured statistic; sensor values matched to the sampling time; source/provenance marked `verified_physical`; and multiple independent culture cycles. Build interval-specific validation/splitting rules before modelling `minWeightG` and `maxWeightG`.
