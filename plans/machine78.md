# PrawnHub — Simplify Growth Page UI

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Simplify the existing Growth page. The current design has too many features. I want a minimal, clean, modern, and farmer-friendly interface.

### Keep ONLY these 3 main sections:

**1. Latest Growth**
- Latest measured weight: 1.2–1.5 g
- Culture day: DOC45
- Sampling date: November 15, 2026
- Number of sampled prawns: 5

Display the weight prominently in a simple card.

**2. Growth History**
- Show the six existing measured observations.
- Use one clean line chart with minimum and maximum weight endpoints.
- Make the chart easy to read.
- Avoid additional charts, complicated filters, and unnecessary statistics.

**3. Machine Learning Result**
- Show the existing experimental DOC49 result.
- Lower endpoint: 1.18–1.19 g
- Upper endpoint: 1.47–1.50 g
- Display an orange "Experimental" label.
- Add a short explanation that more real farm measurements are needed before the model can be validated.

### UI design
- Simple English.
- Large readable numbers.
- Clean rounded cards.
- Comfortable spacing.
- Green for measured growth information.
- Orange for experimental results.
- Minimal icons.
- No unnecessary animations.
- Easy navigation and minimal scrolling.

### Remove from the main Growth page
- Repeated model diagnostics.
- Multiple technical information cards.
- Detailed RMSE and model parameters.
- Redundant growth statistics.
- Unnecessary buttons and filters.
- Repeated explanations.

If technical information is required for existing functionality, preserve it in the underlying implementation or a secondary details area rather than displaying it prominently.

### Restrictions
- Only modify the Growth page and necessary supporting files.
- Do not change other screens.
- Do not modify Firebase device controls, ESP32 firmware, History, authentication, Admin, or Reports.
- Do not fabricate data or validated predictions.
- Preserve existing model safeguards.
- Do not write demonstration values into Firebase.
- Reuse the existing chart library.

### Final task
Build the application, run relevant tests, inspect the Git diff, and report all modified files.

**Goal:** A farmer should understand the latest prawn weight, growth history, and machine-learning result within a few seconds.