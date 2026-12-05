# PrawnHub Experimental Multi-Culture ML Inference Contract

**Status: EXPERIMENTAL ONLY — NOT VALIDATED FOR FARM, FEEDING, OR HARVEST DECISIONS.**

`tools/ml/inference_contract.py` is a local, fail-closed inference boundary. It does not train a model, create data, alter an artifact, or connect to Android, Firebase, or ESP32. It intentionally does not load or fall back to the legacy DOC-only endpoint experiment.

## Request schema

Each request must contain exactly these fields:

| Field | Type / allowed value | Purpose |
|---|---|---|
| `workflow` | `range_endpoints` or `individual_weight` | Chooses a separate target workflow. |
| `culture_day` | Non-negative integer | The sole currently supported feature. |
| `weight_unit` | `g` | Rejects ambiguous or incompatible units. |

`range_endpoints` returns only `min_weight_g` and `max_weight_g`: endpoints for a representative sample range. `individual_weight` returns only `individual_weight_g`: a measured-individual target. The contract never derives one target from the other.

## Required artifact contract

Prediction requires both a Joblib model artifact and JSON metadata. Both must declare `experimental_not_validated_not_for_farm_decisions`, define exactly `culture_day` as their feature list, and identify an explicit `model_id` and `model_version`.

Metadata must contain `supported_culture_day_range` as two non-negative inclusive integers and list the requested workflow. The artifact must contain that workflow's validation-selected model and every required target model. Missing, malformed, incompatible, unavailable, or endpoint-order-invalid artifacts are rejected.

Artifacts are accepted only from the fixed configured local multi-culture artifact directory. Before deserialization, the artifact SHA-256 is checked against a separately protected, pinned allowlist in trusted deployment configuration; the editable metadata hash is descriptive only and is not the trust anchor. Joblib/pickle files must **never** come from untrusted sources: a pinned digest establishes integrity only while its configuration is protected, and never makes a compromised trusted artifact safe.

## Response schema

Successful responses include `prediction_status`, `workflow`, `model_id`, `model_version`, the inclusive supported DOC range, a workflow-specific `prediction` object, and explicit limitations. They do not include confidence intervals, biological-accuracy claims, farm recommendations, feeding advice, or harvest advice.

## Rejection behavior

The contract rejects missing fields, unknown workflow values, missing values, non-integer or unsupported DOC values, non-gram units, missing artifacts, status/feature incompatibility, unsupported workflows, malformed metadata, and unordered predicted endpoints. Callers must surface the rejection as unavailable experimental inference, never substitute an older model or a literature/RRL value.

## Verification

```powershell
python -m unittest tools/ml/test_inference_contract.py
```
