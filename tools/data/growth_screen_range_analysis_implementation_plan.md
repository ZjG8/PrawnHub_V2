# Growth Screen Range Analysis — Implementation Plan

Assessment date: 2026-11-16  
Scope: read-only inspection of the current Android project, the farm-range CSV,
and the separate RRL-reference CSV. No Android, Firebase, farm-data, or model
file was modified for this assessment.

## Current Growth screen architecture

`GrowthActivity` extends `BaseNavActivity` and renders
`activity_growth.xml`. It initializes the standard bottom navigation, binds the
existing Growth cards/buttons, and maintains Firebase listeners only while the
activity is alive.

| Concern | Current implementation | Assessment |
| --- | --- | --- |
| Culture lifecycle | `GrowthActivity` reads `/growth/start_date`, `/growth/status`, `/growth/harvested_at`, and `/growth/target_harvest_days`; it writes start/reset/harvest state and an entry under `/growth/completed_cultures/{startDate_timestamp}`. | Preserve unchanged. A range view must not write to these paths. |
| Water context | It reads `/settings` thresholds and bounded `/ShrimpHub/history` queries (`limitToLast(250)` and `limitToLast(1500)`). Simulated/reconstructed history rows are excluded. | Preserve the bounded-query and provenance protections. Sensor conditions are not farm weights. |
| Existing chart | `growthChart` is an MPAndroidChart `LineChart` showing a bucketed **Water Condition** score, not biological growth. | Preserve it and its label. Do not reuse it to imply a weight trend. |
| Duration/progress | `GrowthStageEstimator` and `HarvestPredictionService` calculate DOC, configured-duration progress, and estimated target date. | Preserve as a duration/planning feature only; it does not establish measured body weight or readiness. |
| Weight card | `DocGrowthBaselinePredictionService` supplies a DOC-only experimental value based on midpoint-derived legacy data; `GrowthActivity` labels it experimental and not measured. | Do not use it as input to, overlay on, or validate the range analysis. Future work should retain the warning or replace it only through separately approved work. |
| Water-condition scoring | `PondConditionEvaluator` is the current settings-based condition evaluator. `SensorGrowthPredictor` exists as a legacy utility and explicitly warns that it is not biological growth or harvest readiness. | Keep water-condition UI and biological range data visibly separate. |
| Navigation | `BaseNavActivity` binds the Growth tab; `AdminDashboardActivity` also links to `GrowthActivity`. | Preserve activity, manifest entry, and navigation routes. |

## Existing UI/features to preserve

- Culture start-date picker, active/harvested/inactive states, harvest
  confirmation, and reset behavior that retains sensor history.
- Configured duration progress, target-date explanation, and the warning to
  confirm actual prawn size and condition before harvesting.
- Water-condition cards, Farm Advice, bounded sensor history parsing, and the
  existing Water Trend chart.
- Bottom navigation, existing card/theme resources, accessibility-sized text,
  empty states, and error handling for unavailable Firebase data.
- The distinction already present in `GrowthStageEstimator` between a DOC rule
  and biological/ML prediction.

## Existing data sources and Firebase paths

| Source | Contents | Current consumer | Constraint |
| --- | --- | --- | --- |
| `/growth` | Start date, culture status, harvest timestamp, configured target days, completed-culture metadata | `GrowthActivity` | Does not contain farm weight ranges or RRL references. |
| `/settings` | Water-condition threshold values | `GrowthActivity`, Dashboard | Does not contain a weight target or universal harvest rule. |
| `/ShrimpHub/history` | Timestamped sensor data | `GrowthActivity`, History, Dashboard, Reports | Environmental context only; not evidence of prawn body weight. |
| `tools/data/prawnhub_growth_dataset_v1.csv` | Six unique manual five-prawn farm weight ranges with date and DOC | Python data tooling | Not packaged for Android runtime; bounds are farm observations and midpoint fields are non-measured. |
| `tools/data/prawnhub_rrl_harvest_references.csv` | Seven verified literature entries | Python/data documentation | Not packaged for Android runtime; never a farm observation or ML target. |

