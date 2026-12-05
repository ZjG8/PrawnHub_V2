Improve the existing Growth screen of my PrawnHub V2 Android application, with a strong focus on USER-FRIENDLINESS.

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

The target users are prawn farmers who may not have an IT or technical background. The screen must be understandable without requiring users to understand machine learning, regression, or technical prediction terminology.

IMPORTANT:
The Estimated Prawn Weight feature is already implemented and working. Improve its presentation only. Do not recreate or replace its calculation logic.

### 1. Estimated Prawn Weight

Create a clean, prominent card.

Display:
- Estimated Prawn Weight
- Estimated value in grams (example: 1.362 g)
- Current culture day (example: Day 45)
- A short explanation: "This is an estimated weight based on the number of days since culture started. It is not an actual measured weight."

Avoid technical explanations on the main screen.

### 2. Growth Stage

Use a separate section titled "Growth Stage".

Display the current stage using simple, readable wording.

Add a short explanation:
"This stage is based on the number of days since culture started."

Do not confuse the growth stage with estimated prawn weight or actual biological measurements.

### 3. Growth Progress

Use simple wording:
"Growth Progress"

If no harvest target has been configured, display:
"Set a harvest target to view growth progress."

Do not show misleading percentages or progress bars when the target is missing.

### 4. Culture Information

Use a clean information card with these fields:

- Culture Start Date
- Days of Farming
- Harvest Target
- Days Remaining
- Current Growth Stage

Use farmer-friendly values:
- "Not set" instead of technical terms such as "null" or "unavailable".
- "Not configured" only where it helps explain a missing setting.
- Never display zero as a substitute for missing information.

### 5. User Experience and Visual Design

- Follow the existing PrawnHub color scheme and design.
- Use clear visual hierarchy.
- Make important values large and easy to read.
- Use consistent spacing and alignment.
- Use simple labels and short descriptions.
- Avoid excessive technical information.
- Avoid overcrowding the screen.
- Ensure text does not get clipped on smaller Android screens.
- Keep cards visually consistent with the rest of the app.
- Use accessible text contrast and comfortable font sizes.
- Keep navigation and existing buttons intact.

### 6. Preserve Existing Functionality

Do not:
- Change the DOC-only prediction formula or coefficients.
- Change the existing prediction service or calculation logic.
- Modify Firebase records or database structure.
- Modify ESP32 firmware.
- Change sensor monitoring or history.
- Change harvest calculation logic.
- Remove existing functionality.
- Redesign unrelated screens.

Make only necessary Growth screen UI and wording changes.

### 7. Verification

Run:
`gradlew.bat assembleDebug testDebugUnitTest`

Check that:
- Estimated weight still displays correctly.
- Growth stage remains separate from estimated weight.
- Missing harvest targets are explained clearly.
- The screen works when data is missing.
- Existing functionality remains intact.

Finally, report modified files, UI changes, and build/test results.

Do not simply suggest improvements. Implement them directly in the existing project.