# PrawnHub V2 — Implement Admin New Culture Creation and DOC0 Saving

PROJECT:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## OBJECTIVE

Implement a fully working Start New Culture feature in PrawnHub V2.

The Admin must be able to:
1. Select a new culture start date.
2. Enter the initial minimum and maximum prawn weights.
3. Select independent units (mg or g) for each weight.
4. Review the initial DOC0 measurement.
5. Confirm and save the new culture to Firebase.
6. Activate the new culture only after Firebase confirms successful saving.

This implementation must preserve existing PrawnHub functionality and historical records.

## 1. STRICT CHANGE SCOPE

You may modify only files directly required for:
- Growth Activity.
- Growth-specific data persistence and models.
- Firebase security rules required for the new culture records.
- Growth-specific layouts and resources.
- Relevant Growth Activity tests.

You may modify a shared Firebase repository or helper only if it is necessary for Growth Activity. Preserve all its existing behavior for other features.

Do not modify:
- Dashboard UI or functionality.
- History UI or functionality.
- Settings.
- Admin Dashboard.
- Login or role selection.
- SessionStore or authentication flow.
- Reports.
- Manage Users.
- Notifications.
- Manual or automatic feeding.
- ESP32 firmware.
- Sensor collection or control logic.
- Existing navigation or bottom navigation.

Before editing, inspect the project and list the exact files you intend to modify. Keep the change set minimal.

If an additional shared file must be modified, explain why it is required and limit the change to the Growth-related functionality.

## 2. FIREBASE DATA STRUCTURE

Implement a separate culture-specific structure:

`/growth/cultures/{cultureId}`

Example:

growth
  cultures
    {cultureId}
      culture_id
      start_date
      status: "active"
      created_at
      initial_measurement
        doc: 0
        measurement_date
        min_weight_g
        max_weight_g
        min_unit
        max_unit
        sample_count
        notes
      measurements

Requirements:
- Generate a unique culture ID.
- Never reuse the previous culture ID.
- Store normalized numerical weights in grams.
- Preserve the independently selected original units.
- Store optional sample count and notes only when provided.
- Associate future measurements with the correct culture ID.
- Follow the existing project's date and timestamp conventions.

Do not overwrite or restructure existing `/growth` fields.

Do not put DOC0 into `/growth/latest_measurement`.

Preserve the existing DOC63 measurement, including its 12–15 g range dated December 3, 2026.

Preserve previous cultures and all harvest records.

## 3. FIREBASE SECURITY RULES

The user explicitly authorizes the necessary narrowly scoped Firebase security-rule changes for Admin culture creation.

Before editing:
- Inspect the actual current rules.
- Preserve all existing rules and permissions.
- Do not replace the entire rules file with a simplified version.
- Do not broaden permissions on `/growth`.
- Do not make any new path publicly writable.

Add a narrowly scoped write rule for:

`/growth/cultures/$cultureId`

Requirements:
- Require `auth != null`.
- Require the authenticated user's role to be `admin`.
- Require the authenticated user's status to be `active`.
- Validate required culture fields and their data types where practical.
- Validate culture ID consistency.
- Restrict writes to the intended culture record structure.
- Prevent unauthorized Farmer writes.
- Preserve existing restrictions on `/growth/latest_measurement` and other existing Growth fields.

IMPORTANT:
Do not assume that a locally selected Admin role is sufficient. Verify that the actual Firebase authenticated UID satisfies the existing Admin authorization model.

If the existing Admin claims or user-record structure differs from the expected rule, inspect it and use the actual established authorization structure. Do not weaken authentication.

Prepare the complete revised rules for review. Do not deploy Firebase rules automatically unless an existing authorized deployment workflow explicitly requires user confirmation.

## 4. ADMIN START NEW CULTURE IMPLEMENTATION

Locate:

`GrowthActivity.showInitialWeightConfirmation()`

Fix the existing hardcoded error behavior.

The Confirm button must perform the actual persistence operation.

