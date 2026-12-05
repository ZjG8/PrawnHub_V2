# PrawnHub Experimental Range-Endpoint ML Report

**Status: EXPERIMENTAL ONLY — NOT VALIDATED FOR FARM, FEEDING, OR HARVEST DECISIONS.**

## Dataset and method

- Input: `tools\data\prawnhub_ml_training_dataset.csv`
- Actual weekly sampling events: 6
- Feature: `culture_day` (DOC) only.
- Separate regressors predict recorded `minWeightG` and `maxWeightG`; these are five-prawn representative-sample range endpoints, not average weights.
- No RRL references, sensor features, synthetic data, duplicated rows, midpoint targets, or individual-prawn labels were used.
- Positive targets were log-transformed for the linear and Random Forest regressors because the observed endpoints span milligrams to grams. The median baseline is evaluated in grams without a target transform.
- Each predicted pair is ordered after prediction: `predicted_min_weight_g = min(raw lower, raw upper)` and `predicted_max_weight_g = max(raw lower, raw upper)`.

## Evaluation

Leave-one-out (LOO) fits each endpoint model on five observations and predicts the held-out event. Because its training folds include observations later than the held-out date, LOO is not reliable time-series validation here. Chronological evaluation uses the first three events for the first prediction, then expanding prior history for each later event. It has only three held-out predictions.

| Model | LOO combined MAE / RMSE (g) | LOO guarded R² (min / max / combined) | Chronological combined MAE / RMSE (g) | Chronological guarded R² (min / max / combined) | Ordering violations |
|---|---:|---:|---:|---:|---:|
| median_baseline | 0.729442 / 0.764062 | -1.436461 / -1.173432 / -1.233155 | 0.894583 / 0.922298 | -10.638527 / -10.274159 / -8.660201 | 0 |
| linear_log | 15.574450 / 38.091409 | -4945.202932 / -6151.119445 / -5549.293197 | 37.097942 / 54.912082 | -33539.624767 / -45503.245303 / -34242.571739 | 0 |
| random_forest_log | 0.258205 / 0.355512 | 0.459265 / 0.538418 / 0.516528 | 0.611770 / 0.615812 | -4.231181 / -3.995608 / -3.306647 | 0 |

## Comparison with the median baseline

| Candidate | LOO combined MAE difference vs median (g) | Chronological combined MAE difference vs median (g) |
|---|---:|---:|
| median_baseline | +0.000000 | +0.000000 |
| linear_log | +14.845008 | +36.203359 |
| random_forest_log | -0.471236 | -0.282813 |

No candidate is declared best: selecting one based on these same tiny-sample scores would be circular. The artifact preserves all candidates for experimental inspection.

## Prediction errors for the median reference

The generated CSV records signed errors as prediction minus recorded endpoint, in grams. Positive errors over-predict; negative errors under-predict.

| DOC | Actual min–max (g) | LOO predicted min–max (g) | Min error (g) | Max error (g) |
|---:|---:|---:|---:|---:|
| 0 | 0.000700–0.001000 | 0.600000–0.800000 | +0.599300 | +0.799000 |
| 7 | 0.010000–0.015000 | 0.600000–0.800000 | +0.590000 | +0.785000 |
| 14 | 0.080000–0.250000 | 0.600000–0.800000 | +0.520000 | +0.550000 |
| 21 | 0.600000–0.800000 | 0.080000–0.250000 | -0.520000 | -0.550000 |
| 30 | 0.800000–1.000000 | 0.080000–0.250000 | -0.720000 | -0.750000 |
| 45 | 1.200000–1.500000 | 0.080000–0.250000 | -1.120000 | -1.250000 |

RMSE is shown because it highlights large errors that MAE can mask; neither metric estimates future performance with this dataset.

## Artifacts and reproducibility

- Model bundle: `tools\ml\artifacts\endpoint_experiment_models.joblib`
- Prediction detail: `tools\ml\artifacts\endpoint_experiment_predictions.csv`
- Input SHA-256: `48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3`
- Python: `3.12.10`; scikit-learn: `1.6.1`.
- Candidate configuration: `{"linear_log": {"check_inverse": true, "func": "log", "inverse_func": "exp", "regressor": "LinearRegression()", "regressor__copy_X": true, "regressor__fit_intercept": true, "regressor__n_jobs": null, "regressor__positive": false, "transformer": null}, "median_baseline": {"constant": null, "quantile": null, "strategy": "median"}, "random_forest_log": {"check_inverse": true, "func": "log", "inverse_func": "exp", "regressor": "RandomForestRegressor(n_estimators=300, n_jobs=1, random_state=20261117)", "regressor__bootstrap": true, "regressor__ccp_alpha": 0.0, "regressor__criterion": "squared_error", "regressor__max_depth": null, "regressor__max_features": 1.0, "regressor__max_leaf_nodes": null, "regressor__max_samples": null, "regressor__min_impurity_decrease": 0.0, "regressor__min_samples_leaf": 1, "regressor__min_samples_split": 2, "regressor__min_weight_fraction_leaf": 0.0, "regressor__monotonic_cst": null, "regressor__n_estimators": 300, "regressor__n_jobs": 1, "regressor__oob_score": false, "regressor__random_state": 20261117, "regressor__verbose": 0, "regressor__warm_start": false, "transformer": null}}`
- Reproduce from repository root: `python tools/ml/endpoint_range_experiment.py`
- Query a candidate bundle: `python tools/ml/predict_endpoint_range.py --culture-day 21 --candidate-model median_baseline`
- Compare regenerated input hash and configuration before interpreting a rerun.

## Limitations

- Six chronological observations are not an independent training/validation/test dataset; no culture/batch identifiers establish independent cycles.
- Range endpoints describe a small representative sample. They are not a population mean, an individual-prawn measurement, or a harvest-readiness target.
- LOO and the three-point chronological scores are highly unstable and are not estimates of reliable generalization.
- DOC is the only feature. No verified time-matched sensor summaries are available in the input dataset.
- Predictions outside DOC 0–45 are extrapolation and the supplied prediction script rejects them unless explicitly overridden for inspection.
- Do not integrate this artifact into Android or use it for farm decisions.
