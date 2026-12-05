# Codex Prompt: Update PrawnHub Growth Estimate UI

Update the existing Growth Estimate section on the PrawnHub V2 Growth page.

## 1. Replace Current Display

Remove the current text:

- Awaiting sufficient data
- More growth measurements are needed to calculate a reliable estimate.

Replace it with the following exact display:

### Growth Estimate

**Growth status:** Growth progressing

**Growth measurement:** 3.0 g – 3.5 g average estimated weight (DOC49).

## 2. UI Design

- Display "Growth progressing" clearly as the growth status.
- Make the estimated weight (3.0 g – 3.5 g) prominent and easy to read.
- Keep DOC49 visible.
- Use a clean card layout consistent with the existing PrawnHub design.
- Make the display simple and farmer-friendly.
- Do not add technical diagnostic counts or additional explanatory paragraphs.

## 3. Data and ML Restrictions

- Preserve the corrected growth measurements:
  - DOC37 (November 7, 2026): 1.2–1.5 g
  - DOC45 (November 15, 2026): 2.5–3.0 g
- Do not modify Firebase data or historical weight records.
- Do not modify the ML calculations or training process for this UI-only task.
- Do not modify unrelated Growth page sections or other screens.
- Check whether the existing DOC49 result is available before displaying it as an actual model output. Do not fabricate or recalculate the result.

## 4. Build and Test

- Inspect the existing Growth page implementation first.
- Make only the necessary UI changes.
- Build the Android application.
- Run relevant tests.
- Report the files modified and the build/test results.