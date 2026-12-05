# Growth Weight Traceability Report

## Scope and conclusion

This is a read-only trace of the repository contents as of 2026-11-15. No
source dataset was changed, no values were derived from a reference range, and
no model was trained.

The project clarification establishes that the six observations came from
manual indoor-farm sampling of five representative prawns. The repository does
not, however, preserve an exact numeric mean for any sampling event. It stores
a date, DOC, sample size, and a reported weight range. The numeric midpoint
columns are calculated values, not recorded farm means, and must remain
ineligible as measured-weight targets.

No RRL source table, RRL reference-range column, or external-reference value
was found in `tools/data/`, the relevant pipeline scripts, or the checked prior
dataset version. Accordingly, the present ranges are treated as the preserved
farm observation records described by the project clarification; they cannot
be labelled as RRL values from repository evidence. RRL comparisons, if kept,
need a separately sourced reference dataset with citation and units.

## Exact source and locations

| Item | Exact location | What it preserves | Classification |
| --- | --- | --- |
| Primary source rows | `tools/data/prawnhub_growth_dataset_v1.csv`, rows 2-7 | Date, DOC, sample size `5`, reported farm weight range, range endpoints, and sensor summary | Farm observation record; not an exact mean target |
| Earlier/alternate prepared-like copy | `tools/data/prawnhub_growth_dataset_v1.csv.csv`, rows 2-7 | The same date/DOC/range/sample-size representation, plus converted grams and sensor classifications | Derived/alternate copy; not an exact mean target |
| Standard prepared output | `tools/data/prawnhub_growth_dataset_prepared_v1.csv`, rows 2-7 | Carries the range/endpoints forward and converts endpoints/midpoint to grams | Derived output; not a target source |
| Reconstructed sensor variant | `tools/data/prawnhub_growth_dataset_reconstructed_v1.csv`, rows 2-7 | Carries the same growth fields while changing sensor provenance only | Derived output; not a target source |
| Reconstructed prepared output | `tools/data/prawnhub_growth_dataset_prepared_reconstructed_v1.csv`, rows 2-7 | Carries the same growth fields into a sensitivity-only sensor dataset | Derived output; not a target source |
| Baseline output | `tools/data/growth_baseline_predictions.csv` | Fitted and leave-one-out predictions based on midpoint values | Prediction output; never a target source |

The repository history has no earlier committed revision of either source CSV,
and the searched CSV, JSON, Markdown, and text files contain no exact
per-observation farm mean or raw individual weights.

## Column provenance and separation

| Columns | Meaning | Permitted use |
| --- | --- | --- |
| `sampling_date_ph`, `culture_day`, `sample_size_prawns`, `reported_average_weight_range`, `weight_min_mg`, `weight_max_mg` | Preserved details of the manually sampled farm observation. `sample_size_prawns` is `5` for each source row. | Traceability and descriptive analysis only until an exact mean and time are recovered. |
| `estimated_midpoint_mg_not_exact`, `estimated_midpoint_g_not_exact` | Arithmetic midpoint of `weight_min_*` and `weight_max_*`. | Explicitly non-measured; never map to `measured_weight_g`. |
| `baseline_fitted_weight_g`, `leave_one_out_estimate_g` | Outputs of the DOC-only baseline. | Predictions only; never training labels. |
| Sensor columns and reconstructed sensor fields | Environmental readings/provenance. They do not establish a prawn weight. | Feature review only; reconstructed values remain excluded from standard training. |

There are no repository columns identified as RRL reference ranges. If RRL
comparisons are added later, keep them in distinct fields such as
`rrl_reference_min_g`, `rrl_reference_max_g`, `rrl_citation`, and
`rrl_reference_purpose`; do not place them in measured-target columns.

## Transformation trace

1. `prawnhub_growth_dataset_v1.csv` is the source read by
   `tools/prepare_growth_dataset.py` (`INPUT_FILE`, lines 33-36).
2. The preparation script validates the source range/endpoints and verifies
   that `estimated_midpoint_mg_not_exact` is the arithmetic midpoint (lines
   239-302). It writes the range, endpoints, and midpoint unchanged in meaning
   to `prawnhub_growth_dataset_prepared_v1.csv` (lines 395-454), adding unit
   conversions.
3. `tools/reconstruct_sensor_dataset.py` takes the same primary source and
   writes `prawnhub_growth_dataset_reconstructed_v1.csv`. Its reconstruction
   is explicitly for sensor fields; it does not recover or create weight
   measurements.
4. `tools/prepare_growth_dataset_reconstructed.py` preserves those growth
   fields in the reconstructed prepared output (lines 236-291).
5. The legacy `tools/train_growth_baseline.py` consumes
   `estimated_midpoint_g_not_exact` (line 30), producing prediction files.
   This is historical prototype behaviour, not evidence of a measured target.
6. The guarded validator requires `measured_weight_g`, `culture_id`, a sampling
   timestamp, documented method, and approved provenance. The current prepared
   dataset lacks these fields, so it remains blocked.

## Required training-field mapping

No exact measured averages are available to map. The safe mapping is therefore
intentionally incomplete:

| Required field | Available evidence | Mapping decision |
| --- | --- | --- |
| `culture_id` | No culture identifier in any inspected data file. | Do not infer or invent. |
| `sampling_datetime_ph` | Date only in `sampling_date_ph`; no weighing time. | Do not invent a timestamp. |
| `culture_day` | Present in the primary source rows: 0, 7, 14, 21, 30, 45. | May be copied when a matching raw record is recovered. |
| `measured_weight_g` | No exact recorded mean; only ranges/endpoints and calculated midpoints. | Leave absent. Do not use a midpoint. |
| `sample_size_prawns` | `5` in each primary source row. | May be copied when a matching raw record is recovered. |
| `measurement_method` | Project clarification says manually weighed representative sample; no record-level procedure, scale, or aggregation note exists. | Preserve as an audit note, but do not fabricate a documented training value. |
| `target_provenance` | Project clarification supports farm-origin provenance; no row-level target provenance field exists. | Do not backfill. Add only with the original measurement record. |

## Next safe action

Recover the original weigh-sheet, logbook, scale export, or farm record for
each date. It must identify the culture, weigh time with timezone, exact mean
in grams (or all individual weights and the documented aggregation), sample
size, method, and measured-farm provenance. Only then create a new additive
measured-target dataset; preserve the existing range datasets unchanged and
keep any RRL comparison table separate.
