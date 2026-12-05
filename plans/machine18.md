
PROJECT: PrawnHub_V2
PATH: C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2

TASK: Perform a READ-ONLY architecture audit and implementation plan for adding Firebase-based weekly farm weight observations to PrawnHub.

IMPORTANT:
- Do not modify any files.
- Do not write to Firebase.
- Do not change Firebase security rules.
- Do not modify ESP32 firmware.
- Do not modify existing Growth screen behavior.
- Do not train or change any ML model.
- Inspect the actual repository before making recommendations.
- Do not assume that existing Firebase paths or permissions work in a particular way without checking.

PROJECT REQUIREMENTS

We want a user-friendly farm weight record feature.

1. DATA MEANING

The farm records prawn weight ranges weekly.

Each weekly record represents a sampling event:
- Five representative prawns are weighed.
- The lowest and highest observed weights are recorded as a range.
- The range represents a sample used to describe the pond population.
- It does not mean every prawn in the pond was individually weighed.
- It does not represent an exact population average.

There are currently six weekly farm observations.

Preserve their original sampling dates, culture days, sample sizes, and reported weight ranges.

Never:
- Generate individual prawn weights.
- Treat range midpoints as measured averages.
- Treat six weekly observations as six individual prawns.
- Convert farm observations into literature-derived values.
- Invent missing measurements or metadata.

2. PROPOSED FIREBASE STRUCTURE

Evaluate whether this path fits the existing database:

/growth/farm_weight_observations/{observationId}

Potential fields:
- samplingDate
- cultureDay
- sampleSize
- minWeightG
- maxWeightG
- reportedRange
- originalUnit
- samplingMethod
- dataSource
- createdAt
- createdBy
- updatedAt
- updatedBy
- schemaVersion

Recommend the final schema based on the actual repository and existing Firebase conventions.

Use unique Firebase keys. Avoid using array indexes as record identifiers.

3. EXISTING ANDROID ARCHITECTURE

Inspect:
- GrowthActivity
- activity_growth.xml
- Existing Growth screen components
- LoginActivity and role-selection flow
- Admin and farmer dashboards
- SessionStore and role management
- Firebase initialization and repository classes
- Existing Firebase RTDB paths
- Existing Firebase security rules
- Existing data models and UI conventions
- Existing chart implementation

Determine how the new feature can integrate without breaking existing functionality.

4. ACCESS CONTROL

Recommended permissions:
- Admin: create and edit farm weight observations.
- Farmer: read observations only.
- Unauthorized users: no access.

Inspect how the app currently identifies an authenticated administrator.

Determine whether the existing Firebase security rules can securely enforce these permissions.

Do not assume hiding buttons is sufficient security.

Identify any risks involving authentication, user roles, UID mapping, and database rules.

5. USER-FRIENDLY INTERFACE PLAN

Recommend an interface that is simple for farm administrators and farmers.

Administrator experience:
- Clear Add Weekly Record action.
- Simple sampling date input.
- Culture day display or calculation, with its source clearly defined.
- Sample size input.
- Minimum and maximum weight inputs.
- Clear unit selection (mg or g).
- Automatic range formatting.
- Input validation.
- Confirmation before saving.
- Clear success and error messages.

Farmer experience:
- Easy-to-read weekly records.
- Clear weight range display.
- Sampling date and sample size.
- Simple historical range chart.
- Optional literature comparison.
- Explanations that avoid suggesting automatic harvest readiness.

Do not design the interface around technical database terminology.

6. DATA MIGRATION

Inspect the existing files containing:
- Six weekly farm weight observations.
- Seven RRL harvest reference entries.
- Existing traceability reports.

Identify the authoritative source files and exact values.

Prepare a safe migration plan for the six farm observations into Firebase.

Do not migrate or modify anything yet.

Do not duplicate existing records if migration is later repeated.

RRL references should remain separate from farm observations. Recommend how the Android app should load the existing seven references from local JSON assets.

7. EXISTING GROWTH SCREEN PROTECTION

Preserve:
- Culture lifecycle and start-date functions.
- Harvested and active culture states.
- Existing water quality cards.
- Existing Water Trend chart.
- Existing sensor history behavior.
- Existing navigation and farmer/admin flows.

The new farm weight range chart must not be confused with the existing water condition chart.

Do not present range comparisons as biological predictions or harvest recommendations.

DELIVERABLE

Create:

tools/data/firebase_farm_weight_architecture_audit.md

Include:

1. Existing Firebase architecture findings.
2. Relevant Android classes and file paths.
3. Current authentication and role implementation.
4. Existing security rule findings and risks.
5. Recommended final Firebase schema.
6. Recommended access permissions.
7. Six-record migration plan.
8. Recommended Android UI and navigation.
9. Data validation requirements.
10. Testing plan.
11. Implementation sequence.
12. Risks, limitations, and unresolved decisions.

Clearly distinguish confirmed repository findings from recommendations and unknowns.

FINAL REQUIREMENT:
This is an audit and planning task only. Do not implement the feature yet.
