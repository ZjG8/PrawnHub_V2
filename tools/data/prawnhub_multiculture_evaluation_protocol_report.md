# PrawnHub multi-culture evaluation protocol report

**Date:** 2026-11-18  
**Scope:** future multi-culture evaluation safeguards only. No farm observations were created, the original six-observation dataset was not changed, no model was replaced, and no Android/Firebase changes were made.

## Existing capabilities confirmed

- `assess_multiculture_readiness.py` validates future collection files, requires configured culture/event coverage, and refuses training when criteria fail.
- `culture_partitions()` creates deterministic culture-disjoint train/validation/test splits.
- `train_multiculture_models.py` uses a fixed random-forest seed, records reproducibility metadata, keeps range endpoints and individual weights separate, uses validation MAE for candidate selection, and retains experimental-only status.
- The preserved six-observation endpoint experiment already reports descriptive MAE/RMSE/baseline comparisons, but it is a single chronology and is not eligible multi-culture validation.

## Changes made

- Added guarded R² to the future multi-culture pipeline: unavailable for fewer than two or constant target values.
- Added populated DOC-band metrics (0–14, 15–30, 31+) and explicit per-target test deltas against the median baseline.
- Added reproducibility/metric/baseline/insufficient-data tests.
- Added the evaluation protocol with provisional threshold rationale, prediction eligibility, and leakage protections.

## Verification

Executed:

```text
python -m unittest tools/ml/test_train_multiculture_models.py tools/ml/test_assess_multiculture_readiness.py tools/ml/test_validate_ml_observation_collection.py tools/ml/test_endpoint_range_experiment.py
```

Result: **18 tests passed, 0 failures** (19.075 seconds). `git diff --check` passed.

## Readiness and limitations

The evaluation process is ready to receive future real, validated multi-culture data, but no eligible dataset currently exists. Therefore no multi-culture MAE/RMSE/R²/baseline results are reported, no prediction is eligible for display, and no scientific validation is claimed. The configured thresholds are leakage-control safeguards rather than universal biological/statistical sufficiency thresholds; a domain expert must review a future collection design and held-out results before any operational proposal.
