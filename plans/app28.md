# Fix Latest Weight Reverting to 12–15 g — PrawnHub V2

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Problem

Growth History correctly displays the corrected DOC63 measured weight range:

**9–11 g — December 3, 2026**

However, the Latest Weight section still reverts to:

**12–15 g**

The corrected measurement must be the single source of truth for both displays.

## Required investigation

1. Inspect `GrowthActivity.java`, `activity_growth.xml`, measurement models, Firebase listeners, and any local persistence or caching used by Latest Weight.
2. Search the project for all old DOC63 values, particularly 12–15 g, 12.0, and 15.0.
3. Identify exactly where Latest Weight obtains its displayed value.
4. Compare its data source and sorting logic with Growth History.
5. Check for hardcoded fallback values, stale cached measurements, duplicate records, or incorrect latest-record selection.
6. Inspect the actual Firebase measurement associated with the October 1 culture. Do not assume that changing a displayed value also updated Firebase.

## Required correction

- Use the same verified measurement record for Latest Weight and Growth History.
- Display **9–11 g** for DOC63, dated December 3, 2026.
- Ensure older 12–15 g values cannot override the corrected measurement.
- Select the latest measurement using actual measurement dates or DOC values, not arbitrary Firebase child-key ordering.
- Preserve the distinction between an individual sampled weight range and pond-wide average weight.
- If Firebase contains conflicting records, do not silently overwrite them. Report the conflict and identify the source used.

## Safety constraints

- Do not modify ESP32 firmware.
- Do not change sensor monitoring or unrelated screens.
- Do not delete historical measurements.
- Do not change Firebase security rules.
- Do not replace the Growth History implementation unnecessarily.
- Preserve existing uncommitted changes.

## Verification

1. Confirm Latest Weight displays 9–11 g.
2. Confirm Growth History displays the same 9–11 g measurement.
3. Restart the app and verify the value remains correct.
4. Refresh data from Firebase and verify it does not revert to 12–15 g.
5. Run `testDebugUnitTest`, `assembleDebug`, and `git diff --check`.

Report the exact source of the stale 12–15 g value and the files changed. Do not claim live Firebase verification unless it was actually performed.