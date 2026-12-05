# Codex Task: Fix PrawnHub Growth Page Performance and Implement Sensor-Based ML Harvest Prediction

## Project Context

I am working on my existing PrawnHub Android application in Android Studio using **Java and XML**.

- Project: `PrawnHub_V2`
- Package: `com.example.prawnhub_v2`
- Firebase Realtime Database history path: `/ShrimpHub/history`
- Main grouped history fields:
  - `timestamp`
  - `temperature`
  - `tds`
  - `turbidity`
  - `waterLevel`
- Some legacy history entries may contain:
  - `timestamp`
  - `param_type`
  - `rec_val`
  - `status`
- ESP32 timestamps are stored as Unix seconds (`now.unixtime()`); convert to milliseconds for Java date/time APIs.
- The History screen has tens of thousands of records and has experienced freezes/ANR. The Growth page also lags or becomes unresponsive.
- Keep the existing Java/XML architecture, Firebase schema, and ESP32 integration. Do not migrate to Flutter.

## Core Project Requirement: Sensor-Based Harvest Prediction

The project is an **IoT- and machine-learning-based prawn farming system**. The intended harvest prediction should be based on patterns in the sensor readings over time—not simply a fixed harvest date.

The system may use the culture start date to determine when enough sensor history has accumulated for an initial prediction. **Do not display a predetermined target harvest date such as culture start date + 30 days as the actual prediction.** After approximately one month of collected sensor history, the system should attempt to generate a harvest-date estimate from the available data, provided a suitable trained and validated model exists.

The real/estimated harvest date must be derived from the ML model's output using sensor-history features and the culture start date as appropriate. The model's exact target, input features, output format, and runtime integration must be verified from existing project code, training data, or model artifacts. Do not invent them.

If a trained, compatible, validated model is not available, the Growth page must explain that the prediction is not available yet and identify what is missing. Do not fake an ML prediction, model accuracy, confidence percentage, or sensor-based harvest date. Do not silently fall back to a fixed 30-day date while presenting it as ML output.

## Goals

1. Diagnose and fix Growth page lag.
2. Inspect the existing ML implementation and establish whether a real trained model exists.
3. Make the Growth page use sensor-history data to generate and display an ML harvest-date prediction when a compatible validated model is available.
4. Show culture duration/progress and a defensible estimated growth stage without falsely presenting elapsed time as measured biological growth.
5. Keep the screen responsive with tens of thousands of history records.

## 1. Inspect Before Changing Code

Inspect the existing:
- Growth Activity/Fragment and XML layout
- Firebase listeners/repositories and history parsing
- culture start-date and culture-status storage
- model files, ML training scripts/notebooks, feature preparation code, dependencies, and prediction code
- any saved model artifact (for example, TensorFlow Lite, ONNX, or another format already used by the project)
- actual data available for model training, including whether it contains labeled actual harvest dates or growth measurements

Before editing, briefly report:
1. the actual cause(s) of the Growth page lag;
2. whether a trained ML model exists and is compatible with Android;
3. what the model predicts and which features it expects, based on source code/artifacts;
4. whether enough labeled data exists to evaluate the prediction.

Do not assume a model exists just because the project is described as ML-based. Do not claim that the model is trained, accurate, or validated unless the repository and available evaluation results prove it.

## 2. Fix Growth Page Performance

