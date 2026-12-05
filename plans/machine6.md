# PrawnHub V2 — Fix Farmer Dashboard NullPointerException

The Farmer Dashboard crashes when opening because of a confirmed NullPointerException in the ML forecast rendering flow.

Logcat evidence:

```text
FATAL EXCEPTION: main
java.lang.NullPointerException:
Attempt to invoke virtual method
'float java.lang.Float.floatValue()' on a null object reference

at DashboardActivity.number(DashboardActivity.java:128)
at DashboardActivity.forecastNumber(DashboardActivity.java:126)
at DashboardActivity.renderForecast(DashboardActivity.java:121)
at DashboardActivity$3.onDataChange(DashboardActivity.java:114)
```

Other Logcat evidence confirms:
- ML model loading completed without blocking the dashboard.
- The model loaded 3 targets successfully.
- 80 records were loaded from `/ShrimpHub/history`.
- The crash happens afterward in `renderForecast()`.

## Required fixes

1. Inspect `DashboardActivity.java`, especially lines 114, 121, 126, and 128.
2. Trace the actual forecast JSON/model output and identify which field or value is null.
3. Inspect `number()`, `forecastNumber()`, and `renderForecast()` for unsafe Float-to-float conversions and nullable values.
4. Make forecast parsing null-safe. Check for missing fields, null values, invalid numbers, and unavailable prediction targets before converting values.
5. If a target has no valid forecast, display a clear "Prediction unavailable" state for that target instead of crashing.
6. Do not replace missing values with fabricated predictions or arbitrary zero values.
7. Preserve valid temperature, TDS, and turbidity forecasts.
8. Keep water-level forecasting unavailable because its training result did not beat the persistence baseline.
9. Ensure Firebase callbacks cannot crash the Farmer Dashboard when forecast data is incomplete.
10. Preserve existing dashboard design, sensor readings, Firebase history, and ESP32 controls.
11. Do not change or delete Firebase records.
12. Keep model loading and inference off the main UI thread.

## Verification

- Add tests for null, missing, invalid, and valid forecast values.
- Verify that all three available targets display correctly when valid.
- Verify that missing targets display an unavailable state.
- Navigate to the Farmer Dashboard and confirm it no longer crashes.
- Run:

```cmd
gradlew.bat testDebugUnitTest assembleDebug
```

Report the exact null field, root cause, files modified, and test results. Do not claim the issue is fixed unless verified.