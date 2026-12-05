# PrawnHub — Integrate Firebase Sensor History into Growth Machine Learning

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Improve the Growth Machine Learning pipeline by using historical sensor readings from Firebase as reference inputs for growth analysis.

The following sensor data should be used:
- Temperature
- Salinity (TDS sensor reading, using the existing conversion logic)
- Turbidity

These readings are ML inputs only. Do NOT display water-condition cards or sensor readings on the Growth page.

## 1. Retrieve historical sensor data

Read historical records from the existing Firebase sensor history.

Use:
- Temperature
- Salinity
- Turbidity
- Timestamp
- Culture day (DOC), when available or reliably derived

Use historical readings, not just the latest sensor values.

## 2. Match sensor readings with actual weight samples

Use the six existing verified weight sampling events:

- DOC0: 0.7–1 mg
- DOC7: 10–15 mg
- DOC14: 80–250 mg
- DOC21: 0.6–0.8 g
- DOC30: 0.8–1.0 g
- DOC45: 1.2–1.5 g

For each weight sampling event, calculate appropriate historical sensor features from the readings before that sampling date.

Possible features:
- Average temperature
- Minimum and maximum temperature
- Average salinity
- Minimum and maximum salinity
- Average turbidity
- Minimum and maximum turbidity

Document the time window used for each sample. Handle missing sensor readings without inventing values.

## 3. Machine-learning evaluation

First inspect the available dataset and existing ML pipeline.

Determine whether the historical sensor records can be reliably matched to all six weight samples.

If the data is sufficient for exploratory analysis:
- Create a sensor-informed growth research dataset.
- Analyze relationships between sensor conditions and measured weight ranges.
- Compare the existing DOC-only research approach with the sensor-informed approach where technically meaningful.

Important:
- Six observations from one chronology are not enough for reliable independent validation.
- Do not claim improved accuracy without evidence.
- Do not fabricate training samples.
- Do not generate unsupported harvest dates.
- Do not claim that sensor variables improve prediction just because they are included.

If the data is insufficient, clearly report what is missing and keep the sensor-informed model experimental.

## 4. Growth page

Keep the existing minimal three-section design:
1. Latest Weight
2. Growth History
3. Growth Estimate

Do not display temperature, salinity, or turbidity cards.

Keep the existing DOC49 result clearly labeled EXPERIMENTAL unless a new model passes appropriate evaluation.

## 5. Protection requirements

- Do not modify ESP32 firmware.
- Do not modify Firebase device-control paths.
- Do not change pump, feeder, aerator, filter, or motor controls.
- Do not modify History, authentication, Admin, or Reports.
- Preserve existing Random Forest v1 artifacts and safeguards.
- Do not overwrite existing weight observations.
- Keep research datasets and artifacts reproducible.

## 6. Final verification

Run the relevant ML tests and Android build if application code changes.

Report:
- Number of historical sensor records retrieved.
- Number of weight samples successfully matched.
- Sensor feature dataset location.
- Missing data and limitations.
- Whether the sensor-informed model is exploratory or validated.
- All modified files.

The goal is to use actual farm water-condition history to support growth research, without displaying sensor readings on the farmer-facing Growth page.