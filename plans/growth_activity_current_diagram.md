# Growth Activity — Current Text-Based UI Diagram

```text
Growth Activity
└── Scrollable content
    ├── Back
    ├── Latest Weight
    │   ├── Measured weight range
    │   ├── Measurement date and DOC
    │   └── Sample size, when available
    ├── Experimental Sample-Range Prediction [hidden by default]
    ├── Harvest Evaluation [hidden by default]
    ├── Growth History
    │   ├── Measurement coverage [shown in harvested state]
    │   ├── Latest observed measurement [shown in harvested state]
    │   ├── Measured sample ranges and interpretation [shown in harvested state]
    │   └── Low/high measured-range chart, when data exists
    ├── Growth Estimate
    │   ├── Growth status and latest measured weight
    │   ├── Progress indicator and reference note
    │   └── Sensor and feeding evidence [normally hidden]
    ├── Possible Harvest
    │   ├── Estimate status
    │   ├── Latest measured weight and date [hidden after harvest; shown in active state]
    │   └── After harvest: estimate unavailable, explanation,
    │       target harvest date unavailable, days remaining unavailable
    ├── View Previous Culture History [shown when another harvested culture exists]
    ├── Measurement Collection [hidden after harvest]
    │   ├── Measurement-storage note
    │   └── Add Prawn Weight [role/state dependent]
    ├── Culture Information [hidden by default]
    ├── Growth Stage and water-condition details [mostly hidden]
    ├── Water Trend [hidden unless data is available]
    ├── Set Start Date / Start New Culture
    ├── Manage Harvest [active culture only]
    └── Reset Culture [active culture only]
└── Bottom navigation
```

## State behavior

### Active culture

- Shows the active culture’s start date, current DOC, measured weight, Growth Estimate, and Possible Harvest section.
- Growth History uses measurements associated with that active culture.
- “Add Prawn Weight” is available to Admin or Farmer roles while the culture is active.
- “Manage Harvest” is available while the culture is active; “Reset Culture” is available before harvest.
- If earlier harvested cultures exist, “View Previous Culture History” opens a read-only list of their measurements.

### Harvested culture

- The screen prioritizes Latest Weight, Growth History, and Possible Harvest.
- Growth Estimate, Experimental Sample-Range Prediction, Harvest Evaluation, and Measurement Collection are hidden.
- Possible Harvest reports “Harvest estimate unavailable,” explains that a new culture is needed for timing, and marks the target date and days remaining unavailable.
- The current harvested culture’s recorded measurements remain visible. Missing weight or sample-size information is shown as unavailable.
- “View Previous Culture History” lists older harvested cultures when available.
- “Start New Culture” remains available.

### New culture

- After Firebase confirms creation, the screen switches to the new active culture and its DOC0 initial measurement.
- The previous culture listener is detached and the measurement list is cleared before the new culture is observed.
- Earlier harvested cultures remain available through “View Previous Culture History.”

### No active or harvested culture

- Growth timing remains unavailable until a culture is started.
- The start-culture flow asks for the start date and initial prawn weight range.

### Navigation and actions

- **Back** returns to the previous screen.
- **Bottom navigation** provides the app’s standard destinations.
- **Manage Harvest** opens the harvest flow for an active culture.
- **Reset Culture** resets active-culture metadata, subject to Admin access.
- **View Previous Culture History** displays saved harvested-culture measurements without changing the current culture.

```text
Data flow
Firebase /growth/cultures
    ├── newest active culture → active presentation + its measurements
    └── otherwise newest harvested culture → harvested presentation + its measurements

New culture save confirmed
    └── detach prior measurement listener → select new culture → show DOC0 and new timing

Previous harvested cultures
    └── read-only history dialog; records are not edited or removed
```
