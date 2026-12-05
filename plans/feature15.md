Fix the 8-hour timestamp offset in the PrawnHub V2 History List.

### Problem
History timestamps consistently display approximately 8 hours ahead of actual Philippine time.

Example:
- Actual Philippine time: November 20, 2026, 2:03 AM.
- History List displays: November 20, 2026, 10:02 AM.

### Goal
Keep the Timestamp field visible, but display the correct actual time in the Philippines.

### Investigate
Trace the complete timestamp pipeline:

DS3231 RTC → ESP32 `rtc.now()` → `unixtime()` → Firebase timestamp → Android HistoryTime.java → HistoryAdapter formatting.

Inspect:
- `firmware/shrimphub_esp32/shrimphub_esp32.ino`
- `app/src/main/java/com/example/prawnhub_v2/HistoryTime.java`
- `HistoryActivity.java`
- `HistoryAdapter.java`

### Implementation
1. Identify exactly where the additional UTC+8 offset originates.
2. Correct the source of the offset rather than applying arbitrary adjustments in multiple locations.
3. Ensure future Firebase timestamps represent valid Unix UTC instants.
4. Ensure Android displays timestamps using `Asia/Manila`.
5. Preserve the Timestamp field in every History List item.
6. Ensure date-range filtering uses the same correct timezone interpretation.

### Historical data protection
- Do not rewrite or delete existing Firebase history.
- Do not blindly subtract eight hours from all historical timestamps.
- Keep historical retrieval and pagination working.
- Preserve sorting and duplicate prevention.

### Preserve existing functionality
Do not modify unrelated sensor monitoring, pumps, feeder, Firebase rules, graph analytics, or other screens.

### Verification
Test:
- A new Firebase reading.
- A historical Firebase reading.
- A reading near midnight.
- Date filtering across two different calendar dates.

Build the Android project and report the exact cause, files changed, and test results.

### Implementation report (2026-11-20)

**Cause:** the DS3231 in this setup is maintained in Philippine local wall time. The firmware passed those timezone-free fields directly to RTClib's `unixtime()`, which interprets them as UTC. This made the generated numeric epoch eight hours ahead. `HistoryTime` and `HistoryAdapter` already parse numeric Unix epochs as instants and format them in `Asia/Manila`; they do not add an extra offset. Date-range boundaries and client-side filtering also use `Asia/Manila`.

**Changes:**

- `firmware/shrimphub_esp32/shrimphub_esp32.ino` converts the observed Manila-local RTC time to a UTC Unix value before writing timestamp fields. New individual sensor History entries, grouped History records, feeder History entries, sensor last-update values, and feeder event timestamps use that epoch. Human-readable status strings continue to use local RTC time.
- If the RTC is unavailable, `getUnixTime()` returns zero instead of mislabeling uptime as a Unix epoch. Timestamped history/growth/feed writes are skipped until a valid RTC is available; live sensor values and control operation continue.
- `app/src/test/java/com/example/prawnhub_v2/HistoryTimeTest.java` now checks a new UTC epoch rendering at Manila time and a date range spanning two Manila calendar dates near midnight.
- `HistoryAdapter` keeps the visible `Timestamp:` field and existing formatting path. No Firebase history was changed, and retrieval, sorting, pagination, deduplication, filters, and graphs were left intact.

**Verification:** `testDebugUnitTest assembleDebug` succeeded, including 92 unit tests; `git diff --check` passed for the touched files. The build validates Android code but does not compile or flash ESP32 firmware. A live Firebase write, a physical RTC reading, and on-device midnight/date-filter checks were not available here; confirm the corrected time after flashing the firmware. Historical records continue to be interpreted according to their stored type (numeric epochs as UTC instants; timezone-free text as Manila local time), without blanket correction.
