# PrawnHub Experimental Multi-Culture Training Pipeline

**Status: EXPERIMENTAL ONLY — NOT VALIDATED FOR FARM, FEEDING, OR HARVEST DECISIONS.**

This pipeline uses only future farm collection records validated by the collection validator. It keeps `sample_range` endpoint targets separate from actual `individual_weight` targets, and uses `culture_id` as the only split unit.

## Commands

```powershell
python tools/ml/train_multiculture_models.py --input-glob 'tools/data/future_observations/*.csv'
python -m unittest tools/ml/test_train_multiculture_models.py tools/ml/test_assess_multiculture_readiness.py tools/ml/test_validate_ml_observation_collection.py tools/ml/test_endpoint_range_experiment.py
```

Input files found: 0.

## Current result

Training was refused; no model artifacts were written.

- Training refused by readiness assessment. Need at least 5 independent cultures; found 0. Need at least 9 sample-range events for endpoint regression; found 0. Need at least 30 genuinely measured individual weights for individual-weight modeling; found 0. Need individual-weight records from at least 5 independent cultures; found 0.

## Safeguards and limitations

- No rows from one culture can occur in more than one train, validation, or test partition.
- Range endpoints are never converted into individual-prawn weights.
- RRL/literature labels and unverified sensor features are rejected by the upstream validator.
- This does not modify original observations, Android, Firebase, or ESP32 code.
- Independent cultures meeting a minimum count are still not proof of scientific validity; review design, provenance, and held-out results before any future use.
