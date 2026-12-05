Continue the PrawnHub V2 ML data pipeline work.

Project directory:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

IMPORTANT PROJECT CLARIFICATION:

The prawn weights were obtained from our actual indoor farm. We manually weighed a representative sample of five prawns and recorded their average weight. The RRL references were used to compare growth and determine harvest readiness, not as substitutes for our farm measurements.

TASK: Trace and correctly separate the actual farm weight records from the RRL reference values.

1. Inspect all relevant files:
   - `tools/data/`
   - `tools/prepare_growth_dataset.py`
   - `tools/prepare_growth_dataset_reconstructed.py`
   - `tools/collect_growth_observation.py`
   - `tools/validate_growth_training_data.py`
   - `tools/train_growth_models.py`
   - Relevant documentation and previous dataset versions.

2. Identify the original source of the manually recorded average weights.
3. Identify which columns contain actual farm measurements and which contain RRL reference ranges or calculated midpoints.
4. Trace how the actual measurements became the current prepared CSV values.
5. Check whether the actual average measurements are preserved in another CSV, JSON, Markdown file, or previous dataset version.
6. If actual measured averages are available, map them to:
   - `culture_id`
   - `sampling_datetime_ph`
   - `culture_day`
   - `measured_weight_g`
   - `sample_size_prawns`
   - `measurement_method`
   - `target_provenance`

7. Keep RRL reference data separate from actual measured targets.
8. Do not calculate actual measured weights using RRL midpoints.
9. Do not invent missing dates, measurements, culture IDs, or provenance.
10. Do not delete or overwrite existing datasets.
11. Do not modify Android code, Firebase, firmware, or train a model yet.

DELIVERABLE:

Produce a traceability report containing:
- Exact source file and location