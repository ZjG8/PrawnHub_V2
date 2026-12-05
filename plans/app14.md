# PrawnHub V2 — Implement Start New Culture and DOC0 Persistence

PROJECT:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## CRITICAL SCOPE RESTRICTION

Implement changes ONLY in the Growth Activity feature.

**Do not modify or break any other part of PrawnHub.**

Before editing, inspect the existing project architecture and identify the minimum files required.

You may modify:
- GrowthActivity.java
- Growth-specific Java classes or repositories, only if absolutely necessary
- Growth-specific layouts and resources, only if absolutely necessary

Do NOT modify:
- DashboardActivity
- HistoryActivity
- SettingsActivity
- AdminDashboardActivity
- LoginActivity
- WelcomeActivity
- RoleSelectionActivity
- SessionStore or authentication behavior
- Navigation or bottom navigation
- Farm reports
- Manage Users
- Notifications
- Auto feeding or manual feeding
- Sensor monitoring or controls
- ESP32 firmware
- Existing Firebase security rules
- Unrelated Firebase database paths

If a change outside Growth Activity is necessary, STOP and explain why before modifying it. Do not silently expand the scope.

---

## 1. FIX THE EXISTING CONFIRMATION HANDLER

Codex diagnostics identified:

`GrowthActivity.showInitialWeightConfirmation()` around line 104.

Current behavior:
- Validates the initial weight.
- Displays a confirmation dialog.
- Pressing Confirm displays a hardcoded error.
- Does not call `startCulture(date)`.
- Does not save a new culture or DOC0 measurement.

Implement the actual Confirm operation.

After the user confirms:
1. Validate the selected start date.
2. Validate minimum and maximum initial weights.
3. Normalize both weights to grams for numerical comparison and storage.
4. Create a unique culture ID.
5. Save the culture metadata and initial DOC0 measurement.
6. Activate the culture only after Firebase confirms successful persistence.
7. Display a success message only after successful saving.
8. Display the actual failure reason if saving fails.

Never activate a culture locally if its required Firebase data was not successfully saved.

Prevent duplicate submissions while a save operation is in progress.

---

## 2. CREATE A CULTURE-SPECIFIC FIREBASE STRUCTURE

Inspect the existing `/growth` data before implementing the new structure.

Use a separate culture-specific collection so multiple farming cycles can be preserved.

Recommended structure:

`/growth/cultures/{cultureId}`

Each culture should contain:

- `culture_id`
- `start_date`
- `status`
- `created_at`
- `initial_measurement`
- `measurements`

Initial measurement:

- `doc`: 0
- `measurement_date`
- `min_weight_g`
- `max_weight_g`
- `min_unit`
- `max_unit`
- `sample_count` (optional)
- `notes` (optional)

Use the project's existing naming conventions and timestamp format where appropriate.

The structure above is a target design, not permission to overwrite or restructure existing Firebase data.

IMPORTANT:
- Do not write DOC0 into the existing restricted `latest_measurement` field.
- Do not overwrite the existing DOC63 measurement.
- Do not delete or modify existing harvest records.
- Do not replace existing growth history.
- Do not reuse the previous culture ID.
- Generate a unique ID for every new culture.
- Do not reuse the October 1, 2026 start date automatically.

---

## 3. PRESERVE INDEPENDENT WEIGHT UNITS

The initial measurement form must retain separate unit selectors:

Minimum weight:
- mg
- g

Maximum weight:
- mg
- g

Examples:
- 800 mg – 1.2 g
- 0.8 g – 1.2 g
- 800 mg – 1200 mg

Convert values to grams before comparing or saving normalized values.

Conversion:
- mg / 1000 = g
- g = unchanged

Reject:
- Zero or negative weights.
- Non-numeric values.
- NaN or infinite values.
- Maximum weight lower than minimum weight after conversion.
- Invalid sample counts.
- Invalid dates.

Keep the original entered units if the database structure supports them.

The confirmation dialog must show the actual entered values and their respective units.

Do not force both endpoints to use the same unit.

---

## 4. ADMIN AND FARMER PERMISSIONS

Preserve the existing role behavior.

ADMIN:
- Continue using the existing Firebase Authentication.
- Only an authenticated and authorized active Admin may create or manage culture lifecycle records.
- Verify actual Firebase authentication before attempting an Admin write.

