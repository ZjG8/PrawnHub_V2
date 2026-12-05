Perform a prediction-behavior diagnostic for the existing PrawnHub experimental range-endpoint models.

Inspect:
- `tools/ml/endpoint_range_experiment.py`
- `tools/ml/predict_endpoint_range.py`
- `tools/ml/artifacts/endpoint_experiment_models.joblib`

Requirements:
1. Generate predictions for every DOC from 0 to 45.
2. Check whether predicted minimum and maximum endpoints increase as DOC increases.
3. Check whether predicted minimum ever exceeds predicted maximum.
4. Compare predictions at DOC 0, 7, 14, 21, 30, and 45 against the actual recorded ranges.
5. Identify flat sections, sudden jumps, decreasing predictions, and implausible behavior.
6. Compare all three candidates: median baseline, linear_log, random_forest_log.
7. Save diagnostic results to `tools/ml/artifacts/endpoint_prediction_behavior.csv`.
8. Create `tools/data/prawnhub_ml_behavior_diagnostic.md` with findings and limitations.

Do not change the original dataset, invent observations, tune models to force favorable results, or integrate into Android. Keep all results labeled experimental. Run existing tests afterward and report their actual results.