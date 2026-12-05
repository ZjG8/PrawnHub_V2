# PrawnHub History Page — Text-Based Diagram

Reflects the current `HistoryActivity`, `HistoryAdapter`, and `activity_history.xml` behavior.

## Screen layout

```text
+------------------------------------------------------------------+
| [Back]                                                           |
| History                                                          |
|                                                                  |
| DATE & TIME RANGE                                                |
| Start: [date] [time]                                             |
| End:   [date] [time]                                             |
| [Apply Filter]                                                   |
| [Show All History]                                               |
|                                                                  |
| [Sensor filter: All Sensors v]                                   |
|   All Sensors | Temperature | Salinity | Turbidity | Water Level |
|                                                                  |
| HISTORY LIST                                                     |
|   Loading / empty / partial-result message when applicable       |
|   Sensor: Temperature                 Value: 29.4 C               |
|   Timestamp: Dec 2, 2026 · 10:30 AM  Status: Normal             |
|   ...                                                            |
| [Load Older Records]   (when another Firebase page is available)  |
| [Load More Rows]       (when more loaded matches can be shown)    |
|                                                                  |
| GRAPH ANALYTICS                                                  |
| Temperature Trend                 [line chart]                   |
| Salinity Trend (ppt)              [line chart]                   |
| Turbidity Trend                   [line chart]                   |
| Water Level Trend                 [line chart]                   |
+------------------------------------------------------------------+
| Dashboard | History | Growth | Settings                          |
+------------------------------------------------------------------+
```

The content scrolls vertically; bottom navigation stays below it. The list initially displays up to 250 matching sensor rows. Charts are capped at 500 points per sensor.

## Data and interaction flow

```text
Open History
     |
     +--> Default range: last 7 days (Philippine time)
     |       [Start Date] / [End Date] -> date picker + time picker
     |       [Apply Filter] -> validate start < end -> query selected range
     |       [Show All History] -> clear date filter
     |
     +--> Read Firebase /ShrimpHub/history
             |
             +--> No date range: order by timestamp, load latest 100 records
             |       [Load Older Records] -> next bounded page (100 rows)
             |
             +--> Date range: bounded timestamp query in 100-row pages
                     Manila-local date/time bounds
                     Numeric-timestamp fallback if string query has no matches
             |
             v
       Parse supported timestamp formats and sensor record shapes
             |
             +--> Combined row -> available temperature, salinity/TDS,
             |                   turbidity, and water-level items
             +--> Legacy single-sensor row -> infer/normalize sensor type
             +--> Skip invalid or missing timestamp/value records
             v
       Deduplicate records and sensor rows across pages/query results
             |
             +--> Sensor filter -> matching rows in newest-first order
             |       Show first 250; [Load More Rows] reveals another 250
             +--> Selected time range -> filter chart records
                     -> one trend chart per sensor, up to 500 points each
```

## Page states and notes

- Loading, no records, connection errors, and incomplete date-range results have separate messages.
- The sensor filter controls both visible rows and which sensor chart is shown.
- Missing sensor values are omitted from their charts. Row values use sensor-specific units where applicable.
- “Show All History” removes the date filter; records are still loaded in bounded pages, with older records available through pagination.
- Date filtering, display, and timestamp parsing use Philippine time.
