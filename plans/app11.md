# PRAWNHUB V2 — RESTORE GROWTH ACTIVITY TO DEFAULT STATE AND SUPPORT NEW CULTURE INITIALIZATION

Act as a Senior Android Java Developer specializing in Android Studio, Java, and Firebase Realtime Database.

PROJECT:
C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2

## 1. STRICT SCOPE — GROWTH ACTIVITY ONLY

Modify ONLY the Growth Activity feature.

The objective is to restore the Growth Activity to its default state because the previous prawn batch has already been harvested, and prepare it for a new culture.

ABSOLUTELY DO NOT MODIFY OTHER APPLICATION FEATURES.

Do not modify:
- WelcomeActivity
- RoleSelectionActivity
- LoginActivity
- DashboardActivity
- AdminDashboardActivity
- HistoryActivity
- SettingsActivity
- Reports
- Manage Users
- Bottom navigation
- Authentication or SessionStore
- ESP32 firmware or sensor configuration
- Firebase security rules
- Feeder functionality
- Notifications
- Other unrelated application features

Do not redesign or refactor the entire application.

Only modify GrowthActivity-related Java classes, XML layouts, and strictly necessary Growth-specific resources.

If a required change would affect another application feature, STOP and explain the dependency before making that change.

## 2. RESTORE THE GROWTH ACTIVITY TO ITS DEFAULT STATE

The previous culture has already been harvested.

When Growth Activity opens after the previous culture is harvested, display a clean new-culture state.

Expected initial display:

LATEST WEIGHT
- No measurement available for the new culture.

GROWTH HISTORY
- No measurements recorded for the new culture.
- Do not show previous culture measurements as new-culture measurements.

GROWTH ESTIMATE
- Display "Waiting for new culture."
- Do not display the previous culture's growth progress or harvest readiness.

POSSIBLE HARVEST / CULTURE TIMING
- Display unavailable until sufficient new culture data exists.

MEASUREMENT COLLECTION
- Keep the existing Add Prawn Weight functionality.
- Preserve existing role permissions.

CULTURE INFORMATION
- Culture Start Date: Not set
- DOC: Not started
- Status: Not Started
- Growth Stage: Not available

WATER CONDITIONS
- Continue displaying live sensor readings.

FARM ADVICE
- Preserve the existing water-condition advice logic.

WATER TREND
- Continue displaying existing sensor history and trend information.

Display a message:

"Start a new culture to begin tracking prawn growth."

## 3. NEW CULTURE INITIALIZATION — REQUIRE INITIAL WEIGHT

When the user selects "Start New Culture", implement the following workflow within Growth Activity only.

STEP 1 — SELECT CULTURE START DATE

- Display a date picker.
- Allow the user to select the actual stocking/culture start date.
- Do not automatically reuse October 1, 2026 or the previous culture's date.

STEP 2 — ENTER INITIAL PRAWN WEIGHT

After selecting the date, ask:

"What is the initial weight of your prawns?"

Provide these fields:

- Minimum Weight
- Maximum Weight
- Weight Unit: mg or g
- Number of Sampled Prawns (optional)
- Measurement Notes (optional)

The entered weight must represent the actual measured weight range of sampled individual prawns, not total pond biomass.

STEP 3 — CONFIRMATION

Before creating the new culture, show:

- Culture Start Date
- Initial DOC: 0
- Initial Weight Range
- Weight Unit
- Sample Count, if provided

Require confirmation before saving.

STEP 4 — CREATE NEW CULTURE

After confirmation:

- Create a new culture lifecycle.
- Associate the new start date with the new culture.
- Save the initial actual weight as the first measurement at DOC0.
- Associate the measurement with the new culture ID.
- Set the culture status to Active.
- Display the new culture's initial measurement in Latest Weight and Growth History.
- Calculate DOC from the new culture start date.

Do not activate the new culture if the initial weight is missing or invalid.

## 4. INITIAL WEIGHT VALIDATION

- Minimum weight must be greater than zero.
- Maximum weight must be greater than or equal to minimum weight.
- Reject negative values and invalid input.
- Handle mg and g consistently.
- Do not silently substitute the previous culture's measurement.
- Do not use ML-generated predictions as actual initial measurements.

## 5. PRESERVE PREVIOUS CULTURE RECORDS

The previous culture has already been harvested.

Preserve:
- Previous culture start date.
- Actual harvest date and status.
- All previous farm-entered weight measurements.
- All previous harvest records.
- Verified bundled growth measurement history.
- Previous culture records and charts wherever supported.

Do not delete or overwrite:
- Firebase `/growth/harvest_records`
- Previous Firebase `/growth` measurements.
- `/ShrimpHub/history`
- `/ShrimpHub/feedLogs`

Do not mix previous culture measurements into the new culture's Latest Weight, Growth Estimate, or new-culture Growth History.

Previous records should remain accessible as historical records.

## 6. CURRENT GROWTH ACTIVITY UI REFERENCE

Use this existing screen structure as the reference. Preserve its visual design and existing functionality.

