# PrawnHub V2 — Growth Prediction Fix + Farmer-Friendly UI

Update the PrawnHub V2 Farmer interface using simple English only. Combine the Growth prediction functionality fixes with the farmer-friendly UI redesign.

## PART 1 — FIX GROWTH PREDICTION

Inspect `GrowthActivity.java`, `GrowthStageEstimator.java`, `activity_growth.xml`, and the Firebase data structure before modifying anything.

1. Correctly integrate `GrowthStageEstimator` with `GrowthActivity`.
2. Display the actual DOC, estimated stage, prediction status, and estimation method instead of displaying only `GrowthStageEstimator.METHOD`.
3. Read these Firebase fields:
   - `/growth/start_date`
   - `/growth/status`
   - `/growth/target_harvest_days`
4. Calculate the estimated harvest date only when:
   - Culture status is active.
   - Start date is valid.
   - Target harvest days is greater than zero.

   Formula: `start_date + target_harvest_days`.

5. Display:
   - Estimated Harvest Date
   - Days Remaining
   - Days of Farming
   - Growth Progress
   - Prediction Method and Status
6. If `target_harvest_days` is zero or missing, display "Harvest target not set yet." Do not invent a harvest date or automatically assume a culture duration.
7. Recalculate the remaining days and update the display whenever Firebase growth data changes.
8. Preserve existing DOC stage rules, sensor monitoring, water-condition chart, harvest/reset functions, and bounded history queries.
9. Do not read the entire Firebase database or `/ShrimpHub` parent.
10. Do not delete, overwrite, or modify historical sensor records.
11. Verify that method signatures and result fields in `GrowthStageEstimator.java` match how `GrowthActivity.java` calls them.

## PART 2 — FARMER-FRIENDLY UI

The Farmer interface is intended for Filipino farmers, including those with limited computer and smartphone experience.

LANGUAGE:
- Use simple English ONLY.
- Do not use Filipino translations.
- Avoid technical terms, complicated sentences, and computer-related jargon.

DESIGN:
- Clean, modern white and soft-green theme.
- Large readable text and buttons.
- Rounded cards, simple icons, and clear spacing.
- Minimum touch target of 48dp.
- Responsive layout for different Android screen sizes.
- Keep the existing bottom navigation.

GROWTH PAGE:
Use these simple labels:
- Days of Farming
- Growth Progress
- Estimated Harvest Date
- Days Remaining
- Farming Status
- Start Date

Show a simple progress bar when a valid target duration is configured.

Include a short explanation:
"The harvest date is only an estimate. Check the actual prawn size and condition before harvesting."

WATER CONDITIONS:
Use simple cards for:
- Water Temperature
- Water Salt Level
- Water Clarity
- Water Height

Use readable status labels:
- Normal
- Needs Checking
- Attention Needed
- No Data

FARM ADVICE:
Replace technical analysis with a section called "Farm Advice". Show short, understandable messages based only on actual sensor readings and configured thresholds. Do not generate unsupported recommendations.

## PART 3 — PRESERVE EXISTING FUNCTIONALITY

- Do not redesign the Admin interface.
- Preserve existing Firebase paths, data, listeners, and working functions.
- Do not modify ESP32 firmware.
- Keep bounded history queries.
- Never delete or overwrite historical sensor records.
- Do not load the entire Firebase database.
- Inspect existing Java and XML files before editing.
- Do not remove existing features unnecessarily.

## PART 4 — TESTING

- Build the Android project and fix compilation errors.
- Verify that the Growth page displays the estimator results.
- Verify that the harvest date appears only when a valid target duration exists.
- Verify that remaining days update correctly.
- Verify behavior when the culture is inactive, harvested, or missing a start date.
- Verify that the Farmer interface remains readable on different screen sizes.

Finally, report:
1. All modified files.
2. The Firebase fields required.
3. Any remaining issues.
4. Build and test results.