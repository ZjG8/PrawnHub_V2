# PrawnHub ML Prediction Reliability Hardening Report

**Status:** Engineering safeguards and labeling only. These changes do not establish scientific validation or farm, feeding, or harvest suitability.

## Changes made

- `GrowthPredictionService.PredictionResult.available()` now returns the existing unavailable result for negative, NaN, or infinite weights. Zero and positive finite weights remain available.
- Added focused Android tests for invalid and valid result weights, plus DOC semantics.
- The DOC baseline description now identifies directly observed DOC values (0, 7, 14, 21, 30, 45), labels other supported values as interpolation, and explains that DOC 0's negative raw regression output is clipped to 0 g. The growth card shows this explanation.
- Removed `GrowthActivity.renderEstimatedWeight()` after confirming it had no call sites; `renderWeightCard()` is the active renderer.
- The Python request validator rejects a non-string workflow cleanly. The metadata validator now requires workflow manifests to contain exactly the `targets` field.
- Added inference tests for negative/boolean/fractional DOC, missing and unexpected request keys, malformed workflow types and manifests, metadata and artifact ID/version mismatches, missing and extra target models, and empty, multiple, nonnumeric, NaN, and infinite outputs.

## Verification

| Check | Result |
|---|---|
| `python -m unittest tools/ml/test_inference_contract.py` | **12 tests passed, 0 failures** |
| `$env:JAVA_HOME='C:\Program Files\Android\Android Studio\jbr'; .\gradlew.bat testDebugUnitTest` | **43 tests passed, 0 failures** |
| `git diff --check` | **Passed**; Git emitted only existing LF-to-CRLF working-copy notices. |

The first Android test run exposed a mismatch between the new semantics assertion and the displayed DOC list. The wording was aligned with the listed values, and the full Android suite then passed.

## Modified files

- `app/src/main/java/com/example/prawnhub_v2/GrowthPredictionService.java`
- `app/src/main/java/com/example/prawnhub_v2/DocGrowthBaselinePredictionService.java`
- `app/src/main/java/com/example/prawnhub_v2/GrowthActivity.java`
- `app/src/main/res/layout/activity_growth.xml`
- `app/src/test/java/com/example/prawnhub_v2/DocGrowthBaselinePredictionServiceTest.java`
- `tools/ml/inference_contract.py`
- `tools/ml/test_inference_contract.py`
- `tools/data/prawnhub_ml_prediction_reliability_hardening_report.md`

No prediction formula, dataset, trained model, Firebase data, firmware, or unrelated Android screen was changed. No confidence intervals or accuracy claims were added.
