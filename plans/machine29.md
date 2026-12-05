Improve the existing multi-culture ML pipeline based on `tools/data/prawnhub_ml_pipeline_code_audit.md`.

Modify only relevant ML pipeline, readiness, test, and report files.

1. Require at least 5 independent cultures before creating train/validation/test partitions: at least 3 training cultures, 1 validation culture, and 1 test culture. Apply this to both workflows. Keep thresholds configurable and explicitly label them engineering safeguards, NOT scientifically established sufficiency.
2. Ensure individual-weight readiness also checks culture distribution, not just total individual count.
3. Add an explicit production assertion that culture IDs do not overlap across partitions immediately before artifact writing.
4. Record Python version, scikit-learn version, random seed, model configuration, and SHA-256 hashes of all input CSV files in model metadata.
5. Extend refusal tests to verify that no output directory or model artifacts are created when readiness fails.
6. Add regression checks confirming the original six-observation dataset and existing endpoint experiment artifacts remain unchanged during pipeline execution.
7. Ensure every public training entry point uses validated input loading.
8. Preserve separate sample-range endpoint and individual-weight workflows, existing provenance rules, and experimental-only status.
9. Update `tools/data/prawnhub_ml_training_pipeline_report.md` and relevant tests.

Do not generate training data, lower safeguards to force training, or claim scientific validity. Do not modify Android, Firebase, ESP32, original datasets, or existing endpoint artifacts.

Run all ML tests and report changed files, test results, and readiness status.