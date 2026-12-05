# Growth Activity — Current Text UI Diagram

Based on `activity_growth.xml` and `GrowthActivity.java` (December 4, 2026).
The page scrolls vertically; bottom navigation remains anchored below it. Content
and action states can vary with data availability, culture status, and user role.

## Screen layout

```text
+------------------------------------------------------------------+
| [← Back]                                                         |
|                                                                  |
| LATEST WEIGHT                                                    |
|   [latest measured individual prawn weight range]                |
|   [measurement date · DOC]                                       |
|   [sample size / availability]                                    |
|                                                                  |
| [Experimental Sample-Range Prediction — hidden by default]       |
| [Harvest Evaluation — hidden by default]                         |
|                                                                  |
| Growth History                                                   |
|   [verified coverage / latest observed sample / sample ranges]   |
|   [low and high measured range chart, when records exist]        |
|   [measurement source and interpretation note]                   |
|                                                                  |
| Growth Estimate                                                  |
|   [Growth progressing / Ready for Partial Harvest]               |
|   [latest verified weight range · date · DOC]                    |
|   [progress or rule-based readiness indicator]                   |
|   [sensor evidence across measured intervals]                     |
|   [feeder logs across measured intervals; motor steps]           |
|                                                                  |
| Possible Harvest / Culture Timing                                |
|   [harvest estimate unavailable; explanation]                    |
|   [target date / days remaining unavailable]                     |
|                                                                  |
| Measurement Collection                                           |
|   [farm-entered records are separate from bundled history]       |
|   [Add Prawn Weight — admin/farmer role]                          |
|                                                                  |
| Culture Information                                              |
|   [culture start date] [DOC] [status] [growth stage]             |
|                                                                  |
| WATER CONDITIONS                                                |
|   [temperature] [salt level] [clarity] [water height]            |
| FARM ADVICE                                                      |
|   [water condition summary]                                      |
| WATER TREND                                                      |
|   [water-condition chart, or more-readings message]              |
|                                                                  |
| [Set Start Date / Start New Culture]                             |
| [Manage Harvest]                                                 |
| [Reset Culture]                                                  |
+------------------------------------------------------------------+
| Bottom navigation                                                |
+------------------------------------------------------------------+
```

## Data and rendering flow

```text
GrowthActivity opens
  ├─ Verified bundled growth measurement history
  │    ├─ coverage summary, latest measured range, observed records
  │    ├─ lower/upper measured-range chart
  │    └─ benchmark progress and harvest availability messaging
  ├─ Firebase /growth and /growth/harvest_records
  │    ├─ culture start/status/harvest metadata and farm measurements
  │    ├─ calculate DOC and provisional elapsed-day growth stage
  │    └─ render active, not-started, harvested, or unavailable state
  ├─ Firebase /settings
  │    └─ water thresholds and overflow limit
  ├─ Firebase /ShrimpHub/history
  │    ├─ latest water readings and condition labels/advice
  │    └─ water-condition trend when at least two usable points exist
  └─ Firebase /ShrimpHub/feedLogs
       └─ count feed events in measurement intervals; amounts are motor steps
```

## Main states and actions

```text
No valid culture start date
  ├─ DOC and stage unavailable; prompt to set start date
  └─ harvest action disabled

Active culture
  ├─ show DOC, stage, measured progress, and water/feeder context
  ├─ admin or farmer can add a farm measurement
  ├─ admin can manage harvest when eligible
  └─ reset clears active culture metadata only

Harvested culture
  ├─ show actual recorded harvest status/date
  ├─ disable harvest and reset actions
  └─ offer Start New Culture

Unavailable culture data
  └─ show unavailable state and disable culture-dependent actions
```

## Interpretation

- Growth stage is provisional and based on elapsed culture days.
- Weight ranges describe sampled individual prawns, not pond biomass or an average.
- The progress reference is a display benchmark; a rule-based readiness indicator is not an ML prediction or probability.
- Water readings and feeder logs provide context and do not directly measure prawn growth. Feeder amounts are motor steps, not grams.
- Harvest estimate remains unavailable without verified outcomes, sufficient independent-culture validation, and an available predictor.
- The experimental prediction and harvest evaluation sections are hidden by default unless explicitly provisioned and made visible.
