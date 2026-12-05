# PRAWNHUB V2 — COMPREHENSIVE SYSTEM INTEGRATION AND BACKEND AUDIT

## Project Information

Project directory:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Application: PrawnHub V2

Package: `com.example.prawnhub_v2`

Firebase project: `prawnhub-a5eca`

Database region: `asia-southeast1`

Project type: BSIT Capstone — IoT-Based and Machine Learning Control System for Indoor Prawn Farming

## AUDIT ROLE

Act as a senior software architect, Android Java developer, Firebase backend engineer, IoT engineer, embedded systems engineer, and capstone technical evaluator.

Conduct a comprehensive source-code audit of the entire PrawnHub V2 system.

Your responsibility is to determine whether the actual implementation is consistent across:

1. Android application
2. Firebase Realtime Database
3. Firebase Authentication and Security Rules
4. Firebase Cloud Functions
5. ESP32 firmware
6. Physical sensor and actuator integration
7. Growth and harvest management
8. Data storage, synchronization, and reporting

The goal is to determine whether PrawnHub is technically reliable, correctly integrated, and defensible during a capstone presentation.

# IMPORTANT: STRICT READ-ONLY MODE

DO NOT MODIFY ANY PROJECT FILES.

Do not:
- Edit Java files.
- Edit XML layouts.
- Edit Firebase rules.
- Modify Cloud Functions.
- Modify ESP32 firmware.
- Change Firebase data.
- Install or update dependencies.
- Run deployment commands.
- Reset or initialize the database.
- Commit or discard Git changes.
- Reformat source files.

You may run read-only inspections, searches, builds, and tests if they do not modify source files or external systems.

Inspect Git status first. Preserve and report all existing uncommitted changes.

If a command could deploy, upload, overwrite, or change live data, DO NOT execute it.

# PART 1 — PROJECT STRUCTURE AND COMPONENT INVENTORY

Inspect the complete repository.

Identify:

- Android activities and fragments.
- Java classes and models.
- XML layouts.
- Firebase configuration.
- Realtime Database rules.
- Cloud Functions.
- ESP32 source files.
- Sensor drivers.
- Relay and motor control implementations.
- ML model assets and manifests.
- Growth measurement datasets.
- Reports and export utilities.
- Tests and test coverage.

Produce a component inventory with:

| Component | File/path | Responsibility | Integration status |
|---|---|---|---|

Do not assume a component is operational merely because its source file exists.

Distinguish:
- Implemented
- Referenced
- Connected
- Tested
- Runtime verified
- Not verifiable from source

# PART 2 — ANDROID APPLICATION FLOW

Inspect the actual implementation of:

- WelcomeActivity
- RoleSelectionActivity
- LoginActivity
- DashboardActivity
- AdminDashboardActivity
- HistoryActivity
- GrowthActivity
- SettingsActivity
- ReportsActivity
- ManageUsersActivity
- AboutActivity
- SessionStore and other authentication/session helpers

Verify:

1. Launcher and navigation flow.
2. Farmer and admin access separation.
3. Admin authentication.
4. Session persistence.
5. Logout behavior.
6. Bottom navigation.
7. Activity lifecycle and Firebase listener cleanup.
8. Duplicate listeners.
9. Asynchronous callbacks that can update obsolete screens.
10. Error and loading states.

Check whether farmer users can reach restricted admin functions through alternate navigation paths.

Report any mismatch between the documented workflow and actual source code.

# PART 3 — FIREBASE BACKEND AND DATABASE STRUCTURE

Inspect Firebase configuration and all database references in Android, Cloud Functions, and ESP32 firmware.

Build a complete database path inventory.

At minimum, investigate:

`/users`

`/settings`

`/ShrimpHub/temperature`

`/ShrimpHub/tds`

`/ShrimpHub/turbidity`

`/ShrimpHub/waterLevel`

`/ShrimpHub/history`

`/ShrimpHub/control`

`/ShrimpHub/control/requests`

`/ShrimpHub/control/status`

`/ShrimpHub/feeder`

`/ShrimpHub/feedLogs`

`/history`

`/growth`