- Never stringify/log the entire Firebase history snapshot or log every record/chart point.
- Do not scan and sort all tens of thousands of records each time Growth opens.
- Use bounded Firebase queries ordered by timestamp, with a documented time window and limit sufficient for the model's verified input features.
- If the model requires one month of history, fetch/process that month efficiently and cap or paginate the data where possible. Do not load the entire history node unnecessarily.
- If the model needs regular time intervals, aggregate raw records into the required intervals using the model's actual preprocessing rules. Do not invent resampling rules that differ from training.
- Perform expensive parsing, feature engineering, inference, and chart aggregation off the Android main thread. Update views only on the main thread.
- Downsample chart data into hourly/daily buckets where appropriate, but do not downsample or alter model input data unless that is consistent with the model's training pipeline.
- Parse Firebase numeric values safely (`Long`, `Integer`, `Double`, etc.).
- Handle Unix-second timestamps and millisecond timestamps.
- Avoid per-record Firebase reads.
- Prevent duplicate listeners and remove listeners in the appropriate lifecycle methods.
- Show loading, empty, error, and prediction-unavailable states.
- Do not fabricate sensor values to fill missing data.
- Preserve all records under `/ShrimpHub/history`.

## 3. Growth Screen Layout and State

Implement or preserve this order:

### A. Culture progress
- Circular indicator and `Growth Progress: N%`.
- Clearly label any elapsed-time-based progress as **culture duration**, not measured biological growth.
- Show culture start date, elapsed days, and days of usable sensor history.
- If there is no culture start date, prompt the user to set it; do not silently use today.

### B. Harvest prediction card
When the model is truly available:
- Display `ML-predicted harvest date`.
- Display the prediction generated from the model using the sensor-history features required by its training pipeline.
- Show the prediction generation/update time.
- Show the amount of history used and the prediction status.
- Show confidence/uncertainty only if the model or a defensible evaluation/calibration method actually supplies it.
- State that the date is an estimate and must be confirmed by farm observations.

When the model is missing, incompatible, not yet validated, or the data is insufficient:
- Do not display a fabricated date.
- Show a clear status such as `ML harvest prediction unavailable`.
- Explain the actual reason, e.g. `Need approximately 30 days of usable sensor history`, `Trained model not found`, `Model is not compatible with Android`, `Insufficient valid sensor records`, or `Model requires labeled training data`.
- Show progress toward the one-month history requirement only if this requirement is actually part of the model/project design. Otherwise explain that it is a requested readiness gate, not a scientifically universal rule.
- Do not use a fixed date as a substitute for the model's prediction.

### C. Estimated growth stage
- Inspect whether a validated stage classifier or stage rules already exist.
- If one exists, use it with the required features.
- If not, do not claim that sensor readings alone directly reveal actual prawn size, weight, or biological stage.
- If a duration-based stage indicator is useful, clearly label it as a **culture-duration stage estimate** and keep it separate from ML output.
- If there is not enough information to assign a defensible stage, display `Growth stage unavailable — model or farm growth measurements needed`.

### D. Latest sensor conditions
Show latest valid values from `/ShrimpHub/history`:
- Temperature (°C)
- TDS/salinity with the existing verified unit/label
- Turbidity with the existing calibrated unit
- Water level with the unit actually produced by the ESP32

Use the newest valid timestamp. Support grouped and legacy records where possible. Missing/invalid values should show `Unavailable`, not `0`. Clearly distinguish actual live readings from historical data.

### E. Growth analysis and condition trend
- Use a bounded and downsampled trend window.
- Reuse existing configured sensor thresholds; do not invent thresholds or arbitrary score weights.
- If a condition score exists, preserve its verified definition. Otherwise only add one if its thresholds and calculation are defensible and documented.
- Label water-condition compliance separately from biological growth and harvest prediction.
- Show `Not enough history data yet` if data is insufficient.

## 4. ML Harvest Prediction Pipeline

Build on the existing ML pipeline if present. Do not design a new pretend model merely to populate the UI.

1. Trace the intended model pipeline from training data to inference.
2. Confirm the prediction target. It may be actual harvest date, days-to-harvest, or another output; use only the target verified in the existing project. If the target is not defined, report this gap and propose a clear target for approval rather than silently choosing one.
3. Confirm that training examples include ground-truth labels (for example, actual harvest date or days until actual harvest). Sensor readings alone without outcome labels cannot establish supervised harvest-date prediction accuracy.
4. Confirm model input features and preprocessing exactly match training:
   - sensor columns and units
   - missing-value handling
   - sample interval/resampling
   - feature order and scaling/normalization
   - sequence/window length
   - any culture metadata required
