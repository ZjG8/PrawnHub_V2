# PrawnHub Growth Release Readiness

**Status: NOT RELEASE-READY FOR GROWTH OR HARVEST PREDICTION.** The Growth evidence and fail-closed behavior are reproducible, but the only weight dataset is six observations from one unconfirmed chronology. The app can display experimental RF sample-range estimates within DOC 0–45; no model is approved or independently validated for farm use. Harvest date and readiness estimates remain unavailable.

## A. Scope and environment

- Repository: `PrawnHub_V2`; inspected revision at start: `b14c1a38cb4b135398221a9d81b7b7bb0e017b1b`.
- Verification time: 2026-11-19 05:13, Asia/Manila (UTC+08:00).
- Environment: Windows 11; Python 3.12.10; NumPy 2.2.5; SciPy 1.15.3; OpenJDK 21.0.10; Gradle wrapper 9.4.1.
- Reproducible entry point: `python tools/ml/verify_growth_release.py`. Use `--check-only` to verify source schemas and fingerprints without running suites.
- Commands run:
  - `python tools/ml/verify_growth_release.py --check-only` — exit 0.
  - `python -m unittest tools.ml.test_continuous_growth_experiment tools.ml.test_endpoint_range_experiment tools.ml.test_inference_contract tools.ml.test_provision_endpoint_range_manifest tools.ml.test_export_android_endpoint_model tools.ml.test_harvest_readiness tools.ml.test_farm_measurement_intake tools.ml.test_assess_multiculture_readiness tools.ml.test_validate_ml_observation_collection` — exit 0; 67 tests passed.
  - `$env:JAVA_HOME='C:\Program Files\Android\Android Studio\jbr'; .\gradlew.bat testDebugUnitTest assembleDebug` — exit 0; 70 Android unit tests, no failures/errors/skips, and debug APK built. Gradle marked unit tests `UP-TO-DATE` and reused the existing result files.
  - `git diff --check` — exit 0.
- The Python suite initially could not write its temporary files under the sandbox. It was rerun with normal temporary-directory access and passed. No Firebase-dependent test or Firebase write was run. No emulator or rendered-device acceptance test was run.

## B. Implementation status

| Phase | Status | Evidence and observed behavior |
|---|---|---|
| Machine70 — continuous-growth research integration | `implemented_and_verified` for diagnostics and integrity gates; prediction readiness remains false | `tools/ml/continuous_growth_experiment.py`, `tools/ml/artifacts/continuous_growth_v2_manifest.json`, `GrowthResearchDiagnostics.java`, `GrowthResearchDiagnosticsTest`, and `test_continuous_growth_experiment`. Logistic/Gompertz curves are diagnostic fits only. The Android diagnostics asset is digest-checked and reports blockers. |
| Machine71 — verified measurement collection | `implemented_but_not_fully_verified` | `farm_measurement_intake.py`, versioned intake/export schemas, append-only measurement/correction/harvest ledgers, and `test_farm_measurement_intake` implement and test validation. The actual registry, verified export, and ledgers contain zero accepted records, so no newly collected farm event has been verified and the model dataset has not expanded. |
| Machine72 — harvest readiness evaluation | `implemented_and_verified` as a readiness refusal pipeline; no predictor is implemented or eligible | `harvest_readiness.py`, `prawnhub_harvest_research_contract_v1.json`, `prawnhub_harvest_readiness_v1.md`, and `test_harvest_readiness`. It reports unavailable, produces no model artifact, and refuses grouped evaluation without the required independent cultures and outcomes. |
| Machine73 — Growth dashboard integration | `implemented_but_not_fully_verified` | `GrowthActivity.java`, `GrowthMeasurementHistory.java`, `GrowthResearchDiagnostics.java`, `HarvestTimingPresentation.java`, `activity_growth.xml`, and Growth/harvest unit tests. Source and unit behavior distinguish observed ranges, experimental endpoints, diagnostics, and withheld harvest estimates. There was no emulator or rendered-device acceptance pass. |

Verified Growth UI capabilities:

- Shows the six canonical low/high sample ranges and labels them as observed ranges, not means or individual records.
- Shows continuous-growth candidate fit metrics as in-sample diagnostics, with prediction readiness `NOT READY` and reasons.
- Displays the experimental RF v1 endpoint estimate only inside its manifest domain, DOC 0–45, with a not-validated warning. It is not a supported farm prediction. At DOC outside that range, it withholds the estimate.
- Shows harvest estimate/date/days remaining as unavailable. It does not enable in-app sample entry; the separate local intake workflow is documented and requires actual sourced/verified events.

## C. Dataset and model provenance

### Canonical growth observations

