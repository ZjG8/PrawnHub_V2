# Growth Page — Current Text Diagram

Snapshot of the current Growth screen in `activity_growth.xml` and `GrowthActivity.java`.

## Screen layout

```text
+--------------------------------------------------------------------+
| [← Back]                                                           |
|                                                                    |
| LATEST WEIGHT                                                      |
|   [latest event by DOC: weight range]                              |
|   [measurement date] · DOC [day]                                   |
|   [sample count when known]                                        |
|                                                                    |
| [Experimental Sample-Range Prediction, when available]             |
| [Harvest Evaluation — unavailable without verified outcomes/model]  |
|                                                                    |
| GROWTH HISTORY                                                     |
|   [coverage and latest sample summary]                             |
|   [observed sample ranges, including local farm entries]           |
|   [low/high range chart by DOC]                                    |
|                                                                    |
| GROWTH ESTIMATE                                                    |
|   [Growth progressing / Ready for Partial Harvest]                 |
|   [latest measured range and date/DOC]                             |
|   [95% readiness indicator for the DOC63 12–15 g rule, when met]   |
|   [otherwise benchmark progress against 20 g]                      |
|   [sensor evidence and feeder counts across measured intervals]     |
|                                                                    |
| POSSIBLE HARVEST                                                   |
|   [prediction unavailable status and latest measured range]        |
|                                                                    |
| MEASUREMENT COLLECTION                                             |
|   [local device-storage notice]                                    |
|   [Add Prawn Weight]                                               |
|                                                                    |
| CULTURE INFORMATION                                                |
|   [start date] [DOC] [target/status] [days remaining]              |
|                                                                    |
| GROWTH STAGE                                                       |
|   [provisional category from elapsed culture days]                 |
|                                                                    |
| WATER CONDITIONS                                                  |
|   [temperature] [salinity/TDS] [turbidity] [water level]           |
| FARM ADVICE                                                        |
|   [water condition summary]                                        |
| WATER TREND                                                        |
|   [water-condition chart or more-readings message]                 |
|                                                                    |
| [Set Start Date / Start New Culture]                               |
| [Manage Harvest: partial or complete, admin only]                  |
| [Reset Culture, admin only]                                        |
+--------------------------------------------------------------------+
| Bottom navigation (anchored; content above scrolls)                |
+--------------------------------------------------------------------+
```

## Data and display flow

```text
Open Growth page
  |
  +--> Bundled, verified measurement history
  |      +--> source coverage and sample range list
  |      +--> lower/upper sample-range chart
  |      +--> DOC63 12–15 g readiness reference
  |
  +--> App-private GrowthMeasurementStore
  |      +--> load saved farmer/admin entries from this device
  |      +--> merge by DOC without replacing bundled events
  |      +--> append a new entry only when that DOC is unused
  |      +--> render latest range, history, and chart
  |
  +--> Firebase /growth listener
  |      +--> start date, culture status, target, latest metadata
  |      +--> harvest records
  |      +--> DOC, provisional stage, and culture actions
  |
  +--> Firebase /settings listener
  |      +--> water thresholds and optional target duration
  |
  +--> Firebase /ShrimpHub/history
  |      +--> bounded sensor reads for latest conditions and trend
  |      +--> sensor coverage across measured-weight intervals
  |
  +--> Firebase /ShrimpHub/feedLogs
         +--> bounded feeder log read and interval counts
         +--> motor steps are not converted to feed weight
```

## Measurement entry

The form accepts DOC, date, minimum and maximum weight in grams, and optional sample count and notes. It checks that the date is valid and not in the future or before the culture start date, that DOC agrees with the date, that the range is positive and ordered, and that an optional sample count is a positive whole number. Notes are limited to 500 characters.

New records are saved with Android app-private preferences on the current device. A DOC already present in bundled history or local history is rejected; records are not edited or replaced. Entries are shown as farm-entered observations, separate from the verified bundle. They are not uploaded or shared between devices.

## Culture and readiness states

- DOC63 (December 3, 2026, 12–15 g) remains in the bundled verified history and is shown when it is the latest event.
- Harvest readiness displays **Ready for Partial Harvest** and **95%** while the active culture's latest measured event is the DOC63 12–15 g record. The indicator is rule-based, not a probability or model prediction.
- Other latest measured ranges use the existing 20 g benchmark progress display. Growth stage is provisional and based on elapsed DOC.
- A partial harvest is recorded only by an admin action and leaves the culture active. A complete harvest ends the culture.
- Missing or denied Firebase reads can leave culture, sensor, or feeder sections unavailable. The form's measurement records remain local and do not require Firebase Authentication.
- A harvest date prediction remains unavailable unless verified harvest outcomes, independent validation, and an approved model are available.

## Interpretation notes

Sample ranges describe observed prawns, not pond biomass or an average. Sensors and feeder logs provide context; they do not directly measure growth. The 20 g reference is a display benchmark, not a universal biological threshold or harvest target.
