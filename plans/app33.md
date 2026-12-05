# PrawnHub V2 — Locate and Completely Remove Visible Dashboard Harvest Recommendation

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## Problem

The Dashboard still visibly displays this section despite previous removal attempts:

`Harvest recommendation — hidden unless readiness condition met`

Previous edits did not remove the visible element.

Do not assume it is located in `activity_dashboard.xml`. Identify the actual rendered view.

## Step 1 — Trace the visible component

Inspect the complete Dashboard rendering path:

- `DashboardActivity.java`
- `activity_dashboard.xml`
- All layouts included by the Dashboard layout
- Layout variants under `res/layout-*`
- Any dynamically inflated layouts
- View binding, `findViewById`, and programmatic view creation
- Dashboard adapters or custom views, if applicable

Search the entire Android project for:
- `Harvest recommendation`
- `harvest recommendation`
- `harvestRecommendation`
- `harvest`
- The old `12–15 g` recommendation text
- Related view IDs and string resources

Identify the exact view responsible for the visible section.

## Step 2 — Remove the actual component

Completely remove the recommendation component from the actual rendered Dashboard.

Depending on where it is defined:
- Delete its XML element.
- Remove its `<include>` if it exclusively contains the recommendation.
- Remove its programmatic creation or insertion.
- Remove its recommendation-only adapter item or binding.
- Remove its recommendation-only visibility and update logic.
- Remove its unused strings and resources.

Do not merely set `GONE` while leaving a placeholder or reserved spacing.

## Step 3 — Preserve unrelated features

Do not change:
- Pond Status
- One-Hour Water Forecast
- Sensor Readings
- System Controls
- Feed Control
- Admin Tools
- Bottom navigation
- Growth Activity and harvest records
- Firebase data or security rules
- ESP32 firmware

Preserve uncommitted changes. Inspect Git status before editing.

## Step 4 — Verify the actual rendered result

1. Build with `assembleDebug`.
2. Install and launch the newly built APK if the environment permits.
3. Open Dashboard and inspect the actual rendered screen.
4. Confirm the recommendation section is absent, not merely hidden in one layout variant.
5. Confirm there is no blank space where it used to be.
6. Search the project again for remaining recommendation-only UI references.

If runtime installation or visual verification is unavailable, explicitly report that limitation instead of claiming the visible UI was verified.

## Final report

Provide:
- Exact file and view ID responsible for the visible section.
- Why previous removal attempts did not work.
- Exact files modified.
- Build result.
- Whether the actual running Dashboard was visually verified.