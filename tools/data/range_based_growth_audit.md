# Range-Based Growth Dataset Audit

Audit date: 2026-11-15  
Scope: read-only inventory and assessment of `tools/data/` and the relevant
preparation, collection, validation, and training scripts. No dataset, code,
model, Android component, Firebase record, or firmware was changed.

## Evidence boundary

Confirmed repository evidence is labelled as such below. The project owner's
clarification establishes that the ranges are actual manual indoor-farm
observations from representative five-prawn samples, not RRL-generated
values. The repository does not independently contain the raw weigh sheets,
individual weights, exact sample means, weighing times, culture IDs, or batch
IDs; those facts cannot be reconstructed from the files.

No RRL reference table or RRL-derived range column was found in the audited
data files. RRL values must remain a separately sourced comparison/readiness
resource, not farm-target data.

## Complete file inventory

| File | Kind | Rows / status | Audit role |
| --- | --- | --- | --- |
| `prawnhub_growth_dataset_v1.csv` | CSV | 6 | Primary range-observation source |
| `prawnhub_growth_dataset_v1.csv.csv` | CSV | 6 | Alternate/earlier derived copy |
| `prawnhub_growth_dataset_prepared_v1.csv` | CSV | 6 | Standard preparation output |
| `prawnhub_growth_dataset_reconstructed_v1.csv` | CSV | 6 | Sensor-reconstruction variant |
| `prawnhub_growth_dataset_prepared_reconstructed_v1.csv` | CSV | 6 | Prepared reconstructed-sensor variant |
| `growth_baseline_predictions.csv` | CSV | 6 | Legacy midpoint-based prediction output; not source data |
| `growth_baseline_model.joblib` | Model artifact | 1 file | Legacy prototype artifact; not audited as farm data |
| `growth_baseline_report.txt` | Report | 1 file | Documents legacy midpoint prototype |
| `growth_baseline_evaluation_report.txt` | Report | 1 file | Documents legacy evaluation |
| `growth_dataset_validation_report.txt` | Report | 1 file | Standard preparation report |
| `growth_dataset_reconstruction_report.txt` | Report | 1 file | Sensor reconstruction report |
| `growth_dataset_reconstructed_validation_report.txt` | Report | 1 file | Reconstructed preparation report |
| `growth_data_analysis_report.txt` | Report | 1 file | Descriptive analysis report |
| `growth_model_readiness_report.md` | Report | 1 file | Guarded scalar-target readiness report |
| `growth_weight_traceability_report.md` | Report | 1 file | Farm-range/provenance trace from Machine13 |
| `prawnhub_growth_dataset_v1_data_dictionary.md` | Documentation | 1 file | Source schema documentation |
| `prawnhub_ml_readiness_audit.md` | Documentation | 1 file | Earlier scalar-model readiness audit |
| `growth_baseline_actual_vs_loo.png` | Image | 1 file | Legacy prototype visualization |
| `growth_baseline_prediction_errors.png` | Image | 1 file | Legacy prototype visualization |
| `growth_weight_analysis.png` | Image | 1 file | Descriptive visualization |
| `sensor_analysis.png` | Image | 1 file | Sensor visualization |

No other CSV, JSON, or historical farm-weight dataset was present under
`tools/data/`. Git history contains no prior committed version of the source
CSV files.

## Source, counts, and duplicate analysis

The primary source is `prawnhub_growth_dataset_v1.csv` (six rows, lines 2-7).
All five range-bearing dataset variants and the baseline output contain the
same six sampling-date/DOC/range signatures. The signature used for this
comparison is `(sampling_date_ph, culture_day, reported_average_weight_range,
weight_min_mg, weight_max_mg)`.

| Dataset | Rows | Unique sampling dates | Range-bearing rows | Invalid/missing bounds | Distinct culture/batch IDs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary source | 6 | 6 | 6 | 0 | 0 (field absent) |
| Alternate copy | 6 | 6 | 6 | 0 | 0 (field absent) |
| Standard prepared | 6 | 6 | 6 | 0 | 0 (field absent) |
| Reconstructed | 6 | 6 | 6 | 0 | 0 (field absent) |
| Prepared reconstructed | 6 | 6 | 6 | 0 | 0 (field absent) |
| Baseline predictions | 6 | 6 | 6 | N/A: no bounds retained | 0 (field absent) |

