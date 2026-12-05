# PrawnHub ML Readiness Audit

Audit scope: dataset and model readiness only. This report does not train a model, change Firebase data, change firmware, or change the Android app.

## Decision

**Prawn-growth model training is not ready.** The repository has six growth observations from one culture, no exact measured-weight target, incomplete and reconstructed sensor summaries, and no independent holdout culture. A Random Forest regressor, a Linear Regression baseline, or a fair comparison between them would not be reliable with this material.

## Dataset inventory

| File | Rows | Unique DOC values | Purpose / status |
| --- | ---: | ---: | --- |
| `prawnhub_growth_dataset_v1.csv` | 6 | 6: 0, 7, 14, 21, 30, 45 | Source growth observations and daily sensor summaries. |
| `prawnhub_growth_dataset_prepared_v1.csv` | 6 | 6 | **Exact input to `tools/train_growth_baseline.py`.** |
| `prawnhub_growth_dataset_reconstructed_v1.csv` | 6 | 6 | Adds user-confirmed reconstructions for DOC 7 and 14; raw sensor records are unavailable. |
| `prawnhub_growth_dataset_prepared_reconstructed_v1.csv` | 6 | 6 | Prepared reconstructed variant; marks all rows `growth_model_training_eligible=no`. |
| `growth_baseline_predictions.csv` | 6 | 6 | Output from the existing DOC-only Linear Regression prototype; not a source dataset or target source. |

There are no duplicate `(sampling_date_ph, culture_day)` records in these CSVs. The six culture days are all distinct. The source and prepared datasets have missing temperature, TDS, turbidity, and water-level summaries at DOC 7 and 14. The reconstructed variant fills those cells by copying the DOC 0 values based on user confirmation; it is not recovered sensor history and cannot be used as standard training data.

The prepared source dataset reports six valid date, DOC, sample-size, range, and midpoint fields. That is validation of file structure only, not evidence that the labels are ground truth. Water-level summaries are additionally flagged as anomalous at DOC 30 and DOC 45.

## Target-variable assessment

The current training script uses `estimated_midpoint_g_not_exact` as its target. It is calculated from the endpoints of each reported average-weight range:

- DOC 0: 0.7–1 mg -> midpoint 0.00085 g
- DOC 7: 10–15 mg -> midpoint 0.0125 g
- DOC 14: 80–250 mg -> midpoint 0.165 g
- DOC 21: 0.6–0.8 g -> midpoint 0.7 g
- DOC 30: 0.8–1 g -> midpoint 0.9 g
- DOC 45: 1.2–1.5 g -> midpoint 1.35 g

Individual weights are unavailable, and the exact measured mean for each five-prawn sample is unavailable. Therefore the current target is an **estimated literature-/reported-range midpoint**, not an actual measured prawn weight. Existing model predictions and `baseline_fitted_weight_g` / `leave_one_out_estimate_g` must never be reused as targets.

## Feature assessment

| Candidate feature | Availability and provenance | Audit decision |
| --- | --- | --- |
| DOC | Available at all six rows; derived from the culture start date. | Valid descriptive feature, but six values from one culture are insufficient for training/validation. |
| Temperature | Physically measured according to the stated data rule; source prepared CSV is missing DOC 7 and 14 and reconstructed values are not raw history. | Potential future feature only after matching raw readings to real weighings and collecting more cultures. |
| Salinity / TDS | The October–November firmware produced randomized values. | **Invalid model input. Exclude all historical TDS values.** Do not describe them as physical measurements. |
| Turbidity | The October–November firmware produced randomized values. | **Invalid model input. Exclude all historical turbidity values.** Do not describe them as physical measurements. |
| Water level | Present on some rows, but anomalous at DOC 30 and DOC 45. | Exclude pending separate sensor/data review; it is not part of the requested candidate-feature set. |

Daily summaries are not necessarily readings taken at the time the prawns were weighed. This mismatch also prevents a valid sensor-to-growth feature relationship from being inferred from the present files.

## Existing implementations and reports

- `tools/train_growth_baseline.py` trains a **DOC-only Linear Regression** model from `prawnhub_growth_dataset_prepared_v1.csv`, using all six midpoint labels. It reports an exploratory leave-one-out MAE of 0.097670 g and RMSE of 0.123900 g. These metrics are not reliable accuracy evidence because of the sample size, label uncertainty, and single-culture dependence.
- `tools/evaluate_growth_baseline.py` evaluates that prototype's saved predictions and produces the baseline evaluation report and charts. It does not provide an independent test set.
- `tools/train_sensor_forecast.py` contains `RandomForestRegressor`, but it forecasts sensor values one hour ahead from a Firebase history export. It is not a prawn-weight growth model and cannot establish readiness for growth prediction.
- Reconstruction and preparation scripts correctly identify reconstructed records and state that growth-model training is not ready.
- Android integrates `DocGrowthBaselinePredictionService`, a DOC-only experimental Linear Regression formula. It does not contain a Random Forest growth model. The separate dashboard sensor forecast is not a prawn-weight prediction feature.

## Model readiness

| Question | Result | Reason |
| --- | --- | --- |
| Random Forest Regression | Not ready | Six observations cannot support tree complexity, tuning, or meaningful out-of-sample evaluation. |
| Linear Regression baseline | Prototype exists only | A six-point DOC-only fit is useful for demonstration, not a dependable baseline. Its target is midpoint-derived. |
| Fair RF vs. linear comparison | Not ready | Both models would be trained/evaluated on the same six dependent observations; no unseen culture exists. |
| Reliable validation | Not ready | Leave-one-out is exploratory only. It cannot replace a culture-level, time-aware holdout set. |

## What is required before training

1. Collect exact individual prawn weights or a documented measured sample mean, with weighing time, unit, sample size, method, pond/culture identifier, and observer.
2. Collect multiple independent cultures/ponds across complete cycles; reserve whole unseen cultures for final testing.
3. Record a reliable culture start date so DOC is reproducible for every measurement.
4. Replace or repair the randomized TDS and turbidity firmware path, then collect verified raw values. Do not backfill them from the present historical data.
5. Match temperature readings to each weighing time (or use a predeclared aggregation window), retain raw provenance, and explicitly mark missing values.
6. Resolve water-level anomalies before considering that feature.
7. Define the target before modelling: measured grams per prawn (or a clearly documented measured sample mean), never a prediction or midpoint proxy.
8. Pre-register a culture-level train/validation/test split and evaluation metrics before comparing Linear Regression with Random Forest.

## Limitations

- The audit relies on repository datasets, scripts, and reports; it does not independently verify farm observations.
- User-confirmed physical records are not independent verification.
- The current evidence cannot establish model accuracy, scientific validity, or production readiness.
- This report intentionally makes no recommendation to deploy a Random Forest growth model now.
