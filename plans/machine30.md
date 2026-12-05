Design an experimental ML inference layer for PrawnHub. Inspect the existing validator, readiness assessor, training pipeline, and DOC-only endpoint experiment.

Create an inference design without integrating it into Android, Firebase, or ESP32.

Requirements:
1. Separate sample-range endpoint inference from measured individual-weight inference.
2. Define explicit input schemas and validation for each workflow.
3. Require a compatible trained artifact and metadata before prediction. Never silently fall back to the old experimental DOC-only model.
4. Check model status, feature compatibility, supported DOC range, units, and missing values.
5. Return structured predictions with lower/upper endpoints where applicable, model ID/version, prediction status, and limitations.
6. Reject invalid, unsupported, or unavailable-model requests clearly.
7. Never convert sample ranges into individual weights or use RRL references as predictions or training labels.
8. Do not invent confidence intervals or claim biological accuracy.
9. Preserve experimental-only status and prevent farm, feeding, or harvest recommendations.
10. Add unit tests for valid inputs, invalid inputs, missing artifacts, incompatible metadata, unsupported DOC, and separate target workflows.

Create:
- `tools/ml/inference_contract.py`
- `tools/ml/test_inference_contract.py`
- `tools/data/prawnhub_ml_inference_design.md`

Do not train models, generate synthetic farm data, modify existing datasets/artifacts, or change Android/Firebase/ESP32.