# PrawnHub Future ML Observation Collection Guide

This template collects future **farm measurements** only. It does not train a model, change the original six observations, or make farm recommendations.

## One culture cycle and sampling event

- Give every independent culture cycle a stable `culture_id`, such as `pond_a_cycle_01`. Do not reuse it for a later stocking cycle, even in the same pond.
- Give each weighing session a `sampling_event_id`. All rows from the same session use the same culture ID, DOC, and ISO-8601 Philippine timestamp (for example, `2026-11-17T09:00:00+08:00`).
- Record weights in grams (`g`) after any manual conversion. Preserve the original unit and conversion details in `notes`; do not mix units in ML fields.

## Choose the correct observation type

- `sample_range`: Enter one row for a real representative sample. Enter the actual number weighed in `sample_size_prawns`, and its observed lower and upper weights in `min_weight_g` and `max_weight_g`. This remains a range endpoint observation—not an average or fabricated individual records.
- `individual_weight`: Use only if each individual prawn was actually weighed. Enter its stable `individual_prawn_id` and `individual_weight_g`. Leave range fields blank. Never derive individual values from a range.
- A sampling event may contain a range row and genuine individual rows, but their culture, DOC, and timestamp must agree.

## Provenance and optional sensors

- `weight_provenance` must describe a real farm measurement and begin with `farm_`, such as `farm_manual_representative_sample_range` or `farm_scale_individual_measurement`.
- Set `verification_status` to `verified_farm_measurement` only after a responsible farm operator has checked the culture ID, DOC, sampling timestamp, count, unit, and recorded weights against the source log/scale record. Do not submit pending or retrospective guesses in this file.
- Never put RRL, literature, reference, estimated, midpoint, predicted, synthetic, simulated, randomized, or reconstructed values in this collection file as farm training labels.
- Sensors are optional. If any sensor value is recorded, its `sensor_timestamp_ph` must exactly match the sampling timestamp and `sensor_provenance` must be `farm_sensor_timestamp_matched`. Leave all sensor fields blank when this evidence is unavailable.

## Validation

Run this before accepting a collection file:

```powershell
python tools/ml/validate_ml_observation_collection.py path\to\observations.csv
```

The validator rejects missing culture IDs or verification status, invalid dates/DOC/sample sizes/ranges, duplicate records, inconsistent events, non-gram units, fabricated individual values, synthetic/estimated/RRL/literature provenance, and unmatched sensor records. Passing validation only confirms data structure; it does not validate a model or support farm decisions.

## Keep cultures separate in future evaluation

Collect at least several verified events for each independent culture before considering training. Future training, validation, and test datasets must be partitioned by `culture_id`, never by randomly splitting rows: observations from the same culture share stock, environment, and chronology, so putting them in different partitions would leak information and make evaluation appear better than it is. The readiness tool creates culture-disjoint partitions and refuses training when its configured independent-culture requirements are not met.
