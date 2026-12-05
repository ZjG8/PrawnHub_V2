# PrawnHub V2 — Remove Dashboard Harvest Recommendation

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Remove the conditional Harvest Recommendation card from Dashboard Activity.

The Dashboard currently displays a harvest recommendation when the Growth data listener detects a harvest-ready condition. Its text still references the outdated 12–15 g at DOC63.

The user wants this recommendation removed, not replaced with another harvest recommendation.

## 1. Inspect before editing

Inspect:
- `activity_dashboard.xml`
- `DashboardActivity.java`
- Any related Dashboard layouts, adapters, and Growth listeners used exclusively for this recommendation.

Check Git status and preserve all existing uncommitted changes.

## 2. Remove the recommendation UI

- Remove the Dashboard Harvest Recommendation card from the layout.
- Remove its visibility logic and text updates from `DashboardActivity.java`.
- Remove only the Growth listener or callback code that is exclusively used by this Dashboard recommendation.
- Remove unused references, variables, and imports associated exclusively with the removed card.

## 3. Preserve unrelated functionality

Do NOT modify:
- Latest Weight or Growth History in Growth Activity.
- Growth measurements or Firebase records.
- Harvest completion or Previous Culture History.
- One-Hour Water Forecast.
- Pond Status.
- Sensor readings or sensor listeners.
- System Controls and relay mappings.
- Feed Control, schedules, or manual feeding.
- Admin Tools and user management.
- Bottom navigation.
- Firebase security rules.
- ESP32 firmware.

Do not remove any Growth functionality merely because it shares a Firebase path with the recommendation.

## 4. Correct outdated references

Search the Dashboard code and its related resources for the old `12–15 g at DOC63` recommendation text.

Remove obsolete recommendation strings and any recommendation-only references. Do not change actual historical measurement records.

The correct recorded DOC63 sample range remains **9–11 g**, but the Dashboard should no longer display a harvest recommendation.

## 5. Verification

Run:
- `testDebugUnitTest`
- `assembleDebug`
- `git diff --check`

Inspect the resulting Dashboard layout and confirm:
1. The Harvest Recommendation card is completely gone.
2. No empty spacing or blank container remains.
3. Sensor cards, forecast, controls, feeding, Admin Tools, and bottom navigation still work.
4. No unrelated Growth Activity behavior was changed.

Report the exact files changed and test results. Do not claim runtime verification unless the app was actually launched and tested.