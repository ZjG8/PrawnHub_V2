# Growth UI Text Diagram

```text
┌─────────────────────────────────────────────┐
│ ← Back                                      │
│                                             │
│ CULTURE PLANNING                            │
│                                             │
│ ┌─────────────────────────────────────────┐ │
│ │              ◯ Progress                 │ │
│ │ Culture-duration progress (planning only)│ │
│ │ ML harvest prediction status             │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ CULTURE INFORMATION                         │
│ ┌─────────────────────────────────────────┐ │
│ │ Culture Start Date                       │ │
│ ├─────────────────────────────────────────┤ │
│ │ ML-predicted harvest date: Unavailable  │ │
│ ├─────────────────────────────────────────┤ │
│ │ Elapsed Days · Usable history span       │ │
│ ├─────────────────────────────────────────┤ │
│ │ Configured duration remaining days       │ │
│ ├─────────────────────────────────────────┤ │
│ │ Growth stage unavailable / duration info │ │
│ ├─────────────────────────────────────────┤ │
│ │ ML harvest prediction unavailable status │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ SENSOR CONDITIONS                           │
│ ┌─────────────────────────────────────────┐ │
│ │ Temperature: latest history value / N/A  │ │
│ │ Salinity: latest history value / N/A     │ │
│ │ Turbidity: latest history value / N/A    │ │
│ │ Water Level: latest history value / N/A  │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ GROWTH ANALYSIS                             │
│ ┌─────────────────────────────────────────┐ │
│ │ Sensor-condition compliance summary      │ │
│ │ (environmental context, not prediction)  │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ GROWTH TREND                                │
│ ┌─────────────────────────────────────────┐ │
│ │ Bounded sensor-condition compliance chart│ │
│ │ or “Not enough history data yet”         │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ [ Set Start Date ]                          │
│ [ Harvest ]                                 │
│ [ Reset Culture ]                           │
├─────────────────────────────────────────────┤
│ Dashboard │ History │ Growth │ Settings ...  │
└─────────────────────────────────────────────┘
```

The ML-predicted harvest date remains unavailable until the project includes a compatible,
validated model and its verified sensor-history preprocessing pipeline.
