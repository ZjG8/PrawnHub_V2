# PrawnHub ML Phase 7 — Complete Growth Module Machine Learning

**Project:** PrawnHub V2

## Objective

Complete the existing machine learning implementation inside the existing Growth module.

This task is strictly limited to ML functionality, model training, evaluation, inference, and integration with the existing Growth feature.

**Do not redesign, modify, or add screens to the Android application.**

## 1. Actual Farm Data and Sampling Method

Use the following user-confirmed information:

### Experimental Indoor Pond
- Initial stocking: 100 prawns.
- Culture duration: 48 days.
- Five different prawns are sampled weekly.
- Only the minimum and maximum weights from the five sampled prawns are recorded.
- Estimated weekly mortality: 1–2 prawns.

### Traditional Pond
- Initial stocking: 100 prawns.
- Culture duration: 48 days.
- Five different prawns are sampled weekly.
- Only the minimum and maximum weights from the five sampled prawns are recorded.
- Estimated weekly mortality: 3–5 prawns.

Important limitations:
- Individual weights are not available.
- Sampled prawns are not necessarily the same individuals each week.
- Mortality values are estimated ranges, not exact verified counts.
- Traditional pond weight records must not be invented.
- Exact cumulative mortality and surviving counts are unavailable.
- Preserve the original six weekly experimental observations and their recorded weight ranges.

## 2. Inspect Existing ML Architecture

Inspect:
- `tools/ml/`
- `tools/data/`
- Existing training scripts.
- Existing model artifacts.
- Observation validation.
- Multi-culture readiness assessment.
- Evaluation protocol.
- Inference contract.
- `GrowthPredictionService.java`
- `DocGrowthBaselinePredictionService.java`
- Existing Growth-related Android tests.

Reuse existing completed components. Identify actual gaps before modifying anything.

## 3. Primary Machine Learning Task

The primary task is:

**Weekly Representative Sample-Range Prediction**

Predict two separate outputs:
- `min_weight_g`
- `max_weight_g`

The observation unit is one weekly sampling event, not one individual prawn.

Requirements:
- Preserve minimum and maximum endpoints as separate targets.
- Ensure predicted minimum does not exceed predicted maximum.
- Do not fabricate individual weights.
- Do not use range midpoints as fabricated individual measurements.
- Do not assume weekly samples are repeated measurements of the same prawns.
- Clearly distinguish actual measurements from experimental predictions.

Keep individual-weight prediction optional and disabled unless genuine individual measurements become available.

## 4. Model Training and Evaluation

Review whether the existing dataset and training pipeline support the intended range-endpoint prediction task.

If training is technically possible:
- Use only verified, genuine farm observations.
- Preserve the original observation records.
- Keep the minimum and maximum targets separate.
- Use reproducible training settings.
- Record model version, artifact digest, feature definitions, and training provenance.
- Compare model performance against the median baseline.
- Report MAE and RMSE separately for each endpoint.
- Use culture-disjoint partitions when sufficient independent culture data becomes available.

If six observations from one culture are insufficient for meaningful validation, do not manufacture data or claim generalization.

Do not train a model merely to produce an artifact if the data cannot support meaningful evaluation.

## 5. Sensor Feature Integrity

Inspect whether historical sensor readings can be reliably matched to weekly weight sampling events.

Only use sensor features when:
- The timestamp matches the sampling event appropriately.
- The sensor source and measurement provenance are known.
- Units and measurement validity are established.
- Missing or invalid readings are handled explicitly.

Do not attach arbitrary daily sensor readings to weekly weight observations.

If reliable timestamp matching is unavailable, keep the model limited to supported features such as culture day.

## 6. Complete Growth ML Inference

Ensure the existing Growth module uses the appropriate experimental sample-range prediction workflow.

Verify:
- Input validation.
- Model identity and version.
- Artifact integrity.
- Feature compatibility.
- Prediction output validation.
- Minimum and maximum endpoint ordering.
- Unavailable-state handling.
- Experimental-only labeling.

Do not expose an untrusted or unvalidated model as a farm-ready prediction.

Keep the existing Growth UI and its current layout unchanged. Only modify underlying ML logic or the minimum necessary existing bindings if required.

## 7. Mortality Data

Treat weekly mortality information as a separate, optional research variable.

The reported values are:
- Experimental: 1–2 deaths per week.
- Traditional: 3–5 deaths per week.

These are estimates, not exact observations.

Do not use these ranges as exact training labels, invent cumulative deaths, calculate unsupported survival rates, or introduce a mortality prediction model without sufficient verified records.

## 8. Tests and Verification

Run relevant:
- Python ML unit tests.
- Training and evaluation tests.
- Inference contract tests.
- Android Growth-related unit tests.
- Full Android unit test suite if changes affect shared code.
- `git diff --check`.

Do not claim biological accuracy based on passing software tests.

## 9. Final Report

Create:

`tools/data/prawnhub_ml_phase7_completion_report.md`

Include:
- Existing components reused.
- Actual ML changes implemented.
- Training dataset and feature definitions.
- Model training status.
- Evaluation metrics and baseline comparison, if valid.
- Inference integration status.
- Exact test results.
- Remaining data limitations.
- Final ML readiness classification.

Classify the final result as:
1. Implemented and tested.
2. Implemented but not scientifically validated.
3. Blocked by insufficient real farm data.
4. Not implemented.

## Strict Restrictions

- Do not redesign the app.
- Do not add comparison screens or new dashboards.
- Do not modify unrelated Android screens.
- Do not modify Firebase rules or firmware.
- Preserve existing working-tree changes.
- Do not delete or replace original observations.
- Do not fabricate individual measurements or traditional pond weights.
- Do not generate synthetic training data.
- Do not claim scientific validation or farm-ready predictions.
- Avoid unnecessary refactoring.

**Final objective:** Finish the existing PrawnHub Growth machine learning implementation, including its sample-range prediction workflow, model evaluation, and secure inference integration, without changing the application's existing UI design.