`/growth/latest_measurement`

`/growth/cultures`

`/growth/completed_cultures`

`/growth/harvest_records`

For each path, report:

| Database path | Android reads | Android writes | ESP32 reads | ESP32 writes | Cloud Function access | Security rule |
|---|---|---|---|---|---|---|

Identify:
- Duplicate data paths.
- Legacy database paths.
- Unused paths.
- Inconsistent key names.
- Different data types for the same field.
- Missing indexes.
- Missing timestamps.
- Conflicting sources of truth.
- Possible accidental overwrites.
- Unbounded database queries.
- Incorrect ordering or filtering.

Do not access or expose credentials, private keys, tokens, or secrets.

# PART 4 — SENSOR DATA FLOW

Inspect ESP32 sensor acquisition and Android sensor listeners.

Verify:

| Parameter | Hardware/source | GPIO | Firebase path | Android display |
|---|---|---|---|---|
| Temperature | DS18B20 | GPIO25 | `/ShrimpHub/temperature` | Dashboard |
| Salinity-related reading | TDS sensor | GPIO34 | `/ShrimpHub/tds` | Dashboard |
| Turbidity | Turbidity sensor | GPIO35 | `/ShrimpHub/turbidity` | Dashboard |
| Water level | HC-SR04 | Trig 12 / Echo 13 | `/ShrimpHub/waterLevel` | Dashboard |

Check:

1. Sensor conversion formulas.
2. Units.
3. Sampling intervals.
4. Invalid sensor values.
5. Calibration implementation.
6. Timestamp source.
7. RTC behavior.
8. Firebase upload failures.
9. Stale-data detection.
10. Reconnection behavior.
11. Sensor availability indicators.
12. Whether historical records match live readings.

Determine whether salinity is directly measured or estimated from TDS/EC conversion.

Do not describe TDS as direct salinity measurement without evidence of an appropriate conversion and calibration.

Report any unsupported claims about measurement accuracy.

# PART 5 — EQUIPMENT CONTROL INTEGRATION

This is a high-priority audit.

Compare the Android Dashboard, Settings Activity, Firebase database paths, and ESP32 relay polling logic.

Previously identified paths include:

Dashboard:
`/ShrimpHub/control/pump1` through `pump4`

ESP32:
`/ShrimpHub/control/requests/pump1`
`/ShrimpHub/control/requests/pump2`
`/ShrimpHub/control/requests/filter`
`/ShrimpHub/control/requests/aerator`

ESP32 reported state:
`/ShrimpHub/control/status`

Settings:
`/ShrimpHub/control/requests/{key}`

Verify the actual implementation rather than assuming these paths are still correct.

Check the equipment mapping:

- Aerator ON → Filter
- Filter ON → Salt Water
- Pump1 ON → Fresh Water
- Pump2 ON → Drain Water

Identify every command path and its corresponding relay.

Determine whether:
- Dashboard requests reach the ESP32.
- Settings requests reach the ESP32.
- ESP32 reports actual relay state.
- Android switches display confirmed state.
- Commands can be duplicated.
- Commands can remain pending indefinitely.
- Device disconnection is handled.
- Commands are acknowledged.
- Invalid or conflicting requests are handled.

Distinguish requested state, acknowledged state, and actual reported state.

Do not modify firmware or recommend changing GPIO assignments without evidence.

# PART 6 — FEEDING SYSTEM

Inspect:

`/ShrimpHub/feeder`

`/ShrimpHub/feedLogs`

Review the manual FEED NOW and automatic feeding workflows.

Verify:

1. Android command creation.
2. ESP32 command polling.
3. Duplicate command protection.
4. Stepper motor operation.
5. Feeding acknowledgment.
6. Feeding status updates.
7. Feed count and last-feed time.
8. Automatic schedule configuration.
9. Timezone handling.
10. Firebase failure behavior.
11. Feeding logs.
12. Manual and automatic command conflicts.

Determine whether feed amount is recorded in motor steps, calibrated grams, or another unit.

Do not claim grams unless the source code and physical calibration support that conversion.

