# FINAL FIX — Delete the Harvest Recommendation Row

Open the PrawnHub V2 project:

`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

In `activity_dashboard.xml`, locate the complete XML view or container responsible for this Dashboard section:

**Harvest recommendation — hidden unless readiness condition met**

Completely DELETE that view/container from the XML layout.

Do not:
- Set its visibility to `GONE`.
- Leave an empty card or placeholder.
- Replace it with another section.
- Keep its reserved height, margins, or spacing.

Also inspect `DashboardActivity.java` and remove only the code that references or updates this removed Dashboard component, including its recommendation-specific visibility logic and exclusively associated listener.

Preserve every other Dashboard section exactly as it is.

Do not modify Growth Activity, Firebase records, ESP32 firmware, sensor monitoring, forecast, controls, feeding, Admin Tools, or bottom navigation.

After editing:
1. Inspect `activity_dashboard.xml` to confirm the entire recommendation view is physically absent.
2. Search the Dashboard layout and Java code for remaining recommendation-only references.
3. Build using `assembleDebug`.
4. Run `git diff --check`.

Report the exact XML view/container removed and the build result.