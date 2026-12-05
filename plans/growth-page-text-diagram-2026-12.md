# Growth Page — Text-Based Diagram (Current)

Current screen structure and data flow based on `GrowthActivity` and `activity_growth.xml` (December 3, 2026).

## Screen layout

```text
+------------------------------------------------------------------+
| [<- Back]                                                        |
|                                                                  |
| LATEST WEIGHT                                                    |
|   [latest verified individual prawn range]                       |
|   [measurement date] · [DOC]                                     |
|   [sample size, when available]                                  |
|                                                                  |
| [Experimental sample-range card — hidden unless available]       |
| [Harvest Evaluation — unavailable until validated outcomes/model]|
|                                                                  |
| GROWTH HISTORY                                                   |
|   [measurement coverage / latest verified sample]                |
|   [observed sample ranges]                                       |
|   [measured lower + upper range chart]                            |
|                                                                  |
| GROWTH ESTIMATE                                                  |
|   [Growth progressing / Ready for Partial Harvest]               |
|   [latest measured weight range + date/DOC]                       |
|   [progress bar vs. 20 g reference; benchmark only]               |
|   [sensor evidence counts across measurement intervals]          |
|   [feeder log counts across measurement intervals]               |
|                                                                  |
| POSSIBLE HARVEST                                                 |
|   [prediction unavailable status and latest measured range]      |
|                                                                  |
| MEASUREMENT COLLECTION                                           |
|   [in-app entry unavailable; use verified farm intake workflow]  |
|                                                                  |
| CULTURE INFORMATION                                              |
|   [start date] [DOC] [harvest estimate/status] [days remaining]  |
|   [growth stage]                                                 |
|                                                                  |
| GROWTH STAGE                                                     |
|   [provisional category from elapsed culture days]               |
|                                                                  |
| WATER CONDITIONS                                                |
|   [temperature] [salinity/TDS] [turbidity] [water level]         |
| FARM ADVICE                                                      |
|   [water condition summary]                                      |
| WATER TREND                                                      |
|   [water-condition score chart, or more-readings message]        |
|                                                                  |
| [Record Latest Measurement — admin, active culture, no saved one]|
| [Set Start Date / Start New Culture]                             |
| [Record Partial Harvest / Complete Culture]                      |
| [Reset Culture — active culture only]                             |
+------------------------------------------------------------------+
| Bottom navigation (anchored; content above scrolls)              |
+------------------------------------------------------------------+
```

## Data and display flow

```text
Open Growth page
  |
  +--> Verified bundled growth measurement history
  |      +--> coverage, latest verified sample, observed ranges
  |      +--> lower/upper sample-range history chart
  |      +--> benchmark progress from latest measured range
  |      +--> if coverage insufficient: harvest estimate unavailable
  |
  +--> Firebase /growth listener
  |      +--> culture start date/status/harvest metadata
  |      +--> latest_measurement and harvest_records
  |      +--> calculate DOC and provisional elapsed-day stage
  |      +--> render harvested / active / not-started / unavailable state
  |
  +--> Firebase /settings listener
  |      +--> water thresholds and overflow limit
  |      +--> optional target duration
  |
  +--> Firebase /ShrimpHub/history (bounded sensor queries)
  |      +--> latest water readings and water condition labels/advice
  |      +--> water-condition trend chart (requires >=2 usable readings)
  |      +--> match available sensor coverage to measured-weight intervals
  |
  +--> Firebase /ShrimpHub/feedLogs (bounded query)
         +--> count feeder events within measured-weight intervals
         +--> display amounts as motor steps, not grams
```

## Culture and action states

```text
No valid start date
  -> DOC/stage unavailable; prompt to set a start date
  -> harvest action disabled

Active culture
  -> show DOC, provisional stage, measured progress, water and feeder context
  -> admin may record the verified latest measurement when eligible
  -> partial harvest records an event and leaves culture active
  -> complete harvest marks culture harvested and records completion
  -> reset clears active culture metadata; sensor history remains

Harvested culture
  -> show actual harvest status/date, not an ML harvest prediction
  -> start new culture is available; reset/harvest actions are disabled

Unavailable culture data
  -> show data-unavailable state and disable culture actions
```

## Interpretation notes

- The 20 g progress reference is a display benchmark, not a universal biological threshold, harvest target, or readiness measure.
- Growth stage is provisional and based on elapsed culture days; it does not assess prawn size or maturity.
- Sensor readings and feeder logs provide context across measurement intervals; they do not directly measure growth. Feeder amounts are motor steps.
- Harvest prediction is unavailable until verified outcomes, independent-culture validation, and a suitable predictor are available.
- Experimental sample-range prediction is hidden unless provisioned and available; its endpoints must not be treated as individual weights or population bounds.
- In-app measurement entry is unavailable; the screen points to the verified farm intake workflow.
