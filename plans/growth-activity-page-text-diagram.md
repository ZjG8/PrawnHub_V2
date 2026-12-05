# Growth Activity — Current Text-Based UI Diagram

Current structure based on `activity_growth.xml` and `GrowthActivity.java` (December 5, 2026). The main content scrolls vertically; bottom navigation stays anchored. Section visibility and displayed values depend on culture state, available records, and user role.

## Screen layout

```text
+------------------------------------------------------------------+
| [<- Back]                                                        |
|                                                                  |
| LATEST WEIGHT                                                    |
|   [latest selected measured sample range]                        |
|   [measurement date · DOC]                                       |
|   [sample size, when available]                                   |
|                                                                  |
| [Experimental Sample-Range Prediction — hidden]                  |
| [Harvest Evaluation — hidden]                                    |
|                                                                  |
| GROWTH HISTORY                                                   |
|   [measurement coverage]                                         |
|   [latest observed measurement summary]                           |
|   [low/high measured range chart]                                 |
|                                                                  |
| GROWTH ESTIMATE                                                  |
|   [growth progress / rule-based partial-harvest status]          |
|   [latest measured range, date, and DOC]                          |
|   [progress against 20 g display reference]                      |
|   [sensor and feeder context, when loaded]                        |
|                                                                  |
| POSSIBLE HARVEST                                                 |
|   [harvest estimate status and explanation]                      |
|   [latest measured range and date, when applicable]              |
|   [target date / days remaining when available]                  |
|                                                                  |
| [View Previous Culture History — when archives exist]            |
|                                                                  |
| MEASUREMENT COLLECTION                                           |
|   [measurement source and interpretation note]                   |
|   [Add Prawn Weight — active culture, Farmer/Admin role]          |
|                                                                  |
| CULTURE INFORMATION [currently hidden by layout/visibility logic] |
|   [culture start date] [DOC] [status] [timing] [growth stage]     |
|                                                                  |
| [Growth Stage details — hidden]                                   |
| [Water conditions — hidden]                                       |
| [Farm Advice — hidden]                                            |
| [Water Trend chart/message — hidden unless applicable]            |
|                                                                  |
| [Set Start Date / Start New Culture]                             |
| [Manage Harvest]                                                 |
| [Reset Culture]                                                  |
+------------------------------------------------------------------+
| Bottom navigation                                                |
+------------------------------------------------------------------+
```

## Measurement and data flow

```text
Growth Activity opens
  +-- /growth/latest_measurement
  |     +-- current/latest measured pointer and metadata
  |     +-- matching Oct 1 start + Dec 3 date + DOC63 value is
  |         normalized to the corrected 9–11 g range in memory
  +-- /growth/cultures
  |     +-- select newest active culture; otherwise newest harvested
  |     +-- load initial and nested culture measurements
  |     +-- select and sort measurement events by DOC for display
  |     +-- matching stale DOC63 range is rendered as 9–11 g
  +-- /growth/completed_cultures
  |     +-- read legacy completed-culture summaries
  |     +-- merge by identical culture ID or exact start date plus
  |         harvest timestamp; sort newest harvest first
  |     +-- legacy summary alone has no measurement history
  +-- /growth/harvest_records
  |     +-- partial harvest metadata; culture remains active
  +-- verified bundled sample-range history
  |     +-- observed measurements, coverage, chart and benchmark data
  +-- /settings
  |     +-- water-condition thresholds and target duration
  +-- /ShrimpHub/history and /ShrimpHub/feedLogs
        +-- sensor/water trends and feeder-event context
```

## Previous Culture History dialog

```text
Previous Culture History
  +-- list item: start date · harvest date
  +-- selected culture:
        +-- start date
        +-- harvest date
        +-- duration calculated from those dates (DOC when valid)
        +-- completed status
        +-- saved culture-linked sample ranges, if present
        +-- otherwise: no recorded growth measurements available
```

For the legacy summary with start date `2026-10-01` and harvest timestamp
`1796267199991`, the timestamp corresponds to December 3, 2026 in Manila;
the date difference is DOC63. The legacy `days_of_culture` field is not used
to calculate the displayed duration. DOC63 weight appears in archived history
only when an actual culture-linked measurement record is loaded; the summary
record by itself does not establish the measurement.

## Main culture states

```text
No culture
  +-- growth timing is unavailable
  +-- start action opens start-date and initial-weight forms

Active culture
  +-- show selected measurements, progress, context and harvest status
  +-- Farmer/Admin may add a measurement
  +-- Admin harvest controls depend on eligibility
  +-- reset affects active culture metadata

Harvested culture
  +-- retain its nested measurements and actual harvested status/date
  +-- hide growth estimate and measurement-entry controls
  +-- disable harvest/reset; allow a new culture

Archived culture
  +-- read-only history dialog; legacy summaries may have no measurements
```

## Interpretation notes

- Weight ranges are measured ranges among sampled individual prawns, not pond biomass or a pond-wide average.
- The corrected DOC63 measurement is 9–11 g for the October 1 culture and December 3 measurement date; it is not an ML prediction.
- The 20 g progress reference is a display benchmark, not a universal biological or harvest threshold.
- Growth stage uses elapsed culture days. Sensor readings and feeder logs provide context and do not directly measure prawn growth; feed amounts are motor steps.
- Harvest timing and experimental prediction remain unavailable unless the necessary validated outcomes/model are provisioned.