Workflow:

1. Validate the selected start date.
2. Validate minimum and maximum weights.
3. Convert both values to grams for comparison and storage.
4. Generate a unique culture ID.
5. Build the culture record.
6. Save the culture record to the new Firebase path.
7. Wait for Firebase success.
8. Only then update the active culture state and Growth Activity display.
9. Show a success message.

Prevent duplicate submissions while saving.

If Firebase rejects the write:
- Do not activate the culture.
- Display the actual error.
- Preserve all existing data.

Do not use a hardcoded success or failure message in place of the actual Firebase result.

## 5. INDEPENDENT WEIGHT UNITS

Keep separate unit selectors:

Minimum:
- mg
- g

Maximum:
- mg
- g

Examples:
- 800 mg – 1.2 g
- 0.8 g – 1.2 g
- 800 mg – 1200 mg

Conversion:
- mg / 1000 = g
- g remains unchanged.

Compare the normalized values.

Reject:
- Empty or invalid weights.
- Zero or negative weights.
- NaN or infinite values.
- Maximum lower than minimum.
- Invalid sample count.
- Invalid date.

The confirmation dialog must preserve the user's original values and units.

## 6. CULTURE LIFECYCLE AND GROWTH INTEGRATION

After a successful save:
- Mark the new culture as active.
- Use its selected start date.
- Set DOC to zero.
- Display the initial measurement.
- Calculate future DOC values using the new culture start date.
- Associate future farm measurements with the active culture ID.
- Ensure measurements from previous cultures are not displayed as current-culture measurements.

Preserve:
- Existing Growth History.
- Existing verified bundled growth dataset.
- Growth chart.
- Latest Weight.
- Growth Estimate.
- Harvest Evaluation.
- Culture Information.
- Water Conditions.
- Farm Advice.
- Water Trends.
- Measurement Collection.
- Add Prawn Weight.
- Manage Harvest.
- Reset Culture.

Do not change the existing sensor, feeder, dashboard, or history data.

If an existing Growth feature reads from the previous culture structure, introduce a compatible Growth-only data-loading strategy rather than changing unrelated consumers.

## 7. FARMER BEHAVIOR

Do not implement Farmer Firebase writes in this phase.

Keep the existing Farmer experience and do not require Farmer login.

For Farmer attempts to create a culture:
- Do not attempt unauthorized direct writes.
- Do not show a false success message.
- Display a clear explanation that secure Farmer culture creation is not yet enabled.
- Keep all other Farmer Growth functionality intact.

Do not implement a Cloud Function or additional backend in this phase.

## 8. TESTING

Run available unit tests and Gradle build.

Verify:
- Admin authenticated with active Admin authorization can create a culture.
- New culture has a unique ID.
- DOC0 measurement is saved correctly.
- Separate mg/g units are preserved.
- Mixed-unit comparisons are correct.
- The culture activates only after Firebase confirms saving.
- Permission denial does not activate a culture.
- Farmer cannot write directly.
- Previous DOC63 measurement remains unchanged.
- Previous harvest records remain unchanged.
- Existing Growth Activity functionality still works.
- Other application screens and navigation remain untouched.

## 9. FINAL REPORT

Report:
1. Exact files modified.
2. Reason each file required modification.
3. Firebase paths introduced.
4. Firebase rules changes prepared.
5. Whether rules were deployed or only prepared.
6. Admin authentication and persistence behavior.
7. Farmer limitation.
8. Unit test results.
9. Gradle build result.
10. Any remaining issues.

Do not claim a successful Firebase test if it was not actually performed against the configured Firebase project.

## FINAL NON-NEGOTIABLE RESTRICTION

Only implement the Admin New Culture and DOC0 functionality and its directly necessary dependencies.

Do not refactor or redesign unrelated PrawnHub functionality.

Do not delete, overwrite, reset, or migrate existing historical measurements, DOC63 records, or harvest records.

Preserve all working features outside the approved Growth Activity scope.