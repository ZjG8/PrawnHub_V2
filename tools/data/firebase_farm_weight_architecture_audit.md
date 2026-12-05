# Firebase Farm Weight Observations: Architecture Audit and Implementation Plan

Audit date: 2026-11-16  
Scope: read-only repository audit for weekly farm-weight observations. No Android code, Firebase data, Firebase rules, firmware, or ML model was changed.

## Evidence status

Statements marked **Confirmed** come from the repository. Statements marked **Recommendation** are an implementation proposal. **Unknown** items cannot be established from the checked files or require a product/operations decision.

## 1. Existing Firebase architecture findings

### Confirmed

The Android app uses Firebase Authentication, Realtime Database, and Cloud Messaging. `app/build.gradle.kts` includes `firebase-auth:22.3.1`, `firebase-database:20.3.1`, and `firebase-messaging:23.4.1`.

The present RTDB paths used by the Android app are:

| Path | Current use | Evidence |
|---|---|---|
| `/ShrimpHub` | Live sensor values, controls, feeder state, and history | `DashboardActivity.java`, `AdminDashboardActivity.java` |
| `/ShrimpHub/history` | Bounded historical sensor queries, history UI, and Water Condition trend | `GrowthActivity.java`, `HistoryActivity.java` |
| `/settings` | Water thresholds and target harvest days | `GrowthActivity.java`, `DashboardActivity.java`, `SettingsActivity.java` |
| `/growth` | Culture start date, status, harvest timestamp, completed/reset culture metadata | `GrowthActivity.java`; `firebase/growth_workflow_fields.md` |
| `/users/{key}` | Client-managed email, role, status, and registered date records | `LoginActivity.java`, `ManageUsersActivity.java` |
| `/auth/session` | A logout marker written by `AdminDashboardActivity` | `AdminDashboardActivity.java` |

There is no existing RTDB read or write to `/growth/farm_weight_observations`, no farm-weight repository class, and no farm-weight Android data model.

`GrowthActivity` currently listens to `/settings`, `/growth`, and bounded `/ShrimpHub/history` queries. Its one `LineChart` is labelled `Water Condition` with description `Water readings over time`. Its culture start, harvest, reset, active/harvested states, water cards, and sensor-history listeners must remain independent of this feature.

MPAndroidChart (`com.github.PhilJay:MPAndroidChart:v3.1.0`) is already available, so a separate range chart can reuse the existing chart library without adding a chart dependency.

### Recommendation

Keep farm observations under the existing growth domain, at:

`/growth/farm_weight_observations/{observationId}`

This is additive, does not mix measurements with sensor history, and does not change any firmware-owned path. Use `push()` or a server-created unique key; never use a list position, DOC, or date alone as the key.

Add a dedicated `FarmWeightObservationRepository` that owns this path and maps snapshots to an immutable app model. It should not be folded into `GrowthActivity`'s sensor-history parsing.

## 2. Relevant Android files and integration points

| File | Confirmed responsibility | Recommended feature impact |
|---|---|---|
| `app/src/main/java/com/example/prawnhub_v2/GrowthActivity.java` | Culture lifecycle, water cards, bounded sensor reads, existing Water Condition chart | Preserve current behavior; optionally add a separate entry point/card that opens a new farm-weight screen. Do not repurpose its water chart. |
| `app/src/main/res/layout/activity_growth.xml` | Existing Growth screen layout and `growthChart` | Do not replace existing controls or chart. A compact read-only summary/link may be added only after existing content. |
| `app/src/main/java/com/example/prawnhub_v2/BaseNavActivity.java` | Dashboard/History/Growth/Settings navigation | Reuse normal Activity navigation; do not add a fifth bottom-nav destination unless product design explicitly calls for it. |
| `app/src/main/java/com/example/prawnhub_v2/LoginActivity.java` | Firebase email/password admin login and `/users/{uid}` role/status check | Existing admin login behavior is a UI/session check only; server authorization needs rules/claims work. |
| `app/src/main/java/com/example/prawnhub_v2/RoleSelectionActivity.java` | Farmer route stores `farmer` locally and opens dashboard without Firebase sign-in | Must be redesigned/decided before a rules-protected farmer read experience can work. |
| `app/src/main/java/com/example/prawnhub_v2/SessionStore.java` | SharedPreferences role string | Use only for UI visibility; never as authorization. |
| `app/src/main/java/com/example/prawnhub_v2/AdminDashboardActivity.java` | Admin session guard and Growth entry point | An administrator can navigate to the feature through Growth or a new card. |
| `app/src/main/java/com/example/prawnhub_v2/ManageUsersActivity.java` | Reads/writes roles and statuses under `/users` | Current client-side user management cannot safely grant server authorization under current rules. |
| `app/src/main/AndroidManifest.xml` | Existing activities | Add any new Activity here during implementation. |
| `firebase/database.rules.json` | Current RTDB security configuration | Must be changed and deployed separately before production writes/reads are enabled. |

