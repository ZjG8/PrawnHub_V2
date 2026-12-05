Investigate the PrawnHub ESP32 feeder command failure.

Current Firebase observations:
- `/ShrimpHub/temperature`, `tds`, `turbidity`, and `waterLevel` continue updating.
- `/ShrimpHub/feeder/feedNow = true`
- `/ShrimpHub/feeder/feeding = false`
- `/ShrimpHub/feeder/feedCount = 118`
- Android displays "Waiting for ESP32".

Tasks:
1. Inspect the complete ESP32 firmware.
2. Trace where `readFeedControlFromFirebase()` is called in `loop()`.
3. Verify it is called repeatedly even while sensor uploads and other Firebase operations run.
4. Inspect Firebase.ready(), getBool() success handling, authentication/token state, and fbdo.errorReason().
5. Check whether another function blocks or prevents feeder polling.
6. Verify the actual Firebase paths and commandStatus acknowledgment writes.
7. Identify why sensor writes succeed while feeder reads or writes may fail.
8. Add diagnostic logging for feeder polling and failed Firebase operations.
9. Preserve motor safety and increment feedCount only after actual completed dispensing.
10. Do not reset pending commands, fabricate completion, weaken Firebase Rules, or modify sensor history.

Report the exact root cause and proposed fix before modifying code.