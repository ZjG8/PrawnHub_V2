# PrawnHub V2 — Definitive Fix for Latest Weight (9–11 g at DOC63)

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Problem

The Growth Activity Latest Weight section still displays the outdated **12–15 g**, even though the corrected DOC63 measurement is **9–11 g** and Growth History already references the corrected range.

The previous correction did not resolve the problem.

This task is to identify and fix the actual source of the incorrect Latest Weight display.

## Required expected result

For the October 1, 2026 culture:

| Field | Correct value |
|---|---|
| Latest measured weight | **9–11 g** |
| Measurement date | December 3, 2026 |
| Days of Culture | DOC63 |
| Measurement type | Actual sampled individual prawn weight range |

Latest Weight and Growth History MUST display the same measurement.

## 1. Trace the actual displayed value

Inspect `GrowthActivity.java`, `activity_growth.xml`, measurement models, adapters, and all relevant Firebase listeners.

Identify:

- The exact method that sets the Latest Weight text.
- The exact variable or model supplying its value.
- The Firebase path supplying that value.
- Whether a separate latest-measurement listener overrides the culture measurement.
- Whether a bundled sample-range dataset, hardcoded fallback, cached value, or stale Firebase record overrides the corrected measurement.
- Whether the view is updated again after Growth History finishes loading.

Search the entire project for:
- `12–15`
- `12-15`
- `12.0`
- `15.0`
- Other DOC63-specific old values.

Do not assume the problem is solved merely because the source contains a 9–11 g normalization rule.

## 2. Establish one source of truth

Refactor the selection logic so Latest Weight references the same selected measurement object or model record used by Growth History.

Do not independently calculate or select the latest weight for the Latest Weight card.

The selected record must provide:
- Low weight: 9.0 g
- High weight: 11.0 g
- Measurement date: December 3, 2026
- DOC: 63

Use the existing measurement-selection logic where possible.

Do not use Firebase child-key ordering alone to determine which measurement is newest.

## 3. Correct the stale value

Investigate why the Latest Weight card still renders 12–15 g.

Remove or correct the actual conflicting source once identified.

If `/growth/latest_measurement` conflicts with the verified culture-linked DOC63 measurement, determine which record is authoritative before changing any data.

Do not silently overwrite Firebase records or invent a measurement.

The corrected 9–11 g range must remain consistent across:
- Latest Weight
- Growth History latest measurement summary
- Growth History chart endpoint
- Growth Estimate latest measured range
- Possible Harvest latest measured range, if that section displays the latest measurement

All sections must reference the same selected measurement where applicable.

## 4. Preserve historical accuracy

- Do not modify unrelated historical measurements.
- Do not change the DOC63 measurement into an average.
- Do not present 9–11 g as an ML prediction.
- Do not use the legacy `days_of_culture` value of 17 to determine DOC.
- Preserve the October 1 start date and December 3 measurement date.
- Calculate DOC from verified dates when needed.

## 5. UI requirements

Latest Weight must visibly show:

**9–11 g**

December 3, 2026 · DOC63

Use the existing UI design. Do not redesign the Growth Activity screen.

## 6. Safety constraints

- Inspect Git status before editing.
- Preserve existing uncommitted work.
- Do not modify ESP32 firmware.
- Do not modify sensor monitoring, Firebase security rules, or unrelated activities.
- Do not delete or migrate Firebase records.
- Avoid broad refactoring.

## 7. Verification

Run:
- `testDebugUnitTest`
- `assembleDebug`
- `git diff --check`

Inspect the final code to confirm the Latest Weight view and Growth History use the same measurement record.

Report:
1. The exact cause of the old 12–15 g display.
2. The source of the corrected 9–11 g measurement.
3. The methods and files changed.
4. Whether all applicable Growth Activity sections now show 9–11 g.
5. Whether the value remains correct after reopening Growth Activity and reloading Firebase.

Do not claim runtime or live Firebase verification unless actually tested.