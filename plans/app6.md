# PrawnHub V2 – Fix GrowthActivity Latest Measurement (DOC63)

Act as a senior Android Java developer. Correct the GrowthActivity implementation because it continues to display the outdated DOC59 measurement instead of the latest actual farm measurement.

**Project directory:**
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## 1. Correct Growth Measurement Data

The latest verified growth records are:

| DOC | Date | Weight | Status |
|---|---|---|---|
| DOC0 | October 1, 2026 | 0.7–1 mg | Previous measurement |
| DOC7 | October 8, 2026 | 10–15 mg | Previous measurement |
| DOC14 | October 15, 2026 | 80–250 mg | Previous measurement |
| DOC21 | October 22, 2026 | 0.6–0.8 g | Previous measurement |
| DOC30 | October 31, 2026 | 0.8–1.0 g | Previous measurement |
| DOC37 | November 7, 2026 | 1.2–1.5 g | Previous measurement |
| DOC45 | November 15, 2026 | 2.5–3.0 g | Previous measurement |
| DOC52 | November 22, 2026 | 3.5–5.5 g | Previous measurement |
| DOC59 | November 29, 2026 | 6.0–9.0 g | Previous measurement |
| **DOC63** | **December 3, 2026** | **12–15 g** | **Ready for Partial Harvest** |

Culture start date: October 1, 2026.

DOC63 is the latest actual measurement supplied by the farm.

Do not remove, replace, or overwrite DOC59 or any earlier measurement.

## 2. Fix GrowthActivity's Latest Measurement Logic

The Growth page currently displays:

`6.0–9.0 g · November 29, 2026 · DOC59`

It must instead display:

`12–15 g · December 3, 2026 · DOC63`

Inspect the complete implementation of:

- `GrowthActivity.java`
- Growth repository and data models
- Bundled growth measurement assets
- Latest measurement selection and sorting logic
- Growth chart and history adapter
- Firebase `/growth` data
- Any hardcoded DOC59 values
- Any ML prediction fallback that might override actual measurements

Identify the exact reason DOC59 remains selected.

Fix the underlying source of truth and selection logic. Do not simply replace the TextView text.

**Priority rules:**
1. Latest verified actual farm measurement.
2. Earlier actual farm measurements.
3. ML estimates, clearly distinguished from actual measurements.

An older ML prediction must never override a newer actual measurement.

## 3. Growth Page Display

Update the existing Growth page to display:

- Current DOC: **DOC63**
- Latest Weight: **12–15 g**
- Measurement Date: **December 3, 2026**
- Growth Status: **Ready for Partial Harvest**
- Growth Readiness: **95–100%**

The 95–100% value is a harvest-readiness indicator, not a validated ML prediction.

Keep the existing layout and design. Do not introduce unnecessary cards or redesign the page.

## 4. Growth History

Ensure Growth History contains DOC63 as its newest measurement.

Expected newest entry:

`DOC63 | December 3, 2026 | 12–15 g | Ready for Partial Harvest`

Requirements:
- Keep DOC59 at 6.0–9.0 g, November 29, 2026.
- Preserve all earlier records.
- Sort records consistently by DOC or measurement date.
- Prevent duplicate DOC63 entries when the page reloads.
- Do not fabricate intermediate DOC60–DOC62 measurements.

## 5. Harvest Status

DOC63 represents readiness for partial harvest.

Requirements:
- Show Ready for Partial Harvest.
- Do not automatically mark the entire culture as harvested.
- Keep the culture active if only partial harvesting is recorded.
- Allow the admin to record the actual partial harvest.
- Treat complete harvest as a separate admin-confirmed action.

## 6. Dashboard Synchronization

Use the same latest measurement and harvest-readiness source for both dashboards.

**Farmer Dashboard:**

Display:

"Your prawns have reached harvest-ready weight of 12–15 g at DOC63. Please coordinate with the admin for partial harvesting."

**Admin Dashboard:**

Display:
- DOC63
- Latest Weight: 12–15 g
- Ready for Partial Harvest
- Growth Readiness: 95–100%

Keep admin-only harvest actions restricted to authorized admins.

## 7. Firebase and Local Data Consistency

Inspect how GrowthActivity combines bundled measurement assets and Firebase data.

The latest actual measurement must not be hidden by stale Firebase values or an outdated hardcoded fallback.

Use the existing data architecture wherever possible.

If DOC63 must be persisted under `/growth/latest_measurement`, inspect the current schema and implement it consistently.

Requirements:
- Preserve all previous records.
- Keep one source of truth for the latest measurement.
- Ensure GrowthActivity and both dashboards show consistent data.
- Do not overwrite unrelated culture metadata.
- Do not weaken Firebase security rules.
- Do not delete sensor history or feeder logs.
- Do not modify ESP32 firmware.

## 8. Performance and Stability

The application previously experienced unresponsiveness and DashboardActivity crashes.

Avoid:
- Duplicate Firebase listeners.
- Heavy processing on the main thread.
- Repeated chart reconstruction.
- Unnecessary database reads.
- Infinite rendering or callback loops.
- NullPointerExceptions from missing views.

Do not remove working features to hide errors.

## 9. Required Verification

After implementation:

1. Confirm GrowthActivity displays DOC63.
2. Confirm Latest Weight displays 12–15 g.
3. Confirm December 3, 2026 is displayed.
4. Confirm DOC59 remains in Growth History.
5. Confirm DOC63 appears only once.
6. Confirm the chart includes DOC63.
7. Confirm 95–100% readiness is displayed.
8. Confirm farmer and admin dashboards show the same recommendation.
9. Confirm partial harvest does not end the remaining culture.
10. Close and reopen the app and verify persistence.
11. Run existing unit tests.
12. Build the APK successfully.

## 10. Final Report

After implementation, report:

- Why DOC59 was still displayed.
- Which files were modified.
- Whether the source was Firebase, bundled assets, hardcoded data, or selection logic.
- Which Firebase fields were updated.
- Unit test results.
- APK build result.

Do not claim successful Firebase persistence unless the write and subsequent read have actually been verified.

Implement the necessary changes only. Preserve all unrelated features and existing UI behavior.