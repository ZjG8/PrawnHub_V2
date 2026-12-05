# History Activity — Current Text UI Diagram

Based on `activity_history.xml` and `HistoryActivity.java`.

```text
HISTORY SCREEN
┌──────────────────────────────────────────────┐
│ Back                                         │
│                                              │
│ History                                      │
│                                              │
│ ┌────────────── Harvest History ───────────┐ │
│ │ Tap to expand / collapse                 │ │
│ │                                          │ │
│ │ Collapsed by default                     │ │
│ │                                          │ │
│ │ When expanded, one entry per harvested   │ │
│ │ culture, sorted newest harvest first:    │ │
│ │                                          │ │
│ │   Culture <confirmed culture ID>         │ │
│ │   · tap entry to expand its details      │ │
│ │                                          │ │
│ │   Expanded culture details:              │ │
│ │     Start date                           │ │
│ │     Harvest date                         │ │
│ │     Culture duration                     │ │
│ │     Latest measured weight range         │ │
│ │     Latest measurement DOC               │ │
│ │     Harvest status                       │ │
│ │     Historical measured ranges by DOC    │ │
│ │                                          │ │
│ │   Missing values: Unavailable            │ │
│ │   Empty state:                            │ │
│ │     No harvested cultures yet.            │ │
│ │     Completed culture records will appear │ │
│ │     here after harvesting.                │ │
│ └──────────────────────────────────────────┘ │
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

## Interaction and data flow

```text
History Activity opens
  ├─ Harvest History listener reads /growth/cultures
  │    ├─ Keeps records whose culture_id matches the record key
  │    ├─ Keeps status = harvested
  │    ├─ Sorts by harvested_at, newest first
  │    └─ Expanding a culture shows its nested measurements
  │
  ├─ Sensor and feeding history load from existing history sources
  │    ├─ Date range: Apply Filter / Show All History
  │    ├─ Sensor filter: All / Temperature / Salinity / Turbidity / Water Level
  │    ├─ Load Older Records: fetches another history page
  │    └─ Load More Rows: reveals more already loaded rows
  │
  └─ Graph Analytics shows four sensor trends
```

The screen is vertically scrollable. Harvest History is separate from the date-range and sensor filters. Culture details use only measurements nested under the culture record; a measurement with a conflicting explicit `culture_id` is omitted.
