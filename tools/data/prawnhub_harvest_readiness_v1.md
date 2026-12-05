# Harvest Outcome Research Readiness v1

**Status: `unavailable`; no harvest predictor was trained or provisioned.**

## Audited source counts

- Measurement ledger events: 0
- Verified model-ready growth events: 0
- Legacy chronology: 6 range rows, not treated as independent confirmed cultures (SHA-256 `48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3`)
- Confirmed cultures represented in growth: 0
- Actual verified harvest outcomes: 0 (partial 0, final 0)
- Observed growth DOC range: `None`

## Readiness blockers

- No verified model-ready growth events are available.
- No farm-confirmed culture IDs are represented in verified growth data.
- Need at least 5 independent growth cultures; found 0.
- Each future confirmed culture must contribute at least 3 verified pre-outcome growth events.
- Need at least 15 verified range events; found 0.
- No actual verified partial or final harvest outcomes are available.
- Culture-disjoint evaluation needs at least two independent cultures in each split.
- Observed growth DOC coverage is unavailable.

## Target and evaluation contract

The target is an actual partial/final harvest event date and type, not a mathematical weight-threshold crossing and not a farm management/readiness decision. Growth features are limited to verified pre-outcome sample-range events; the modeled statistic is minimum/maximum, with mean available only when directly documented or computed from a complete set of individually measured prawns.
Partial and final outcomes remain distinct. No post-harvest fields, sensor telemetry, or future measurements may leak into training features. Metrics would report date error in days and separately evaluate each outcome type using culture-grouped holdout; uncertainty calibration is not claimed without adequate independent data.
- No split assigned: insufficient distinct confirmed culture IDs.

## Threshold crossing

The separate weight-threshold crossing path is unavailable because the upstream continuous growth model is not approved for prediction and there is no validated target coverage. Reference categories (15 g, 20–25 g, 25–30 g) are not universal biological thresholds. A future crossing estimate must name its sample statistic, remain inside validated DOC/weight evidence, report asymptote-unreachable targets explicitly, and must not be called an actual harvest date or harvest readiness.

## Reproducibility and safeguards

- Source bundle SHA-256: `6c7923e4be8c725aa4a7691f205e4823013ed3beefbb623403e7230fc20577d3`
- Growth export SHA-256: `8dcce82ee26caec45e9e6439d3bc2bfa128965d45c133e209cde60c6e1283501`
- Actual harvest ledger SHA-256: `8e3b849ee482986d2411caa8f4243cd36480689760f29b8c87c0d0d57678d6a6`
- Predictor artifact: absent; artifact fingerprint is null.
- Five cultures / three events per culture / fifteen events remain engineering safeguards only, not scientific sufficiency claims.
- Android continues to show harvest prediction unavailable: no actual harvest outcomes, insufficient independent culture records, and no approved artifact.
- Existing Random Forest v1, Growth behavior, Machine70 diagnostics, Machine71 measurement ledger, and protected controls are unchanged.

