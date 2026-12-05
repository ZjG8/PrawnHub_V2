# PrawnHub Dashboard — Text Diagram

This diagram reflects the current Android dashboard layout in `activity_dashboard.xml`.
The main content scrolls vertically; the bottom navigation stays visible.

```text
┌────────────────────────────────────┐
│ PrawnHub                      [LOGO]│
├────────────────────────────────────┤
│ POND STATUS                         │
│ Healthy / Monitor conditions /      │
│ Action needed                       │
├────────────────────────────────────┤
│ ONE-HOUR WATER FORECAST             │
│ Model status                        │
│ Predicted sensor values             │
│ Prediction time                     │
├────────────────────┬───────────────┤
│ TEMPERATURE        │ SALINITY      │
│ Reading (C)        │ Reading (ppt) │
│ Condition          │ Condition     │
├────────────────────┼───────────────┤
│ TURBIDITY          │ WATER LEVEL   │
│ Reading            │ Reading (ft)  │
│ Condition          │ Condition     │
├────────────────────────────────────┤
│ SYSTEM CONTROLS                    │
│ Filter                    [switch] │
│ Salt Water                [switch] │
│ Fresh Water               [switch] │
│ Drain Water               [switch] │
├────────────────────────────────────┤
│ FEED CONTROL                       │
│ Feeder command status              │
│ ESP32 schedule: state · time · gap │
│ Last feed                          │
│ Feed amount (device steps)         │
│ Feed count                         │
│ [             FEED NOW            ]│
├────────────────────────────────────┤
│ EMERGENCY CONTROLS                 │
│ Emergency action status            │
│ [        EMERGENCY ACTION         ]│
├────────────────────────────────────┤
│ ADMIN TOOLS (admin role only)      │
│ User summary                       │
│ Sensor/settings preview            │
│ [Manage Users]                     │
│ [Export Report]                    │
└────────────────────────────────────┘
┌────────────────────────────────────┐
│ Dashboard       History             │
│ Growth          Settings            │
└────────────────────────────────────┘
```

## Interaction notes

- Sensor cards display live readings and their current condition. Pond Status summarizes the conditions.
- The forecast card shows an unavailable/loading state until a local forecast model and enough recent history are available.
- Feed Now submits the existing manual feeder command and shows the reported feeder status. The schedule is executed by the ESP32; the app displays its enabled state, configured start time, and interval.
- Emergency Action opens a chooser for supported ON requests (aerator, filter, pump 1, or pump 2), then asks for confirmation. The status text distinguishes request submission from the ESP32's reported relay state; neither confirms physical operation.
- Admin Tools appear only when the stored session role is `admin`.
- Dashboard, History, Growth, and Settings are the persistent bottom-navigation destinations.