## 3. Authentication and role implementation

### Confirmed

* `LoginActivity` signs in with Firebase Auth, then reads `/users/{authenticatedUid}` and accepts an active `admin` role. It writes `admin` into `SessionStore` before opening `AdminDashboardActivity`.
* `AdminDashboardActivity` additionally checks for local role `admin` and a non-null Firebase current user. `ManageUsersActivity` checks only the local role.
* `RoleSelectionActivity` opens the farmer dashboard without Firebase Authentication and writes `farmer` only to `SessionStore`.
* `SessionStore` is ordinary local `SharedPreferences`. Any local role can be altered on a rooted/debugged client and is unavailable to RTDB rules.
* `ManageUsersActivity` creates a record using `push()` below `/users`, even though the login lookup expects `/users/{FirebaseAuth UID}`. Its UI does not create Firebase Authentication users. Therefore a client-created user record is not reliable UID-to-role mapping.

### Consequence

The present farmer flow cannot satisfy “authenticated farmers may read observations” if RTDB rules require `auth != null`; it normally has no authenticated user. Conversely, signing in as any account currently provides broad database access under the deployed rule file.

## 4. Security-rule findings and risks

### Confirmed

`firebase/database.rules.json` currently states:

```json
".read": "auth != null",
".write": "auth != null"
```

The only nested rule is an index declaration for `/ShrimpHub/history`; it does not restrict access. Thus every authenticated account can currently read and write all database paths, including `/growth`, `/users`, `/settings`, controls, and any future farm-weight node.

The repository has no custom-claims setup, Cloud Functions/Admin SDK role assignment, rule test suite, or rule deployment evidence. It is **unknown** whether the checked rules are the deployed production rules; verify the Firebase console/project before any rollout.

### Recommendation: authorization prerequisite

Do not rely on hiding Add/Edit buttons. Before enabling the feature, choose a server-verifiable role source:

1. **Preferred:** Firebase Authentication custom claims (`auth.token.role == 'admin'` or `farmer`) assigned only by a trusted Admin SDK/Cloud Function/admin process.
2. **Alternative:** `/users/{auth.uid}/role` and `/users/{auth.uid}/status` maintained only by a trusted server process, with rules that prevent users from writing their own roles. This is weaker/more complex than claims and still requires careful bootstrap administration.

All farmer users must authenticate, including the existing farmer route. Rules should permit only active admin users to create/update/delete observations, active farmers/admins to read, and no one else. Apply least privilege to the rest of the database as a separate hardening project; adding a restrictive child rule below the current root `.write: auth != null` will not protect it unless the root rule is replaced/structured appropriately.

Illustrative target policy (not a deploy-ready rule file):

| Actor | Read observations | Create | Update | Delete |
|---|---:|---:|---:|---:|
| Active admin | Yes | Yes | Yes | Prefer no; use correction/audit policy |
| Active farmer | Yes | No | No | No |
| Unauthenticated/unknown/disabled | No | No | No | No |

Rules should validate required fields, types, allowed units, positive sample size, ordered normalized bounds, immutable `createdAt`/`createdBy`, and `updatedAt`/`updatedBy` tied to `auth.uid`. Because RTDB rules cannot reliably parse arbitrary display strings, validate numeric canonical fields in rules and create the `reportedRange` server/client-side from those values; do not trust it as source of truth.

## 5. Recommended final Firebase schema

### Recommendation

Store canonical numeric bounds in grams, preserve the reported unit and formatted source range, and retain the fact that this is a representative sample range rather than a mean.

```json
{
  "growth": {
    "farm_weight_observations": {
      "-OPushKeyExample": {
        "samplingDate": "2026-10-01",
        "cultureDay": 0,
        "sampleSize": 5,
        "minWeightG": 0.0007,
        "maxWeightG": 0.001,
        "reportedRange": "0.7–1 mg",
        "originalUnit": "mg",
        "samplingMethod": "manual_representative_five_prawn_range",
        "dataSource": "farm_manual_observation",
        "createdAt": { ".sv": "timestamp" },
        "createdBy": "Firebase Auth UID",
        "updatedAt": { ".sv": "timestamp" },
        "updatedBy": "Firebase Auth UID",
        "schemaVersion": 1
      }
    }
  }
}
```

Keep `samplingDate` as ISO local date (`YYYY-MM-DD`) and show it in Asia/Manila. `cultureDay` is the recorded value, not a calculated replacement. At entry time the UI may propose it only when an active culture has a valid `growth/start_date`; it must visibly identify the source and let the admin correct it. A historical migration must use the original recorded culture day.

