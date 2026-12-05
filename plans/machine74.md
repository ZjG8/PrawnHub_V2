# Machine74 — Growth Model Verification, Release Readiness, and Capstone Evidence

**Project:** PrawnHub V2  
**Project path:** `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`  
**Plan type:** Release verification, reproducibility, model governance, and capstone evidence

## 1. Objective

Prepare a defensible verification package for the PrawnHub Growth feature and its research pipeline. Establish which capabilities are implemented and operational; distinguish measured observations, diagnostic fits, supported predictions, and unavailable outputs; verify dataset/model fingerprints; reproduce tests and builds; and align capstone claims with demonstrated evidence.

This is a verification and documentation task. Do not create artificial data, manufacture model performance, or enable unsupported predictions.

## 2. Mandatory prerequisite audit

Inspect the actual repository, code, manifests, tests, and final diff. Do not assume plans were implemented merely because their Markdown files exist.

Audit:
- Machine70 — Continuous Growth Research Integration
- Machine71 — Verified Growth Measurement Collection and Dataset Expansion
- Machine72 — Harvest Outcome Modeling and Readiness Evaluation
- Machine73 — Growth Dashboard Integration and Acceptance Testing

Classify each as `implemented_and_verified`, `implemented_but_not_fully_verified`, `partially_implemented`, `not_implemented`, or `blocked`. Provide file paths, test names, and observed behavior as evidence. Missing or failing prerequisites remain blockers; do not bypass safeguards.

## 3. Protected scope

Do not modify or regress:
- ESP32 firmware, sensor acquisition, relay logic, pumps, feeder, aerator, or filter controls;
- Firebase control paths, device authorization, or direct-control behavior;
- Firebase History records or historical telemetry;
- authentication, roles, admin dashboard, and session handling;
- PDF/Excel reports unrelated to Growth verification;
- RF v1 artifacts, inference behavior, pinned hashes, or verification safeguards;
- user measurement, culture, or harvest records.

No destructive Firebase operations, bulk writes, deletes, migrations, or reimports. Make only scoped changes required to fix a demonstrated release-readiness defect or add reproducible verification/documentation. Report out-of-scope defects instead of changing unrelated features.

## 4. Model and dataset provenance audit

Inspect canonical datasets, manifests, artifacts, and loading/presentation code. Record:
- dataset path and SHA-256;
- model artifact paths and SHA-256;
- model identifier/version;
- observation count;
- chronology count and verified culture-ID count separately;
- observed DOC range;
- target semantics (sample low/high endpoints, not mean);
- provenance fields and unresolved metadata inconsistencies;
- model readiness status and exact blockers;
- whether candidate fits are diagnostic-only or eligible for prediction.

Verify fingerprints using existing mechanisms. If verification is absent, document the gap and add a fail-closed check only if it does not alter model outputs or weaken safeguards. Never silently update a pinned hash to make a mismatch pass; review and document every artifact change.

The user's clarification that farm sensor readings from October 1 onward are physical readings may be documented as user-confirmed context. Do not claim this independently verifies sensor records or resolves every Firebase metadata mismatch.

## 5. Prediction and harvest claim audit

Search application code, ML scripts, tests, and capstone-facing text for claims about predicted weight, sample-range endpoints, growth rate, accuracy/RMSE, harvest date/days remaining, harvest readiness, marketable size, culture identity, and sample size.

Classify each as:
1. directly observed farm measurement;
2. deterministic calculation from observations;
3. candidate model fit/diagnostic;
4. supported prediction evaluated on independent cultures;
5. provisional reference classification;
6. unsupported or misleading claim.

Correct demonstrably misleading claims only within this plan's scope.

Safeguards:
- Do not label in-sample RMSE as validation accuracy.
- Do not call a candidate Logistic/Gompertz curve a validated predictor.
- Do not extrapolate RF v1 beyond its verified DOC range.
- Do not infer harvest dates from fitted curves or reference bands.
- Do not equate threshold crossing with an actual farm harvest decision.
- Do not present provisional 15 g, 20–25 g, and 25–30 g bands as universal biological rules.
- Executable code or a rendered chart does not establish model validity.
- Never create synthetic records to satisfy tests or demos.

## 6. Reproducible verification suite

Create or update one documented verification entry point for the Growth/model subsystem, using existing tooling and avoiding unnecessary dependencies.

