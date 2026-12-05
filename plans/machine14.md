## Task: Complete Prawn Weight Range Dataset Audit

Perform a **read-only audit** of all available PrawnHub farm weight records to determine whether the complete range-based dataset is suitable for growth analysis and possible interval-based ML.

### Important context
- The weight observations originate from actual manual measurements at the indoor prawn farm.
- Five representative prawns are sampled, and their weights are summarized into ranges.
- The ranges are farm observations, not values generated from RRL literature.
- Exact individual weights and exact averages are not available to me now.
- Range midpoints are estimates, not measured averages.
- RRL references are for comparison and harvest-readiness assessment, not for generating farm observations.

### Audit tasks

1. Inspect all relevant files under `tools/data/`, including CSVs, alternate copies, prepared datasets, reconstructed datasets, and historical versions.
2. Identify the original source dataset or datasets. Do not assume the previously inspected six-row CSV represents the complete dataset.
3. Count:
   - Total records in each file.
   - Unique sampling dates.
   - Unique culture or batch identifiers, if present.
   - Records containing reported weight ranges.
   - Records with missing or invalid ranges.
4. Inspect the range formats and units. Identify whether values are expressed in mg, g, or mixed units.
5. Check for duplicate observations across files. Do not count duplicate copies as independent farm observations.
6. Determine whether the ranges have valid minimum and maximum values and whether any conversions are inconsistent.
7. Identify available sensor fields and their provenance separately. Do not assume every sensor field is suitable for ML.
8. Examine existing preparation scripts and ML validators to determine whether they can support interval-valued weight targets.
9. Evaluate possible approaches:
   - Interval regression using lower and upper weight bounds.
   - Range-based growth trend analysis.
   - Classification of growth or harvest-readiness categories using separately sourced RRL references.
10. Assess whether the records represent independent farming cycles or repeated observations from one culture.

### Restrictions
- Do not modify, overwrite, delete, or rename existing files.
- Do not invent exact average weights.
- Do not treat range midpoints as measured targets.
- Do not add RRL values to the farm observation dataset.
- Do not train or deploy any model.
- Do not change Android, Firebase, or ESP32 code.

### Required output

Create `tools/data/range_based_growth_audit.md` containing:

- Audit scope and date.
- Complete file inventory.
- Record counts per file.
- Duplicate analysis.
- Total unique farm observations.
- Sampling-date coverage.
- Range and unit validation.
- Sensor-data eligibility findings.
- Culture/batch independence findings.
- Recommended modeling approach and its limitations.
- Missing information and next requirements.

Clearly distinguish confirmed repository evidence from assumptions based on the project owner's clarification.

At the end, give a clear decision: READY FOR RANGE-BASED ANALYSIS, NEEDS DATA CLEANUP, or INSUFFICIENT DATA.