- Dataset: `tools/data/prawnhub_ml_training_dataset.csv`.
- SHA-256: `48bb36886fd27d98b2adf549a8d2b47165f1c23c63bcdf6a11f1e4a6916d76b3`.
- Events: 6; legacy chronologies: 1; verified culture IDs: 0; verified model-ready events: 0.
- Observed DOC range: 0–45 (DOC 0, 7, 14, 21, 30, 45).
- Every event is an observed low/high endpoint range among five representative prawns. Endpoints are not the mean, five known individual weights, or population bounds.
- The separate current model-ready export `tools/data/prawnhub_verified_growth_dataset_v1.csv` is header-only. SHA-256 `8dcce82ee26caec45e9e6439d3bc2bfa128965d45c133e209cde60c6e1283501`.
- Confirmed culture registry: 0. The single legacy sequence is not represented as a verified independent culture.

### Continuous-growth diagnostics and RF v1

- Diagnostic model: `prawnhub-continuous-sample-range-growth` v`2.0.0-research`; manifest `tools/ml/artifacts/continuous_growth_v2_manifest.json`; manifest SHA-256 `b9165b56579e19028297c8011f301c81034c13858ceb111aafbb6fdd7943247d`.
- Candidate families: Logistic and Gompertz. Both were fit to the six historical observations for diagnostics. Reported training RMSE values are in-sample residual summaries, not validation accuracy, prediction uncertainty, or biological evidence. No continuous-growth predictor artifact exists (`artifact_sha256: null`).
- Android diagnostics asset SHA-256: `c79a6b879944b65e030e26c8fcedf9522fdee7837769696af5e1df6a70f7140f`; its digest is pinned in the manifest and checked by app code/tests.
- Android RF model ID/version: `prawnhub-growth-sample-range-rf` v1; status `experimental_not_validated_not_for_farm_decisions`.
- RF source data is the same six-event dataset (SHA-256 above). Original Joblib artifact `tools/ml/artifacts/endpoint_experiment_models.joblib` SHA-256 `32fdfad916580c4777c6fab45e120e1b6d79b22ecb218585b6d477262c773ed0`.
- Packaged RF inference artifact `app/src/main/assets/ml/endpoint_range_rf_v1.tsv` SHA-256 `b7f0aad4f84c035440e23bf904ce7662776c99c690215d6eb40cbfce43efdcd4`; pinned in `endpoint_range_rf_v1.manifest.properties` and checked by the verifier. Supported input shape is whole-number DOC 0–45. This is an integrity boundary, not evidence of predictive validity.

### Harvest evidence

- Actual measurement ledger events: 0; verified growth export events: 0; confirmed training cultures: 0.
- Actual verified harvest outcomes: 0 (partial 0, final 0). Ledger SHA-256: `8e3b849ee482986d2411caa8f4243cd36480689760f29b8c87c0d0d57678d6a6`.
- Harvest contract `prawnhub-harvest-outcome-research` v`1.0.0-research`: status `unavailable`; prediction not ready; artifact absent; validation metrics null.
- Exact readiness blockers include no verified model-ready events, no confirmed culture IDs, no actual harvest labels, insufficient independent cultures/events for the culture-disjoint split, and no verified DOC coverage in the new model-ready export.
- The plan’s five-culture / three-events-per-culture / fifteen-event gates are engineering safeguards, not scientifically established sufficiency thresholds.

### Provenance caveat

The user confirmed that farm sensor readings from October 1 onward are physical readings. That is recorded here as user-confirmed context only. It does not independently verify those sensor records or settle conflicting Firebase `dataStatus` metadata. Sensor telemetry is not used as a prawn-weight target and does not resolve missing culture identity or harvest outcomes.

## D. Test and build results

| Check | Result | Evidence |
|---|---|---|
| Dataset schema, six original sample ranges, and fingerprints | PASS, exit 0 | `verify_growth_release.py --check-only`; checks schema/order/values/semantics, manifest counts, diagnostics hash, RF hashes, verified export/harvest hashes and schemas, and unavailable harvest gate. |
| Continuous-growth experiment and withheld extrapolation/readiness | PASS, 67 Python suite tests overall | `test_continuous_growth_experiment`; includes DOC 49 withholding, single-chronology reporting, and diagnostic-only fit behavior. |
| RF v1 experiment/inference and integrity | PASS, included in 67 Python tests; Android model unit tests included in 70 Android tests | `test_endpoint_range_experiment`, `test_inference_contract`, `test_provision_endpoint_range_manifest`, `test_export_android_endpoint_model`, and `VerifiedEndpointRangeModelTest`. |
| Measurement intake schema/provenance and harvest readiness withholding | PASS, included in 67 Python tests | `test_farm_measurement_intake`, `test_harvest_readiness`, and `test_assess_multiculture_readiness`. |
| Android Growth/harvest unit tests | PASS, included in 70 Android tests | `GrowthMeasurementHistoryTest`, `GrowthResearchDiagnosticsTest`, `HarvestTimingPresentationTest`, `GrowthPredictionPresentationTest`, and related service tests. Gradle reports the task up-to-date; 24 XML suite files report 70 tests, zero failures/errors/skips. |
| Full Android unit test task | PASS, exit 0 | `testDebugUnitTest`; task up-to-date. |
| Android debug build | PASS, exit 0 | `assembleDebug`; APK packaging completed. |
| Firebase-dependent tests/writes | Not run / not required | The release verification is deterministic and offline; no Firebase write was made. |
| Emulator/E2E/rendered-device check | Not run | No device-level acceptance result is claimed. |