5. Use approximately one month of usable history as the prediction readiness gate only if this matches the project requirement/model design. Do not confuse elapsed culture days with the amount of valid sensor history available.
6. Convert model output to a calendar date using the saved culture start/current date and the model's actual output semantics:
   - if output is days-to-harvest, convert that duration using the correct reference date;
   - if output is a date, validate and format it;
   - never assume the output type.
7. Reject or flag invalid outputs (negative days, impossible dates, missing features, out-of-range values) according to documented rules. Do not silently clamp predictions to a preferred date.
8. Do not modify model outputs with arbitrary hand-written sensor weights and call the result ML.
9. If no compatible model exists, implement the clean inference interface and UI state, but keep the prediction unavailable until a real model and valid input pipeline are supplied. If the project has a separate Python model, document the supported integration approach rather than attempting to execute Python directly inside Android.
10. Do not claim accuracy or confidence unless supported by holdout/test evaluation. Report relevant evaluation metrics only if they are actually available.

## 5. Culture Controls and Data Integrity

Keep or implement `Set Start Date`, `Harvest`, and `Reset Culture` if they already belong to the Growth page design:
- `Set Start Date`: let the user choose/save the actual culture start date.
- `Harvest`: ask for confirmation and save a culture status/event. Never delete sensor history.
- `Reset Culture`: confirmation dialog; reset only culture metadata/status according to existing behavior. Never delete `/ShrimpHub/history`.
- Do not silently change culture dates when the page opens.
- Reuse existing storage conventions. If a dedicated Firebase culture metadata path is needed, keep it separate from sensor history and ESP32 fields.
- Preserve `dataStatus` labels such as `simulated_reconstruction`. Do not silently train on or treat simulated records as real sensor readings. Exclude them from model inference/training unless the documented model pipeline explicitly handles them.

## 6. Recommended Separation of Responsibilities

Use the existing architecture where possible, with clear separation between:
1. repository for bounded Firebase history and culture metadata;
2. parser/timestamp normalizer for grouped and legacy records;
3. model input preparation/aggregation matching training;
4. ML inference service that wraps the actual model;
5. growth-stage logic, if supported;
6. UI state/rendering.

Suggested class names only if they fit the project: `GrowthRepository`, `HistoryRecordParser`, `HarvestPredictionService`, `GrowthMetrics`. Avoid unnecessary abstractions.

## 7. Testing and Deliverables

- Report the actual cause(s) of lag and how the fix addresses them.
- List changed files and why.
- State whether a real trained model was found, its format, prediction target, required features, and how it is invoked.
- If no model is found, state exactly what is missing and do not present a dummy output.
- Document the bounded Firebase query/time window and how the app handles one month of history.
- Build the Android project and run relevant tests. Report actual results only.
- Add tests for:
  - no culture start date
  - insufficient history
  - one month of usable history
  - missing/invalid sensor fields
  - grouped and legacy records
  - Unix seconds vs milliseconds
  - model input feature ordering/preprocessing
  - invalid model output
  - model missing/incompatible/unvalidated
  - target date conversion from the verified model output
  - simulated history records excluded or labeled appropriately
- Do not claim emulator or live Firebase testing unless actually performed.
- Provide manual test steps: set culture start date, verify history accumulation/readiness state, confirm latest readings refresh, verify model prediction only appears when valid, verify chart remains responsive, test Harvest/Reset confirmations, and reopen Growth repeatedly to check for ANRs and duplicate listeners.

## Important Principle

The intended final behavior is **sensor-history-based ML harvest prediction**. One month is the requested history-collection/readiness milestone, not the harvest date itself. The actual predicted harvest date must come from the project's verified ML model and its real sensor-history input pipeline. If those are not available yet, clearly report the blocker instead of substituting a fixed 30-day harvest date or inventing an ML prediction.
