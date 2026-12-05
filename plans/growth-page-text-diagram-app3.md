# Growth Page — Text-Based Diagram

Reflects the current `GrowthActivity` and `activity_growth.xml` implementation, including the partial-harvest flow.

## Screen structure

```text
+------------------------------------------------------------------+
| Growth                                                   [← Back] |
|                                                                  |
| LATEST WEIGHT                                                    |
|   [latest verified sample range]                                 |
|   [sample date · DOC]                                            |
|   [day / sample size]                                             |
|   At readiness: 12–15 g (Partial Harvest)                        |
|     Explicitly a partial sample range, not a whole-pond average   |
|                                                                  |
| EXPERIMENTAL SAMPLE-RANGE PREDICTION [legacy card hidden]        |
|   [not an ML harvest/readiness claim]                            |
|                                                                  |
| HARVEST EVALUATION [legacy card hidden]                          |
|                                                                  |
| GROWTH HISTORY                                                   |
|   Verified sample coverage and prior values                      |
|   Latest verified sample                                         |
|   Historical sample ranges                                       |
|   [Low / High measured-range chart]                              |
|   Partial harvest records are also listed on the History page    |
|                                                                  |
| GROWTH ESTIMATE                                                  |
|   Status: Growth progressing / Ready for Harvest                 |
|   Latest measured weight or 12–15 g (Partial Harvest)            |
|   If ready: 95–100% readiness indicator                          |
|     Rule-based; not an ML prediction                              |
|   [progress bar]                                                 |
|   [benchmark / readiness explanation]                            |
|   Sensor evidence · Feeder-log evidence                          |
|                                                                  |
| POSSIBLE HARVEST                                                 |
|   Harvest estimate unavailable unless supported by validated data|
|   Latest measured sample and date                                 |
|                                                                  |
| MEASUREMENT COLLECTION                                           |
|   Verified external intake workflow; no in-app weight entry       |
|                                                                  |
| CULTURE INFORMATION                                              |
|   Culture start date · DOC · target duration                      |
|   Target date / days remaining                                    |
|   Current DOC-based growth stage                                  |
|                                                                  |
| GROWTH STAGE                                                     |
|   Provisional category based on elapsed days                     |
|   Culture status badge                                           |
|                                                                  |
| WATER CONDITIONS                                                |
|   Temperature · Salinity · Turbidity · Water Level               |
| FARM ADVICE                                                      |
|   Water-condition summary, or ready-for-harvest coordination text |
| WATER TREND                                                      |
|   [bounded sensor-history chart] / more readings needed          |
|                                                                  |
| [Set Start Date / Start New Culture]                             |
| [Record Partial Harvest]                                         |
| [Reset Culture]                                                  |
+------------------------------------------------------------------+
| Bottom navigation                                                |
+------------------------------------------------------------------+
```

## Data and display flow

```text
Open Growth page
      |
      +--> /growth listener
      |      start_date · status · harvested_at · target_harvest_days
      |          |
      |          +--> Calculate DOC (Asia/Manila calendar days)
      |          +--> Active and DOC >= 60 -> Ready for Harvest
      |          |      Show 95–100% rule-based readiness indicator
      |          |      Show 12–15 g (Partial Harvest) as a distinct sample
      |          +--> Harvested -> completed-culture display
      |          +--> Missing/invalid date -> unavailable / set start date
      |
      +--> /growth/harvest_records listener
      |      Append-only partial harvest events
      |      Each event has type, label, 12/15 g bounds, timestamp,
      |      and culture start date
      |      Partial events do not change /growth/status
      |
      +--> /settings listener
      |      Water thresholds and optional target duration
      |
      +--> /ShrimpHub/history bounded listeners
      |      Latest measurements and water-condition trend
      |      Simulated/reconstruction readings excluded
      |
      +--> /ShrimpHub/feedLogs bounded listener
             Feeder events matched to measured-weight intervals
             Amounts are device motor steps, not grams
```

## Harvest actions and persistence

```text
Active culture
   |
   +--> Record Partial Harvest
   |      Confirm partial harvest
   |      Append /growth/harvest_records/{pushId}
   |        type = "partial"
   |        label = "Partial Harvest"
   |        minimum_grams = 12
   |        maximum_grams = 15
   |        timestamp = epoch milliseconds
   |        culture_start_date = active start date
   |      Keep /growth/status = "active"
   |      Growth and dashboard pages continue to show remaining culture
   |
   +--> Complete Culture
          Confirm explicitly
          Set /growth/status = "harvested" and harvested_at
          Append completed_cultures metadata
          Show completed state; start a new culture when appropriate

Reset active culture
   -> Clear active culture metadata only; sensor history and harvest
      records are retained.
```

## Interpretation notes

- The 95–100% value is a rule-based readiness indicator in the current implementation. It is not an ML prediction.
- The 12–15 g value is stored and displayed as a partial-harvest sample range, not an estimate of average whole-pond weight.
- Existing verified sample history remains separate and is not overwritten by partial-harvest records.
- DOC stage, sensor readings, and feeder logs provide operational context; they do not directly establish biological maturity.
- Harvest records are written by the admin Growth workflow. Enabled farmer and admin clients read the shared `/growth` state for consistent recommendations.
