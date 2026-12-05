# PrawnHub ML multi-culture data-collection readiness

**Date:** 2026-11-18  
**Scope:** future-observation collection contract, validation, tests, and guidance only. No model was trained or replaced, no Android UI/prediction was changed, no Firebase data was accessed, and no farm observations were generated.

## Existing readiness capabilities

The repository already had a future-observation contract in `tools/ml/validate_ml_observation_collection.py` and a header-only CSV template. It already required culture IDs, sampling-event IDs, timezone-aware timestamps, DOC, sample size for ranges, measured range endpoints/individual weights, gram units, event consistency, and sensor provenance. `assess_multiculture_readiness.py` already groups observations by culture and creates culture-disjoint train/validation/test partitions.

The original six-observation dataset, `prawnhub_growth_dataset_v1.csv`, uses an earlier schema and was not changed. It remains separate from this future multi-culture collection contract.

## Contract additions

- `verification_status` is now required and must equal `verified_farm_measurement` before a future collection file is accepted.
- A collection record must use exactly one real observation form: `sample_range` with a real count and ordered measured endpoints, or `individual_weight` with a real individual ID and measured weight.
- Provenance must start with `farm_` and now rejects RRL/literature/reference plus estimated, midpoint, predicted, synthetic, simulated, randomized, and reconstructed labels.
- Culture IDs remain mandatory and observation events remain keyed by culture plus event ID; different culture cycles are therefore never combined by the readiness partitioner.

## Collection workflow

1. Create a new, stable `culture_id` per stocking/culture cycle; never reuse it for a later cycle.
2. Record one `sampling_event_id` for each weighing session, plus its timezone-aware Philippine timestamp and DOC.
3. Enter either the actual sampled weight range with sample count, or genuinely measured individual weights. Do not derive individual weights from a range.
4. Convert to grams before entry, retain conversion/source details in `notes`, and mark the row `verified_farm_measurement` only after comparing it with the scale/source log.
5. Run the validator before accepting the file. Only then use `assess_multiculture_readiness.py` to inspect coverage and culture-disjoint partitions.

Future training/evaluation must split only on `culture_id`: data from the same cycle shares stock, environment, and time sequence, so row-level splitting would leak culture-specific information into validation/test results. Passing structural validation is not scientific validation and does not approve a farm model.

## Verification

Executed:

```text
python -m unittest tools/ml/test_validate_ml_observation_collection.py tools/ml/test_assess_multiculture_readiness.py
python tools/ml/validate_ml_observation_collection.py tools/data/prawnhub_ml_observation_template.csv --allow-empty-template
```

Result: **9 tests passed, 0 failures**. The header-only future-observation template is valid.

## Modified files

- `tools/ml/validate_ml_observation_collection.py`
- `tools/ml/test_validate_ml_observation_collection.py`
- `tools/ml/test_assess_multiculture_readiness.py`
- `tools/data/prawnhub_ml_observation_template.csv`
- `tools/data/prawnhub_ml_data_collection_guide.md`
- This report.

## Remaining limitations

- No real multi-culture observation rows exist in the new collection format yet; no readiness threshold or scientific validation has been met or claimed.
- The existing six observations remain a small, single chronology and are not re-labeled as future verified multi-culture records.
- The validator protects collection structure/provenance but cannot independently verify a physical scale, farm log, culture identity, or sensor calibration.