All six primary weight signatures match all six alternate-copy signatures.
The prepared and reconstructed files propagate those same growth records;
their differences concern sensor values/provenance, not independent weighing
events. Therefore the complete audited corpus contains **six unique farm observations**,
not 30 or 36 independent records. Sampling dates are
2026-10-01, 2026-10-08, 2026-10-15, 2026-10-22, 2026-10-31, and 2026-11-15.

## Range and unit validation

The six preserved formats are `0.7–1 mg`, `10–15 mg`, `80–250 mg`,
`0.6–0.8 g`, `0.8–1 g`, and `1.2–1.5 g`: three mg rows and three g rows.
Every source row has a positive lower bound no greater than its upper bound.
The canonical `weight_min_mg` and `weight_max_mg` values are internally
consistent with the display unit; e.g., 0.6–0.8 g maps to 600–800 mg and
1.2–1.5 g maps to 1200–1500 mg. The prepared variants correctly convert those
bounds to grams.

`estimated_midpoint_mg_not_exact` and `estimated_midpoint_g_not_exact` equal
the arithmetic midpoint of their recorded bounds. This validates the
calculation only. It does **not** make a midpoint an exact average or a
measured ML target.

## Sensor fields and eligibility

The source provides temperature, TDS, turbidity, and water-level daily means
for four of six dates; October 8 and October 15 are blank. The standard
prepared file classifies four rows as `user_confirmed_physical` and two as
`review_required`; all six state `growth_model_training_eligible=no`.

The reconstructed variants fill all six sensor rows, but two are explicitly
`reconstructed_from_user_confirmation_using_october_1_values`. They are not
recovered measurements and are unsuitable as standard ML features. TDS and
turbidity also have historical provenance concerns documented by the existing
validator/readiness audit, while water level has anomalies. Thus no complete,
verified sensor-feature set is available for model training.

## Existing pipeline support

- `collect_growth_observation.py` records a range, endpoint values, and a
  calculated midpoint; it does not capture an exact mean or interval target
  provenance.
- Both preparation scripts validate positive ordered bounds and preserve ranges,
  so they can support non-ML range trend reporting.
- `validate_growth_training_data.py` requires scalar `measured_weight_g`,
  culture ID, timestamp, method, approved measured provenance, and complete
  eligible features. It intentionally rejects midpoint-derived labels.
- `train_growth_models.py` consumes scalar `measured_weight_g` only. Neither
  script implements interval regression, interval-aware scoring, or
  culture-level splitting for the currently absent culture IDs.

## Feasible approaches and limitations

| Approach | Current status | Limitation |
| --- | --- | --- |
| Range-based growth trend analysis | Descriptive-only possible | Six dependent observations, no exact means, no culture identifier, and no replicated cycle prevent inference or predictive validation. Display intervals, never midpoint-as-measurement. |
| Interval regression with lower/upper bounds | Not ready | Bounds are valid, but only six observations exist, culture/batch independence is unproven, timestamps/feature coverage are incomplete, and the existing pipeline has no interval-training or scoring implementation. |
| Growth/harvest-readiness classification against RRL | Not ready | No cited, separately structured RRL reference table or labels exist; using references must not replace farm targets. |

## Culture/batch independence

No CSV contains `culture_id` or `batch_id`. DOC values form one chronological
series (0, 7, 14, 21, 30, 45), but this is not proof of a single culture. The
number of farming cycles and their independence therefore cannot be determined
from repository data. For analysis, treat all six rows as one non-independent
time series until original records establish otherwise.

## Missing information and next requirements

1. Retain/recover original weigh records with culture or batch ID, full
   sampling timestamp/timezone, the exact range definition, and weighing
   method.
2. Collect multiple independent culture cycles before evaluating a predictive
   interval model; reserve whole cultures for validation and testing.
3. Define interval-target semantics (for example, observed min/max individual
   weights versus an uncertainty interval around a sample statistic) before
   building interval regression or its scoring rules.
4. Collect feature measurements matched to sampling time with verified physical
   provenance; do not use reconstructed sensor values as raw observations.
5. Store RRL citations and comparison categories in a distinct reference
   dataset, never in farm weight target fields.

## Decision

**INSUFFICIENT DATA.** The six range observations are internally valid and can
support transparent descriptive range-based trend displays, but they are not
sufficiently independent, complete, or provenance-rich for interval-based ML
or harvest-readiness classification.
