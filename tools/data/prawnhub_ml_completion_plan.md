# PrawnHub ML Capstone Completion Plan

**Current status: experimental research tooling only. No existing prediction is validated for farm, feeding, or harvest decisions.**

## Completed components

- Dataset provenance and validation: the original six-observation endpoint dataset is preserved in `tools/data/prawnhub_ml_training_dataset.csv`; future collection is schema/provenance-validated by `tools/ml/validate_ml_observation_collection.py`.
- Endpoint experiment: `tools/ml/endpoint_range_experiment.py` compares median baseline, log-linear regression, and log-random-forest candidates for separate observed sample-range endpoints. Reproducible outputs are in `tools/ml/artifacts/endpoint_experiment_*` and `tools/data/prawnhub_ml_experiment_report.md`.
- Evaluation reporting: LOO and chronological metrics are reported, with no best-model claim. Random forest has lower reported error than the median baseline in this six-event experiment, while the log-linear candidate is materially unstable.
- Multi-culture safeguards: `tools/ml/assess_multiculture_readiness.py`, `tools/ml/train_multiculture_models.py`, and tests enforce validated inputs, culture-disjoint partitions, five-culture engineering safeguards, separate range/individual targets, and refusal before artifact output when readiness fails.
- Inference design: `tools/ml/inference_contract.py` specifies separate prediction payloads and fail-closed validation. It is not ready to serve a production artifact because no eligible multi-culture artifact exists and artifact-trust provisioning remains incomplete.
- Harvest references: `tools/data/prawnhub_rrl_harvest_references.csv` is traceable background/reference material, not a training label source. Validators reject RRL/literature provenance in future farm observations.

## Critical limitations

The original data has six chronological observations from one culture and uses DOC as its only feature. It cannot establish independent generalization, biological accuracy, individual-prawn weight prediction, harvest classification, reliable uncertainty, or actionable farm recommendations. LOO leaks later time context into some folds; chronological evaluation has only three held-out predictions. Range endpoints are not population means or individual weights.

## Remaining work, ordered by priority

| Priority | Task | Exact files | Acceptance criteria |
|---:|---|---|---|
| P0 | Collect real, validated multi-culture observations. | `tools/data/prawnhub_ml_observation_template.csv`, `tools/ml/validate_ml_observation_collection.py`, `tools/ml/assess_multiculture_readiness.py` | At least five independent `culture_id` values; at least three train cultures, one validation culture, one test culture; each has the configured event coverage. No RRL, reconstructed, or fabricated labels. |
| P0 | Maintain separate target evidence. | Same collection template and validator | At least nine valid range events for endpoint workflow and at least 30 genuinely measured individual weights distributed across qualifying cultures for individual workflow. Never derive individual records from ranges. |
| P1 | Re-run readiness and train only if safeguards pass. | `tools/ml/assess_multiculture_readiness.py`, `tools/ml/train_multiculture_models.py` | Readiness reports eligible future farm files; train/validation/test culture sets do not overlap; metadata records environment, inputs, model configuration, and partitions. |
| P1 | Complete artifact approval before invoking inference. | `tools/ml/inference_contract.py`, `tools/data/prawnhub_ml_inference_design.md`, `tools/data/prawnhub_ml_inference_audit.md` | An authorized operator provisions a protected artifact trust anchor; no application caller chooses the trust root; malformed/unapproved artifacts fail closed. This is a release-engineering task, not a reason to train or deploy the six-row experiment. |
| P2 | Update reproducibility/readiness documentation after real collection. | `tools/data/prawnhub_ml_readiness_report.md`, `tools/data/prawnhub_ml_training_pipeline_report.md`, `tools/data/prawnhub_ml_completion_plan.md` | Reports identify input file hashes, collection date/range, partition composition, workflow-specific metrics, and limitations without claiming scientific or operational validity. |
| P2 | Conduct an independent scientific review before any operational proposal. | Collection protocol, metadata, held-out results | Evidence supports the intended claim across independent cultures and real operating conditions. This is outside the current software-only repository work. |

## Commands

```powershell
# Validate each new, real farm-observation file.
python tools/ml/validate_ml_observation_collection.py path\to\observations.csv

# Assess all validated future observations; this never trains.
python tools/ml/assess_multiculture_readiness.py --input-glob 'tools/data/future_observations/*.csv'

# Training remains refused until readiness safeguards pass.
python tools/ml/train_multiculture_models.py --input-glob 'tools/data/future_observations/*.csv'

# Verify all current ML behavior.
python -m unittest tools/ml/test_inference_contract.py tools/ml/test_train_multiculture_models.py tools/ml/test_assess_multiculture_readiness.py tools/ml/test_validate_ml_observation_collection.py tools/ml/test_endpoint_range_experiment.py

# Reproduce the preserved six-row endpoint experiment for inspection only.
python tools/ml/endpoint_range_experiment.py
```

## ML completion gate

The capstone ML component is complete as an **experimental multi-culture pipeline** when P0 and P1 acceptance criteria are met, all ML tests pass, artifacts can be independently approved through the documented trust process, and reports preserve target separation and limitations. It is not complete for farm decisions merely because these engineering gates pass; that requires additional real-world validation and domain review.
