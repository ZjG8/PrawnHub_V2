# Restore Original PrawnHub Pump Controls — Firmware-Aligned

Project: `C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

The original SYSTEM CONTROLS order is:

1. Filter
2. Salt Water
3. Fresh Water
4. Drain Water

The supplied ESP32 Arduino firmware establishes these mappings:

| Label | Firebase path | GPIO |
|---|---|---|
| Filter | `/ShrimpHub/control/pump1` | 16 |
| Salt Water | `/ShrimpHub/control/pump2` | 17 |
| Fresh Water | `/ShrimpHub/control/pump3` | 27 |
| Drain Water | `/ShrimpHub/control/pump4` | 26 |

## Tasks

1. Inspect the current Android Dashboard controls and their Firebase write operations.
2. Inspect the existing Arduino firmware mapping.
3. Restore the four original labels and exact order.
4. Ensure each Android switch writes to the matching Firebase path.
5. Preserve the existing active-low relay behavior in firmware; do not modify GPIO assignments.
6. Do not change Arduino firmware.
7. Do not modify Dashboard layout, sensor cards, feed controls, History, Growth, Settings, Farmer/Admin navigation, authentication, or ML files.
8. Do not introduce `filter` or `aerator` Firebase keys for these four pump controls.
9. If other code depends on the old `filter` or `aerator` keys, report the dependency instead of silently changing it.

## Verification

- Confirm all four Android Firebase paths match the firmware.
- Confirm the displayed order is correct.
- Confirm existing ON/OFF behavior is preserved.
- Run relevant Android tests and `git diff --check`.
- Report exact changed files and any remaining discrepancies.

Do not perform unrelated refactoring.