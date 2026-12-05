Implement the PrawnHub V2 DOC-based Growth Stage Estimator for Pacific whiteleg shrimp (Litopenaeus vannamei), initially stocked at PL10–PL15.

Requirements:
1. Create `GrowthStageEstimator.java`.
2. Calculate DOC from Firebase `/growth/start_date` using the current date.
3. Read the active culture status from `/growth/status`.
4. Use configurable provisional DOC categories:
   - 0–30: Nursery / Early Development
   - 31–60: Juvenile / Early Grow-out
   - 61–90: Grow-out / Subadult
   - 91+: Harvest Evaluation
5. Display DOC, estimated stage, prediction status, and method in the Farmer Growth page.
6. Recalculate when Firebase culture data changes and handle culture resets correctly.
7. Detect missing, invalid, future, or inconsistent stocking-date/DOC values.
8. Never claim actual biological growth stage, body weight, harvest readiness, or ML accuracy based on DOC alone.
9. Preserve existing Firebase growth records, reset_cultures history, GrowthActivity functionality, and Admin settings.
10. Do not overwrite existing growth data or modify ESP32 firmware unnecessarily.

This is a rule-based DOC estimator, not a trained ML model. Keep the prediction logic separate so a validated Random Forest model can replace it later.

Inspect the existing GrowthActivity.java and Firebase structure before modifying anything. Build and test the project, then report modified files.