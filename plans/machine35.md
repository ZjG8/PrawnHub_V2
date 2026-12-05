Perform a fresh READ-ONLY security audit of the current PrawnHub ML inference implementation.

Inspect the actual current source, tests, training metadata writer, and design document. Do not rely on the previous audit report.

Verify:
1. Expected artifact hash comes from an independently protected trust anchor, not editable artifact metadata.
2. Public inference functions cannot accept caller-controlled trusted-root overrides.
3. Metadata uses an exact schema, rejects unknown keys, and requires valid nonempty workflow manifests.
4. Tests cover ID/version mismatch, wrong targets, missing components, malformed workflows, NaN, infinity, empty, multiple, and nonnumeric predictions.
5. Hash/signature verification happens before joblib deserialization.
6. Joblib limitations and artifact provisioning are documented accurately.

Update only `tools/data/prawnhub_ml_inference_audit.md`. Do not modify source, tests, datasets, artifacts, Android, Firebase, or ESP32. Report PASS, FAIL, or WARNING with exact file and line references. Keep the system experimental only.