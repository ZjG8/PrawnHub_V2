# PrawnHub – Update Growth Data and Current Growth Page

Update the existing PrawnHub V2 Growth page using the corrected prawn weight measurements below.

## 1. Corrected Growth Dataset

Use these records as the correct measurements:

| Culture Day | Sampling Date | Measured Weight Range |
|---|---|---|
| DOC 0 | October 1, 2026 | 0.7–1 mg |
| DOC 7 | October 8, 2026 | 10–15 mg |
| DOC 14 | October 15, 2026 | 80–250 mg |
| DOC 21 | October 22, 2026 | 0.6–0.8 g |
| DOC 30 | October 31, 2026 | 0.8–1.0 g |
| DOC 37 | November 7, 2026 | 1.2–1.5 g |
| DOC 45 | November 15, 2026 | 2.5–3.0 g |

Each sampling event represents five representative prawns. The measurements are observed minimum-to-maximum weight ranges, not average weights.

Correct the existing local training dataset and any Growth page data source that still contains the incorrect DOC45 measurement.

## 2. Latest Measured Weight Card

Update the displayed latest measurement to:

**Latest Measured Weight**

**2.5–3.0 g**

November 15, 2026 · DOC45

Do not continue displaying 1.2–1.5 g as the latest measurement. That range belongs to DOC37.

## 3. Growth Estimate

Keep the Growth Estimate section simple.

Do not display the old `1.35 g average estimated weight (DOC49)` result as if it were still a valid estimate. The corrected DOC45 measurement changes the training data, so the old estimate must not be reused without reevaluation.

Only display a new model result if the updated model pipeline produces a supported result. Otherwise, display:

**Growth status**

Awaiting sufficient data

"More growth measurements are needed to calculate a reliable estimate."

## 4. Possible Harvest

Keep the existing section title:

**Possible Harvest**

Display prominently:

**November 30 – December 2, 2026**

Keep the harvest weight goals:

- Partial harvest: approximately 15 g
- Preferred market weight: 20–25 g
- Final harvest: 25–30 g

## 5. ML and Data Integrity

- Update the local training dataset with all seven corrected measurements.
- Re-run the existing model training and evaluation workflow if supported by the project.
- Do not assume the corrected dataset automatically makes the model validated.
- Preserve the existing validation safeguards.
- Do not invent missing weight measurements or harvest outcomes.
- Do not modify Firebase records or sensor history.
- Do not overwrite existing model artifacts without checking the project's current versioning and evaluation process.

## 6. UI Design

- Simple and farmer-friendly.
- Large, readable latest weight and Possible Harvest date.
- Clean cards and consistent spacing.
- No technical diagnostic counts.
- No unnecessary explanatory paragraphs.

## 7. Restrictions and Verification

- Do not modify unrelated screens.
- Preserve existing functionality.
- Inspect the current implementation before editing.
- Build the Android application.
- Run relevant tests.
- Report the modified files, dataset corrections, model evaluation results, and build/test results.