FARMER:
- Must continue using the existing Farmer experience without requiring a login.
- Do not modify SessionStore, RoleSelectionActivity, LoginActivity, or authentication behavior.
- Do not pretend that local Farmer role selection grants Firebase write permission.

CRITICAL SECURITY REQUIREMENT:

The current `/growth` rules require an authenticated active Admin for writes.

Therefore, a Farmer cannot securely write to `/growth` directly under the existing rules.

Do NOT:
- Make `/growth` publicly writable.
- Set `.write` to `true`.
- Remove Admin authentication.
- Add unrestricted unauthenticated database writes.
- Bypass Firebase permission checks.
- Claim that Farmer saving works if no authorized write mechanism exists.

If a secure Farmer write mechanism requires a Cloud Function, backend endpoint, App Check configuration, or Firebase rules change:
1. Do not implement it.
2. Do not modify files outside the approved Growth Activity scope.
3. Keep the Farmer interface intact.
4. Display a clear, accurate message explaining that secure Farmer saving requires additional backend authorization.
5. Report the exact additional work and request approval.

Implement and test the Admin persistence path independently where the existing rules permit it.

---

## 5. START NEW CULTURE LIFECYCLE

After successful persistence:

- Set the new culture as active.
- Use the selected start date.
- Set initial DOC to 0.
- Display the saved initial measurement.
- Calculate subsequent DOC values from the new culture start date.
- Associate future farm measurements with the active culture ID.
- Ensure previous culture measurements do not appear as measurements belonging to the new culture.

If a previous culture was harvested:
- Preserve its harvested status.
- Preserve its harvest date and records.
- Allow a new culture to be created separately.
- Never overwrite the previous culture.

Do not automatically reset unrelated dashboard, history, sensor, or feeder data.

---

## 6. INTEGRATE WITH EXISTING GROWTH ACTIVITY

Preserve all existing Growth Activity features and working UI.

Do not remove or redesign:
- Growth History
- Growth chart
- Latest Weight
- Growth Estimate
- Harvest Evaluation
- Culture Information
- Water Conditions
- Farm Advice
- Water Trends
- Measurement Collection
- Add Prawn Weight
- Manage Harvest
- Reset Culture

Make the new culture data compatible with the existing Growth Activity display.

Ensure Add Prawn Weight uses the active culture ID when saving new measurements.

Do not change the existing verified bundled growth dataset or its historical values.

Do not treat DOC0 as a replacement for existing verified historical records.

---

## 7. ERROR HANDLING AND DATA SAFETY

Provide accurate messages for:
- Firebase permission denied.
- Missing authentication.
- Invalid measurement.
- Invalid date.
- Network failure.
- Duplicate culture ID.
- Incomplete Firebase write.
- Unsupported Farmer write authorization.

Use Firebase completion listeners or the existing repository's established success/error handling.

Do not display success before Firebase confirms the write.

If a multi-location write is used, verify that all intended paths are authorized and saved.

Avoid partial activation:
- If initial measurement saving fails, do not mark the culture active.
- Do not leave incomplete culture metadata that appears to be a valid active culture.
- Preserve all existing records.

Do not silently swallow Firebase exceptions.

---

## 8. TESTING REQUIREMENTS

After implementation, run the available Gradle tests and build.

Test or verify:

1. Admin can create a new culture when authorized by existing Firebase rules.
2. DOC0 initial measurement is saved in the new culture's record.
3. Minimum and maximum units remain independent.
4. Mixed-unit weights are compared correctly.
5. The new culture receives a unique ID.
6. Previous culture and harvest records remain unchanged.
7. Subsequent measurements belong to the correct culture.
8. A failed Firebase write does not activate the culture.
9. Farmer is not required to log in.
10. Farmer is not falsely shown a successful save when authorization is unavailable.
11. Existing Growth Activity features still work.
12. Other application screens and navigation remain untouched.

Report:
- Files modified.
- Firebase paths introduced.
- Exact fields saved.
- Build and test results.
- Admin save result.
- Farmer save limitation, if applicable.
- Any required backend or security work not implemented.

---

## FINAL STRICT RESTRICTION

ONLY implement the Growth Activity changes authorized above.

Do not modify any unrelated application feature, Firebase security rules, existing historical records, harvest records, ESP32 firmware, or authentication behavior.

Do not perform broad refactoring or redesign the application.

If the requested functionality cannot be completed safely within this scope, stop and explain the limitation rather than modifying unrelated files.