# PrawnHub — Farmer-Friendly Growth Machine Learning UI

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective
Improve the existing Growth page to make it simple, modern, clean, and easy to understand, especially for farmers who are not familiar with technology or machine learning.

Do not redesign the entire application. Only improve the existing Growth page.

## 1. Growth Overview
At the top, display a simple summary card containing:
- Latest measured prawn weight range: 1.2–1.5 g
- Culture day: DOC45
- Last sampling date: November 15, 2026
- Number of sampled prawns: 5

Use large, readable numbers and clear labels.

## 2. Growth History
Create a clean growth chart showing the actual recorded sample ranges:

| DOC | Minimum | Maximum |
|---|---|---|
| 0 | 0.7–1 mg | 0.7–1 mg |
| 7 | 10–15 mg | 10–15 mg |
| 14 | 80–250 mg | 80–250 mg |
| 21 | 0.6–0.8 g | 0.6–0.8 g |
| 30 | 0.8–1.0 g | 0.8–1.0 g |
| 45 | 1.2–1.5 g | 1.2–1.5 g |

Use separate lines for the lower and upper endpoints. Make the chart easy to read and clearly label the units.

## 3. Machine Learning Growth Result
Create a section named **Growth Estimation**.

Show the existing Logistic and Gompertz research results at DOC49:

- Lower endpoint: 1.18–1.19 g
- Upper endpoint: 1.47–1.50 g

Display an "Experimental Result" label.

Add this simple explanation:

"Our system uses growth data to study how prawns may grow over time. These results are still experimental and need more farm measurements before they can be trusted for farm decisions."

Do not present these values as actual measurements or validated predictions.

## 4. Model Status
Show a simple status card:

- Recorded sample events: 6
- Confirmed independent cultures: 0
- Verified harvest outcomes: 0
- Model status: Still under evaluation

Move technical information such as RMSE, Logistic parameters, Gompertz parameters, and validation details into a collapsible section called **Advanced Model Details**.

## 5. Design Requirements
- Use a modern and clean dashboard design.
- Use large readable text and numbers.
- Use simple English that farmers can understand.
- Use rounded cards with consistent spacing.
- Use green for normal statuses and orange for experimental or warning statuses.
- Never rely on color alone; always include status text.
- Use simple icons only when helpful.
- Avoid excessive technical information.
- Make the page responsive to different Android screen sizes.
- Follow the application's existing theme and design system.

## 6. Important Restrictions
- Only modify the Growth page and strictly necessary supporting files.
- Do not change the Dashboard, History, Login, Admin, Reports, or other screens.
- Do not change ESP32 firmware or Firebase device-control paths.
- Do not fabricate measurements, harvest dates, or growth predictions.
- Do not write demonstration results into Firebase.
- Preserve the existing Random Forest model and its safeguards.
- Reuse existing chart libraries and project architecture.

## 7. Final Verification
After implementation:
1. Build the Android application.
2. Run relevant tests.
3. Check that all six measured observations display correctly.
4. Check that the experimental DOC49 result is clearly labeled.
5. Verify that the Growth page is easy for a farmer to understand.
6. Report modified files and any remaining limitations.

**Main goal:** A farmer should be able to open the Growth page and quickly understand the latest measured prawn weight, historical growth, and experimental machine-learning result without needing technical knowledge.