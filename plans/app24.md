# CODEX TASK: Remove Harvest History from History Activity — PrawnHub V2

## PROJECT
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## OBJECTIVE

Remove the entire **Harvest History** section from the History Activity.

The section to remove is the expandable Harvest History component that displays completed cultures, including their culture IDs, start dates, harvest dates, duration, measured weight ranges, DOC, and harvest status.

After removal, History Activity should focus only on:
- Sensor history
- Feeding history
- Available partial-harvest event records from existing history sources
- Date and time filtering
- Sensor filtering
- History pagination
- Graph analytics

## 1. REMOVE HARVEST HISTORY COMPLETELY

Inspect:
- `HistoryActivity.java`
- `activity_history.xml`
- Any History-specific adapters, models, or helper classes used exclusively by Harvest History.

Remove the following:

- Harvest History section heading and container.
- Expand/collapse control.
- Harvested culture list.
- Individual culture expandable entries.
- Culture detail fields.
- Harvest History empty-state messages.
- Firebase listener that reads `/growth/cultures` exclusively for Harvest History.
- Harvest History-only adapters, models, and callbacks, if no longer used elsewhere.
- Any unnecessary layout space or margins left behind.

Do not leave an empty card, blank section, unused divider, or placeholder.

## 2. PRESERVE THE REST OF HISTORY ACTIVITY

The resulting screen must retain this structure:

```text
HISTORY SCREEN
┌──────────────────────────────────────────────┐
│ Back                                         │
│                                              │
│ History                                      │
│                                              │
│ ┌──────────── Date & Time Range ───────────┐ │
│ │ Start Date & Time                        │ │
│ │ [yyyy-MM-dd HH:mm]                       │ │
│ │ End Date & Time                          │ │
│ │ [yyyy-MM-dd HH:mm]                       │ │
│ │ [Apply Filter]   [Show All History]      │ │
│ └──────────────────────────────────────────┘ │
│                                              │
│ Sensor filter                                │
│ [All Sensors ▼]                              │
│   All Sensors | Temperature | Salinity       │
│   Turbidity | Water Level                    │
│                                              │
│ History List                                 │
│ ┌──────────────────────────────────────────┐ │
│ │ Status / loading / empty message         │ │
│ │                                          │ │
│ │ RecyclerView rows                        │ │
│ │   Sensor readings                        │ │
│ │   Feeding history                        │ │
│ │   Available partial-harvest records      │ │
│ └──────────────────────────────────────────┘ │
│ [Load Older Records]   (when available)      │
│ [Load More Rows]        (when more to show)  │
│                                              │
│ Graph Analytics                              │
│   Temperature Trend       [line chart]       │
│   Salinity Trend (ppt)    [line chart]       │
│   Turbidity Trend         [line chart]       │
│   Water Level Trend       [line chart]       │
└──────────────────────────────────────────────┘
Bottom navigation (included shared navigation)
```

## 3. PRESERVE EXISTING FUNCTIONALITY

Do not modify the behavior of:

**Date and Time Range**
- Start date and time.
- End date and time.
- Apply Filter.
- Show All History.

**Sensor Filter**
- All Sensors.
- Temperature.
- Salinity.
- Turbidity.
- Water Level.

**History List**
- Existing sensor-reading records.
- Existing feeding records.
- Existing partial-harvest records, if supported by the current history source.
- Loading, empty, and error states.
- RecyclerView behavior.

**Pagination**
- Load Older Records must continue fetching another history page.
- Load More Rows must continue revealing additional already-loaded rows.

**Graph Analytics**
- Temperature Trend.
- Salinity Trend.
- Turbidity Trend.
- Water Level Trend.

**Navigation**
- Preserve the shared bottom navigation.
- Preserve the Back button.
- Preserve existing Admin and Farmer access behavior.

## 4. FIREBASE AND DATA SAFETY

- Remove only the `/growth/cultures` read/listener used exclusively by Harvest History.
- Do not delete or modify any Firebase culture records.
- Do not change Firebase database rules.
- Do not modify sensor or feeding history paths.
- Do not change existing history queries or pagination.
- Do not modify GrowthActivity or its culture-management functionality.
- Do not modify the Generate Farm Reports feature.

If a Firebase helper is shared with another feature, retain it.

## 5. STRICT FILE SCOPE

Only modify files directly required to remove Harvest History from History Activity.

Do not modify:
- DashboardActivity.
- AdminDashboardActivity.
- GrowthActivity.
- ReportsActivity.
- LoginActivity.
- RoleSelectionActivity.
- SettingsActivity.
- ManageUsersActivity.
- ESP32 firmware.
- Firebase rules.
- Sensor-reading logic.
- Feeding automation.
- Other unrelated screens or features.

Do not perform unrelated refactoring or redesign.

Inspect Git changes first and do not overwrite uncommitted work.

## 6. TESTING

Verify:

1. History Activity opens normally.
2. No Harvest History section remains.
3. Date and time filtering works.
4. Show All History works.
5. All five sensor filter options work.
6. Sensor history still loads.
7. Feeding history still loads.
8. Existing partial-harvest history records still appear when available.
9. Load Older Records works.
10. Load More Rows works.
11. All four graph analytics remain functional.
12. Bottom navigation works.
13. No unnecessary `/growth/cultures` listener remains in HistoryActivity.

Run:
- `assembleDebug`
- `git diff --check`

Inspect the final Git diff and confirm that unrelated files were not modified.

## 7. FINAL RESPONSE

Report:
- Files modified.
- Harvest History components removed.
- Firebase listener removed, if applicable.
- Existing History features preserved.
- Build and test results.
- Any remaining limitations.

## FINAL STRICT INSTRUCTION

Remove Harvest History ONLY from History Activity.

Do not replace it with another section. Do not move it to another screen. Do not redesign the History Activity.

Everything else must remain unchanged.