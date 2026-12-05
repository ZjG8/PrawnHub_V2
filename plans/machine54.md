# Phase 8 — Experimental Model Provisioning and Growth Inference

**Project:** PrawnHub V2  
**Path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Enable the existing Growth feature to produce clearly labeled **experimental sample-range predictions** using the existing endpoint-range Random Forest model.

This is for capstone demonstration only. The model is not scientifically validated and must not be presented as accurate, farm-ready, or suitable for feeding or harvest decisions.

## Important project constraints

1. Do not redesign, restructure, or add screens to the Android app.
2. Preserve the existing Growth UI layout and navigation.
3. Only modify the existing Growth prediction logic and the minimum supporting code required.
4. Do not modify Firebase data, ESP32 firmware, sensor collection, or unrelated modules.
5. Do not fabricate training observations, individual prawn weights, additional cultures, or validation results.
6. Preserve the original six-observation dataset.
7. Keep minimum and maximum sample weights as separate prediction targets. Never treat their midpoint as an actual individual prawn weight.
8. Do not use the model for mortality prediction or harvest decisions.

## Implementation tasks

### 1. Inspect the existing implementation

Before changing anything, inspect:

- `tools/ml/endpoint_range_experiment.py`
- `tools/ml/inference_contract.py`
- `tools/ml/test_inference_contract.py`
- `tools/ml/artifacts/endpoint_experiment_models.joblib`
- `tools/data/prawnhub_ml_training_dataset.csv`
- Existing Growth prediction services, models, repositories, and tests.
- The Phase 7 completion report and prediction reliability hardening report.

Identify the actual model structure, feature requirements, target names, existing Android inference architecture, and current fail-closed behavior.

Do not assume that Python Joblib artifacts can be loaded directly by Android.

### 2. Provision the experimental model

Use the existing endpoint-range Random Forest candidate if its artifact and model structure can be verified.

Create an explicit model manifest containing:

- Model ID and version
- Model type and algorithm
- Target names: `min_weight_g` and `max_weight_g`
- Input features and units
- Dataset filename and SHA-256
- Original model artifact SHA-256
- Exported inference artifact SHA-256, if applicable
- Training observation count
- Culture count
- Training and evaluation limitations
- Experimental-only status
- Creation date

The manifest must not claim independent-culture validation.

Do not silently replace or overwrite the original model artifact.

### 3. Make inference usable by the existing Android Growth feature

Determine the safest architecture supported by the current project.

If Android cannot directly use the existing Joblib model, implement a verifiable export format for the trained endpoint models and a corresponding Android inference evaluator, provided this can be done without changing the model's mathematical behavior.

Requirements:

- Preserve the trained model's actual predictions.
- Do not substitute a new formula, baseline, or fabricated prediction.
- Verify Python-versus-Android prediction parity using fixed test inputs and documented numerical tolerances.
- Validate all required inputs, units, and DOC values.
- Reject missing, malformed, negative, NaN, or infinite predictions.
- Reject minimum predictions greater than maximum predictions.
- Verify model identity, version, manifest, and artifact hash before inference.
- Fail closed if verification or inference fails.

If the current architecture cannot support this safely, document the exact blocker instead of implementing a misleading approximation.

### 4. Connect predictions to the existing Growth feature

Use the existing Growth prediction service and presentation flow.

The existing Growth card should display:

- Predicted minimum sample weight (g)
- Predicted maximum sample weight (g)
- Model status: Experimental
- A clear warning: "Experimental prediction — not validated for farm, feeding, or harvest decisions."

Do not add a new screen, card, chart, or dashboard.

Do not display a prediction when model verification or inference fails. Retain the existing unavailable state with a meaningful reason.

Do not label predictions as measured weights, actual population minimum/maximum, or individual prawn weights.

### 5. Testing

Add or update tests for:

- Correct model manifest and artifact hash verification
- Model ID and version mismatch
- Missing or corrupted artifact
- Missing or invalid inputs
- Negative, NaN, and infinite predictions
- Minimum/maximum endpoint ordering
- Python-versus-Android prediction parity
- Experimental status and warning
- Fail-closed behavior when verification fails
- Existing Growth behavior and regression protection

Run the relevant Python tests, Android unit tests, and `git diff --check`.

Do not weaken or remove existing tests to make the implementation pass.

## Scientific and reporting limitations

The available dataset contains only six weekly sample-range observations from one culture. Each observation represents the minimum and maximum weight from five different sampled prawns, not five individually recorded measurements.

Therefore:

- Do not claim independent-culture validation.
- Do not claim population-wide accuracy.
- Do not claim biological or farm readiness.
- Do not present descriptive evaluation metrics as proof of generalization.
- Do not invent confidence intervals or prediction uncertainty.
- Do not use the model to recommend feeding, water treatment, or harvesting actions.

The predictions are experimental estimates generated from a very limited dataset.

## Final deliverables

Create:

`tools/data/prawnhub_ml_phase8_completion_report.md`

The report must document:

1. Files inspected and changed.
2. Model selection and provisioning details.
3. Model and manifest SHA-256 values.
4. Actual Android inference architecture.
5. Python-versus-Android parity results, if implemented.
6. Tests executed and their actual results.
7. Whether experimental predictions are now available in Growth.
8. Any remaining technical blockers.
9. Scientific limitations and explicit non-deployment status.

**Important:** Do not report completion of a task that was not implemented or tested. Do not claim predictions are available unless an actual Android inference test demonstrates that the verified model produces them.

Keep the work limited to Phase 8. Preserve unrelated existing changes and do not proceed to another phase automatically.