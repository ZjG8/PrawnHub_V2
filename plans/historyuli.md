# PrawnHub – Fix History Screen Performance and Firebase Sync

Work on my existing PrawnHub Android application using **Java and XML in Android Studio**. Preserve the current architecture, UI features, Firebase schema, ESP32 integration, and working functionality. Do not rewrite unrelated parts.

## Main Goal
Fix the History screen becoming unresponsive or crashing because Firebase Realtime Database is synchronizing too much data and exhausting Android memory.

Logcat shows:
`Firebase Database encountered an OutOfMemoryError`

The history database is located at:
`/ShrimpHub/history`

It contains thousands of existing records. **All historical records must remain accessible and searchable. Do not delete, overwrite, or permanently restrict access to older records.**

## Requirements

### 1. Firebase History Loading
- Inspect `HistoryActivity.java`, its adapter, Firebase references, and related code.
- Identify and fix the actual cause of excessive Firebase synchronization.
- Load the newest 100–200 records initially.
- Implement pagination to retrieve older records when needed.
- Allow users to search older records using Start Date & Time, End Date & Time, and Apply Filter.
- Date-range searches must query the complete available history, not only the initially loaded records.
- Use efficient Firebase queries with appropriate timestamp ordering and limits.
- Add `.indexOn: ["timestamp"]` to the existing Firebase rules if needed. Preserve all existing security rules.
- Prevent duplicate listeners and remove listeners when no longer needed.
- Handle Firebase errors, loading states, and empty results.
- Do not load the entire history node into memory.

### 2. Preserve Existing Data Compatibility
Support both record formats:

**Grouped records:**
- `timestamp`
- `temperature`
- `tds`
- `turbidity`
- `waterLevel`

**Legacy records:**
- `timestamp`
- `param_type`
- `rec_val`
- `status`

Handle Firebase numeric values safely, including `Long` and `Double`. ESP32 timestamps use Unix seconds, so convert correctly to milliseconds for Java date/time APIs.

### 3. Filtering and Display
- Preserve All Sensors and individual sensor filters.
- Display newest records first.
- Ensure date-range boundaries are inclusive.
- Use the same filtered records for the history list and graphs.
- Keep all four charts: Temperature, TDS/Salinity, Turbidity, and Water Level.
- Do not let pagination or the initial loading limit silently exclude records matching the selected date range.

### 4. Date and Time
- Use 12-hour time with AM/PM.
- Display format: `MM/dd/yyyy hh:mm AM/PM`.
- Preserve the previous seven days as the default date range.
- Validate that the start date/time is not later than the end date/time.
- Keep date filtering accurate when converting timestamps.

### 5. UI Layout
Maintain this order:
1. Header with Back button and History title.
2. Start Date & Time and End Date & Time.
3. Apply Filter button and All Sensors dropdown.
4. History List.
5. Graph Analytics.

Remove the Firebase Verification panel and its unused Java references, but keep the Firebase listener and synchronization functionality.

### 6. Performance and Reliability
- Avoid unnecessary Firebase listeners and repeated full-list processing.
- Avoid loading large datasets into RecyclerView or charts simultaneously.
- Use background processing where appropriate.
- Update the adapter efficiently.
- Ensure the History screen remains responsive during searches and pagination.
- Do not fabricate or hardcode sample history records.

## Implementation Workflow
1. Inspect the existing code before editing.
2. Explain the confirmed cause of the crash briefly.
3. Implement the smallest necessary changes.
4. Preserve existing functionality and Firebase data.
5. Build the project and fix introduced compilation errors.
6. Review timestamp handling, date filtering, pagination, legacy compatibility, and chart synchronization.
7. Report changed files, implementation details, build results, and any remaining limitations.

**Important:** Never claim that all historical records are searchable unless the implemented Firebase queries actually support the complete date range. Do not modify ESP32 firmware unless a genuine compatibility issue is discovered. Do not clear, recreate, or overwrite `/ShrimpHub/history`.