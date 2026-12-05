# PrawnHub ML Inference Fresh Security Audit

**Status: READ-ONLY AUDIT. Experimental only; not validated for farm, feeding, or harvest decisions.**

This audit inspected the current source, tests, training metadata writer, and design document. No source, test, dataset, artifact, Android, Firebase, or ESP32 file was changed.

| # | Result | Finding and evidence |
|---:|---|---|
| 1 | FAIL | The expected digest is selected from `TRUSTED_ARTIFACT_DIGESTS`, an empty, mutable module dictionary (`tools/ml/inference_contract.py:10`, `47-48`), rather than an independently protected deployment allowlist or signed manifest. Tests directly overwrite both the root and digest mapping at `tools/ml/test_inference_contract.py:60-61`. Editable metadata is no longer the comparison source, but the replacement does not provide independent trust or artifact provisioning. |
| 2 | PASS | Public `load_compatible_model` and `predict` no longer accept a caller-controlled root (`inference_contract.py:43`, `53`); both use `TRUSTED_ARTIFACT_ROOT` at line 44. Resolved strict paths and `is_relative_to` containment at lines 28-31 prevent normal path traversal and resolved symlink escape. |
| 3 | WARNING | Top-level metadata schema is exact (`set(value) != fields`) at `inference_contract.py:33-35`, and workflows must be a nonempty dictionary at line 39. However nested manifest dictionaries permit unknown keys because line 41 only checks `manifest.get("targets")`; strict nested schema is incomplete. |
| 4 | FAIL | The required adversarial test cases are absent. `test_inference_contract.py:75-114` covers standard input, corruption/hash mismatch, outside-root path, and malformed JSON only. It lacks explicit ID/version mismatch, wrong-target, missing-component, malformed-workflow, NaN, infinity, empty, multiple, and nonnumeric-output tests. |
| 5 | PASS | Metadata is validated and the pinned-digest comparison occurs before deserialization: JSON/schema at `inference_contract.py:45-46`, digest lookup/comparison at `47-48`, and `joblib.load` only at line 50. |
| 6 | WARNING | The design document accurately states that Joblib must not be untrusted and that a pinned digest does not make compromised artifacts safe (`tools/data/prawnhub_ml_inference_design.md:25`). However its statement that the allowlist is “separately protected” is not supported by the current empty mutable dictionary or a provisioning mechanism. |
| 7 | PASS | Numeric response validation rejects empty/multiple/non-numeric/non-finite outputs at `inference_contract.py:60-62`, and no fallback path exists (`55-66`). This behavior needs the missing direct tests above. |
| 8 | PASS | Training metadata retains identity, feature, range, workflow manifest, and post-write digest fields at `tools/ml/train_multiculture_models.py:138-141`; readiness refusal remains before artifact creation at lines 115-116. |

## Conclusion

Do not treat the current inference layer as ready for operational use. Complete an independently protected digest/signature provisioning design, strict nested-manifest validation, and the missing adversarial tests before another review. This audit makes no biological-accuracy or operational-readiness claim.
