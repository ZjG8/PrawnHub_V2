# machine69 — Continuous Growth and Harvest Prediction Model Development

**Project:** PrawnHub V2  
**Path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Develop the next version of PrawnHub's experimental ML system to support continuous growth estimation and ML-driven harvest-time prediction.

The existing DOC 0–45 Random Forest must not remain the only available growth model.

The desired system should accept any valid nonnegative DOC, including DOC 49 and later, without arbitrarily restricting input to the old training range.

## 1. Audit Available Data

Inspect all existing ML datasets and available Firebase historical data.

Identify:

- Culture start dates and culture identifiers.
- DOC values.
- Actual measured minimum and maximum prawn weights.
- Measurement dates.
- Actual harvest dates and outcomes.
- Environmental readings available for each observation.
- Whether measurements are independent or repeated observations from the same culture.

Do not treat temperature, TDS, turbidity, or water-level readings as prawn-weight measurements.

Do not treat simulated or reconstructed values as genuine weight labels.

## 2. Develop and Compare Growth Models

Evaluate appropriate continuous growth models:

- Logistic growth regression.
- Gompertz growth regression.
- Other justified continuous growth approaches.

Compare their suitability using the available real observations.

Evaluate:
- Parameter stability.
- Residual errors.
- Fit quality.
- Prediction uncertainty.
- Behavior beyond observed DOC.
- Risk of unrealistic or biologically impossible predictions.

Do not choose a model simply because it produces a numerical result for DOC 49 or DOC 90.

If the six available observations cannot support a stable model, document this limitation and identify the minimum additional measurements needed.

## 3. Separate Growth and Harvest Predictions

Develop two clearly separated prediction outputs.

**A. Experimental Growth Prediction**
- Estimated minimum sample weight.
- Estimated maximum sample weight.
- Actual DOC used.
- Model version.
- Prediction uncertainty.
- Interpolation or extrapolation status.

**B. Experimental Harvest-Time Prediction**
- Estimated date of reaching a selected marketable-weight reference.
- Estimated days remaining.
- Predicted weight range at target crossing.
- Prediction uncertainty.
- Whether a valid crossing can be estimated.

Use the project's existing literature reference classifications:
- Approximately 15 g: partial-harvest reference.
- 20–25 g: preferred marketable-weight reference.
- 25–30 g: final-harvest reference.

These are provisional reference classifications, not universal biological thresholds.

Do not claim that an estimated date establishes actual harvest readiness.

## 4. Support Any Valid DOC

The new model must not use a fixed DOC 0–45 input restriction.

Accept valid nonnegative DOC values.

However:
- Distinguish interpolation from extrapolation.
- Report unsupported extrapolation.
- Detect unstable predictions.
- Never clamp DOC.
- Never fabricate a prediction when model confidence is insufficient.

Any-DOC input support does not mean every future prediction is scientifically supported.

## 5. Model Architecture and Versioning

Create a separately versioned model instead of overwriting the existing trusted model.

Preserve:
- Existing Random Forest model v1.
- Existing manifests and hashes.
- Existing inference safeguards.
- Existing model verification.

Give the new model its own manifest, identity, training-data fingerprint, artifact hashes, and inference contract.

## 6. Growth Screen Integration

Integrate the new model into:

- Experimental Sample-Range Prediction.
- Harvest Prediction & Progress.
- Culture Information.
- Growth Stage, only where supported by the selected model.

Growth Progress must use the predicted harvest period rather than requiring a manually configured harvest duration.

Keep elapsed DOC-based stage classification distinct from biological maturity.

## 7. Data Limitations

If actual measured weight observations or independent culture cycles are insufficient:

- Do not fabricate training records.
- Do not duplicate observations.
- Do not claim validation.
- Document exactly what data is missing.
- Build the pipeline so genuine future observations can be added.
- Show a clear unavailable or insufficient-data state in the app.

## 8. Protected Features

Do not modify:
- ESP32 or Arduino firmware.
- Pump controls and Firebase control paths.
- History records.
- Authentication.
- Firebase rules.
- Feeder and aerator controls.
- Admin dashboard.
- Reports and exports.
- Unrelated Android modules.

Keep existing functioning features intact.

## 9. Testing

Add Python tests for model fitting, predictions, uncertainty, extrapolation, and harvest-target crossing.

Add Android tests for model verification, prediction parsing, unavailable states, and Growth screen integration.

Run:

`python -m unittest discover -s tools/ml -p "test_*.py"`

`.\gradlew.bat testDebugUnitTest`

`.\gradlew.bat assembleDebug`

## 10. Final Report

Report the selected model, available data, model comparison, DOC 49 prediction if supported, harvest prediction feasibility, uncertainty, artifacts created, test results, and protected files left untouched.

**Important:** Implement a genuine new prediction capability. Do not merely remove the DOC restriction, change UI text, or force the existing Random Forest to extrapolate.