# PART 7 — GROWTH AND HARVEST DATA INTEGRITY

Audit GrowthActivity.java and every related model, Firebase path, and bundled measurement asset.

Investigate:

- Active culture selection.
- New culture creation.
- Initial measurement saving.
- Measurement collection.
- Latest Weight.
- Growth History.
- Growth Estimate.
- Partial harvest.
- Complete Harvest.
- Reset Culture.
- Previous Culture History.
- Legacy completed-culture records.

Verify that each measurement is linked to the correct culture ID.

Check whether Latest Weight, Growth History, and other Growth sections use the same authoritative measurement.

Investigate potential conflicts between:

`/growth/latest_measurement`

`/growth/cultures`

`/growth/completed_cultures`

Bundled growth measurement assets.

Check the December 3, 2026 harvested culture:

- Culture start: October 1, 2026.
- Harvest date: December 3, 2026.
- Expected duration: DOC63.
- Corrected measured sample range: 9–11 g.

The 9–11 g range is an actual sampled individual prawn weight range, not pond-wide average weight or biomass.

Verify whether:
- The measurement exists in Firebase.
- The measurement is linked to the correct culture.
- The harvested record preserves its measurements.
- Legacy completed-culture records can be displayed.
- DOC is calculated from valid dates.
- The old `days_of_culture=17` value is incorrectly used.
- Starting a new culture can restore an old 12–15 g value.
- Resetting affects only the intended active culture.
- Archived measurements remain intact.
- Stale callbacks can overwrite new culture data.

Do not modify any growth records.

# PART 8 — FIREBASE AUTHENTICATION AND SECURITY

Inspect:

- Firebase Authentication usage.
- `/users/{uid}` authorization.
- Realtime Database security rules.
- Custom claims.
- Cloud Function authorization.
- Account provisioning.
- Admin and farmer restrictions.

Check for inconsistencies between:
- `role=admin`
- `role=farmer`
- `status=active`
- `enabled=true`
- `auth.token.role`
- `auth.token.enabled`

Verify whether database rules actually enforce authorization independently of the Android UI.

Inspect whether the Cloud Function:
- Requires authentication.
- Verifies admin claims.
- Validates user input.
- Prevents unauthorized account provisioning.
- Handles errors.
- Uses appropriate privileges.

Do not disclose secrets or private configuration values.

Do not claim deployed rules match local rules unless deployment state can actually be verified.

# PART 9 — HISTORY AND REPORTING

Inspect HistoryActivity and ReportsActivity.

Verify:

1. Historical sensor data sources.
2. Legacy versus current sensor-history paths.
3. Date/time filtering.
4. Sensor filtering.
5. Partial-harvest history.
6. Pagination.
7. Chart data.
8. Report date-range selection.
9. PDF generation.
10. XLSX generation.
11. Missing readings.
12. Duplicate readings.
13. Timestamp interpretation.
14. Asia/Manila timezone conversion.

Check whether the exported report accurately represents the selected Firebase records.

Do not assume that the report is accurate merely because the export file is successfully generated.

# PART 10 — MACHINE LEARNING AUDIT

Separate the environmental forecasting model from the growth model.

For each model, report:

- Model purpose.
- Input variables.
- Output variables.
- Asset files.
- Loading mechanism.
- Runtime calling activity.
- Supported input range.
- Training dataset.
- Validation method.
- MAE and RMSE, if available.
- Known limitations.

Verify whether the growth inference service is actually invoked by GrowthActivity.

Do not claim that a model powers a screen if its inference service is not connected.

For the endpoint-range growth model, inspect its supported DOC range and validation reports.

Treat DOC63 as outside the model's documented support range if that remains true.

Do not produce fabricated accuracy claims or extrapolated predictions.

# PART 11 — SYSTEM FAILURE AND RECOVERY ANALYSIS

Evaluate what happens under these conditions:

| Scenario | Expected safe behavior | Actual implementation |
|---|---|---|
| Wi-Fi disconnected | Show unavailable/stale status | Inspect |
| Firebase unavailable | Do not falsely confirm operations | Inspect |
| ESP32 restarts | Reconnect and report current state | Inspect |
| Sensor failure | Show invalid/unavailable reading | Inspect |
| RTC time incorrect | Detect or qualify timestamps | Inspect |
| Duplicate feed command | Avoid duplicate execution | Inspect |
| Pump command not acknowledged | Show unconfirmed status | Inspect |
| User loses authorization | Deny protected operation | Inspect |
| New culture starts | Isolate new measurement history | Inspect |
| Culture is harvested | Preserve historical measurements | Inspect |
| Old measurement callback arrives | Do not overwrite current culture | Inspect |

Classify each finding as:
- Verified safe
- Partially implemented
- Not implemented
- Cannot verify from source

# PART 12 — TESTING AND BUILD VERIFICATION

Inspect existing automated tests.

Run only safe local verification commands:

`testDebugUnitTest`

`assembleDebug`

`git diff --check`

Do not deploy anything.

Report:
- Tests passed.
- Tests failed.
- Build result.
- Missing test coverage.
- Runtime behavior that cannot be established through source inspection.

A successful build must not be presented as proof of physical hardware integration.

# PART 13 — CAPSTONE PANEL DEFENSE REPORT

Generate a professional report containing:

## A. Executive Summary
Explain the actual architecture and overall integration status.

## B. Verified System Workflow
Describe how data moves from sensors to ESP32, Firebase, and Android, and how control commands return to the physical device.

## C. Backend Data Architecture
Provide the actual database path inventory and identify the authoritative source for each category of information.

## D. Integration Findings
List every inconsistency between Android, Firebase, Cloud Functions, and ESP32.

## E. Security Assessment
Explain the actual authorization flow and any gaps.

## F. Data Integrity Assessment
Explain how sensor records, feeding records, growth measurements, and harvest records are stored and retrieved.

## G. ML Assessment
Distinguish operational models from experimental or disconnected models.

## H. Reliability Assessment
Explain device failure, Firebase failure, stale readings, command acknowledgment, and recovery behavior.

## I. Critical Findings
Rank findings using:

- CRITICAL — could cause unsafe or incorrect physical operation, data corruption, or unauthorized access.
- HIGH — major functionality or integration failure.
- MEDIUM — reliability, data consistency, or usability concern.
- LOW — documentation, cleanup, or minor maintainability issue.

For each finding include:
1. Finding ID.
2. Severity.
3. Exact source file and method.
4. Relevant Firebase path.
5. Actual behavior.
6. Expected behavior.
7. Evidence.
8. Recommended fix.
9. Whether the fix requires Android, Firebase, Cloud Function, or ESP32 changes.

## J. Panel Defense Questions
Prepare at least 25 realistic technical questions with concise, technically accurate suggested answers based on the actual implementation.

Do not invent capabilities.

## K. Demonstration Checklist
Provide a practical sequence for demonstrating:
- Farmer login.
- Admin login.
- Live sensor monitoring.
- Historical readings.
- Equipment control.
- Manual feeding.
- Automatic feeding.
- Growth measurements.
- Culture completion.
- Previous Culture History.
- Reports.
- Firebase data synchronization.

Only include demonstrations that the source code and available test environment support.

## L. Final Readiness Verdict
Classify the system as:
- Ready for presentation.
- Ready with minor corrections.
- Requires critical fixes before presentation.
- Insufficient evidence to determine.

Explain the reasoning.

# FINAL REQUIREMENTS

1. This is an audit, not an implementation task.
2. Do not modify project files or live Firebase data.
3. Cite exact file paths, class names, method names, and line numbers for findings.
4. Distinguish source-level evidence from runtime verification.
5. Do not invent Firebase records or deployment status.
6. Do not claim physical hardware operation without a valid test.
7. Do not hide architectural problems to make the project look better.
8. Prioritize correctness, data integrity, safety, and defensible technical claims.
9. Preserve all existing user changes.
10. Present findings in clear, simple technical English suitable for a BSIT capstone defense.

At the end, provide a concise list of the five most important corrections to make before the final presentation, ordered by risk.

**Do not implement any correction. Wait for explicit authorization after delivering the audit report.**