Audit the multi-culture ML training pipeline without modifying any files.

Inspect:
- `tools/ml/train_multiculture_models.py`
- `tools/ml/test_train_multiculture_models.py`
- `tools/ml/assess_multiculture_readiness.py`
- `tools/ml/validate_ml_observation_collection.py`

Verify:

1. Culture-level splitting prevents the same culture from appearing in multiple partitions.
2. Preprocessing, feature selection, and hyperparameter tuning use training data only.
3. Test data is never used for model selection.
4. Sample-range endpoint and individual-weight workflows have separate targets, features, and evaluation.
5. Metrics include MAE, RMSE, sample counts, and culture counts where applicable.
6. Evaluation does not misleadingly claim independent validation when data is insufficient.
7. Reproducibility includes fixed random seeds and recorded model configuration.
8. No synthetic, RRL-derived, inferred, or fabricated farm observations enter training.
9. Insufficient data prevents model training and artifact creation.
10. The existing six-observation dataset and experimental artifacts remain untouched.

Write findings to `tools/data/prawnhub_ml_pipeline_code_audit.md`.

Classify each finding as PASS, WARNING, or FAIL. Include file names and line numbers, explain any leakage risks, and recommend corrections without implementing them.

Do not modify Android, Firebase, ESP32, existing datasets, or model files.