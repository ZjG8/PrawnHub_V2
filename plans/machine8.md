Review my already implemented DOC-only prawn weight prediction feature in PrawnHub V2.

IMPORTANT: This is an audit, not a request to implement the feature again.

Inspect the existing implementation and verify:

1. The Java prediction formula matches the Python baseline:
   - Intercept: -0.12168555
   - DOC coefficient: 0.03297832
2. Negative estimates are clipped to 0 g.
3. Predictions are only available for DOC 0–45.
4. DOC is calculated consistently with the existing GrowthStageEstimator.
5. The Growth screen displays the correct estimated weight in grams.
6. Missing start dates, inactive cultures, harvested cultures, and out-of-range DOC are handled correctly.
7. The estimate is not confused with actual measured weight, growth progress, or harvest readiness.
8. No TDS, turbidity, temperature, or water-level values are used as model inputs.
9. Existing Firebase functionality, sensor monitoring, navigation, and harvest features remain unchanged.

Calculate and compare the Java outputs against the Python baseline at DOC 0, 7, 14, 21, 30, and 45.

Run:
`gradlew.bat assembleDebug testDebugUnitTest`

Do not modify files unless you identify a specific defect. If changes are necessary, explain the defect first, make the smallest correction, and rerun the tests.

Report:
- Audit findings
- Prediction comparison table
- Files changed, if any
- Build and test results
- Remaining limitations

Do not claim that the model is scientifically validated or production-ready.