# Codex Prompt: Simplify PrawnHub Growth Page for Farmers

## Project constraints
- Existing Android app uses Java/XML in Android Studio. Preserve the architecture.
- Firebase history path: `/ShrimpHub/history`.
- Grouped records: `timestamp`, `temperature`, `tds`, `turbidity`, `waterLevel`; legacy records may use `param_type`, `rec_val`, `status`.
- History has tens of thousands of records and the Growth page lags. Keep queries bounded and processing off the main thread.
- Never delete or rewrite sensor history.

## Goal
Make the Growth page simple for farmers who are not comfortable with technical terms. Use plain labels, short information, readable text, clear status messages, and minimal cards. Avoid jargon such as “culture-duration progress,” “usable history span,” “sensor-condition compliance,” and “ML status” in the farmer-facing UI.

## Desired layout
1. Back button and title: **Growth**
2. **Growth Progress** card
3. **Culture Information** card
4. **Current Water Conditions** card
5. **Growth Insights** section only if the data supports useful information
6. Existing bottom navigation

Keep Set Start Date, Harvest, and Reset Culture actions clearly separated below the main information.

## Growth Progress
- Remove the circular culture-duration progress indicator.
- Remove the line “Culture-duration progress (planning only).”
- The main progress should reflect a real validated model output based on sensor-history data, if the project has such a model.
- Inspect the current project for a trained compatible model or a validated growth scoring method and verify its expected inputs and preprocessing.
- Do not use elapsed days divided by a fixed duration as biological growth progress.
- Do not invent a percentage or apply arbitrary weights and call it sensor-based ML.
- If no valid model outputs growth progress, show: **“Growth progress is not available yet.”** Supporting text: **“The system needs a validated growth model to estimate progress from water readings.”**
- A water-condition status may be shown separately if the app has verified thresholds. Do not present water quality as biological growth progress.
- If the model predicts only harvest date/days-to-harvest, do not convert that output into a growth percentage unless a documented validated conversion exists.

## Culture Information
Keep this card compact and show:
- **Culture Start Date:** actual saved date, or “Not set”
- **Predicted Harvest Date:** show a date only when a real compatible model successfully produces a valid prediction; otherwise “Not available yet”
- **Days Since Start:** `N days` (optional)
- **Prediction Status:** short plain-language status only when useful, e.g. “Collecting water readings,” “Not enough readings yet,” “Prediction model is not available,” “Prediction updated Oct 28,” or “Prediction could not be calculated.”

Use the exact label **“Predicted Harvest Date:”**, not “ML-predicted harvest date.”
Do not display “usable history span” or technical model details to farmers. If the start date is missing, show “Not set” and make Set Start Date obvious.
The project intends to predict harvest timing from sensor-history patterns after approximately one month of data collection. That month is a data-collection/readiness milestone, not the harvest date. Do not substitute culture start date + 30 days as the predicted harvest date.
A predicted date is an estimate and does not prove the prawns are ready to harvest.

## Current Water Conditions
Show the latest valid history values:
- **Temperature:** value with °C
- **Salinity:** use the project's verified unit/conversion
- **Turbidity:** use the project's verified calibrated unit
- **Water Level:** use the unit actually produced by the ESP32

Read the newest valid timestamp from `/ShrimpHub/history`. Support grouped and legacy records if the existing app supports them. Missing/invalid values should show “Unavailable,” not zero or fabricated values. Show “Normal” / “Check water” only if backed by configured verified thresholds.

## Growth Insights
- Show a short trend summary only if a documented calculation supports it.
- A small bounded chart may be used if it helps the farmer understand changes.
- If there is insufficient data, show “More water readings are needed to show a trend.”
- Avoid the term “sensor-condition compliance” in the main UI. If showing a condition score, call it **Water Condition** and explain it describes water readings, not prawn size or weight.

## ML prediction integrity
- Inspect whether a trained model and preprocessing pipeline exist.
- Verify the target (harvest date, days-to-harvest, growth stage, or other), input features, and Android compatibility.
- If a valid model exists, use its real output.
- If missing, incompatible, unvalidated, or history is insufficient, show “Not available yet” and the real reason in plain language.
- Do not invent predictions, accuracy, confidence, or growth stages.
- Sensor readings do not directly measure prawn size/weight.
- Respect `dataStatus` labels such as `simulated_reconstruction`; do not silently present simulated history as real data or train on it as real data.

## Performance and Firebase safety
- Do not parse the entire history node whenever Growth opens.
- Use a bounded, documented query/window sufficient for the real model input and recent water conditions.
- Do not log the whole snapshot or every record/chart point.
- Perform feature preparation, aggregation, and inference off the main thread.
- Downsample chart display points if needed, but do not alter model inputs unless consistent with model training preprocessing.
- Prevent duplicate listeners and remove listeners at the proper lifecycle point.
- Show loading, empty, error, and prediction-unavailable states.
- Never delete, overwrite, or bulk-rewrite `/ShrimpHub/history`.
- Do not change ESP32 firmware/schema unless a verified compatibility issue requires it.

## Actions
- **Set Start Date:** choose and save the actual culture start date.
- **Harvest:** confirm before marking the culture harvested; preserve sensor history.
- **Reset Culture:** confirm and explain what resets; never delete history.
- Do not reset culture metadata automatically when the page opens.

## Required work
1. Explain the actual cause(s) of lag before the fix.
2. State whether a valid model exists and whether it can produce harvest prediction and growth progress.
3. Update only necessary Java/XML/resources and related helpers.
4. Ensure values/statuses come from real data or clearly identified model states.
5. Build and run relevant tests; report actual results. Do not claim emulator/live Firebase testing unless performed.
6. List changed files and manual test steps.
7. Test missing start date, insufficient history, unavailable model, valid model output, missing sensor fields, large history, and repeated navigation.

## Design principle
Keep the page calm and easy for non-technical farmers. Prioritize these labels:
- Growth Progress
- Culture Information
- Culture Start Date
- Predicted Harvest Date
- Days Since Start
- Prediction Status
- Current Water Conditions
- Growth Insights

Growth Progress must use real validated model output if available. Never use a fixed-duration circle or invented percentage as a substitute for sensor-based prediction.
