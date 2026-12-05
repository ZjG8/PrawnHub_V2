# PrawnHub ML — Multi-Culture Evaluation Protocol

## Objective
Audit and complete the experimental evaluation protocol for future multi-culture prawn growth observations.

## 1. Inspect existing implementation
Review:
- `tools/ml/assess_multiculture_readiness.py`
- Existing model training and evaluation scripts.
- Existing experiment reports and completion plan.
- Existing regression metrics and baseline comparisons.
- Existing tests.

Do not recreate existing functionality.

## 2. Define evaluation requirements
Establish:
- Culture-disjoint training, validation, and test partitions.
- Minimum independent culture requirements.
- Minimum observation coverage per culture.
- Protection against culture leakage.
- Reproducible partitioning and random seeds.
- Clear handling of insufficient datasets.

Do not invent a universal minimum dataset size. Document proposed thresholds as provisional and justify them.

## 3. Define regression evaluation
For future eligible datasets, specify:
- MAE.
- RMSE.
- R², only when statistically meaningful.
- Baseline comparison.
- Per-culture performance.
- Prediction errors across different DOC ranges.

Do not report metrics as validated results when no eligible multi-culture dataset exists.

## 4. Define prediction eligibility
Establish explicit conditions under which:
- Training is permitted.
- Evaluation is permitted.
- Experimental predictions may be displayed.
- Predictions must be marked insufficient-data or unreliable.

Keep experimental growth estimates separate from actual measured weights and literature harvest references.

## 5. Tests
Add focused tests only for missing protections:
- No culture overlap across partitions.
- No evaluation with insufficient independent cultures.
- Reproducible partitioning.
- Correct metric calculations.
- Baseline comparison.
- Insufficient-data handling.

Run relevant existing and new tests.

## Restrictions
- Do not create synthetic farm observations.
- Do not modify the original six-observation dataset.
- Do not claim scientific validation.
- Do not replace the existing model.
- Do not change Android UI or Firebase.
- Do not refactor unrelated components.
- Preserve existing completed functionality.

## Deliverables
Create:

`tools/data/prawnhub_multiculture_evaluation_protocol.md`

`tools/data/prawnhub_multiculture_evaluation_protocol_report.md`

Report existing capabilities, changes made, exact test results, unresolved limitations, and whether the evaluation process is ready for future real multi-culture data.

Keep implementation minimal and token-efficient.