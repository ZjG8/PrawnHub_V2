# Codex Task: Set the Default Growth Screen After Harvesting

## Objective

Update the PrawnHub Growth Activity so that, when the current culture has been harvested, the default Growth screen displays these three sections:

1. Latest Weight
2. Growth History
3. Possible Harvest / Culture Timing

These sections should become the primary visible content after harvesting.

## 1. Latest Weight

Display the latest verified measured individual prawn weight range from the harvested culture.

Show:
- Latest measured weight range.
- Measurement date and DOC.
- Sample size, if recorded.
- If sample size is unavailable, display "Sample size unavailable."

Important:
- Use actual saved measurements only.
- Do not replace measured values with ML predictions.
- Do not invent sample sizes or measurement dates.
- Preserve the original measurement units and correct range.
- If no verified measurement exists, display an appropriate unavailable state.

## 2. Growth History

Keep the previous culture's historical measurements visible after harvesting.

Display:
- Verified measurement coverage.
- Latest observed sample.
- Historical measured weight ranges.
- Low and high measured range chart, when records exist.
- Measurement source and interpretation note.

Requirements:
- Preserve all existing historical records.
- Do not erase or reset the chart after harvesting.
- Do not treat predicted values as actual measurements.
- Clearly distinguish measured sample ranges from pond-wide average weights.
- Do not include measurements from a future culture in the previous culture's history.

## 3. Possible Harvest / Culture Timing

After harvesting, display an unavailable state instead of calculating a new harvest estimate from the harvested culture.

Display:
- "Harvest estimate unavailable."
- Explanation: "The previous culture has been harvested. Start a new culture to calculate growth and possible harvest timing."
- Target harvest date: unavailable.
- Days remaining: unavailable.

Do not calculate harvest timing using the previous culture's start date after it has been harvested.

## 4. Hide These Sections by Default After Harvesting

The following sections should remain hidden by default:

- Experimental Sample-Range Prediction
- Harvest Evaluation

Do not delete their existing functionality or stored data. Only change their default visibility for the harvested-culture state.

## 5. New Culture Behavior

When the user starts a new culture:

- Switch the Growth screen to the active-culture presentation.
- Use the new culture's own start date and DOC0 measurement.
- Calculate growth and possible harvest timing from the new culture's records only.
- Do not carry over the previous culture's DOC, measurements, predictions, or harvest estimates.
- Preserve the previous harvested culture and its history.

## 6. UI and Scope Restrictions

- Keep the existing PrawnHub design language.
- Make the three requested sections the primary visible sections after harvesting.
- Avoid unnecessary cards, duplicate information, and diagnostic counts.
- Preserve existing navigation and working Growth functionality.
- Do not change Dashboard, History, Settings, Admin features, Firebase authentication, ESP32 firmware, or sensor functionality.
- Do not delete or migrate Firebase data.
- Modify only Growth-related files unless another dependency is absolutely necessary. If so, explain it before modifying it.

## 7. Verification

Test these states:

1. Active culture: existing active-culture behavior remains unchanged.
2. Harvested culture: the three requested sections appear by default.
3. Harvested culture with no measurements: show honest unavailable states.
4. New culture started: show only the new culture's active measurements and timing.
5. Previous harvested culture: its historical measurements remain preserved and accessible.

Run `assembleDebug` and `git diff --check`.

## Final Report

List:
- Files modified.
- How the harvested state is detected.
- How the three sections become the default.
- How previous culture history is preserved.
- Build and test results.

Do not modify unrelated application features.