# Dashboard Activity — Current Text-Based UI Diagram

Current page structure based on `activity_dashboard.xml` and `DashboardActivity.java` (December 5, 2026). The dashboard content scrolls vertically; bottom navigation stays anchored below it. Sensor values, forecast, feeder status, and admin data update asynchronously.

## Screen layout

```text
+------------------------------------------------------------------+
| PrawnHub                                                  [Logo] |
+------------------------------------------------------------------+
| POND STATUS                                                      |
|   [Waiting for sensor data / Healthy / Monitor conditions /      |
|    Action needed]                                                |
+------------------------------------------------------------------+
| [Harvest recommendation — hidden unless readiness condition met] |
+------------------------------------------------------------------+
| ONE-HOUR WATER FORECAST                                          |
|   [model/loading/availability status]                             |
|   [predicted sensor values, when available]                       |
|   [prediction time, when available]                               |
+------------------------------------------------------------------+
| SENSOR READINGS — two-column grid                                |
| +------------------------------+ +------------------------------+ |
| | Temperature                  | | Salinity                     | |
| | [value · °C]                 | | [value · ppt]                | |
| | [condition label]            | | [condition label]            | |
| +------------------------------+ +------------------------------+ |
| | Turbidity                    | | Water Level                  | |
| | [value · NTU]                | | [value · ft]                 | |
| | [condition label]            | | [condition label]            | |
| +------------------------------+ +------------------------------+ |
+------------------------------------------------------------------+
| SYSTEM CONTROLS                                                  |
|   Filter                                      [switch]           |
|   Salt Water                                  [switch]           |
|   Fresh Water                                 [switch]           |
|   Drain Water                                 [switch]           |
+------------------------------------------------------------------+
| FEED CONTROL                                                     |
|   [current feeder/command status]                                |
|   [ESP32 automatic schedule status · time · interval]             |
|   [last feed time]                                               |
|   [feed amount in device steps]                                  |
|   [feed count]                                                   |
|   [FEED NOW]                                                     |
+------------------------------------------------------------------+
| ADMIN TOOLS — visible to Admin role only                        |
|   [registered user count]                                        |
|   [temperature/salinity/turbidity settings preview]              |
|   [Manage Users]                                                 |
|   [Export Report]                                                |
+------------------------------------------------------------------+
| [Dashboard] [History] [Growth] [Settings]                        |
+------------------------------------------------------------------+
```

## Runtime behavior

- Pond status and sensor cards start with layout placeholders. Live card values and condition labels render after all four live sensor readings are available.
- The one-hour water forecast loads an offline model, then uses a bounded recent-history query. Status, forecast values, and prediction time reflect model/history availability.
- The harvest recommendation card is hidden by default and shown when the Growth data listener recognizes an active DOC63 harvest-ready record.
- Control switches mirror Firebase control state and send requests when changed.
- Feed Control shows feeder state and schedule from Firebase. `FEED NOW` sends a manual request and waits for device status.
- Admin Tools is hidden for non-admin roles.
- Bottom navigation is included separately from the scrollable dashboard content.

## Data sources

```text
/ShrimpHub/temperature, /tds, /turbidity, /waterLevel
  -> live sensor cards and overall pond status

/ShrimpHub/history (last 80 timestamped rows)
  -> one-hour forecast input when the offline model is available

/ShrimpHub/control/{mapped pump key}
  -> System Controls switch state and control requests

/ShrimpHub/feeder and /settings
  -> feeder state, automatic schedule and configured water thresholds

/growth
  -> conditional harvest recommendation

/users (Admin role only)
  -> registered user summary
```

## Current text discrepancy

The dashboard recommendation string in `DashboardActivity` still says **12–15 g at DOC63**, while Growth Activity’s corrected measured range is **9–11 g**. The recommendation is conditionally hidden; when visible, its current text remains stale.
