# PrawnHub — Growth Estimate and Harvest Prediction UI Fix

Modify only the existing Growth page and necessary ML integration files.

## 1. Growth Estimate

Remove the large "EXPERIMENTAL" label.

Do not show "Not available" when the existing research curve outputs can be calculated.

Display:

**Growth Estimate**

LOW: 1.18–1.19 g

HIGH: 1.47–1.50 g

DAY 49

Use large numbers and maximize the available card space.

These values must come from the existing Logistic and Gompertz research calculations, not arbitrary hardcoded values.

Do not bypass model safeguards or label these outputs as validated predictions. Include a small, unobtrusive note elsewhere in the section: "Research estimate — not yet validated."

## 2. Harvest Prediction

Add a simple Harvest Prediction section below Growth Estimate.

Use the actual farm weight records and available historical Firebase sensor data:
- Temperature
- Salinity
- Turbidity
- Culture day
- Actual measured weight ranges

Use the existing harvest reference values:
- Around 15 g: partial-harvest reference
- 20–25 g: preferred marketable-weight reference
- 25–30 g: final-harvest reference

These are provisional farm/market references, not universal biological thresholds.

## 3. Harvest prediction calculation

First inspect the existing ML pipeline and available data.

Determine whether a defensible harvest-time estimate can be calculated.

Requirements:
- Do not invent harvest dates.
- Do not use synthetic weight observations.
- Do not assume the existing DOC49 curve can reliably predict when prawns reach 15–25 g.
- Do not extrapolate unsupported growth curves.
- Do not use current sensor readings as a substitute for historical sensor exposure.
- Use aligned historical sensor features only if the records support it.

If the data cannot support a harvest date, show:

"More growth data needed"

Do not leave a blank card or display a fake date.

If a supported prediction can be produced, show an estimated harvest window and clearly identify its uncertainty and evidence.

## 4. UI requirements

Keep the page minimal:
1. Latest Weight
2. Growth History
3. Growth Estimate
4. Harvest Prediction

Use simple English, large values, and short labels.

Remove Advanced Model Details from the visible page.

## 5. Protection

Preserve existing model artifacts and safeguards. Do not modify ESP32 controls, Firebase control paths, History, Login, Admin, or Reports.

Run ML tests and Android build. Report the actual prediction method, inputs, outputs, limitations, and changed files.

Do not claim a harvest prediction was successfully generated unless the model actually supports it.