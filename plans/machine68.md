# PrawnHub V2 — Remove Fixed DOC Range and Develop Continuous Growth Prediction

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Update the existing experimental Growth ML system so that it is not artificially restricted to DOC 0–45.

The model should accept any valid nonnegative Days of Culture (DOC), including DOC 49, DOC 60, DOC 90, and later culture days.

The long-term objective is to support continuous growth estimation and ML-driven harvest-time prediction.

## 1. Audit the Existing Model

Inspect:

- Python training pipeline.
- Training dataset.
- Random Forest endpoint models.
- Model manifests and hashes.
- Python inference contract.
- Android model exporter and verifier.
- `GrowthPredictionService`.
- `ExperimentalRangeGrowthPredictionService`.
- `GrowthActivity`.
- All DOC range checks and hardcoded 0–45 restrictions.

Identify every location where DOC 0–45 is enforced.

## 2. Remove the Artificial Fixed DOC Restriction

Remove the hardcoded DOC 0–45 input restriction where it is only an application-level limitation.

Requirements:

- Accept valid nonnegative integer DOC values.
- Do not reject DOC 46 or later solely because of the old limit.
- Validate against invalid inputs, negative DOC, overflow, missing values, and malformed data.
- Preserve fail-closed behavior for model integrity and invalid inference.
- Never silently clamp DOC to 45.
- Never substitute DOC 45 for a later culture day.

## 3. Address Random Forest Extrapolation

Important: Random Forest regression generally cannot extrapolate a meaningful growth trend beyond the training data. Removing the input restriction does not solve this limitation.

Inspect whether the current model produces constant or otherwise unreliable endpoint estimates outside its training DOC range.

Do not present those estimates as reliable growth predictions.

Evaluate an appropriate continuous growth modeling approach using genuine available data.

Possible alternatives include:

- Growth-curve regression.
- Nonlinear regression.
- A suitable time-series or longitudinal model.
- Another justified model that can estimate growth beyond the observed DOC range.

Do not choose a model merely because it produces a number for every DOC.

Document the mathematical assumptions, data requirements, and limitations.

## 4. Preserve the Existing Endpoint Predictions

Maintain the distinction between:

- Minimum sample-range weight endpoint.
- Maximum sample-range weight endpoint.

Do not turn these into individual-prawn weight predictions or pond biomass.

Preserve experimental labeling and warnings.

Do not fabricate or duplicate training observations.

## 5. Harvest-Time Prediction

Inspect whether the available dataset can support a genuine harvest-time prediction.

The intended capability is to estimate when prawns may reach the defined marketable weight criteria.

Do not derive harvest dates from an arbitrary configured duration.

Do not claim harvest-time prediction is implemented unless a real model and appropriate labeled data support it.

If the dataset is insufficient, identify the exact missing observations and implement a clear unavailable state.

## 6. Model Versioning and Security

If the model or inference contract changes:

- Create an appropriate new model version.
- Update the manifest and artifact hashes.
- Update the exporter and Android verifier consistently.
- Preserve model identity checks and fail-closed behavior.
- Never bypass integrity verification.
- Preserve the previous model artifacts for rollback.

Do not overwrite trusted artifacts without a justified versioned migration.

## 7. Growth Screen

Make sure GrowthActivity:

- Passes the actual DOC to the prediction service.
- Does not clamp DOC.
- Displays the actual DOC used.
- Shows unavailable or extrapolation warnings when appropriate.
- Does not display unreliable estimates as validated predictions.
- Keeps Growth Progress, Culture Information, and Growth Stage separate from the endpoint model unless supported by a genuine model.

## 8. Protected Features

Do not modify:

- ESP32 or Arduino firmware.
- Pump controls and Firebase control paths.
- History records or History functionality.
- Authentication.
- Firebase rules or configuration.
- Feeder and aerator controls.
- Admin dashboard.
- Reports and exports.
- Unrelated Android features.

## 9. Testing

Add tests for:

- DOC 0.
- DOC 45.
- DOC 46.
- DOC 49.
- DOC 60.
- DOC 90.
- Negative DOC.
- Missing and malformed DOC.
- Values beyond the training-data range.
- Model integrity failure.
- Unreliable extrapolation handling.

Run:

`.\gradlew.bat testDebugUnitTest`

`.\gradlew.bat assembleDebug`

Run all relevant Python ML tests.

## 10. Final Report

Explain:

1. Where the old DOC restriction existed.
2. Whether it was removed.
3. How the selected model handles DOC beyond training observations.
4. Whether predictions at DOC 49 and later are scientifically or statistically supported.
5. Whether harvest-time prediction is feasible with existing data.
6. Model version and manifest changes.
7. Python and Android test results.
8. Confirmation that protected features remain untouched.

**Critical:** The objective is to support any valid DOC input, not to manufacture reliable predictions outside the available evidence. Never disguise extrapolation as validated ML output.