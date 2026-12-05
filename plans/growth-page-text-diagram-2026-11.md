# Growth Page — Current Text Diagram

Reflects `GrowthActivity` and `activity_growth.xml` after the Growth-page implementation. The page is vertically scrollable; the bottom navigation remains anchored at the bottom.

## Screen layout

```text
+------------------------------------------------------------------+
| [<- Back]                                                        |
|                                                                  |
| EXPERIMENTAL SAMPLE-RANGE PREDICTION                             |
|   [minimum - maximum g sample range]                             |
|   DOC / model ID / version / experimental status                 |
|   Warning: representative weekly sample endpoints, not individual|
|            weights or actual population bounds; not validated for|
|            farm, feeding, or harvest decisions.                  |
|                                                                  |
| GROWTH PROGRESS                                                   |
|   [progress toward configured harvest target]                    |
|   [progress explanation / target status]                         |
|   [horizontal progress bar]                                       |
|   Harvest date is an estimate; check actual prawn size/condition. |
|                                                                  |
| CULTURE INFORMATION                                               |
|   Culture Start Date                                              |
|   Days of Farming (DOC)                                           |
|   Harvest Target + estimated target date                          |
|   Days Remaining                                                   |
|   Current Growth Stage (DOC category)                             |
|                                                                  |
| GROWTH STAGE                                                      |
|   Stage is based on elapsed days since culture start.             |
|   [culture status badge]                                          |
|                                                                  |
| WATER CONDITIONS                                                  |
|   Temperature   | Salinity/TDS | Turbidity | Water Level          |
|                                                                  |
| FARM ADVICE                                                       |
|   [summary of available water conditions]                         |
|                                                                  |
| WATER TREND                                                       |
|   [water-condition score line chart, when enough records exist]   |
|   [otherwise: more readings needed]                               |
|                                                                  |
| [Set Start Date / Start New Culture]                              |
| [Harvest] (enabled only when target reached for active culture)   |
| [Reset Culture] (active culture only; does not erase history)     |
+------------------------------------------------------------------+
| Bottom navigation                                                 |
+------------------------------------------------------------------+
```

## Data and update flow

```text
Open Growth page
      |
      +--> Load and verify pinned endpoint-range model assets
      |      app/src/main/assets/ml/endpoint_range_rf_v1.manifest.properties
      |      app/src/main/assets/ml/endpoint_range_rf_v1.tsv
      |      ID/version/hash/schema checks; fail closed on any failure
      |
      +--> Firebase /growth listener
      |      start_date, status, harvested_at, target_harvest_days
      |           |
      |           +--> Parse strict yyyy-MM-dd in Asia/Manila
      |           +--> Calculate DOC from start date and current time
      |           +--> If active and valid: DOC -> endpoint RF -> min/max
      |           |      Supported only for DOC 0..45; no extrapolation
      |           |      Model input is DOC only (not harvest target/history)
      |           +--> If missing, inactive, harvested, invalid, outside
      |                  range, or model failure: show unavailable reason
      |
      +--> Firebase /settings listener
      |      thresholds + target harvest days
      |           +--> target days -> progress / remaining-days estimate
      |           +--> thresholds -> water status and farm-advice summary
      |
      +--> Firebase /ShrimpHub/history bounded listeners
             +--> latest readings -> current water-condition labels/advice
             +--> recent trend records -> bucketed water-condition chart
             +--> simulated/reconstruction records excluded
             +--> sensor history is environmental context, not growth data
```

## Culture actions and states

```text
No valid start date
  -> Prediction unavailable; prompt to set a start date

Set Start Date
  -> Reject future date -> confirm -> write /growth/start_date and active status

Active culture
  -> Show DOC stage, target progress, water data, and model result if supported
  -> Harvest button enabled only after configured target is reached
  -> Reset clears active culture metadata only; history is retained

Harvest
  -> Confirm -> record harvested status/time and completed-culture metadata
  -> Disable active-culture actions; show completed state
```

The endpoint model is experimental and trained from six observations from one culture. Its outputs are sample-range endpoints, not individual-prawn weights, pond biomass, validated biological growth, or harvest advice. The harvest-target progress estimate is separate from the endpoint model.
