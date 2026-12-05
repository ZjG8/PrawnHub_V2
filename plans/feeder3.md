Implement the approved PrawnHub V2 feeder diagnostics and acknowledgment system based on the investigation report.

1. Add ESP32 Serial diagnostics for Firebase.ready(), failed feedNow reads, Firebase errorReason(), request acceptance, motor start/completion, and failed Firebase writes.
2. Preserve the existing non-blocking stepper implementation.
3. Add commandStatus and lastCommandTime under `/ShrimpHub/feeder`.
4. Use statuses pending, accepted, feeding, completed, and failed where appropriate.
5. Only ESP32 may acknowledge command processing and actual motor completion.
6. Increment feedCount only after all motor steps complete.
7. Clear feedNow only after successful completion or an explicitly handled cancellation.
8. Add Android status handling: Request sent, Waiting for ESP32, Feeding, Completed, and Timed out.
9. Do not fabricate completion or automatically reset a pending command just because of a timeout.
10. Check Firebase write results and log actual errors.
11. Preserve existing Firebase paths, sensor history, pump controls, and feeding schedules.
12. Do not weaken Firebase Rules or introduce public write permissions.
13. Inspect existing code before editing; avoid duplicate fields and conflicting feeder implementations.
14. Run Android unit tests and assembleDebug. Report modified files and remaining hardware verification requirements.