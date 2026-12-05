# PrawnHub — Live Sensor-Informed Growth and Harvest Prediction

Inspect the existing Android project and ML pipeline before making changes.

## Objective
Make Growth Estimate and Harvest Prediction automatically update using actual historical Firebase sensor readings and verified prawn weight measurements.

## Data inputs
Retrieve historical Firebase data:
- Temperature
- Salinity
- Turbidity
- Timestamps

Combine these with:
- Culture day (DOC)
- Actual measured minimum and maximum prawn weights
- Sampling dates
- Sample sizes

Use historical sensor readings aligned with each weight sampling period. Do not simply use the latest sensor reading as a replacement for historical exposure.

## Growth Estimate
Develop a sensor-informed research model that estimates the low and high prawn weight endpoints.

Requirements:
- Use actual Firebase history.
- Use actual measured weight samples as targets.
- Automatically refresh the estimate when new valid data becomes available.
- Display the latest calculated result.
- Never fabricate missing measurements.
- Do not reuse the existing DOC49 curve output as if it were sensor-informed.
- Compare against the existing Logistic/Gompertz baseline.
- Evaluate whether sensor inputs actually improve performance.

## Harvest Prediction
Investigate whether the available model and data can estimate when the prawns may reach:
- Approximately 15 g
- 20–25 g
- 25–30 g

These are provisional farm/market reference ranges.

Only display an estimated harvest window if the model supports it through appropriate validation.

If there is insufficient evidence, show a short status instead of an invented date.

## Live update behavior
- Listen for new Firebase sensor records.
- Refresh sensor features when new readings arrive.
- Recalculate estimates only when valid input data is available.
- Avoid recalculating on every UI redraw.
- Show the last successful calculation time.
- Handle missing, stale, or disconnected sensor data safely.

## Growth page UI
Keep only:
1. Latest Weight
2. Growth History
3. Growth Estimate
4. Harvest Prediction

Remove:
- Long research explanations
- Advanced Model Details from the main page
- Separate experimental warning at the top
- Long harvest-reference descriptions
- Water-condition display cards

Use large numbers, simple English, and minimal text.

## Critical ML safeguards
There are currently only six measured weight events from one legacy chronology.

Do not claim that a sensor-informed model is validated or more accurate without appropriate evaluation.

Do not create synthetic weight labels or fake harvest outcomes.

Preserve the existing Random Forest v1 and Logistic/Gompertz research artifacts.

Do not bypass prediction safeguards just to populate the UI.

## Final report
Tell me:
1. How many Firebase sensor records were retrieved.
2. How many weight events were successfully matched.
3. Whether a sensor-informed model could actually be trained and evaluated.
4. Whether live estimates work.
5. Whether harvest prediction is supported.
6. What files were changed.
7. Whether Android tests and build passed.

Do not modify unrelated screens, ESP32 firmware, Firebase control paths, or existing working features.