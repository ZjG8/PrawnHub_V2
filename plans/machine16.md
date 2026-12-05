## Task: Correct RRL Reference Category Semantics

Make a minimal, additive correction to `tools/data/prawnhub_rrl_harvest_references.csv`.

1. Rename the category `reported farm harvest-weight range` to `reported farm average body-weight range` for:
   - CLAPANO-2022-SMALLHOLDER
   - CLAPANO-2022-COMMERCIAL

2. Update the corresponding descriptions in `rrl_reference_traceability_report.md`.

3. Explicitly document that 14–30 g and 27–35 g are reported average body-weight ranges for the respective farm types, not individual shrimp weight intervals.

4. Keep the reported culture-period ranges as descriptive study context, not harvest recommendations.

5. Preserve all seven reference IDs, source values, citations, and existing farm datasets.

6. Do not change Android, Firebase, ESP32, or ML training code.

7. Revalidate the CSV and report the result.