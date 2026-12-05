Prepare the next-stage PrawnHub ML data collection structure.

Inspect the existing dataset, validation scripts, and ML artifacts.

Create:
1. `tools/data/prawnhub_ml_observation_template.csv` for future farm sampling records.
2. `tools/data/prawnhub_ml_data_collection_guide.md` explaining how to record observations correctly.
3. A Python validator that checks required fields, units, valid DOC, culture IDs, sampling dates, weight ranges, and missing values.

Requirements:
- Preserve the original six farm observations and existing datasets.
- Support multiple independent culture cycles.
- Distinguish sampling-event ranges from individual-prawn measurements.
- Allow individual weights when actually measured; never fabricate them.
- Keep sensor readings optional and require timestamp matching and provenance before accepting them as ML features.
- Never use RRL references as farm training labels.
- Reject duplicate or inconsistent records.
- Do not train a new model or modify Android, Firebase, or ESP32.
- Add automated tests and document actual test results.

Keep the structure compatible with future range-endpoint regression and possible individual-weight prediction.