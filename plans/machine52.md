# PrawnHub ML — Complete Prediction Reliability Hardening

The previous reliability-hardening implementation is incomplete. Inspect the current source and make only the following missing fixes.

## 1. Android PredictionResult validation

File:
`app/src/main/java/com/example/prawnhub_v2/GrowthPredictionService.java`

Ensure `PredictionResult.available()` rejects:
- Negative weights.
- NaN.
- Positive infinity.
- Negative infinity.

Use the existing unavailable-result mechanism. Add focused unit tests for invalid values and valid zero/positive values.

## 2. Python inference contract

Files:
- `tools/ml/inference_contract.py`
- `tools/ml/test_inference_contract.py`

Add focused tests for the missing cases:
- Negative DOC.
- Boolean and fractional DOC.
- Missing and unexpected request keys.
- Model ID/version mismatch.
- Malformed workflow manifests.
- Missing and unexpected target models.
- Empty, multiple, nonnumeric, NaN, and infinite model outputs.

Inspect implementation before changing it. Fix only demonstrated defects. Do not duplicate existing test coverage.

## 3. DOC baseline semantics

Files:
- `DocGrowthBaselinePredictionService.java`
- `GrowthActivity.java`
- `activity_growth.xml`

Distinguish direct observation DOC values (0, 7, 14, 21, 30, 45) from interpolated DOC values. Explicitly explain the DOC 0 clipped output.

Do not change the prediction formula or dataset.

Remove unused duplicate rendering logic only if confirmed safe.

## 4. Verification

Run:
- Relevant Python inference tests.
- Relevant Android unit tests.
- `git diff --check`.

Create:
`tools/data/prawnhub_ml_prediction_reliability_hardening_report.md`

Report exact results and modified files.

## Restrictions
- Preserve unrelated existing changes.
- Do not modify Firebase, firmware, or unrelated Android screens.
- Do not train or replace models.
- Do not generate synthetic data.
- Do not claim scientific validation.
- Do not add confidence intervals or accuracy claims.

Keep changes minimal.