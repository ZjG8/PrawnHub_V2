Focus ONLY on PrawnHub machine learning. Do not modify Android, Firebase, ESP32 firmware, authentication, or database rules.

Inspect the existing growth dataset, sensor history exports, ML scripts, and data-quality reports.

Prepare an ML training dataset with:
- One row per actual weekly prawn sampling event.
- Features: DOC and available, verified sensor summaries (temperature, salinity/TDS, turbidity).
- Targets: `minWeightG` and `maxWeightG`, preserving the actual five-prawn representative sample ranges.
- Match sensor summaries to the appropriate sampling period.
- Exclude simulated, randomized, duplicated, or unverified measurements.
- Never treat individual sensor readings as separate weight-labeled training samples.
- Never use literature harvest references as farm training labels.
- Do not invent missing values, averages, or weight measurements.

Preserve the original source files. Create:
1. `tools/data/prawnhub_ml_training_dataset.csv`
2. `tools/data/prawnhub_ml_dataset_preparation_report.md`

The report must document feature definitions, target definitions, sensor provenance, missing data, excluded records, row count, and whether the dataset is suitable for experimental model training.

If a feature cannot be verified, exclude it and explain why. Do not train a model yet.