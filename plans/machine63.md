# Growth Page Functional Implementation — PrawnHub V2

**Project:** PrawnHub V2  
**Project Path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Make the existing **Growth page fully functional**, including its growth information, prediction flow, and integration with the existing experimental Random Forest endpoint-range model.

This task is exclusively for the Growth feature. Do not modify unrelated application features.

## 1. Inspect Before Editing

Inspect the current implementation and identify why the Growth page may not be functioning as intended.

Review the relevant files, including:

- `GrowthActivity.java`
- `GrowthPredictionService.java`
- `DocGrowthBaselinePredictionService.java`
- `ExperimentalRangeGrowthPredictionService.java`
- `UnavailableGrowthPredictionService.java`
- `VerifiedEndpointRangeModel` and related model verification classes
- Growth layouts, adapters, and related resources
- Existing model assets and manifests under `app/src/main/assets/ml`
- Relevant ML tests under `tools/ml/` and Android tests

Trace the complete flow from opening the Growth page to retrieving data, calculating predictions, and displaying results.

Do not assume the cause of a problem. Verify it through the existing implementation and tests.

## 2. Make the Growth Page Work

Fix the Growth feature so that:

- The page opens without crashing.
- Existing growth information loads correctly.
- The prediction process works using the available data.
- The existing experimental model is correctly loaded and verified.
- Minimum and maximum predicted weight values are displayed correctly.
- Prediction results update when the relevant input data changes.
- Loading, unavailable, invalid-data, and error states are handled properly.
- The user receives a clear explanation when a prediction cannot be generated.
- The page does not display stale or misleading prediction results.

Preserve the existing Growth page design unless a specific UI correction is necessary to make the feature usable.

## 3. Preserve the Existing ML Architecture

Do not replace or redesign the current ML architecture.

Preserve:

- Model ID: `prawnhub-growth-sample-range-rf`
- Model version: `v1`
- Two separate Random Forest endpoint models.
- Separate `min_weight_g` and `max_weight_g` prediction targets.
- Existing DOC-based input feature.
- Existing model manifests, hashes, identity checks, and inference safeguards.
- Fail-closed behavior when model verification or prediction fails.
- Existing experimental prediction warnings.

The model currently uses six observations from one culture. Its predictions must remain explicitly labeled as experimental sample-range predictions.

Do not claim scientific validation, generalization, actual individual-prawn weight, pond biomass, or reliable harvest readiness.

Do not fabricate, duplicate, or generate training observations.

Do not retrain or replace the existing model as part of this task.

## 4. Data and Prediction Reliability

Check that the Growth page uses the correct source for its input data.

- Verify how Days of Culture (DOC) is obtained.
- Check date parsing and culture-day calculations.
- Handle missing, invalid, or unavailable data safely.
- Prevent invalid values from reaching the model.
- Ensure the displayed prediction corresponds to the actual input used.
- Keep baseline predictions separate from experimental ML predictions.
- Never silently present a baseline result as an ML prediction.
- Do not invent growth observations when Firebase data is missing.

If the existing data is insufficient, show an honest unavailable state instead of fabricating a prediction.

## 5. Strictly Protected Features

Do not modify:

- ESP32 or Arduino firmware.
- Pump controls or Firebase pump-control paths.
- Aerator, filter, feeder, or other hardware controls.
- Firebase configuration, database rules, or Cloud Functions.
- Authentication or role management.
- History page or historical records.
- Admin dashboard.
- Reports and PDF/Excel exports.
- Dashboard navigation or unrelated layouts.
- Any unrelated Android modules.

The existing app and ESP32 controls are already functioning. Do not change them.

## 6. Testing and Verification

After implementation:

1. Run relevant ML unit tests.
2. Run Android unit tests using `.\gradlew.bat testDebugUnitTest`.
3. Run `.\gradlew.bat assembleDebug`.
4. Fix any failures caused by your changes.
5. Verify that model verification and fail-closed behavior remain intact.
6. Verify that the Growth page handles successful predictions and unavailable/error states.
7. Review Git changes and confirm that no protected features were modified.

Do not weaken existing tests or security checks to make the build pass.

## 7. Final Report

Report:

- The actual cause of the Growth page problem.
- Files modified and why.
- What functionality was fixed or implemented.
- How the experimental model is integrated.
- How unavailable and error states behave.
- Tests executed and their results.
- Whether the debug build succeeded.
- Confirmation that pump controls, ESP32 functionality, History, authentication, and unrelated features were left untouched.

**Important:** Make the necessary code changes, not just an inspection report. If a required change would affect a protected feature, stop and explain the dependency before modifying it.