There is currently **no Firebase path** for farm weight ranges or RRL data and
no Android CSV/asset reader for either table. Do not silently create a Firebase
node. Any future app data-source decision requires a reviewed schema, access
rules, versioning, and an explicit owner for provenance updates.

## Recommended future data models

Keep these immutable and separate; do not create a combined `weight` model.

```text
FarmWeightRange
  observationId (stable source-row identifier)
  samplingDatePh
  cultureDay
  sampleSizePrawns
  minWeightG
  maxWeightG
  reportedRangeText
  sourceVersion
  provenance = FARM_MANUAL_RANGE

RrlHarvestReference
  referenceId
  category
  species
  minWeightG? / maxWeightG?
  daysOfCulture? / harvestPercentage?
  sourceCitation / sourceLocation
  verificationStatus

RangeComparison
  farmObservationId
  rrlReferenceId
  relation = BELOW | OVERLAPS | ABOVE | NOT_COMPARABLE
  explanation
```

`RangeComparison` is a display-only geometric comparison of two ranges. It
must not contain a `ready`, `recommendation`, `stage`, or ML-target field. A
missing upper bound (for example, “10 g and above”) must remain open-ended,
not be converted to an arbitrary maximum. The app must validate non-negative
ordered bounds, supported units, source version, and row identity before
rendering any record.

## Recommended chart and screen design

Add a new, clearly separate **Farm Weight Ranges** card below the existing
Water Trend; do not relabel or replace `growthChart`.

1. Show a legend: `Farm range (five-prawn sample)` and `Reference comparison
   (literature; not a threshold)`.
2. Plot DOC (or sampling date, selectable) on X. Plot grams on Y. Render each
   farm observation as a vertical lower-to-upper range bar with endpoint
   markers; no midpoint marker, connecting average line, smoothing, or
   interpolated observations.
3. Use a dedicated chart view. MPAndroidChart is already available. A
   `CombinedChart` with custom range/error-bar rendering, or a purpose-built
   `RangeChartView`, is preferable to forcing a filled line chart because a
   line fill does not faithfully mean “between two observed bounds.”
4. Provide an accessible text-table fallback: date, DOC, sample size, and
   exact displayed range. It is required when the chart has no data or is not
   readable with assistive technology.
5. Put RRL entries in a separate comparison panel or explicitly toggled
   overlay. Default to no overlay. Show citation, category, verification
   status, and all qualifying language next to each displayed reference.
6. A comparison may say “farm range overlaps this reference range”; it must
   never say “ready,” “not ready,” “harvest now,” or assign a universal growth
   stage. Show: `Reference values describe other published contexts; confirm
   actual farm measurements and conditions before harvest.`

## RRL comparison logic

- The RRL dataset is **not a farm observation dataset**, and its entries are
  reference values, **not universal thresholds**.
- Filter to verified entries whose species is compatible with the active
  culture only after species is explicitly recorded; otherwise show the
  reference without claiming applicability.
- Preserve categories: marketable size, preferred harvest size, partial
  harvest, final harvest, and reported farm average body-weight range.
- Report only the mathematical relation of farm interval to literature
  interval. For open-ended references, use `NOT_COMPARABLE` unless the UI can
  accurately express an open-ended comparison.
- Treat `days_of_culture` and `harvest_percentage` as source context, not a
  PrawnHub schedule. Never turn RRL DOC into an estimated date.
- Do not combine rows from `prawnhub_rrl_harvest_references.csv` with the
  farm CSV, Firebase, generated midpoint fields, or ML training inputs.

## Files for a future implementation

