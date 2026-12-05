# Machine72 — Harvest Outcome Modeling and Readiness Evaluation

**Project:** PrawnHub V2  
**Project path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`  
**Scope:** Research pipeline for evaluating harvest-timing feasibility using verified growth and harvest records

## Objective

Prepare and evaluate a defensible harvest-timing research pipeline using only verified biological measurements and actual partial/final harvest outcomes.

The current PrawnHub culture is still ongoing. No actual harvest outcome labels are available for it. The existing continuous-growth research dataset contains six sample-range observations from one chronology, and its candidate Logistic/Gompertz curves do not support a harvest-date estimate. The provisional 15 g, 20–25 g, and 25–30 g weight references are classifications, not observed harvest outcomes or validated universal biological thresholds.

Machine72 must therefore implement a **readiness-gated research and evaluation pipeline**, not manufacture a harvest predictor or show a fabricated harvest date.

## 1. Prerequisite and Source Audit

Before editing, inspect the current project state and the completed outputs of Machine70 and Machine71.

Verify:
- Machine70 diagnostics integration and integrity checks.
- Machine71 measurement-event schema, append-only ledger, validators, and normalized dataset export.
- Current dataset and manifest fingerprints.
- Actual culture IDs and event counts.
- Whether any new genuine weight or harvest records have been supplied since the prior plan.
- Existing model artifacts, tests, and Android Growth presentation.

Do not assume Machine70 or Machine71 succeeded merely because their plans exist. If either is incomplete, report the dependency gap and implement only isolated work that does not depend on missing outputs.

## 2. Define the Harvest Prediction Target Precisely

Document the distinction between these possible targets:

1. **Weight-threshold crossing:** estimated DOC/date when a modeled representative sample-range statistic reaches a specified reference weight.
2. **Partial harvest event:** actual date and size distribution for a recorded partial harvest.
3. **Final harvest event:** actual date and size distribution for a recorded final harvest.
4. **Farm decision/readiness:** a management decision involving more than modeled weight, and not something this model may automatically declare.

Do not conflate a threshold-crossing estimate with an actual harvest date. Do not call a threshold crossing "harvest readiness."

The model must explicitly state whether it predicts a minimum, maximum, mean, median, or another statistic. The existing dataset contains low/high sample-range endpoints among sampled prawns; it does not contain a measured mean.

## 3. Create a Versioned Harvest Research Contract

Define a versioned contract for future harvest-model experiments. Include:

- `model_id`
- `model_version`
- `status`
- `target_definition`
- `target_weight_g` or explicit harvest-event target
- `culture_id`
- `training_culture_count`
- `training_event_count`
- `observed_doc_range`
- `harvest_outcome_count`
- `validation_method`
- `validation_metrics`
- `readiness_blockers`
- source dataset fingerprint
- artifact fingerprint, if an artifact is ever provisioned

The contract must distinguish:
- unavailable,
- research-only candidate,
- eligible for internal evaluation,
- evaluated on held-out cultures,
- approved for experimental app display.

Do not use a status such as validated, accurate, reliable, or farm-ready unless supported by documented evaluation appropriate to that claim.

## 4. Implement Readiness Gates

The pipeline must fail closed unless it has enough valid records to perform culture-disjoint evaluation.

At minimum require:
- Stable, farm-confirmed `culture_id` for every training observation.
- Verified sample-range events with dates, DOC, sample size, units, and provenance.
- Actual partial/final harvest outcomes for any model that claims to predict harvest events.
- More than one independent culture represented in both training and held-out evaluation, with no events from a culture split across folds.
- Adequate observed DOC and weight coverage for the requested target.
- No target leakage from post-harvest information or future measurements.
- Reproducible dataset and artifact fingerprints.

Retain existing five-independent-culture, three-events-per-culture, and fifteen-event checks where applicable, but document that these are engineering safeguards, not scientifically proven sufficiency thresholds. Do not imply that meeting counts alone establishes validity.

If there are no actual harvest outcomes, the harvest-event prediction path must remain unavailable. A separate weight-threshold crossing experiment may be evaluated only if its input growth model is eligible and the target is within supported evidence; it must not be mislabeled as a harvest-date prediction.

## 5. Candidate Modeling and Evaluation

Inspect available verified data first. Do not train a model if readiness gates fail.

If sufficient data exists:
- Compare simple, interpretable baselines before complex models.
- Use culture-disjoint holdout or grouped cross-validation.
- Report errors in days and, where applicable, weight units.
- Report sample counts, culture counts, target coverage, and limitations.
- Compare predictions with actual recorded harvest events.
- Evaluate partial and final harvest separately if the data supports it.
- Assess calibration/uncertainty only with a method supported by sufficient independent data.
- Record failure cases and out-of-domain requests.
- Save a reproducible experiment report and versioned manifest.

If data is insufficient:
- Do not fit a production-facing harvest model.
- Generate a clear readiness report listing exact missing fields, cultures, event counts, harvest outcomes, and DOC/weight coverage.
- Keep the predictor artifact absent.
- Keep Android harvest prediction unavailable.

Do not invent labels, augment with synthetic farm data, or use the existing six records as if they represent independent cultures.

## 6. Weight Threshold Crossing — Separate Experimental Path

If the continuous growth model is still not prediction-ready, do not estimate threshold crossing.

If it later becomes eligible:
- Treat 15 g, 20–25 g, and 25–30 g only as configurable literature/reference categories supplied by the project, not universal biological truths.
- Define the exact sample statistic used for each crossing.
- Calculate crossing date only inside the model's validated DOC and weight domain.
- If the fitted curve's asymptote is below the target, return `unreachable_under_fitted_model` rather than an arbitrary date.
- If the target is outside validated coverage, return unavailable with the reason.
- Propagate uncertainty only if the underlying model supports calibrated uncertainty.
- Never extrapolate beyond evidence simply because the mathematical function returns a number.

## 7. Android Integration

Do not add harvest predictions to the Growth screen unless a versioned predictor artifact passes all readiness and integrity checks.

When unavailable, display a specific state:
- no actual harvest outcomes available;
- insufficient independent culture records;
- target outside validated growth range; or
- model artifact not provisioned.

If only a threshold-crossing experiment is eligible, label it exactly as an experimental estimated weight-threshold crossing, not an ML harvest date or harvest-readiness determination.

Do not add a manually configured harvest date or target duration. Do not replace existing Growth screen behavior with placeholder numbers.

## 8. Protected Features

Do not modify:
- ESP32/Arduino firmware.
- Pump controls or Firebase control paths.
- Firebase History records or History UI.
- Authentication, roles, Firebase rules, or Firebase configuration.
- Feeder, aerator, filter, or motor controls.
- Admin dashboard.
- Reports/exports.
- Existing Random Forest v1 artifacts, manifest, hashes, verifier, or inference safeguards.
- Machine70 diagnostics contract or Machine71 measurement ledger, except for a strictly necessary backward-compatible integration.

## 9. Tests

Add tests for:
- Missing harvest outcomes blocks harvest-event model creation.
- Unconfirmed/missing culture IDs block grouped evaluation.
- No culture leakage between train and validation folds.
- Duplicate or invalid harvest event rejection.
- Partial and final harvest outcomes remain distinct.
- No target leakage from post-harvest or future fields.
- Insufficient target coverage returns unavailable.
- Target above fitted asymptote returns unreachable/unavailable, never a fabricated date.
- Threshold crossing is not labeled as actual harvest date/readiness.
- Dataset and artifact hash mismatch fails closed.
- No synthetic observations or outcomes are generated.
- Current ongoing culture remains without a harvest outcome.
- Existing Random Forest v1 and Growth behavior remain unchanged when the new model is unavailable.

Run:

```powershell
python -m unittest discover -s tools/ml -p "test_*.py"
.\gradlew.bat testDebugUnitTest
.\gradlew.bat assembleDebug
git diff --check
```

Report exact failures if any command cannot run.

## 10. Final Report

Report:
1. Machine70/Machine71 prerequisite status.
2. Current verified weight and harvest dataset counts.
3. Exact readiness blockers.
4. Whether a candidate was trained; if not, why not.
5. Evaluation design and metrics, if performed.
6. Artifact and dataset fingerprints.
7. Android behavior and exact unavailable reason.
8. Tests and build results.
9. Confirmation that protected features remain untouched.

**Critical acceptance rule:** Machine72 must establish whether PrawnHub has evidence to predict harvest timing. If the evidence is insufficient, the correct successful result is a reproducible readiness report and a safely unavailable prediction—not a fabricated harvest date.
