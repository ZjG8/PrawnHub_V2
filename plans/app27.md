# Fix Previous Culture History — Support Legacy Completed Harvest Records

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Fix Previous Culture History in Growth Activity so it displays the actual December 3, 2026 harvest record saved under:

`/growth/completed_cultures/2026-10-01_1796267199991`

The existing implementation primarily reads:

`/growth/cultures`

The legacy completed-culture path must also be supported.

## 1. Inspect before modifying

- Inspect `GrowthActivity.java` and related layouts, adapters, and Firebase listeners.
- Inspect the existing data models and parsing logic for both paths.
- Check Git status and preserve all existing uncommitted changes.
- Determine where the original October 1 culture measurements are stored.
- Do not assume the legacy completed-culture record contains measurement history.

## 2. Support both Firebase paths

Read completed culture records from:

- `/growth/cultures`
- `/growth/completed_cultures`

Combine compatible records for Previous Culture History.

Avoid duplicate entries. Use reliable identifiers and matching fields such as culture ID, start date, and harvest timestamp. Do not merge unrelated cultures merely because their start dates match.

## 3. Preserve the December 3 harvest

Recognize this existing record:

- Start date: `2026-10-01`
- Harvest timestamp: `1796267199991`
- Harvest date: December 3, 2026
- Expected actual culture duration: DOC63

Investigate why the stored `days_of_culture` is 17. Do not silently treat that value as the actual DOC or overwrite the Firebase value.

Calculate or display DOC63 only when the actual start date and harvest date support it.

## 4. Preserve actual measurement history

Locate the original measurement records associated with the October 1 culture.

The final measured sample weight range is **9–11 g at DOC63**.

Display this range only if the corresponding actual measurement record can be verified. Do not fabricate missing measurements or interpret the range as pond-wide average weight.

Keep all existing measurement records unchanged.

## 5. Firebase safety

- Read existing records without migrating or deleting them.
- Do not rewrite Firebase security rules.
- Do not change ESP32 firmware or sensor paths.
- Do not create duplicate harvest records.
- Do not reset or restart the completed culture.
- Preserve existing active-culture and partial-harvest behavior.

## 6. UI requirements

Previous Culture History should show:

- Culture start date
- Harvest date
- Culture duration (when verified)
- Available recorded growth measurements
- Harvest status

Use the existing app design and components. Keep the display farmer-friendly and avoid exposing internal Firebase paths.

## 7. Verification

Run:

- `testDebugUnitTest`
- `assembleDebug`
- `git diff --check`

Report:
1. Which Firebase paths are now read.
2. Whether the December 3 record is displayed.
3. Whether its original measurements were found.
4. How duplicate records are prevented.
5. Whether DOC63 is calculated from verified dates.
6. Any remaining limitations.

Do not claim live Firebase verification unless the actual app successfully reads the database.