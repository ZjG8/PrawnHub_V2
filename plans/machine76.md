# Machine76 — Farmer-Friendly Growth Page and Mock Defense Integration

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Objective

Improve the existing Growth page for tomorrow's mock defense. Integrate the existing growth research results into the application. Keep all unrelated screens and features unchanged.

## 1. Farmer-first Growth dashboard

Make the first screen show:

- Latest measured sample: 1.2–1.5 g
- Sampling date: November 15, 2026
- Culture day: DOC45
- Sample size: 5 representative prawns
- A clear "Measured data" label

Use large readable numbers, simple wording, appropriate spacing, and clear status labels.

## 2. Growth history chart

Display all six measured sample ranges:

| DOC | Minimum | Maximum |
|---|---:|---:|
| 0 | 0.0007 g | 0.0010 g |
| 7 | 0.010 g | 0.015 g |
| 14 | 0.080 g | 0.250 g |
| 21 | 0.60 g | 0.80 g |
| 30 | 0.80 g | 1.00 g |
| 45 | 1.20 g | 1.50 g |

Show both endpoints. Clearly label the chart as measured sample ranges, not average individual weights.

## 3. Experimental machine-learning result

Integrate the existing Logistic and Gompertz research fits.

At DOC49, display:

| Endpoint | Logistic | Gompertz |
|---|---:|---:|
| Low | 1.184560 g | 1.193899 g |
| High | 1.474781 g | 1.501763 g |

Display rounded ranges:
- Low: 1.18–1.19 g
- High: 1.47–1.50 g

Label the section "Experimental DOC49 Curve Output".

Show this disclaimer:

"These values are mathematical extrapolations beyond our latest measured sample at DOC45. They are not actual measurements or validated predictions. Do not use them for feeding or harvesting decisions."

## 4. Technical details

Move technical diagnostics below the main farmer-facing content or into a collapsible section if the existing UI supports it.

Include:
- Logistic and Gompertz candidate fits
- Their in-sample RMSE
- Fitted asymptotes
- Six observations
- One legacy chronology
- Zero confirmed independent culture IDs
- No verified harvest outcomes
- Prediction readiness: NOT READY

Explain that training RMSE is not independent validation.

## 5. Important restrictions

- Do not fabricate growth observations.
- Do not generate a harvest date.
- Do not claim harvest readiness.
- Do not present DOC49 as a validated prediction.
- Do not write demonstration values into Firebase.
- Do not change ESP32 firmware or working device controls.
- Do not modify pump, feeder, aerator, filter, or motor control paths.
- Do not modify History, authentication, admin, or reports.
- Preserve existing RF v1 artifacts and verification safeguards.
- Do not remove existing working Growth features without justification.

## 6. Implementation and verification

First inspect the current Growth screen and identify which research features already exist.

Then:
1. Implement the farmer-friendly layout.
2. Reuse the current chart library.
3. Integrate the existing research result without duplicating model calculations or maintaining conflicting hardcoded model data.
4. Keep demonstration data local and clearly labeled.
5. Add or update relevant tests.
6. Run unit tests and `assembleDebug`.
7. Inspect the final Git diff.
8. List every modified file.
9. Report any incomplete feature honestly.

## Acceptance criteria

The Growth screen must clearly show the six actual observations, the experimental DOC49 curve outputs, and the research limitations. It must be easy for a farmer to understand and suitable for a mock-defense demonstration.

Do not modify unrelated application features.