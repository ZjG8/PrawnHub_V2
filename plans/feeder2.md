Investigate why PrawnHub V2 Manual Feed is not activating the ESP32 feeder.

Current Firebase values:
- `/ShrimpHub/feeder/feedNow = true`
- `/ShrimpHub/feeder/feeding = false`
- `/ShrimpHub/feeder/feedCount = 118`

The Android app successfully writes `feedNow = true`, but the command remains true, the feed count does not increase, and the feeder does not activate.

Previously shared ESP32 firmware uses:
- `handleFeeder()`
- `Firebase.RTDB.getBool("/ShrimpHub/feeder/feedNow")`
- `lastFeedNow` rising-edge detection
- `stepMotor()`
- Firebase completion updates

Tasks:
1. Inspect the Android manual feed request and feeder status listener.
2. Inspect the ESP32 feeder implementation included in the project, if available.
3. Verify exact Firebase paths and field names.
4. Check whether `lastFeedNow` can prevent a new command from triggering.
5. Check Firebase authentication and write failures.
6. Check whether blocking stepper operations, Firebase polling, or other logic can interrupt feeder processing.
7. Check whether `feedNow` can remain true after a failed or interrupted feeding cycle.
8. Add useful Firebase/Serial diagnostics without fabricating feeding completion.
9. Do not automatically increment feedCount or mark feeding complete unless the motor operation actually finishes.
10. Do not change existing sensor history or unrelated controls.

Do not assume the ESP32 is physically accessible for testing. Make no unverified claims about hardware operation.

First report the root cause found in the code and the proposed changes. Do not modify Firebase Rules.