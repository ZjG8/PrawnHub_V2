# Growth Page — Text-Based Diagram

Reflects the current Growth page behavior in `GrowthActivity`.

## Data and display flow

```text
                         GROWTH PAGE
                              |
            +-----------------+------------------+
            |                                    |
       CULTURE DATA                         FARM DATA
    Firebase: /growth                  Firebase: /ShrimpHub/history
    Firebase: /settings                Firebase: /ShrimpHub/feedLogs
            |                                    |
            v                                    v
  Start date, status,                  Latest water readings
  harvest target days                  + water condition trend
            |                         + feeder activity during
            |                           measured intervals
            v                                    |
  Calculate days of culture                      |
  (DOC) and provisional stage                    |
            |                                    |
            +-- No start date -> prompt to set one
            +-- Invalid/unavailable data -> show unavailable
            +-- Active culture -> show DOC, stage, advice
            +-- Harvested -> show completion status
                                                 |
                                                 v
                                  VERIFIED MEASUREMENT HISTORY
                                  Sample weight ranges by DOC
                                  + latest measured sample
                                  + history chart
                                                 |
                                                 v
                                  Weight benchmark progress
                                  against a 20 g reference
                                  (not a harvest-readiness score)

            CULTURE ACTIONS
            +-- Set start date -> save active culture
            +-- Mark harvested -> save actual harvest date
            +-- Reset active culture -> clear culture metadata
                                         (sensor history remains)

            PREDICTION STATUS
            +-- Biological growth / harvest prediction:
                unavailable until an approved model is available
```

## Data sources and meaning

- `/growth`: culture start date, status, harvest date, and optional target duration.
- `/settings`: water condition thresholds and optional target harvest duration.
- `/ShrimpHub/history`: bounded sensor history for current readings and the water-condition trend. Simulated and reconstruction records are excluded.
- `/ShrimpHub/feedLogs`: recent feeder events, counted within verified sample measurement intervals. Recorded amounts are motor steps, not grams.
- Bundled, verified measurement history: sample ranges, dates, and days of culture (DOC).

Water readings and feeder logs are environmental context. They do not directly measure prawn growth. The 20 g reference is a benchmark only, not a universal biological threshold or harvest target.
