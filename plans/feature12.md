Inspect the PrawnHub ESP32 firmware timestamp generation.

The project uses a DS3231 RTC through RTClib.

Observed Firebase record:
- Raw Unix timestamp: 1795135456
- Converted UTC: November 20, 2026, 00:44:16
- Converted Asia/Manila: November 20, 2026, 08:44:16
- Actual Philippine time at the time of checking: approximately November 20, 2026, 00:43

Investigate:

1. Find where `rtc.now()` is called.
2. Find where `unixtime()` is called.
3. Find how the DS3231 is initialized and adjusted.
4. Determine whether the RTC stores UTC or Philippine local time.
5. Find where the timestamp is uploaded to Firebase.
6. Determine whether UTC+8 is being incorrectly applied or omitted.

Do not modify the firmware yet.

Report the exact timestamp-generation code and explain whether the RTC time is being interpreted as UTC or local time.

Preserve all existing sensor, pump, feeder, and Firebase functionality.

## Findings

No firmware changes were made.

### RTC setup

The firmware starts the DS3231 with `rtc.begin()`. It calls `rtc.adjust(DateTime(F(__DATE__), F(__TIME__)))` only when `rtc.lostPower()` is true. That copies the firmware build date and time into the RTC without a timezone conversion. There is no UTC offset, NTP synchronization, or explicit Manila timezone setup in this firmware. The DS3231 stores calendar fields; it does not store a timezone. If the compile-time clock is Philippine local time, those fields are Philippine local time.

### Timestamp generation

```cpp
String getTimestamp() {
  if (!rtcAvailable) {
    return "boot-" + String(millis());
  }
  DateTime now = rtc.now();
  char buf[20];
  sprintf(buf, "%04d-%02d-%02d %02d:%02d:%02d",
          now.year(), now.month(), now.day(),
          now.hour(), now.minute(), now.second());
  return String(buf);
}

unsigned long getUnixTime() {
  if (!rtcAvailable) {
    return millis() / 1000UL;
  }
  return rtc.now().unixtime();
}
```

`getTimestamp()` writes the RTC calendar fields verbatim as a timezone-free string. `getUnixTime()` calls RTClib's `DateTime::unixtime()`, which treats those calendar fields as UTC to calculate seconds since the Unix epoch. The same RTC value is therefore treated as Manila local time by the string path and as UTC by the numeric path.

### Firebase writes and observed offset

`pushSensorData()` uploads the readable string to `/aquarium/last_sync` and the numeric value to `/ShrimpHub/sensors_last_update`. It also writes the same numeric value as `timestamp` in `/ShrimpHub/history/<unixTime>` through `logGrowthHistory()`. Feeder timestamps use `getUnixTime()` as well.

The observed value `1795135456` is 2026-11-20 00:44:16 UTC, or 08:44:16 in Asia/Manila. Compared with the reported actual local time of about 00:43, this is consistent with the RTC containing a Manila wall-clock value that was passed to `unixtime()` as if it were UTC: the encoded instant is about eight hours ahead. `HistoryTime` then explicitly formats numeric epochs in `Asia/Manila`, adding the Manila display offset to that already-shifted instant. This is an 8-hour error caused by interpreting local RTC fields as UTC, followed by the normal Manila display conversion.

If the RTC is unavailable, `getTimestamp()` returns a `boot-<millis>` marker and `getUnixTime()` returns uptime seconds, which is not a wall-clock Unix timestamp.

### Relevant code locations

- RTC begin and power-loss adjustment: `firmware/shrimphub_esp32/shrimphub_esp32.ino`, lines 714-723.
- Timestamp and Unix-time generation: same file, lines 206-223.
- Sensor upload call sites: same file, lines 532-557.
- Grouped history Firebase record: same file, lines 263-275.
- Manila epoch formatting: `app/src/main/java/com/example/prawnhub_v2/HistoryTime.java`, lines 17 and 53-56.
