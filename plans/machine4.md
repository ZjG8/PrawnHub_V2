# PrawnHub V2 — Fix Farmer Dashboard Freeze & Verify ML Integration

Investigate and fix the PrawnHub Android app becoming unresponsive when navigating to the Farmer page after integrating the ML sensor forecasting model.

## 1. Diagnose the freeze
- Inspect recent changes to Farmer Dashboard, ML model loading, JSON parsing, preprocessing, inference, and Firebase listeners.
- Identify the actual cause using Logcat errors and stack traces.
- Check for main-thread blocking, synchronous Firebase operations, heavy calculations, repeated listeners, infinite loops, excessive data loading, and memory issues.
- Check whether model loading or inference blocks the UI thread.
- Move expensive operations to background execution where necessary.
- Prevent duplicate model loading and Firebase listeners during navigation.
- Handle Activity lifecycle and clean up listeners and background tasks properly.

## 2. Verify ML model loading
Inspect the actual generated file:
`app/src/main/assets/sensor_forecast_model.json`

- Open it using Android `getAssets().open("sensor_forecast_model.json")`.
- Parse it using the project's existing JSON library.
- Validate required fields against the actual generated JSON schema.
- Check compatibility between Python training output and Android inference code.
- Verify feature ordering, preprocessing, missing-value handling, and prediction output mapping.
- Log clear success or failure messages using the tag `PrawnHubML`.
- Include exact exceptions when loading or parsing fails.

## 3. Verify prediction inference
- If an inference class exists, test it using valid sample inputs strictly for internal diagnostics.
- Never save diagnostic inputs or outputs to Firebase.
- Never display diagnostic predictions as actual farm forecasts.
- Verify that real sensor readings can be converted into the model's expected input format.
- Confirm that one-hour forecasts are calculated and passed correctly to the Farmer Dashboard.
- Display an unavailable state when the model or required inputs are invalid.

## 4. Preserve existing functionality
- Preserve the existing dashboard UI and navigation.
- Preserve Firebase paths, historical records, sensor readings, and ESP32 equipment controls.
- Do not delete, overwrite, or fabricate Firebase data.
- Do not disable ML forecasting as a permanent workaround.
- Never use predictions to control pumps, aerators, or feeders.
- Clearly distinguish actual readings from predicted readings.

## 5. Test and report
Run:
`gradlew.bat testDebugUnitTest assembleDebug`

After implementation, report:
1. Exact root cause of the Farmer page freeze.
2. Whether the model JSON loads and parses successfully.
3. Whether Android inference matches the Python model schema.
4. Whether valid one-hour forecasts reach the Farmer Dashboard.
5. Files modified and reasons for each change.
6. Unit test and build results.
7. Remaining issues or requirements for real predictions.

Do not claim successful model loading, inference, prediction accuracy, or freeze resolution without actual verification. Do not fabricate results. Inspect existing code before modifying it and avoid unnecessary rewrites.