Use native numeric values, not number strings. Do not store a midpoint/average field. `minWeightG` and `maxWeightG` make sorting, validation, and charting consistent while `reportedRange` and `originalUnit` preserve source representation.

**Unknown:** whether observations need a `cultureId`. Existing six source rows have no culture/batch identifier. Do not invent one for migration. For future records, decide whether to add `cultureId` after the culture lifecycle itself has a stable unique ID; a date is not an adequate substitute.

## 6. Authoritative data and six-record migration plan

### Confirmed sources

* Authoritative farm range source: `tools/data/prawnhub_growth_dataset_v1.csv`, rows 2–7.
* Corroborating provenance: `tools/data/growth_weight_traceability_report.md` and `tools/data/range_based_growth_audit.md`.
* The source contains six unique sampling events, each with `sample_size_prawns = 5`. It does not contain individual prawn weights, an exact measured average, culture/batch ID, or sampling time.
* Separate literature/reference source: `tools/data/prawnhub_rrl_harvest_references.csv` (seven rows), described by `tools/data/rrl_reference_traceability_report.md`. It must remain distinct from farm observations.

### Exact farm records to preserve

| Sampling date | Culture day | Sample size | Original reported range | Stored min–max (g) |
|---|---:|---:|---|---:|
| 2026-10-01 | 0 | 5 | 0.7–1 mg | 0.0007–0.001 |
| 2026-10-08 | 7 | 5 | 10–15 mg | 0.010–0.015 |
| 2026-10-15 | 14 | 5 | 80–250 mg | 0.080–0.250 |
| 2026-10-22 | 21 | 5 | 0.6–0.8 g | 0.6–0.8 |
| 2026-10-31 | 30 | 5 | 0.8–1 g | 0.8–1.0 |
| 2026-11-15 | 45 | 5 | 1.2–1.5 g | 1.2–1.5 |

### Recommendation: safe one-time migration

1. Create a reviewed, version-controlled migration manifest containing only these six records and explicit source row references. It must not include calculated midpoint fields or sensor summaries.
2. Establish and test secure admin/farmer rules and UID/claims provisioning in a non-production Firebase project first.
3. Before each insert, query existing observations by a stable migration fingerprint, for example `schemaVersion + samplingDate + cultureDay + sampleSize + reportedRange + dataSource`. Since RTDB has no compound uniqueness constraint, record a dedicated immutable `migrationSourceId` such as `prawnhub_growth_dataset_v1:row-2` and deny/change-check duplicate migration IDs in trusted migration tooling.
4. Use six generated Firebase push IDs; write with server timestamps and the migration operator's authenticated UID. Log returned keys and a redacted verification export.
5. Re-run only after the manifest/key log check confirms all six `migrationSourceId` values exist. A retry must skip existing IDs, never append duplicates.
6. Reconcile the six stored records field-for-field against the table above. Do not alter local source files or merge the seven RRL rows.

The migration is intentionally not performed by this audit.

### RRL loading recommendation

Package the existing seven reference entries in an Android asset (for example, `app/src/main/assets/rrl_harvest_references.json`) generated from the checked CSV with its citation/verification fields intact. Load it through a separate `RrlHarvestReferenceRepository`, never from the farm-observation RTDB path and never as a fallback for missing farm data. In the UI call it “Literature reference” and explain that it is comparison context, not a weight measurement, prediction, or harvest decision.

## 7. Recommended UI and navigation

### Recommendation

Create a dedicated **Weekly Weight Records** screen/activity opened from a clearly labelled row/card on Growth. This preserves the existing Growth layout and makes the two chart meanings unambiguous.

All authenticated users with read permission see:

* a newest-first list with sampling date, `Sample: 5 prawns`, and the preserved range (`0.6–0.8 g`),
* an empty/loading/error state that never displays zero as missing data,
* a separate chart titled **Sample Weight Range by Week** with one vertical min-to-max interval per sampling event, a clear `g` axis, and a note: “Each line is the lowest to highest weight in a five-prawn sample; it is not an average or a harvest recommendation,”
* an optional expandable Literature Reference section clearly separated visually and textually from farm records.

Administrators additionally see **Add Weekly Record** and an edit action. The add/edit form should contain a date picker; culture day source label/calculation; sample-size number input; unit selector (`mg` or `g`); min and max fields; a live read-only range preview; validation messages; and a final confirmation dialog which repeats the date, sample size, and displayed range before saving. Show a success toast/message only after the RTDB write completes; restore controls and show an actionable error when it fails.

If records are edited, prefer a correction trail rather than silent overwrites: retain created fields and write `updatedAt`/`updatedBy`; the product owner must decide whether historical records should be immutable and corrected by a replacement record instead.

