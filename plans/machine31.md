Perform a read-only security and correctness audit of the PrawnHub ML inference implementation.

Inspect:
- `tools/ml/inference_contract.py`
- `tools/ml/test_inference_contract.py`
- `tools/ml/train_multiculture_models.py`
- Related model metadata and artifact-generation code.

Check:

1. Artifact and metadata paths cannot accidentally load the legacy DOC-only experiment.
2. Metadata validation checks every required field and rejects malformed or incompatible values.
3. Model artifact contents match the declared workflow, features, targets, model ID, and version.
4. Predictions are finite, correctly typed, and physically ordered for range endpoints.
5. Invalid or maliciously malformed metadata cannot bypass validation.
6. Joblib loading is restricted to trusted local artifacts; document the security limitation.
7. Unsupported DOC values and missing features fail closed.
8. Individual-weight inference cannot return range endpoints, and range inference cannot return individual weights.
9. Prediction errors never trigger fallback predictions.
10. Tests cover corrupted artifacts, NaN/infinite outputs, wrong target names, incompatible model metadata, and missing model components.

Write findings to:
`tools/data/prawnhub_ml_inference_audit.md`

Classify findings as PASS, WARNING, or FAIL. Include file names and line numbers. Do not modify any source files, datasets, artifacts, Android, Firebase, or ESP32.

Keep the entire system experimental and do not claim biological accuracy.