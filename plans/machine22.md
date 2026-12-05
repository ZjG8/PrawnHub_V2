Develop an isolated experimental ML prototype using `tools/data/prawnhub_ml_training_dataset.csv`.

Scope: ML only. Do not modify Android, Firebase, ESP32, database rules, or original datasets.

Dataset:
- Six actual weekly observations.
- Feature: `culture_day`.
- Targets: `minWeightG` and `maxWeightG`.
- Targets represent observed minimum and maximum weights from five representative prawns, NOT average weights.

Tasks:
1. Inspect existing ML scripts and dependencies before implementation.
2. Build separate experimental regressors for the lower and upper weight endpoints.
3. Evaluate a simple baseline, linear regression, and Random Forest.
4. Consider log-transformed weight targets because values span mg to grams.
5. Use leave-one-out evaluation and a chronological evaluation where feasible. Clearly report limitations.
6. Report MAE and prediction errors in grams.
7. Ensure predicted lower weight never exceeds predicted upper weight.
8. Save model artifacts and a reproducible prediction script only if technically appropriate.
9. Do not use RRL references, synthetic data, duplicated rows, or sensor values as training data.
10. Clearly label all outputs experimental and not validated for farm decisions.

Create:
- `tools/ml/` for experiment code and artifacts, if appropriate.
- `tools/data/prawnhub_ml_experiment_report.md`

Do not integrate the model into Android. Do not claim reliable generalization from six observations. Preserve all original files.