Where applicable, it must:
1. validate dataset schema and required fields;
2. verify preservation of the six original sample-range observations;
3. validate endpoint ordering, units, dates, DOC, sample size, and semantics;
4. verify model and dataset fingerprints;
5. run continuous-growth experiment tests;
6. run RF v1 integrity and inference tests;
7. test fail-closed behavior for unsupported DOC and missing prerequisites;
8. test harvest-estimate withholding when genuine harvest labels are absent;
9. run relevant Android unit tests;
10. build the Android debug variant.

Do not require Firebase writes. Identify any Firebase-dependent tests and keep them separate from deterministic offline tests. Record exact commands, tool versions where available, exit codes, and results. Skipped, unrun, or blocked tests must not be reported as passed.

## 7. Release-readiness report

Create `prawnhub_growth_release_readiness.md` under the existing `tools/data` or established documentation directory.

Include:

### A. Scope and environment
- project revision/commit, if available;
- verification date/time;
- OS and Java/Python/Gradle versions where available;
- exact commands.

### B. Implementation status
- Machine70–Machine73 status with evidence;
- verified Growth UI capabilities;
- data-entry and harvest-evaluation capabilities verified or withheld.

### C. Dataset/model provenance
- dataset and artifact fingerprints;
- event, chronology, and verified culture counts;
- observed DOC range;
- target semantics;
- readiness state and blockers.

### D. Test/build results
- exact commands and pass/fail/skipped status;
- test counts;
- build task result;
- flaky or environment-dependent tests.

### E. Claim and limitation register
For each significant Growth claim, record exact UI wording, evidence source, supporting evidence, limitation, and whether wording is acceptable for capstone demonstration.

### F. Remaining risks
List unresolved data, model, UI, validation, and environment risks without downgrading blockers to claim readiness.

## 8. Capstone documentation alignment

Inspect only existing Growth/model descriptions and relevant capstone documentation available in the repository. Distinguish:
- environmental sensor monitoring from prawn-weight sampling;
- observed sample-range endpoints from average weight;
- model fitting from model validation;
- diagnostic curves from supported predictions;
- provisional reference bands from biological guarantees;
- threshold crossing from actual harvest outcomes.

Use plain, precise wording. Do not claim autonomous harvest decisions, scientifically validated growth prediction, or reliable harvest-date forecasting without independent evidence. Do not rewrite unrelated chapters; list out-of-scope claims for user review.

## 9. Regression and integrity checks

Verify these remain unchanged or functionally equivalent:
- device-control code and Firebase control paths;
- History records and telemetry;
- authentication and role access;
- admin dashboard;
- report generation;
- RF v1 behavior and artifact integrity.

Use `git diff` and targeted comparisons. Do not use destructive git commands or discard pre-existing user edits. Investigate protected-file changes; do not automatically revert them because they may predate this task.

## 10. Required tests

Run tests relevant to the actual repository:
- Python continuous-growth experiment tests;
- RF v1 integrity/inference tests;
- dataset schema/provenance tests;
- harvest readiness withholding tests;
- Android Growth-related unit tests;
- full Android unit test task;
- Android debug build (`assembleDebug`).

Use actual existing command and test names; do not invent them. If a suite does not exist, report that and identify closest existing coverage.

## 11. Acceptance criteria

Machine74 is complete only when:
- Machine70–Machine73 status is evidence-based;
- model/dataset provenance is documented and verifiable;
- unsupported predictions and harvest estimates remain withheld;
- test/build results are reproducible and accurately classified;
- Growth claims are traceable to their evidence type;
- capstone wording does not overstate model validation or harvest capability;
- protected features and historical records remain untouched;
- unresolved blockers are explicitly listed.

A successful build alone does not establish model validity or release readiness.

## 12. Required final response from Codex

Provide:
1. Machine70–Machine73 audit results.
2. Exact files inspected and changed.
3. Dataset and model fingerprints.
4. Verified observation, chronology, and culture counts.
5. Prediction and harvest capabilities actually enabled.
6. Claim-audit findings and wording corrections.
7. Exact test/build commands, exit codes, and results.
8. Protected-feature regression evidence.
9. Release-readiness report path.
10. Remaining blockers and a justified next plan.

Do not claim release-ready if any acceptance criterion remains unmet.
