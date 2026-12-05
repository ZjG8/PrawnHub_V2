# PrawnHub V2 – Android and Firebase Synchronization Fix

Inspect and fix my existing PrawnHub Android application using Java, XML, and Firebase Realtime Database. Preserve the current UI, architecture, features, Firebase data, and ESP32 integration. Do not rewrite unrelated code.

## 1. SettingsActivity.java
- Stop reading the entire Firebase database through `rootRef.addListenerForSingleValueEvent()`.
- Read `/settings` and `/thresholds` separately.
- Preserve all existing threshold and feeding settings.
- Fix Firebase read/write permission errors.
- Ensure only verified admins can modify system thresholds.
- Keep notification preferences and theme settings working.
- Display useful Firebase error messages.

## 2. AdminDashboardActivity.java
- Replace the listener on the entire `/ShrimpHub` node with individual listeners for current sensor readings.
- Never download `/ShrimpHub/history` just to display dashboard readings.
- Listen for feeding settings updates under `/settings`.
- Display temperature, salinity, turbidity, water level, and feeding configuration correctly.
- Remove listeners appropriately in `onStop()`.

## 3. LoginActivity.java
- Verify Firebase Authentication UID against `/users/{uid}`.
- Require `role = admin` and `status = active`.
- Remove the email-based fallback that attempts to create or modify user records.
- Display actual Firebase permission errors.
- Preserve the existing login and logout flow.

## 4. HistoryActivity.java
- Fix Firebase OutOfMemoryError and unresponsive History screen.
- Load the newest 100–200 records initially.
- Implement pagination and date-range searches across ALL existing historical records.
- Preserve grouped and legacy record formats.
- Support sensor filtering and newest-first ordering.
- Keep charts synchronized with filtered results.
- Avoid downloading the entire history node.
- Never delete, overwrite, or recreate historical records.

## 5. Firebase Realtime Database
Verify and align these paths:

- `/ShrimpHub` – current sensor readings and device controls.
- `/ShrimpHub/history` – historical sensor records.
- `/ShrimpHub/feeder` – ESP32 feeding configuration.
- `/settings` – feeding schedule and application settings.
- `/thresholds` – sensor threshold configuration.
- `/users/{uid}` – admin role and account status.

Preserve existing security rules while adding the necessary permissions and timestamp indexing. Do not use unrestricted public write permissions. Ensure admin authorization is enforced securely, not only through Android UI checks. Account for the Farmer Dashboard's no-login access without exposing unnecessary write permissions.

## 6. ESP32 Compatibility
- Inspect existing Firebase paths and field names before modifying firmware.
- Ensure Android feeding settings match the configuration consumed by ESP32.
- Do not modify Arduino code unless a genuine incompatibility is confirmed.
- Do not change existing sensor pins, hardware behavior, or Firebase data structure unnecessarily.

## Implementation Requirements
1. Inspect all relevant Java files, XML layouts, Firebase initialization, database rules, and ESP32 code available in the project.
2. Identify the confirmed cause of each issue before editing.
3. Make minimal, compatible changes.
4. Preserve existing features and historical data.
5. Avoid duplicate listeners and unnecessary full-database reads.
6. Build the Android project and run available tests.
7. Report modified files, Firebase rule changes, build results, and remaining issues.

**Important:** Do not fabricate readings, delete Firebase records, reset the database, or claim synchronization is fixed without verifying actual Firebase reads and writes. Maintain access to all old history through date-range searches.