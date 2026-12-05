## Task: PrawnHub Growth Screen — Read-Only Implementation Assessment

Project: PrawnHub V2
Package: `com.example.prawnhub_v2`

Inspect the existing Android Growth screen and prepare an implementation plan for range-based farm growth analysis and RRL comparison.

### Project data
Farm observations:
- `tools/data/prawnhub_growth_dataset_v1.csv`
- Contains six unique recorded farm weight ranges.
- Each observation represents a manually sampled group of five prawns.
- These are actual farm observations, not literature values.
- Do not use calculated midpoints as exact measured averages.

Literature references:
- `tools/data/prawnhub_rrl_harvest_references.csv`
- Contains seven separately sourced reference entries.
- Must remain separate from farm observations.
- Must not be used as ML training targets.

### Inspect

1. `GrowthActivity.java` and its XML layout.
2. All Growth-related adapters, models, services, and utilities.
3. Existing growth estimation, growth stage, and harvest prediction logic.
4. Existing charts and graph libraries.
5. Firebase paths and data models used by the Growth screen.
6. Existing farmer dashboard navigation and UI conventions.
7. Existing tests related to Growth and harvest predictions.

### Proposed functionality to assess

- Farm weight range history by sampling date and DOC.
- A range-based growth trend visualization showing lower and upper bounds.
- Separate RRL reference comparisons.
- Clear distinction between farm observations and literature references.
- Explanations that reference values are not universal harvest thresholds.
- No invented averages or automatic harvest recommendations.

### Important restrictions

- Read-only inspection.
- Do not modify Java, XML, Gradle, Firebase, or other project files.
- Do not train or deploy an ML model.
- Do not replace existing Growth features.

### Required output

Create `tools/data/growth_screen_range_analysis_implementation_plan.md`.

Include:
- Current Growth screen architecture.
- Existing features that should be preserved.
- Existing data sources and Firebase paths.
- Recommended data models.
- Recommended chart design.
- RRL comparison logic.
- Files that would need modification in a future implementation.
- Testing requirements.
- Risks, missing information, and limitations.

Finish with a recommended implementation sequence.