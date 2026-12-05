# PrawnHub ML — Prediction Reliability and Robustness Audit

## Objective
Perform a read-only audit of the existing experimental ML pipeline and Android growth prediction integration to identify weaknesses in prediction reliability, unsupported extrapolation, input validation, and uncertainty communication.

## Inspect
- Existing ML training and inference scripts.
- `GrowthPredictionService.java`.
- `DocGrowthBaselinePredictionService.java`.
- GrowthActivity and its prediction UI.
- Existing inference security and completion reports.
- Existing model evaluation and tests.

## Audit requirements

1. Input validation:
   - Missing, invalid, negative, or out-of-range inputs.
   - Unsupported DOC values.
   - Incorrect units and measurement types.

2. Extrapolation:
   - Predictions beyond observed DOC ranges.
   - Predictions beyond observed weight ranges.
   - Clear distinction between interpolation and extrapolation.

3. Prediction reliability:
   - Determine whether uncertainty is actually calculated.
   - Identify unsupported confidence or accuracy claims.
   - Check whether predictions can be mistaken for actual measurements.

4. Android integration:
   - Identify whether experimental predictions are visibly labeled.
   - Check whether unavailable or unreliable predictions are handled safely.
   - Ensure actual measurements and literature references remain separate.

5. Tests:
   - Inspect existing test coverage.
   - Identify concrete missing cases.
   - Do not duplicate existing tests.

## Restrictions
- READ-ONLY audit.
- Do not change source code, datasets, models, Firebase, or Android UI.
- Do not generate synthetic observations.
- Do not claim scientific validation.
- Do not invent confidence intervals or accuracy figures.

## Deliverable
Create:

`tools/data/prawnhub_ml_prediction_reliability_audit.md`

Include:
- Files inspected.
- Verified existing protections.
- Findings and severity.
- Missing tests.
- Recommended next implementation steps.
- Exact evidence and limitations.

Keep the audit focused and token-efficient.