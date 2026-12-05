# PrawnHub V2 — Fix Firebase OutOfMemoryError and Farmer Dashboard Crash

The uploaded Logcat confirms:

`Firebase Database encountered an OutOfMemoryError`

Evidence:
- Heap reached approximately 192 MB with less than 1% free.
- Failure occurred inside Firebase `JsonMapper.unwrapJsonObject()`.
- Firebase was parsing a large incoming JSON response.
- `DashboardActivity` was force-finished after the fatal exception.

The likely cause is an excessively large Firebase Realtime Database read or listener, potentially involving `/ShrimpHub/history`. Verify the exact source before modifying code.

## Required investigation and fixes

1. Inspect every Firebase reference and listener initialized when opening the Farmer Dashboard.
2. Search for unbounded reads or listeners on:
   - `/ShrimpHub`
   - `/ShrimpHub/history`
   - Any parent node containing historical records.
3. Identify the exact query responsible for loading excessive data.
4. Never load the complete historical sensor database into Android memory.
5. Replace unbounded history reads with bounded Firebase queries using `orderByChild()` and `limitToLast()` or appropriate pagination.
6. Preserve access to older history through date-based or paginated loading when users search for it. Do not remove historical records.
7. Keep latest sensor readings separate from historical records. Load only the latest required reading for the dashboard.
8. Inspect ML integration and ensure model loading and inference do not trigger large Firebase reads.
9. Prevent duplicate listeners and remove listeners when the Activity is destroyed or no longer needs them.
10. Avoid converting large Firebase snapshots into complete HashMaps or ArrayLists.
11. Preserve existing Firebase paths, data formats, admin functions, Farmer Dashboard design, and ESP32 controls.
12. Do not delete, overwrite, or migrate existing Firebase records.
13. Do not use `android:largeHeap="true"` as the primary fix.
14. Add diagnostic logs identifying each Firebase path, query limits, and number of records loaded.

## ML model verification

Also verify:
- `app/src/main/assets/sensor_forecast_model.json` loads using `getAssets().open()`.
- JSON parsing matches the actual generated model schema.
- Android preprocessing and inference match the Python training implementation.
- Forecasting runs in the background where appropriate.
- Invalid model or inputs show an unavailable state instead of crashing.
- Diagnostic test inputs are never saved to Firebase or shown as actual farm forecasts.

## Testing

Run:
`gradlew.bat testDebugUnitTest assembleDebug`

Report:
1. Exact Firebase listener or query causing excessive memory use.
2. Files and methods changed.
3. Query limits and pagination strategy implemented.
4. Confirmation that old history remains accessible.
5. ML loading and inference verification.
6. Test and build results.
7. Remaining risks or issues.

Do not claim the issue is fixed without verification.