Fix all FAIL and WARNING findings in `tools/data/prawnhub_ml_inference_audit.md`.

Inspect and update:
- `tools/ml/inference_contract.py`
- `tools/ml/test_inference_contract.py`
- `tools/ml/train_multiculture_models.py`
- `tools/data/prawnhub_ml_inference_design.md`

Requirements:

1. Bind artifact and metadata using matching model_id, model_version, workflow, exact target manifest, and SHA-256 artifact hash.
2. Verify the trusted artifact's hash BEFORE calling joblib.load. Restrict resolved artifact paths to a configured trusted local artifact directory. Reject path traversal and files outside it. Document that Joblib/pickle artifacts must never come from untrusted sources.
3. Strictly validate metadata keys, types, non-empty identifiers, supported DOC range, workflows, feature definitions, and target manifests. Reject malformed nested values with InferenceRejected.
4. Validate predictions: exactly one finite numeric scalar per target; reject empty, multi-value, NaN, infinity, non-numeric, or reversed range endpoints.
5. Normalize malformed artifact, metadata, and prediction failures into safe InferenceRejected errors. Never fall back to another model.
6. Update training metadata generation to produce the required model identity, version, supported DOC range, workflow/target manifest, and artifact hash. Ensure the hash is calculated after artifact writing.
7. Add tests for corrupted Joblib/JSON, hash mismatch, model ID/version mismatch, wrong targets, missing components, malformed metadata, path traversal, NaN/infinity, empty/multiple predictions, and non-numeric output.
8. Keep range and individual workflows completely separate.
9. Preserve all original datasets and legacy endpoint experiment artifacts. Do not fabricate observations or train with insufficient data.
10. Keep experimental-only status. Do not integrate Android, Firebase, or ESP32.

Run the complete ML test suite and report all changed files and results. Do not claim security against arbitrary code execution from a compromised trusted artifact; hash verification only establishes integrity against the expected digest.