## E. Claim and limitation register

| Claim or wording | Evidence source | Limitation | Capstone demonstration |
|---|---|---|---|
| “Observed sample ranges” with six date/DOC/low-high rows | Growth screen (`activity_growth.xml`, `GrowthActivity.java`); pinned canonical dataset and `GrowthMeasurementHistoryTest` | One legacy chronology, zero confirmed culture IDs. Each row is a five-prawn sample’s endpoints, not a mean or individual-level series. | Acceptable if labeled as the six recorded sample ranges and the unresolved culture identity is stated. |
| “Experimental Sample-Range Prediction” and “Predicted low/high endpoints…” | `GrowthActivity.renderWeightCard`; `ExperimentalRangeGrowthPredictionService`; RF v1 manifest | The app can emit DOC-only RF outputs within 0–45, but it has one chronology/six observations and no independent-culture validation. The word “prediction” must stay paired with “experimental” and the not-validated warning; do not present the value as measured weight or validated growth performance. | Acceptable only as a clearly labeled experimental software demonstration, not a scientific or farm-performance result. |
| Logistic/Gompertz in-sample RMSE and fitted asymptotes | Continuous-growth manifest/report and Growth diagnostics UI | In-sample fit diagnostics only; not validation RMSE, accuracy, calibrated uncertainty, future maximum weight, or evidence of farm-specific biological dynamics. | Acceptable as a methods/diagnostics illustration with the limitation shown adjacent to the values. |
| “Harvest estimate unavailable” / no date or days remaining | `HarvestTimingPresentation`, `GrowthActivity`, harvest contract/report, empty outcome ledger, withholding tests | There are no genuine harvest labels or approved predictor. No threshold-crossing estimate is supported either. | Acceptable and required. Do not replace with a countdown or inferred harvest date. |
| Provisional 15 g, 20–25 g, and 25–30 g reference bands | Existing Growth/model documentation and source reference materials | These are project reference classifications, not universal biological rules, verified harvest outcomes, or validated thresholds for this farm. | Present only as provisional references with that qualification; omit from any claim of automatic readiness. |
| Elapsed-DOC growth-stage labels | Growth screen and `GrowthStageEstimator` | Time-based display categories; not a measured growth stage, size, maturity, or harvest decision. | Acceptable only with the existing provisional/time-based caveat. |
| RMSE `0.123900 g` in older baseline reports and metrics in phase 7/8 reports | `growth_baseline_report.txt`, `growth_baseline_evaluation_report.txt`, `prawnhub_ml_phase7_completion_report.md`, `prawnhub_ml_phase8_completion_report.md` | These older reports describe small exploratory/single-chronology evaluation. Their own caveats say they do not establish reliable predictive accuracy. Avoid quoting them as validation results. | Not acceptable as an accuracy claim. They may be mentioned as historical exploratory analysis with the caveat. |

No wording correction was needed to satisfy this plan: current Growth source labels RF outputs experimental and labels harvest output unavailable; the reviewed reports generally carry explicit limitations. This audit did not rewrite unrelated capstone chapters. Any stronger claim found in external capstone material was not available in this repository and remains for its author to review.

## F. Protected-feature regression and remaining risks

This task added only the reproducibility entry point and this report. At the initial inspection, the worktree already had edits in firmware, Firebase rules/schema, controls, authentication/role navigation, admin/dashboard, and other protected areas. They were present before this task’s changes and were not modified by this task. Because those files were already dirty, a comparison to `HEAD` cannot prove their full working-tree state is unchanged; inspect their existing diffs separately before attributing them to any release. No Firebase data or user measurement/harvest record was written, deleted, reimported, or migrated. RF v1 model behavior and its pinned artifact files were not changed.

Remaining blockers and risks:

- No farm-confirmed culture ID, verified new measurement events, or actual partial/final harvest outcomes.
- Only one legacy chronology and six sample-range observations exist; no independent-culture validation is possible.
- RF v1 experimental estimates remain displayable inside DOC 0–45. Integrity verification does not make them scientifically validated.
- No predictor artifact is eligible for growth forecasting or harvest timing. No DOC 49 estimate, harvest date, days remaining, or readiness decision is supported.
- User-confirmed sensor physicality does not resolve conflicting metadata and is not a biological weight label.
- No emulator, UI screenshot, Firebase integration test, or device acceptance run was performed.
- Existing broader worktree edits in protected subsystems need separate provenance/review; this report does not certify those diffs.

## Next evidence needed

Continue only after genuine records are supplied: confirm stable culture IDs and start dates, append independently verified sample-range events with source/provenance, and record actual partial/final harvest outcomes separately when they occur. Re-run the readiness and fingerprint checks after new data. Do not mark growth or harvest prediction ready from record counts alone; require culture-disjoint evaluation and documented model review. Keep the app’s harvest estimate unavailable until those gates and an approved artifact exist.
