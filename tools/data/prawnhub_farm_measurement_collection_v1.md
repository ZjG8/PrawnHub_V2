# PrawnHub Farm Measurement Collection v1

This local workflow captures actual, farm-verified prawn measurements for a future research dataset. It does not infer animal weight from water-quality readings, create example observations, train or approve a model, or change the existing six-row experimental source.

## Files and roles

- `verified_culture_registry_v1.csv`: operator-confirmed culture IDs and start dates. Do not add the current cycle until the farm confirms a stable ID and start date.
- `farm_measurement_intake_template_v1.csv`: one real sampling event per row. Preserve the header and field order.
- `farm_measurement_ledger_v1.csv`: append-only accepted raw event history plus normalized gram columns.
- `farm_measurement_correction_template_v1.csv` and `farm_measurement_correction_ledger_v1.csv`: separately append correction evidence; never edit an accepted row in place.
- `farm_harvest_intake_template_v1.csv` and `farm_harvest_outcome_ledger_v1.csv`: separate actual partial/final harvest outcomes. These are not weight-sampling events and are not model training labels by default.
- `prawnhub_verified_growth_dataset_v1.csv`: deterministic export of validated, active, uncorrected sample-range events only.

All CSV schemas are versioned. JSON Schema companion files describe the per-row contract; code-level validation additionally enforces registry membership, date/DOC consistency, uniqueness, unit conversion, and append-only correction rules.

## Record a sample-range event

1. Run `python tools/ml/farm_measurement_intake.py init`. This creates only missing header-only files and does not overwrite existing files.
2. Have the farm operator confirm a stable `culture_id`, actual culture start date, confirmation source, and timestamp. Add that confirmed record to the culture registry; never guess or backfill identity from an approximate timeline.
3. Copy actual measurements into the intake template. Record the weighed sample count and observed minimum/maximum, the source unit (`g` or `mg`), sampling method, scale/resolution when known, source reference, supplier, independent verifier, and timezone-aware recorded timestamp. Sampling date and DOC must agree with the registry start date.
4. Leave `individual_weights_reported_json` empty unless every prawn in the stated sample was individually weighed. When present, enter a JSON list of all actual measurements, in the same unit as the range, and the list must match the sample count and range endpoints. Leave `reported_mean_weight` blank unless directly documented or computed from a complete individual list. A documented mean requires `documented_mean_and_sample_range` semantics; it is never computed from only min/max.
5. Set both status fields to `verified_farm_measurement` only after source and values have actually been checked. Provenance must identify a real farm measurement, not an estimate, simulation, reconstruction, prediction, or literature value.
6. Validate without writing, then append:

   ```powershell
   python tools/ml/farm_measurement_intake.py validate path\to\completed_measurement.csv
   python tools/ml/farm_measurement_intake.py append path\to\completed_measurement.csv
   ```

The validator rejects unknown/reordered columns, unconfirmed cultures, mismatched DOC, duplicate event IDs or active culture/date events, invalid/non-finite weights, unsupported units, incomplete individual lists, and synthetic or non-farm labels. The ledger keeps reported values and units alongside normalized grams.

## Corrections and superseding events

Do not edit or delete an accepted ledger row. Submit a correction using a new `correction_id`, the ledger `sampling_event_id`, field, exact last accepted `old_value`, `corrected_value`, reason, source reference, verifier, and timestamp; run `append-corrections` to validate and append it. An event with any correction is excluded from model-ready export until a fully corrected replacement measurement event is independently re-recorded. If an event is replaced, submit a new sampling event with `supersedes_event_id` set to the earlier event ID. The history remains intact and the superseded event is excluded from export.

## Actual harvest outcomes

Only enter a harvest row after a real partial or final harvest. Include its confirmed culture/date/DOC, harvest type, measured fraction and/or count and/or biomass, sample size, observed sample range and unit, provenance, source, verifier, and timestamp. A reported mean without individual records must be explicitly documented with `documented_measured_mean_and_sample_range`; otherwise leave it blank. The harvest append command validates and stores outcomes separately. It does not make them growth labels or enable harvest-date prediction. Empty templates are not records, and no current-culture harvest row is supplied by this release.

## Export and research diagnostics

After verified rows have been appended, run:

```powershell
python tools/ml/farm_measurement_intake.py export
python tools/ml/continuous_growth_experiment.py --dataset tools/data/prawnhub_verified_growth_dataset_v1.csv --report tools/data/prawnhub_verified_growth_experiment_v1.md
```

The exporter revalidates the registry, raw ledger, normalized values, and corrections. It sorts deterministically and exports only active, verified, uncorrected range events with explicit semantics and provenance. Environmental sensor fields are not in this schema and must never become weight targets. The research experiment remains non-predictive unless data gates, stability checks, and a separate model review/approval all pass. Five cultures, three events per culture, and fifteen range events are provisional engineering gates, not a claim of scientific sufficiency. The current model-review approval flag is false.

## Initial state and provenance boundary

At introduction, the registry, measurement ledger, correction ledger, harvest ledger, and model-ready export are header-only. No culture ID was confirmed for the current cycle, and no new sampling or harvest measurements were provided, so none are manufactured here. `prawnhub_ml_training_dataset.csv` remains an unchanged legacy six-row single-chronology sample-range dataset; it is not copied into the verified ledger and does not satisfy independent-culture requirements.
