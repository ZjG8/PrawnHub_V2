# PrawnHub Experimental Endpoint Prediction Behavior Diagnostic

**Status: EXPERIMENTAL ONLY — NOT VALIDATED FOR FARM, FEEDING, OR HARVEST DECISIONS.**

This diagnostic describes the behavior of the existing DOC-only candidate models. It does not add observations, tune any candidate, or establish predictive accuracy.

## Scope

- Predictions were generated for every whole DOC from 0 through 45 for `median_baseline`, `linear_log`, and `random_forest_log`.
- Each result is an estimated lower/upper endpoint for a five-prawn representative-sample range, not an average weight or individual-prawn prediction.
- Detailed results: `tools\ml\artifacts\endpoint_prediction_behavior.csv`.

## Behavior checks

| Candidate | Min non-decreasing | Max non-decreasing | Min ≤ max at every DOC | Flat step endpoints | Decreasing step endpoints | Sudden-jump endpoints |
|---|---|---|---|---|---|---|
| median_baseline | True | True | True | 1-45 | none | none |
| linear_log | True | True | True | none | none | 29-45 |
| random_forest_log | True | True | True | 1-3, 5-7, 9-10, 12-14, 17, 20-22, 24-25, 28-29, 31-33, 35-37, 39-45 | none | none |

A step endpoint is the DOC reached after a daily change. Flat and decreasing values are reported mechanically; a sudden jump uses the documented within-candidate rule: daily endpoint change greater than three times the median non-zero absolute daily endpoint change.

## Recorded-range comparison

The following compares candidate estimates at the six recorded DOC values against the original recorded ranges. It is descriptive only; these are not independent validation data.

| DOC | Actual recorded min–max (g) | Candidate | Predicted min–max (g) |
|---:|---:|---|---:|
| 0 | 0.000700–0.001000 | median_baseline | 0.340000–0.525000 |
| 0 | 0.000700–0.001000 | linear_log | 0.003555–0.006370 |
| 0 | 0.000700–0.001000 | random_forest_log | 0.002576–0.004035 |
| 7 | 0.010000–0.015000 | median_baseline | 0.340000–0.525000 |
| 7 | 0.010000–0.015000 | linear_log | 0.011006–0.018729 |
| 7 | 0.010000–0.015000 | random_forest_log | 0.007267–0.011602 |
| 14 | 0.080000–0.250000 | median_baseline | 0.340000–0.525000 |
| 14 | 0.080000–0.250000 | linear_log | 0.034076–0.055064 |
| 14 | 0.080000–0.250000 | random_forest_log | 0.056678–0.133164 |
| 21 | 0.600000–0.800000 | median_baseline | 0.340000–0.525000 |
| 21 | 0.600000–0.800000 | linear_log | 0.105507–0.161894 |
| 21 | 0.600000–0.800000 | random_forest_log | 0.340191–0.562338 |
| 30 | 0.800000–1.000000 | median_baseline | 0.340000–0.525000 |
| 30 | 0.800000–1.000000 | linear_log | 0.451175–0.647754 |
| 30 | 0.800000–1.000000 | random_forest_log | 0.757342–0.972018 |
| 45 | 1.200000–1.500000 | median_baseline | 0.340000–0.525000 |
| 45 | 1.200000–1.500000 | linear_log | 5.083004–6.531926 |
| 45 | 1.200000–1.500000 | random_forest_log | 1.009495–1.282888 |

## Findings and limitations

- The median baseline is completely flat at DOC 1–45 and remains 0.340000–0.525000 g at DOC 45; this is a reference behavior, not biological growth.
- `linear_log` has sudden jumps at DOC 29-45 and reaches 5.083004–6.531926 g at DOC 45, versus the recorded 1.200000–1.500000 g range. This large mismatch is implausible behavior for this tiny experiment, not a result to tune away.
- `random_forest_log` has the reported plateaus and reaches 1.009495–1.282888 g at DOC 45, still below the recorded lower endpoint. Its stepwise behavior is reported rather than corrected.
- Six observations from one chronology cannot validate candidate behavior, establish biological plausibility, or support farm decisions.
- LOO mixes later observations into training folds and is not reliable time-series validation. The existing chronological evaluation has only three held-out events.
- DOC is the only feature. No RRL values, synthetic data, or unverified sensor features were used.
- Do not integrate these artifacts into Android or use them for farm, feeding, or harvest decisions.
