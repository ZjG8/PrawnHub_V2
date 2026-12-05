# Integrate Growth Research Result into PrawnHub

**Project:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

Display the existing growth research result inside the current Growth screen. Do not redesign or move other application screens.

### Display these measured observations

| DOC | Measured sample range |
|---:|---:|
| 0 | 0.7–1 mg |
| 7 | 10–15 mg |
| 14 | 80–250 mg |
| 21 | 0.6–0.8 g |
| 30 | 0.8–1.0 g |
| 45 | 1.2–1.5 g |

Each range represents the low and high weights among five representative prawns, not the average.

### Add an Experimental DOC49 result

- Low endpoint: 1.18–1.19 g
- High endpoint: 1.47–1.50 g

These values come from evaluating the existing Logistic and Gompertz fitted equations at DOC49.

Display this warning:

"Experimental only. DOC49 is beyond our latest measured sample (DOC45). These values are mathematical extrapolations, not actual measurements or validated predictions. Do not use them to decide feeding or harvesting."

### UI requirements

1. Add an Experimental Growth Curve section.
2. Display the six measured sample ranges.
3. Display the Logistic and Gompertz candidate curves.
4. Show the DOC49 result separately.
5. Place RMSE and model diagnostics in an advanced details section.
6. Explain in simple language why the model is not yet validated.
7. Keep the interface readable and farmer-friendly.

### Important restrictions

- Do not fabricate measurements.
- Do not create a harvest date or harvest-readiness prediction.
- Do not write demo data into Firebase.
- Do not modify ESP32 controls, Firebase control paths, History, authentication, admin, or reports.
- Preserve the existing RF v1 model and its safeguards.
- Reuse the chart library already in the project. Do not add unnecessary dependencies.

Inspect the existing Growth implementation first. Make only the smallest necessary changes. Run relevant tests and `assembleDebug`, then report the changed files and test results.