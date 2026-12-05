# Growth Screen — Culture Progress, Information, and Growth Stage Implementation

**Project:** PrawnHub V2  
**Path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Implement the following three sections of the existing Growth screen:

1. Growth Progress
2. Culture Information
3. Growth Stage

Make them dynamically update using the existing Firebase culture data and settings.

The implementation must accurately represent the current culture's progress without inventing biological growth measurements or treating experimental ML predictions as validated growth data.

**Important:** This task is limited to these three Growth screen sections. Preserve all existing working features.

---

## 1. Inspect Existing Implementation

Before editing, inspect:

- `GrowthActivity.java`
- `activity_growth.xml`
- Existing Growth adapters and helper classes
- Firebase `/growth` data structure
- Firebase `/settings` data structure
- Existing culture start-date and harvest logic
- Existing DOC calculations
- Existing growth-stage classification
- Existing experimental Random Forest prediction service

Identify reusable methods and avoid duplicating existing calculations.

Do not redesign the entire Growth screen.

## 2. Growth Progress

Implement a dynamic progress section using:

- Culture start date
- Current Days of Culture (DOC)
- Configured target harvest days from Firebase settings

Calculate:

`Progress (%) = (Current DOC / Target Harvest Days) × 100`

Requirements:

- Display a horizontal progress bar.
- Display the percentage.
- Display current DOC versus target harvest days.
- Display remaining days until the configured target.
- Cap the visual progress bar at 100%.
- Do not allow negative progress.
- Handle missing or invalid dates and target values.
- Update the progress when the culture data or relevant settings change.
- Prevent division by zero.
- Clearly indicate when the target has been reached or exceeded.

The target date is an estimate based on the configured target duration. Do not describe it as a guaranteed harvest date.

**Important:** This is culture-duration progress, not a machine-learning prediction of actual prawn growth.

## 3. Culture Information

Implement dynamic values for:

### Culture Start Date
- Read from Firebase `/growth/start_date`.
- Display in a readable date format.
- Parse strictly using `yyyy-MM-dd`.
- Use `Asia/Manila` for date calculations.

### Days of Farming (DOC)
- Calculate from the culture start date and current Philippine date.
- Use calendar-day difference, not elapsed 24-hour periods.
- Display DOC as a nonnegative whole number.
- Handle invalid or future start dates safely.

### Harvest Target
- Read the configured harvest duration from Firebase `/settings`.
- Display the target in days.
- Calculate the estimated target date from the start date and configured duration.

### Days Remaining
- Calculate target harvest days minus current DOC.
- Show zero when the target has already been reached.
- Clearly distinguish target reached from unavailable data.

All values must remain consistent with the same active culture.

## 4. Growth Stage

Implement a clear growth-stage classification based on DOC.

First inspect whether the project already has configured stage ranges or a documented classification. Reuse those if they exist.

If no existing classification is available, implement these provisional DOC categories:

| DOC | Stage |
|---|---|
| 0–14 | Early Culture |
| 15–30 | Developing Culture |
| 31–45 | Late Culture |
| Above 45 | Beyond Experimental Model Range |

These are application display categories based on elapsed culture days, not scientifically validated biological stages.

Requirements:

- Display the current stage clearly.
- Display a short explanation that the stage is based on elapsed days since culture start.
- Update automatically when DOC changes.
- Handle missing, invalid, future, and completed culture states.
- Do not infer actual prawn size or biological maturity from DOC alone.

Do not use the Random Forest model to determine these stage categories.

## 5. Machine Learning Integration and Separation

Preserve the existing experimental endpoint-range Random Forest model:

- Model ID: `prawnhub-growth-sample-range-rf`
- Version: `v1`
- Separate `min_weight_g` and `max_weight_g` targets.
- DOC-only model input.
- Supported input range: DOC 0–45.
- Existing manifest, hashes, schema validation, and fail-closed safeguards.

Keep the ML sample-range prediction separate from:

- Culture-duration progress.
- Harvest-target progress.
- Culture information.
- DOC-based growth-stage classification.

Do not use the model output to calculate progress percentages, target dates, remaining days, or biological growth stages.

If DOC is outside the model's supported range, display the existing unavailable explanation. Do not extrapolate.

Preserve the experimental warning. The model is based on six observations from one culture and is not scientifically validated.

## 6. Culture State Handling

Respect existing Firebase culture states.

### No valid culture start date
- Show unavailable values.
- Prompt the user to set a culture start date.
- Do not fabricate DOC or progress.

### Active culture
- Display culture information.
- Calculate progress and remaining days.
- Display the DOC-based stage.
- Allow the existing experimental prediction flow when supported.

### Completed/harvested culture
- Display completed status.
- Do not continue presenting it as an active culture.
- Do not accidentally calculate active-culture progress for a completed culture.

### Invalid or missing settings
- Show an unavailable or incomplete configuration state.
- Never substitute arbitrary target durations.

## 7. UI Requirements

Follow the existing Growth screen design.

- Preserve the current card structure and visual style.
- Keep the page vertically scrollable.
- Keep bottom navigation anchored and clickable.
- Use readable labels and values.
- Provide clear unavailable states.
- Avoid unnecessary animations or additional screens.
- Do not add fake growth charts or fabricated biological measurements.

## 8. Strictly Protected Features

Do not modify:

- ESP32 or Arduino firmware.
- Pump controls or Firebase pump-control paths.
- Aerator, filter, feeder, or other hardware controls.
- Firebase configuration, database rules, or Cloud Functions.
- Authentication or role management.
- History page or historical records.
- Admin dashboard.
- PDF/Excel reports and exports.
- Unrelated dashboard navigation.
- Other unrelated Android modules.

Do not modify the existing experimental model artifacts or retrain the model.

## 9. Testing and Verification

Add or update focused tests for:

- DOC calculation.
- Date parsing.
- Philippine timezone handling.
- Progress percentage.
- Progress-bar capping.
- Days remaining.
- Target-date calculation.
- Stage classification.
- Missing and invalid values.
- Future start dates.
- Completed culture behavior.
- DOC outside the ML model's supported range.

Run:

`.\gradlew.bat testDebugUnitTest`

`.\gradlew.bat assembleDebug`

Run the existing Python ML tests if any ML integration code is changed.

Review the Git diff and confirm that no protected features were modified.

## 10. Final Report

Report:

1. Files inspected and modified.
2. How Growth Progress is calculated.
3. How Culture Information is retrieved and calculated.
4. The final DOC stage classifications.
5. How active and completed cultures are handled.
6. How the existing experimental ML prediction remains separate.
7. Tests executed and their results.
8. Whether the debug build succeeded.
9. Confirmation that unrelated features and hardware controls were untouched.

**Implementation requirement:** Make the actual code changes. Do not stop after producing an inspection report. If the existing Firebase schema does not provide a required value, identify the missing field and stop rather than inventing a value or silently changing the database schema.