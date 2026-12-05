Build the next-stage PrawnHub multi-culture ML readiness pipeline.

First inspect existing ML scripts, validators, datasets, and `tools/tests/test_growth_training_pipeline.py`. Reuse existing functionality where appropriate; avoid duplicate pipelines.

Create or improve:
- Multi-culture dataset loader.
- Data-quality and completeness report.
- Training-readiness assessment.
- Automated tests.

Requirements:
1. Load future observation CSV files and validate them using the existing collection validator.
2. Group records by culture_id and sampling_event_id.
3. Keep sample_range and individual_weight targets separate; never derive individual weights from ranges.
4. Report culture count, event count, observation count, missing fields, DOC coverage, and target availability.
5. Prevent culture-level data leakage: all records from one culture must remain in one evaluation partition.
6. Do not randomly split rows from the same culture between training and testing.
7. Make readiness criteria explicit and configurable. Do not claim a dataset is sufficient merely because it passes validation.
8. Refuse model training when independent culture data is insufficient; explain why.
9. Do not fabricate data, alter the original six observations, use RRL values as labels, or include unverified sensor features.
10. Do not train or tune a new model yet.
11. Do not modify Android, Firebase, or ESP32.
12. Add tests for multiple cultures, duplicate events, insufficient data, and culture-level split isolation.

Produce `tools/data/prawnhub_ml_readiness_report.md` and document commands to run the pipeline and tests.