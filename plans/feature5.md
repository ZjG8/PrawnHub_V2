# Update PrawnHub Growth Estimate – Display Actual Numeric Progress

The Growth Estimate section still displays:

- Growth progressing
- DOC49 estimate unavailable

Replace the unavailable message with a useful numeric growth progress display.

## Required UI

**Growth Estimate**

**Growth progressing**

**2.5–3.0 g**

Latest measured weight · DOC45 · November 15, 2026

**Growth Progress**

**13–15%**

Display a horizontal progress bar filled to approximately 14%.

Supporting label:
"Based on a 20 g reference weight."

## Calculation

Use the latest user-provided measured weight range:

- Minimum: 2.5 g
- Maximum: 3.0 g
- Reference weight: 20 g

Calculate:

- Minimum progress = (2.5 / 20) × 100 = 12.5%
- Maximum progress = (3.0 / 20) × 100 = 15%

Display the rounded range as 13–15%.

Use approximately 14% as the visual progress bar fill.

## Important Data Rules

- Use the actual DOC45 measured weight range.
- Do not label this as a measured DOC49 weight.
- Do not fabricate a DOC49 prediction.
- Do not use random or arbitrary progress percentages.
- Clearly identify 20 g as a reference benchmark, not a universal biological threshold or confirmed harvest target.
- Do not interpret the progress percentage as harvest readiness.
- Preserve existing growth calculations and Firebase data.
- Do not modify ESP32 firmware or unrelated screens.

## Implementation

Inspect the current GrowthActivity and its layout. Update the actual displayed UI, not just the data model or a separate unused component.

Make sure the progress bar is visible and the numeric values appear on the Growth page.

Run the Android build and verify the updated screen.