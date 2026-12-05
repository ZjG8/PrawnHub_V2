Investigate the remaining 8-hour timestamp offset in PrawnHub V2.

Observed:
- Actual Philippine time: November 20, 2026, 1:57 AM.
- History screen displays: November 20, 2026, 9:56 AM.
- Older Firebase history is now successfully retrieved.
- Previous Feature 12 investigation identified a possible DS3231 local-time versus Unix UTC conversion issue.

Inspect the CURRENT implementation in both:
1. ESP32 firmware: `firmware/shrimphub_esp32/shrimphub_esp32.ino`
2. Android timestamp handling, particularly `HistoryTime.java` and HistoryActivity.

Trace the complete timestamp path:
DS3231 → rtc.now() → unixtime() → Firebase timestamp → Android parsing → Asia/Manila formatting.

Determine:
- Whether the DS3231 currently stores UTC or Philippine local time.
- Whether the firmware has already been modified to correct the conversion.
- Whether Android applies an additional timezone conversion.
- Whether the displayed 9:56 AM corresponds to the raw Firebase timestamp.

Do not assume the old diagnosis is still the current cause.

If the cause is confirmed, implement the smallest correct fix.

Requirements:
- Future Firebase timestamps must represent valid Unix UTC instants.
- Android must display timestamps in Asia/Manila.
- Do not blindly subtract eight hours from all records.
- Do not modify historical Firebase records.
- Preserve historical retrieval, pagination, filters, graphs, and ESP32 sensor/control functionality.
- Preserve all unrelated existing workspace changes.

Build and test the Android project. Report the root cause, files changed, and verification results.

### Implementation report (2026-11-20)

**Root cause:** the DS3231 stores timezone-free calendar fields. Firmware reads them with `rtc.now().unixtime()`, which treats those fields as UTC. In the deployed setup the RTC is keeping Philippine wall time (consistent with the exact eight-hour lead observed), so its generated Unix value is eight hours ahead. Android parses numeric values as Unix seconds/milliseconds and formats the resulting instant in `Asia/Manila`; it performs the expected UTC-to-Manila conversion and does not add an extra eight hours. The numeric raw Firebase value therefore represents the erroneous RTC-derived epoch.

**Fix:** `firmware/shrimphub_esp32/shrimphub_esp32.ino` now converts the RTC's Philippine-local wall time to a UTC Unix instant by subtracting the UTC+8 offset in `getUnixTime()`. Local human-readable strings remain local Manila wall time. This affects future numeric Unix timestamps only; no Android correction or historical Firebase rewrite was made. The change assumes the DS3231 remains configured to Philippine local time, as observed for this installation; the RTC itself carries no timezone metadata.

**Android path:** `HistoryTime.parseMillis()` preserves numeric epoch values, parses explicit-offset values as instants, and interprets timezone-free strings in `Asia/Manila`. `HistoryTime.format()` displays the parsed instant in `Asia/Manila`. HistoryActivity uses these functions for rows, filtering, and chart timestamps; it does not add a second offset.

**Verification:** `testDebugUnitTest assembleDebug` succeeded and `git diff --check` passed. Android unit tests were reported up-to-date by Gradle. Firmware was not compiled or flashed in this environment, so the corrected timestamp behavior still needs confirmation on the device after deploying the firmware. No live Firebase data was modified.
