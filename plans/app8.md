# PrawnHub V2 — Set Harvest Readiness to 95% and Add Manual Growth Measurement Entry

Act as a senior Android Java developer. Enhance the existing Growth page without redesigning its current layout or breaking existing functionality.

**Project:**
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## 1. Harvest Readiness Indicator

Change the harvest-readiness indicator to display exactly:

**95%**

Requirements:
- Show 95% as the readiness indicator.
- Do not display 95–100%.
- Use a progress bar filled to 95%.
- Label it "Harvest Readiness".
- Treat this as a rule-based readiness indicator, not a validated ML prediction or statistical probability.
- Keep the status "Ready for Partial Harvest".
- Do not confuse the 95% indicator with the existing 20 g benchmark progress.

## 2. Preserve Latest Verified Measurement

The latest verified measurement remains:

| Field | Value |
|---|---|
| DOC | DOC63 |
| Date | December 3, 2026 |
| Weight | 12–15 g |
| Status | Ready for Partial Harvest |

Keep DOC59 (6.0–9.0 g, November 29, 2026) and all previous records unchanged.

DOC63 must remain the latest verified measurement until a newer valid measurement is recorded.

## 3. Add a New Feature: Record Growth Measurement

Add a section or button to the Growth page:

**[Record Growth Measurement]**

Allow both farmer and admin users to enter actual measured prawn weights based on the culture's DOC.

The form should contain:

- DOC (Days of Culture)
- Measurement date
- Minimum weight (g)
- Maximum weight (g)
- Sample count (optional, only when known)
- Notes (optional)

Example:

DOC: 63  
Date: December 3, 2026  
Minimum Weight: 12  
Maximum Weight: 15  
Sample Count: Only if verified  
Notes: Ready for Partial Harvest

Use separate minimum and maximum fields to support sample weight ranges.

## 4. Input Validation

Implement validation before saving:

- DOC must be a non-negative whole number.
- Measurement date must not be before the culture start date or after the current date.
- Minimum weight must be greater than zero.
- Maximum weight must be greater than or equal to minimum weight.
- Reject empty or invalid required fields.
- Prevent duplicate records for the same DOC unless the user explicitly chooses to update an existing measurement.
- Do not allow an unverified sample count to be invented.
- Display clear validation messages.

Calculate DOC from the culture start date and measurement date. If the entered DOC does not match the calculated DOC, ask the user to correct the entry rather than silently accepting inconsistent dates.

## 5. Save and Display Measurement History

Persist newly entered measurements in the existing growth data architecture.

Inspect the existing bundled verified measurement assets and Firebase `/growth` structure before implementation.

Requirements:
- Keep original verified bundled records unchanged.
- Save new user-entered records separately from the bundled historical dataset.
- Add a clear source label, such as "Farm-entered measurement".
- Save the submitting user's UID and timestamp for audit purposes where supported.
- Keep all measurement records after restarting the application.
- Display measurements in chronological order.
- Update the Growth History chart using both verified bundled records and saved farm-entered records without duplicating entries.

Do not overwrite DOC59 or DOC63.

## 6. Latest Measurement Selection

Update the latest measurement logic so that the newest valid actual measurement is displayed.

For example:
- DOC59: 6.0–9.0 g
- DOC63: 12–15 g
- DOC66: a future measurement, if actually recorded

Do not invent DOC66 or any future weight.

An actual measured record must take priority over an older ML estimate.

If a new measurement is saved successfully, update:
- Latest Weight
- Measurement Date
- DOC
- Growth History
- Growth chart
- Relevant growth status

Do not change harvest readiness automatically based only on an arbitrary entered weight. Use the existing documented readiness rule.

## 7. Farmer and Admin Permissions

Both farmer and admin users should be able to record actual growth measurements.

Requirements:
- Both roles can view measurement history.
- Both roles can submit new measurements.
- Only authorized users can edit or delete existing measurements, according to the existing app permission design.
- Preserve admin-only harvest management.
- Do not weaken Firebase Rules or allow unauthenticated writes.
- Inspect the current role and authentication implementation before changing permissions.

If Firebase Rules need adjustment, explain the exact required path and role conditions before making changes. Do not deploy or weaken rules automatically.

## 8. Growth Page Layout

Keep the existing page structure.

Place the new measurement-entry feature near Growth History or the existing Measurement Collection section.

Replace the current unavailable-entry message with the new measurement-entry action.

Expected layout:

LATEST WEIGHT
12–15 g
December 3, 2026 · DOC63

GROWTH HISTORY
Observed sample ranges and chart

GROWTH ESTIMATE
Ready for Partial Harvest
Harvest Readiness: 95%

MEASUREMENT COLLECTION
[Record Growth Measurement]

CULTURE INFORMATION
Existing culture information

WATER CONDITIONS
Existing water readings and advice

Do not add excessive cards or make the page unnecessarily long.

## 9. Performance and Stability

The application previously experienced lag and DashboardActivity crashes.

Ensure:
- Firebase listeners are not duplicated.
- Measurement saving does not block the main thread.
- Charts are not rebuilt unnecessarily.
- Form validation is efficient.
- Listeners are removed appropriately during lifecycle changes.
- Missing views do not cause NullPointerExceptions.

Do not remove existing working features to solve performance issues.

## 10. Testing

Test the following:

1. Harvest Readiness displays exactly 95%.
2. DOC63 still displays 12–15 g.
3. Farmer can open and submit the measurement form.
4. Admin can open and submit the measurement form.
5. Invalid weights and dates are rejected.
6. Duplicate DOC records are handled safely.
7. Newly saved measurements persist after app restart.
8. Growth History and chart display new records.
9. Latest Weight updates only when a valid newer measurement is saved.
10. Previous bundled measurements remain unchanged.
11. Harvest management remains admin-only.
12. App navigation remains responsive.
13. Existing unit tests pass and APK builds successfully.

## 11. Final Report

Report:
- Files modified.
- New measurement data structure.
- Firebase paths affected.
- Permission requirements.
- Validation rules implemented.
- Test and build results.

Do not claim Firebase persistence works unless saving and reading the record have both been verified.

Implement only the necessary changes and preserve the current PrawnHub V2 design.