| File | Planned change |
| --- | --- |
| `app/src/main/java/com/example/prawnhub_v2/GrowthActivity.java` | Add a read-only range/references controller and rendering callbacks without changing lifecycle, water chart, or harvest writes. |
| `app/src/main/res/layout/activity_growth.xml` | Add a separate range-analysis section, legend, empty/error text, reference disclosure, and accessible list; retain current IDs and Water Trend. |
| New `FarmWeightRange.java`, `RrlHarvestReference.java`, `RangeComparison.java` | Immutable parsing/display models and comparison relation. |
| New `GrowthRangeRepository.java` | Read-only, versioned source boundary; reject malformed, midpoint-only, or mixed-provenance input. |
| New `FarmRangeChartRenderer.java` or `RangeChartView.java` | Bounds-only visual renderer with no fabricated mean/trend line. |
| New `RrlReferenceRepository.java` | Loads references separately and preserves source/citation metadata. |
| `app/src/main/assets/...` **only after approval** | A versioned app-runtime copy of the reviewed data, if assets are selected over a secured API. Do not make `tools/data` a runtime dependency. |
| Unit/UI test files | See test requirements below. |

Do not modify `GrowthPredictionService`, `DocGrowthBaselinePredictionService`,
`HarvestPredictionService`, `GrowthStageEstimator`, Firebase rules, or
firmware as part of the range-view feature unless a separately approved change
is required by the final data-source design.

## Testing requirements

1. Unit-test CSV/asset parsing for valid mg/g converted bounds, invalid or
   reversed bounds, missing sample size, unsupported unit, duplicate source
   row, missing provenance/version, and open-ended RRL values.
2. Unit-test that no parser returns a midpoint, estimated average, or prediction
   as a farm observation value.
3. Unit-test comparison relations for below/overlap/above/non-comparable,
   including open-ended RRL references and no automatic recommendation.
4. Unit-test source separation: farm records cannot be parsed as RRL records,
   RRL records cannot be passed to growth prediction/training, and no Firebase
   writes occur from range or reference rendering.
5. UI/instrumentation-test no data, one range, six ranges, malformed source,
   source-version mismatch, reference-toggle behavior, rotation/state restore,
   TalkBack-visible table text, and small-screen layout.
6. Regression-test existing `GrowthStageEstimatorTest`,
   `HarvestPredictionServiceTest`, `HarvestPredictionEstimatorTest`,
   `UnavailableGrowthPredictionServiceTest`, and existing Growth UI lifecycle
   / harvest-reset flows. Existing `DocGrowthBaselinePredictionServiceTest`
   must retain its explicit experimental/non-measured disclaimer.
7. Run Android unit tests and an emulator/manual smoke test confirming bottom
   navigation, start/reset/harvest behavior, water cards, and Water Trend are
   unchanged.

## Risks, missing information, and limitations

- The farm dataset contains only six non-independent range observations, no
  exact means, no culture ID, and no per-row weighing time. It supports display
  of recorded ranges, not validated prediction or harvest decisions.
- The current app has no verified active-culture species field. RRL
  applicability cannot be asserted until species is recorded.
- Farm and RRL CSVs live in developer tooling, not a secured app data
  distribution mechanism. A future source/version/authorization decision is
  required before mobile use.
- Current `growthChart` is water-condition data, and `DocGrowthBaseline...`
  is midpoint-derived legacy experimentation. Confusing either with measured
  range history would mislead users.
- Sensor data is incomplete/reconstructed in portions of the historical CSV
  and does not establish biological body weight.
- RRL sources are context-specific references, not universal thresholds or a
  substitute for real farm observations, species verification, disease checks,
  market conditions, or farmer judgment.

## Recommended implementation sequence

1. Obtain approval for the mobile data-source approach and a versioned schema;
   record active culture species before enabling reference applicability.
2. Create immutable farm-range and RRL-reference models plus separate
   repositories and parser tests; keep the files/read paths isolated.
3. Implement comparison logic and its unit tests with no recommendation state.
4. Add the accessible table and empty/error states to the Growth layout.
5. Add the bounds-only chart and optional clearly labelled RRL overlay while
   preserving Water Trend unchanged.
6. Integrate read-only rendering into `GrowthActivity`; add no Firebase writes
   and no model invocation.
7. Run unit, instrumentation, accessibility, and regression tests; manually
   verify existing Growth lifecycle and navigation before release.
