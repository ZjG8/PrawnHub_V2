# PrawnHub Multi-Culture ML Readiness Report

**Status: DATA COLLECTION / READINESS ONLY — NO MODEL TRAINING OR TUNING WAS RUN.**

## Inputs

- Future observation files loaded: 0
- Observations: 0
- Independent cultures: 0
- Sampling events: 0

## Target availability

- Sample-range events (range-endpoint target only): 0
- Individually measured weights (individual-weight target only): 0
- No individual weights are derived from sample ranges.

## Coverage and completeness

| Culture | Event count | DOC values |
|---|---:|---|

Optional sensor fields missing (not imputed and not accepted as ML features without timestamp-matched provenance):

- `temperature_c` missing in 0 observation(s).
- `salinity_ppt` missing in 0 observation(s).
- `turbidity_ntu` missing in 0 observation(s).
- `water_level_cm` missing in 0 observation(s).

## Configured readiness criteria

- At least 3 independent cultures.
- At least 3 events per culture.
- At least 9 sample-range events before endpoint-regression consideration.
- At least 30 actual individual measurements before individual-weight-model consideration.
- Any future evaluation must partition by `culture_id`; no rows from one culture may appear in different train, validation, or test partitions.

## Assessment

Training is refused because the configured independent-culture criteria are not met:
- Need at least 3 independent cultures; found 0.
- Need at least 9 sample-range events for endpoint regression; found 0.
- Need at least 30 genuinely measured individual weights for individual-weight modeling; found 0.

## Commands

```powershell
python tools/ml/assess_multiculture_readiness.py --input-glob 'tools/data/future_observations/*.csv'
python -m unittest tools/ml/test_validate_ml_observation_collection.py tools/ml/test_assess_multiculture_readiness.py tools/ml/test_endpoint_range_experiment.py
```

The loader validates every input with `validate_ml_observation_collection.py`, rejects RRL/literature labels and duplicate/inconsistent records, and does not alter existing datasets or artifacts.
