## Task: Completely Remove Harvest Recommendation from Dashboard

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

In `activity_dashboard.xml` and `DashboardActivity.java`:

1. Find the entire Harvest Recommendation section, including:
   - Its card/container layout.
   - Its text views and related UI elements.
   - Its visibility conditions.
   - Its Growth Firebase listener or callback if used exclusively for this section.
2. Remove the entire section, not just hide it with `GONE`.
3. Remove unused variables, methods, imports, and obsolete recommendation text associated exclusively with this section.
4. Remove any empty spacing left behind.

### Preserve everything else

Do not modify:
- Pond Status
- One-Hour Water Forecast
- Temperature, Salinity, Turbidity, and Water Level cards
- System Controls and Firebase control mappings
- Feed Control and FEED NOW
- Admin Tools
- Bottom navigation
- Growth Activity and its measurements
- Firebase records, security rules, or ESP32 firmware

Inspect Git status first and preserve uncommitted changes.

### Verification

- Confirm the Harvest Recommendation section no longer exists in the Dashboard layout.
- Confirm no recommendation-only visibility logic remains.
- Confirm the remaining Dashboard sections retain their original order and behavior.
- Run `testDebugUnitTest`, `assembleDebug`, and `git diff --check`.
- Report the exact files changed and test results.

Do not perform unrelated UI redesigns or refactoring.