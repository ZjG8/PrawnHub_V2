# Phase 8 — Experimental ML Model Completion (OFFLINE ONLY)

**Project:** PrawnHub V2  
**Path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## ABSOLUTE RESTRICTION

Complete the machine-learning work independently of the Android application.

**DO NOT MODIFY ANY ANDROID APP FILES.**

Prohibited changes include:
- Activities and Fragments
- XML layouts and resources
- Navigation graphs
- Dashboard
- Growth UI
- History
- Settings
- Farmer or Administrator authentication
- Role permissions
- Firebase Android integration
- Android prediction services
- Android tests

Do not integrate or display predictions in the Android application in this phase.

## Objective

Complete and verify the existing experimental sample-range machine-learning pipeline outside the Android application.

## 1. Inspect existing ML work

Inspect the existing:
- `tools/ml/endpoint_range_experiment.py`
- `tools/ml/inference_contract.py`
- `tools/ml/test_inference_contract.py`
- `tools/ml/artifacts/endpoint_experiment_models.joblib`
- `tools/data/prawnhub_ml_training_dataset.csv`
- Existing ML training and validation scripts
- Phase 7 completion report
- Prediction reliability hardening report

Preserve existing work. Do not unnecessarily recreate completed components.

## 2. Complete model training and evaluation

Use the existing six-observation dataset.

Maintain separate targets:
- `min_weight_g`
- `max_weight_g`

Evaluate the existing Random Forest endpoint models against the median baseline.

Use the existing evaluation protocols:
- Leave-one-out evaluation
- Chronological evaluation
- MAE
- RMSE
- Guarded R²
- Endpoint ordering

Do not fabricate observations or additional cultures.

Do not use predicted values as training labels.

Do not convert sample-range observations into fabricated individual prawn measurements.

## 3. Model provisioning outside Android

Create or update an experimental model manifest.

Include:
- Model ID and version
- Algorithm
- Target names
- Input features and units
- Dataset SHA-256
- Model artifact SHA-256
- Training observation count
- Culture count
- Evaluation results
- Experimental-only status
- Limitations

Verify artifact integrity using the existing inference contract.

Do not modify Android to consume the model.

## 4. Offline inference verification

Verify that the Python inference pipeline:
- Loads the intended model.
- Validates the input contract.
- Checks model identity and artifact integrity.
- Rejects malformed inputs.
- Rejects negative, NaN, or infinite outputs.
- Rejects minimum predictions greater than maximum predictions.
- Produces reproducible outputs for fixed test inputs.

Add or update Python tests only where necessary.

## 5. Strict data integrity

Preserve the original six-observation dataset.

Do not:
- Invent individual weight measurements.
- Invent independent cultures.
- Invent traditional pond weight observations.
- Treat estimated mortality as exact labels.
- Claim population-wide accuracy.
- Claim farm readiness.
- Use the model for feeding or harvest recommendations.

## 6. Allowed modifications

Only modify files under:
- `tools/ml/`
- `tools/data/`

Do not modify any other project directory.

If an existing ML dependency requires a change outside these directories, document the requirement instead of changing it.

## 7. Verification

Run relevant Python ML tests and report actual results.

Run `git diff --check`.

Inspect the final Git diff and confirm that no Android app files were modified.

## 8. Final report

Create:

`tools/data/prawnhub_ml_phase8_completion_report.md`

Include:
1. Existing ML components reused.
2. Files changed.
3. Training and evaluation results.
4. Model artifact and manifest hashes.
5. Inference verification results.
6. Python test results.
7. Remaining scientific limitations.
8. Confirmation that no Android files were modified.

**STOP after Phase 8.**

The deliverable is a verified experimental ML pipeline outside Android, not an Android integration.

Do not automatically proceed to another phase.