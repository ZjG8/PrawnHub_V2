# Task: Update PrawnHub Growth Page and Machine-Learning Growth Dataset

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Update the existing Growth page in `GrowthActivity` to incorporate the latest verified prawn weight measurements into the measurement history, chart, and existing machine-learning pipeline where supported.

## 1. Verified PrawnHub Farm Measurements

Use the following farm-specific dataset:

| DOC | Minimum Weight (g) | Maximum Weight (g) | Midpoint (g) |
|---|---:|---:|---:|
| 0 | 0.0007 | 0.0010 | 0.00085 |
| 7 | 0.010 | 0.015 | 0.0125 |
| 14 | 0.080 | 0.250 | 0.165 |
| 21 | 0.6 | 0.8 | 0.7 |
| 30 | 0.8 | 1.0 | 0.9 |
| 37 | 1.2 | 1.5 | 1.35 |
| 45 | 2.5 | 3.0 | 2.75 |
| 52 | 3.5 | 5.5 | 4.5 |
| 59 | 6.0 | 9.0 | 7.5 |

DOC52 and DOC59 each represent measurements from five sampled prawns. DOC42 must not be included.

## 2. Update Verified Measurement History

- Add DOC52 and DOC59 to the existing verified measurement history.
- Preserve all existing valid measurements.
- Display the minimum and maximum weight ranges.
- Calculate midpoints consistently.
- Ensure the chart includes DOC52 and DOC59 in chronological order.
- Display units consistently in grams.
- Do not label the midpoint as an exact individual measurement.

## 3. Update the Machine-Learning Dataset

Inspect the existing ML implementation, training scripts, model files, preprocessing, feature definitions, and inference code before making changes.

If the project uses a bundled model such as `endpoint_range_rf_v1.*`:

- Determine whether it predicts minimum and maximum weight endpoints.
- Update the training dataset with the new DOC52 and DOC59 farm observations.
- Retrain the model only using the verified PrawnHub farm dataset unless the existing methodology explicitly supports external study data.
- Preserve the model's existing input and output contract unless a necessary change is documented.
- Update the bundled model asset and its metadata/version information together.
- Ensure Android inference uses the updated model and preprocessing logic.
- Do not silently substitute a midpoint-only prediction for a range prediction.

If the existing pipeline cannot reliably retrain from these observations, report the limitation instead of fabricating training results or claiming the model is updated.

## 4. Keep External Research Separate

The following are literature references, not PrawnHub farm measurements:

- DOC46: 2.30 g — tank culture study, Wiley Online Library.
- DOC50: 3.86 g — tank culture study, Wiley Online Library.
- DOC50: 7–8.5 g — pond culture study, Semantic Scholar.

Do not insert these records into the farm training dataset as if they came from the PrawnHub pond. Keep them as separate research benchmarks unless the existing model explicitly supports source-aware external data.

## 5. Preserve the Planned Harvest Target

DOC63–66, 12–15 g is a planned target only.

- Do not add it as an actual measured observation.
- Do not use it as a training label.
- It may be displayed separately as a target or benchmark.

## 6. Growth Page Behavior

Preserve the current Growth page behavior:

- Culture information from `/growth` and `/settings`.
- Sensor history from `/ShrimpHub/history`.
- Feeder activity from `/ShrimpHub/feedLogs`.
- Current culture-day calculation and stage display.
- Water condition trends and feeder activity.
- Set start date, mark harvested, and reset culture actions.
- Existing loading, unavailable, and error states.

Do not confuse water readings or feeder motor steps with direct measurements of prawn weight.

## 7. Prediction Validation

Before enabling updated ML predictions:

- Check training and validation procedures for data leakage.
- Evaluate minimum and maximum endpoint errors separately.
- Compare the updated model with the existing baseline.
- Report the number of actual farm observations used.
- Do not claim the model is accurate or harvest-ready solely because it produces predictions.

If the available data is insufficient for reliable biological predictions, retain the existing unavailable prediction status while displaying the updated verified measurement history.

## 8. Strict Project Safeguards

- Do not modify ESP32 firmware.
- Do not change Firebase database paths, schema, or security rules.
- Do not delete or rewrite existing Firebase sensor history.
- Do not modify unrelated Dashboard, History, Controls, or other screens.
- Preserve existing UI behavior and project architecture.
- Do not remove existing features.
- Avoid unnecessary dependencies and large refactors.
- Preserve uncommitted user changes.

## 9. Verification and Final Report

Build and test the Android application.

Report:
1. Files modified.
2. New measurements added.
3. Whether the ML model was actually retrained.
4. Model version and updated asset, if applicable.
5. Validation results and limitations.
6. Build and test results.
7. Any remaining issues.

Do not report successful model integration unless the updated model is actually loaded and used by the Android Growth page.