```text
+------------------------------------------------------------------+
| [← Back]                                                         |
|                                                                  |
| LATEST WEIGHT                                                    |
|   [latest measured individual prawn weight range]                |
|   [measurement date · DOC]                                       |
|   [sample size / availability]                                   |
|                                                                  |
| [Experimental Sample-Range Prediction — hidden by default]       |
| [Harvest Evaluation — hidden by default]                         |
|                                                                  |
| Growth History                                                   |
|   [verified coverage / latest observed sample / sample ranges]   |
|   [low and high measured range chart, when records exist]        |
|   [measurement source and interpretation note]                   |
|                                                                  |
| Growth Estimate                                                  |
|   [Growth progressing / Ready for Partial Harvest]               |
|   [latest verified weight range · date · DOC]                    |
|   [progress or rule-based readiness indicator]                   |
|   [sensor evidence across measured intervals]                    |
|   [feeder logs across measured intervals; motor steps]           |
|                                                                  |
| Possible Harvest / Culture Timing                                |
|   [harvest estimate unavailable; explanation]                    |
|   [target date / days remaining unavailable]                     |
|                                                                  |
| Measurement Collection                                           |
|   [farm-entered records are separate from bundled history]       |
|   [Add Prawn Weight — admin/farmer role]                          |
|                                                                  |
| Culture Information                                              |
|   [culture start date] [DOC] [status] [growth stage]             |
|                                                                  |
| WATER CONDITIONS                                                 |
|   [temperature] [salt level] [clarity] [water height]             |
| FARM ADVICE                                                      |
|   [water condition summary]                                      |
| WATER TREND                                                      |
|   [water-condition chart, or more-readings message]               |
|                                                                  |
| [Set Start Date / Start New Culture]                             |
| [Manage Harvest]                                                 |
| [Reset Culture]                                                  |
+------------------------------------------------------------------+
| Bottom navigation                                                |
+------------------------------------------------------------------+
```

## 7. EXISTING DATA AND RENDERING FLOW

Inspect and preserve the current implementation:

```text
GrowthActivity opens
  ├─ Verified bundled growth measurement history
  │    ├─ coverage summary, latest measured range, observed records
  │    ├─ lower/upper measured-range chart
  │    └─ benchmark progress and harvest availability messaging
  ├─ Firebase /growth and /growth/harvest_records
  │    ├─ culture start/status/harvest metadata and farm measurements
  │    ├─ calculate DOC and provisional elapsed-day growth stage
  │    └─ render active, not-started, harvested, or unavailable state
  ├─ Firebase /settings
  │    └─ water thresholds and overflow limit
  ├─ Firebase /ShrimpHub/history
  │    ├─ latest water readings and condition labels/advice
  │    └─ water-condition trend when at least two usable points exist
  └─ Firebase /ShrimpHub/feedLogs
       └─ count feed events in measurement intervals; amounts are motor steps
```

Do not remove or replace these existing data sources.

## 8. CULTURE STATES

Implement and preserve these states:

NO VALID CULTURE START DATE
- DOC and growth stage unavailable.
- Prompt the user to start a new culture.
- Disable culture-dependent harvest actions.

ACTIVE CULTURE
- Show DOC, stage, measurements, and water/feeder context.
- Admin or farmer can add a farm measurement, subject to existing permissions.
- Admin can manage harvest when eligible.
- Preserve the existing functionality.

HARVESTED CULTURE
- Show actual recorded harvest status/date.
- Disable harvest and reset actions as appropriate.
- Offer Start New Culture.
- Do not automatically reactivate the harvested culture.

UNAVAILABLE CULTURE DATA
- Display an appropriate unavailable state.
- Disable culture-dependent actions.
- Do not fabricate missing data.

## 9. IMPORTANT INTERPRETATION RULES

- Growth stage is provisional and based on elapsed culture days.
- Weight ranges describe sampled individual prawns, not pond biomass or an average.
- The progress reference is a display benchmark.
- A rule-based readiness indicator is not an ML prediction or probability.
- Water readings and feeder logs provide context and do not directly measure prawn growth.
- Feeder amounts are motor steps, not grams.
- Harvest estimates remain unavailable without verified outcomes, sufficient independent-culture validation, and an available predictor.
- Experimental prediction and harvest evaluation sections remain hidden by default unless explicitly provisioned and made visible.

## 10. FIREBASE AND SECURITY REQUIREMENTS

Inspect the existing Firebase `/growth` structure before implementing changes.

- Reuse the existing Growth Activity architecture wherever possible.
- Preserve the existing Firebase paths and field conventions.
- Keep old and new culture measurements properly separated.
- Do not weaken or modify Firebase security rules.
- Do not introduce a new login requirement for farmers.
- Respect the existing farmer and admin access behavior.
- If existing Firebase permissions prevent a required write, report the exact limitation instead of weakening security.

If the current data model cannot safely separate cultures, stop and explain the required change before implementing it.

## 11. FINAL VERIFICATION

Test the following:

1. Previous culture is already harvested.
2. Growth Activity displays the default new-culture state.
3. Previous harvest date and records remain preserved.
4. Start New Culture requests a date.
5. After date selection, the app requires initial prawn weight.
6. Invalid or missing initial weight prevents culture activation.
7. Valid initial weight creates an active culture.
8. Initial weight is saved and displayed at DOC0.
9. DOC increases correctly based on the new start date.
10. Previous culture measurements do not appear as new-culture measurements.
11. Existing water conditions, sensor history, feeder context, and navigation still work.

Run the Android build and report the result.

## 12. FINAL STRICT RESTRICTION

Before finishing, provide:

- Every modified file and why it was modified.
- Confirmation that only Growth Activity-related files were changed.
- Confirmation that no unrelated Activity, screen, navigation, authentication, ESP32, or Firebase security rules were modified.
- Confirmation that previous harvest records were preserved.
- Confirmation that the new culture requires an initial actual prawn weight.
- Android build result.

Do not perform a full project reset.
Do not refactor unrelated code.
Do not overwrite existing working features.

**ONLY THE GROWTH ACTIVITY MAY BE MODIFIED. ANY CHANGE OUTSIDE THIS SCOPE REQUIRES MY EXPLICIT APPROVAL.**