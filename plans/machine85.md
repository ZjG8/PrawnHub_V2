# Machine78 Update — Farm Operating Conditions for Harvest Prediction

Project: PrawnHub_V2

## Farm operating targets

Use these farm-defined target conditions:

- Temperature: 24–28 °C
- Salinity: 16–20 ppt
- Turbidity: 0–20 NTU
- Feed amount: 30 g (verify whether per feeding or daily total)
- Feeding frequency: 3–4 times per day
- Feeding interval: approximately 4 hours

These are the operating targets maintained by the farm. Do not present them as universal biological thresholds.

## Harvest prediction inputs

Develop the harvest prediction pipeline using:

1. Historical temperature readings.
2. Historical salinity readings.
3. Historical turbidity readings.
4. Recorded feeding events and actual feed quantities, if available.
5. Weekly measured prawn-weight ranges.
6. Duration and consistency of the operating conditions.

## Feature engineering

For every interval between actual weekly weight measurements, calculate:

- Average temperature.
- Percentage of valid readings within 24–28 °C.
- Average salinity.
- Percentage of valid readings within 16–20 ppt.
- Average turbidity.
- Percentage of valid readings within 0–20 NTU.
- Time spent outside each target range.
- Number of recorded feeding events.
- Total actual recorded feed quantity.
- Average feeding interval, when timestamps support it.
- Previous and current measured weight ranges.
- Days between measurements.

Do not fill missing sensor or feeding records with invented optimal values.

## Growth and harvest prediction

Use actual measured weight changes to estimate future growth.

Estimate when the prawns may reach:
- Approximately 15 g: partial-harvest reference.
- 20–25 g: preferred market-weight reference.
- 25–30 g: final-harvest reference.

Use a suitable model only if the available dataset supports it.

Evaluate whether sensor and feeding features genuinely improve predictions compared with a weight-history-only baseline.

Use chronological or whole-culture validation where possible. Do not use random row splitting that leaks future measurements into training.

If the current dataset is insufficient for sensor-informed training, clearly report that limitation. Do not claim the model is sensor-informed unless the features are actually used in model training and inference.

## Live application integration

- Read actual Firebase sensor history.
- Read actual feeding records, if available.
- Read existing weekly weight measurements.
- Update feature summaries when new data arrives.
- Recalculate estimates only when valid inputs are available.
- Show estimated weight range, days to target, and estimated date only when supported.

## UI

Keep the Harvest Prediction farmer-friendly.

Display:
- Current weight.
- Predicted weight range.
- Harvest stage.
- Estimated days remaining.
- Estimated harvest date, if supported.
- Simple data-quality or prediction status.

Do not add raw sensor cards to the Growth page.

## Integrity

- Preserve all original weight records.
- Never fabricate feeding or sensor data.
- Do not assume the feeder motor's activation equals consumed feed.
- Do not assume 30 g is per feeding until verified.
- Preserve Random Forest v1 and existing safeguards.
- Do not invent a harvest date or claim accuracy without validation.

## Verification

Build the app, run relevant tests, and report:
- Firebase fields and paths used.
- Actual matched sensor and feeding records.
- Features used by the model.
- Model comparison results.
- Prediction provenance and limitations.
- Modified files.