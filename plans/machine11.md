Continue PrawnHub V2 ML development.

The ML readiness audit has established that the current dataset is insufficient for reliable prawn-growth model training.

Your task is to prepare the Random Forest growth-model training infrastructure, NOT to train or deploy a production model.

Project:
C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2

OBJECTIVES:

1. Create a reusable Python ML training pipeline.
2. Support Random Forest Regression and Linear Regression.
3. Validate the dataset before training.
4. Require an actual measured prawn-weight target.
5. Reject estimated midpoint labels, reconstructed sensor values, and existing model predictions as ground truth.
6. Exclude historical randomized TDS and turbidity values.
7. Exclude anomalous water-level values.
8. Use DOC and verified temperature as potential features, provided their provenance and measurement timing are documented.
9. Support verified salinity and turbidity only for future validated records.
10. Detect missing values, duplicate observations, invalid units, and insufficient independent cultures.
11. Prepare culture-level train, validation, and test splitting. Never randomly split individual records from the same culture across training and test sets.
12. Calculate MAE, RMSE, and R² when sufficient valid data exists.
13. Generate a clear readiness report explaining why training is allowed or blocked.

FILES:

Inspect the existing tools directory first. Reuse existing scripts and conventions where appropriate.

Create only necessary files, such as:
- tools/train_growth_models.py
- tools/validate_growth_training_data.py
- tools/data/growth_model_readiness_report.md

STRICT RULES:

- Do not fabricate training data.
- Do not use literature midpoints as actual measured weights.
- Do not use predicted weights as training targets.
- Do not automatically fill missing sensor values with copied or randomized values.
- Do not claim model accuracy without independent validation.
- Do not replace the existing Android DOC-only model.
- Do not modify Firebase or ESP32 firmware.
- Do not delete or overwrite existing datasets.
- Do not train a model if the readiness checks fail.

If the dataset is insufficient, the scripts must safely stop training and explain exactly what data is missing.

Run appropriate Python validation tests and report all files created or modified, test results, and remaining requirements.

Implement the pipeline directly in the project.