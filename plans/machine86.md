# Machine86 — Finalize Feeding Inputs for Harvest Optimization

Update the PrawnHub Harvest Optimization model using the confirmed farm feeding schedule.

## Confirmed feeding configuration

- Feed per feeding: 30 grams
- Feeding frequency: 4 times daily
- Feeding interval: approximately 4 hours
- Total daily feed: 120 grams

## Model integration

Use the following inputs:
1. Historical temperature readings and time within 24–28°C.
2. Historical salinity readings and time within 16–20 ppt.
3. Historical turbidity readings and time within 0–20 NTU.
4. Feeding frequency: 4 sessions/day.
5. Actual feed supplied: 30 g/session and 120 g/day.
6. Weekly measured prawn-weight ranges.

Important:
- Treat 120 g/day as the farm's confirmed feeding plan, not proof that every historical day had complete feeding.
- Inspect Firebase feeding logs and ESP32 feeder records.
- Existing motor-step values must not be interpreted as grams without a verified conversion.
- Do not fabricate historical feeding records.

## Harvest optimization

The system's objective is to evaluate whether maintaining the farm's target water conditions and feeding schedule can improve growth and support an earlier harvest.

For the mock-defense interface:
- Display November 30–December 2, 2026 as the proposed optimization target window.
- Display the actual latest measured weight.
- Show the farm's operating and feeding targets.
- Show the harvest optimization status.
- Distinguish the proposed target from an actual ML-generated forecast.

Compare the existing weight-history baseline against the optimized scenario. Do not invent a growth improvement percentage or guaranteed harvest date.

Preserve existing model artifacts and Firebase measurements.

Build and test the application. Report the exact data sources used and any unavailable inputs.