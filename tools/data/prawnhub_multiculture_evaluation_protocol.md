# PrawnHub multi-culture evaluation protocol

**Status: experimental data protocol only — not scientifically validated and not for farm, feeding, or harvest decisions.**

## Eligibility and partitioning

Use only rows accepted by `validate_ml_observation_collection.py`: verified farm measurements with a valid culture, event, timestamp, DOC, target form, unit, and provenance. Keep range-endpoint targets and actual individual-weight targets as separate workflows; never turn a range into individual-prawn weights.

Partition only by `culture_id`, never by individual row. The deterministic current allocation sorts culture IDs, then assigns the configured training cultures first, validation cultures next, and remaining cultures to test. A culture must occur in exactly one partition. Candidate selection uses validation MAE only; untouched test cultures are not used for selection.

The default safeguards are provisional engineering thresholds, not universal scientific minimums: five independent cultures, three training cultures, one validation culture, one test culture, three events per culture, nine range events for endpoint work, and thirty genuine individual measurements for individual-weight work. They exist to prevent obvious culture leakage and too-small partitions. A future domain review may raise or replace them based on the study design.

The random-forest candidate has fixed `random_state=20261117` and uses one job. Reports/artifacts record input hashes, package versions, model configuration, seed, and partition cultures for reproducibility.

## Regression evaluation

For each target and candidate, report:

- MAE (g), the average absolute error.
- RMSE (g), which emphasizes large errors.
- R² only when the evaluated target has at least two observations and non-zero target variance; otherwise report it as unavailable.
- The MAE/RMSE difference from the median baseline. Negative differences are lower error, not proof of validity.
- Overall, per-culture, and populated DOC-band scores: DOC 0–14, 15–30, and 31+.

Do not pool or conceal an empty DOC band. Do not call any metric a validated result until an eligible real multi-culture dataset exists and an independent domain review has assessed the design and held-out findings.

## Prediction eligibility

Training is permitted only after the configured readiness assessment succeeds and a workflow has qualifying targets in the required independent cultures. Evaluation is permitted only on the culture-disjoint validation/test partitions after training. If either criterion fails, the workflow must refuse artifact creation/evaluation and report insufficient data.

Any future displayed experimental estimate must retain `experimental_not_validated_not_for_farm_decisions`, identify its target semantics (range endpoint versus individual weight), show only within its documented DOC range, and be kept separate from measured weights and literature harvest references. It must be marked insufficient-data/unreliable whenever no eligible artifact exists, readiness fails, a requested DOC is outside the supported range, target semantics do not match, or artifact trust/approval fails. This protocol does not authorize Android display changes.

## Commands

```powershell
python tools/ml/assess_multiculture_readiness.py --input-glob 'tools/data/future_observations/*.csv'
python tools/ml/train_multiculture_models.py --input-glob 'tools/data/future_observations/*.csv'
python -m unittest tools/ml/test_train_multiculture_models.py tools/ml/test_assess_multiculture_readiness.py tools/ml/test_validate_ml_observation_collection.py
```

No command above creates farm observations. The training command must refuse when the future collection is insufficient.
