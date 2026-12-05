# STRICT SCOPE: Add Harvest History Only — PrawnHub V2

## Main Objective

Implement the new **Harvest History** feature inside the existing History Activity.

This is a narrowly scoped change. Do not modify or refactor unrelated application components.

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## 1. ALLOWED CHANGES

Only modify:

- Existing History Activity Java file, specifically to add Harvest History display and loading.
- Existing History Activity layout/resource files, only where necessary for the new section.
- A History-specific adapter or helper, only if necessary for displaying culture records.

Do not create unnecessary new architecture or refactor existing code.

## 2. HARVEST HISTORY FEATURE

Add one collapsible section named **Harvest History** to the existing History screen.

Display harvested cultures from the existing Firebase `/growth/cultures` records.

Each entry should show:
- Culture number or ID.
- Start date.
- Harvest date.
- Culture duration.
- Latest actual measured weight range.
- Latest measurement DOC.
- Harvest status.

Allow users to expand a culture entry to view its summary and historical measurements.

Sort harvested cultures by harvest date, newest first.

If no harvested cultures exist, show:

"No harvested cultures yet."

"Completed culture records will appear here after harvesting."

## 3. DATA RULES

- Read existing Firebase culture records.
- Do not create a duplicate Harvest History database path.
- Do not modify existing culture records.
- Do not write, delete, migrate, or reset Firebase data.
- Do not hardcode dates, weights, DOC, or sample counts.
- Display unavailable when a value is missing.
- Do not associate records with a culture if their culture ID is unconfirmed.
- Preserve partial and final harvest distinctions if those fields already exist.
- Keep historical measurement values unchanged.

This task is primarily a read-only UI implementation.

If the existing database does not contain enough information for a requested field, show "Unavailable" rather than changing the database schema.

## 4. STRICTLY PROHIBITED CHANGES

Do not modify or redesign:

- DashboardActivity.
- GrowthActivity.
- LoginActivity.
- RoleSelectionActivity.
- AdminDashboardActivity.
- SettingsActivity.
- WelcomeActivity.
- SessionStore.
- Bottom navigation behavior.
- ESP32 firmware.
- Sensor-reading logic.
- Sensor calibration.
- Automatic feeding.
- Manual feeding.
- Notifications.
- Firebase authentication.
- Firebase database rules.
- Existing `/ShrimpHub/history`.
- Existing `/ShrimpHub/feedLogs`.
- Existing Growth Activity calculations, charts, predictions, and harvest workflow.

Do not change shared classes or global resources.

Do not rename existing Firebase paths, fields, classes, or IDs.

Do not perform general code cleanup or unrelated bug fixes.

## 5. EXISTING HISTORY FUNCTIONALITY MUST REMAIN UNCHANGED

The current Sensor History and Feeding History must continue working exactly as before.

Preserve:
- Existing layouts.
- Existing navigation.
- Existing filters.
- Existing listeners.
- Existing timestamps and formatting.
- Existing Firebase queries.
- Existing behavior for Admin and Farmer.

Only add the Harvest History section.

## 6. IMPLEMENTATION SAFETY

Before editing:

1. Inspect the current Git working tree.
2. Identify existing uncommitted changes.
3. Inspect the History Activity and its layout.
4. Inspect the existing `/growth/cultures` data structure.
5. Confirm which existing fields identify harvested cultures and their dates.

Do not overwrite or discard existing uncommitted changes.

If implementing this feature requires modifying any prohibited file or changing Firebase rules, STOP and explain why. Do not proceed without approval.

## 7. TESTING

- Run `assembleDebug`.
- Run `git diff --check`.
- Verify Harvest History displays existing harvested cultures.
- Verify the empty state.
- Verify culture sorting.
- Verify existing Sensor History still works.
- Verify existing Feeding History still works.
- Verify no Firebase records or rules were changed.

## 8. FINAL REPORT

List:
- Every modified file.
- Exact changes made.
- Confirmation that only the allowed History-related files were modified.
- Confirmation that no Firebase data or rules were changed.
- Build and test results.

**FINAL RULE: If a change is not directly necessary to add Harvest History inside the existing History Activity, DO NOT MAKE THAT CHANGE.**