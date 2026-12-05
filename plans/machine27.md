Build the PrawnHub experimental multi-culture ML training pipeline.

Inspect and reuse:
- `tools/ml/validate_ml_observation_collection.py`
- `tools/ml/assess_multiculture_readiness.py`
- Existing endpoint experiment scripts and tests.

Requirements:
1. Create separate training workflows for sample-range endpoint regression and genuinely measured individual-weight regression.
2. Use culture_id as the grouping unit. Never split records from one culture across training, validation, and test sets.
3. Compare suitable regression candidates against simple baselines, including Random Forest and Linear Regression where appropriate.
4. Report MAE, RMSE, sample counts, culture counts, and per-culture evaluation results.
5. Prevent data leakage during preprocessing and model selection.
6. Reject training when the readiness assessment fails.
7. Do not treat configured minimum thresholds as proof of scientific validity.
8. Save model artifacts, metadata, feature definitions, and reproducibility information only when training is eligible.
9. Never fabricate observations, derive individual weights from ranges, use RRL references as labels, or use unverified sensor features.
10. Preserve the original six observations and existing experimental artifacts.
11. Add automated tests for training refusal, culture-level isolation, separate target types, reproducibility, and artifact status.
12. Do not modify Android, Firebase, or ESP32.

Create `tools/data/prawnhub_ml_training_pipeline_report.md` documenting implementation, tests, limitations, and exact commands to run it.

Do not claim model accuracy or validation without sufficient independent farm data.