## 8. Data validation requirements

### Recommendation

Validate before enabling confirmation and again in repository/rules:

* Authenticated active admin authorization for mutation; authenticated active farmer/admin authorization for read.
* Sampling date is a real ISO date, not future-dated, and its timezone/display policy is Asia/Manila.
* `cultureDay` is a whole number `>= 0`; migration uses supplied values, while UI-calculated values disclose their start-date source.
* `sampleSize` is a positive whole number; no claim should imply this is a population count.
* Original unit is exactly `mg` or `g`; min and max are finite, positive decimal values; min is no greater than max.
* Convert input to normalized grams using decimal-safe parsing/formatting. Avoid binary-float string artifacts in displayed values.
* `reportedRange` is generated from validated original-unit inputs rather than accepted as arbitrary user text.
* `samplingMethod`, `dataSource`, and `schemaVersion` use an allowlist. The six imported rows use `manual_representative_five_prawn_range` and `farm_manual_observation`.
* Enforce reasonable documented operational upper bounds only after farm staff supplies them; do not invent biological limits from the six rows or literature references.

## 9. Testing plan

1. **Model/repository unit tests:** parse valid snapshots; reject absent/invalid date, non-integral sample size, non-positive bounds, reversed bounds, unsupported units, malformed numeric values, and midpoint/average fields if introduced; verify source range formatting and mg-to-g conversion.
2. **UI unit/instrumentation tests:** farmer sees read-only records; admin sees Add/Edit; confirmation contains validated values; loading/empty/read-denied/write-failure states are truthful; chart interval labels do not say “average” or “prediction.”
3. **Security-rules emulator tests:** unauthenticated and disabled/unknown accounts cannot read; farmer can read only; farmer cannot create/update/delete; admin can create/edit only schema-valid records; users cannot spoof audit UIDs/timestamps or change roles through `/users`.
4. **Migration dry-run test:** load the six-row manifest into an emulator, verify exactly six unique migration source IDs and exact values; repeat it and assert zero new records.
5. **Regression/instrumentation test:** Growth still shows culture lifecycle, harvested state, water cards, bounded sensor reads, Water Condition chart, and bottom navigation unchanged. Verify the farm range chart is on its own screen and does not query `/ShrimpHub/history`.
6. **Manual acceptance:** use real admin and farmer test accounts on a staging Firebase project; test date picker, both units, invalid input, cancelled confirmation, network loss, rule denial, repeated navigation, and screen-reader-friendly labels.

## 10. Implementation sequence

1. Resolve identity design: authenticated farmer account provisioning and custom-claim or trusted UID-role ownership.
2. Design, emulator-test, review, and deploy least-privilege RTDB rules; do not enable the UI beforehand.
3. Add immutable Java model, mapper, repository, and unit tests for the recommended schema.
4. Add dedicated read-only Weekly Weight Records screen/list/range chart and regression tests; preserve Growth screen behavior.
5. Add admin-only form, confirmation, repository mutation, and validation/rules tests.
6. Package the seven RRL entries as a separate local asset and add the clearly optional comparison UI.
7. Execute the reviewed, idempotent six-record migration in staging, reconcile it, then schedule a separately approved production migration.
8. Verify builds, unit/instrumentation/rules tests, and real staging admin/farmer flows before release.

## 11. Risks, limitations, and unresolved decisions

* **Critical security risk:** broad root rules mean any authenticated user can currently mutate all RTDB data. UI role checks do not correct this.
* **Identity risk:** farmer navigation is unauthenticated, and `/users` records are not reliably keyed by Firebase Auth UID. Both conflict with secure per-role RTDB access.
* **Data meaning:** a range from five representative prawns is not five independent weekly records, a population average, an exact measured mean, or evidence of harvest readiness. Do not calculate/display a midpoint as a measured value.
* **Data provenance:** the six records lack culture/batch ID, sampling time, individual weights, exact mean, and raw weigh sheets. None should be fabricated during migration.
* **Chart interpretation:** an interval/range chart communicates sampled min/max only. It must remain separate from the existing Water Condition chart and from literature comparisons.
* **RRL limitation:** the seven CSV rows are reference context, not farm observations or a biological prediction model. Their local asset format/copyright/review process remains a product/legal decision.
* **Audit trail decision:** decide whether edits are allowed, whether corrections are replacement-only, retention duration, and who can view change history.
* **Culture-day decision:** establish whether future culture day is manual, calculated from `/growth/start_date`, or both. The current six records retain their recorded DOC regardless.
* **Deployment unknown:** this audit inspected the checked-in rule file, not live Firebase configuration. Confirm project ID/environment, deployed rules, authentication providers, and test accounts before implementation.

