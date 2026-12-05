# PrawnHub ML — Multi-Culture Data Collection Readiness

## Objective
Prepare the existing PrawnHub ML pipeline for collecting and validating real-world observations from multiple independent prawn culture cycles.

## Instructions

First, inspect the existing ML implementation, documentation, dataset, validation scripts, and tests. Reuse existing components. Do not recreate completed functionality.

### 1. Audit current data readiness
- Identify the existing observation schema and validation rules.
- Identify whether culture IDs, DOC, observation dates, sample sizes, and weight ranges are properly represented.
- Identify missing fields or validation gaps.
- Preserve the original six-observation dataset.

### 2. Establish a multi-culture observation contract
Ensure the data model can distinguish:
- Independent culture cycles.
- Observation dates and DOC.
- Sample size.
- Measured minimum and maximum weight.
- Measurement units and method.
- Data provenance and verification status.

Do not invent culture IDs, timestamps, measurements, or individual weights.

### 3. Prepare a collection template
Create or update a practical CSV template for future farm observations.

Requirements:
- One row represents one actual observation event.
- Preserve sample weight ranges.
- Clearly distinguish measured individual weights from group sample ranges.
- Include culture identification and data provenance.
- Include validation instructions.

### 4. Validate multi-culture separation
Add or update tests to ensure:
- Different cultures are not accidentally combined.
- Missing culture identifiers are rejected where required.
- Invalid dates, DOC values, sample sizes, and weight ranges are rejected.
- Existing valid observations remain compatible.
- No synthetic observations are silently treated as real farm measurements.

### 5. Documentation
Document:
- How to record a new culture.
- How to record each observation.
- How to verify measurements.
- How future data will be separated for training and testing.
- Why observations from the same culture must not leak across training and evaluation datasets.

### Restrictions
- Do not train or replace the existing ML model.
- Do not generate fake farm observations.
- Do not change existing predictions or Android UI.
- Do not modify Firebase production data.
- Do not remove existing functionality.
- Do not claim scientific validation.

### Deliverables
1. Updated or confirmed observation contract.
2. Multi-culture CSV collection template.
3. Focused automated tests.
4. Data collection instructions.
5. A concise report at `tools/data/prawnhub_multiculture_data_readiness_report.md`.

Run the relevant tests and report exact results, modified files, remaining limitations, and whether the existing implementation already satisfied any requirements.

Keep changes minimal and avoid unnecessary refactoring.