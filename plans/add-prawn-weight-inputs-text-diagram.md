# Add Prawn Weight — Input Diagram

Describes the current Growth Activity inputs and their entry paths.

## Current Add Prawn Weight button behavior

```text
Growth Activity → Measurement Collection → [Add Prawn Weight]
                                      |
                                      v
                         Check selected farm role
                            /             \
                   admin or farmer       other / none
                         |                    |
                         v                    v
              Inform user that        Ask user to select
              a culture must be        a farm role
              active first
```

The existing measurement editor is currently unavailable while there is no
active culture. The fields below describe the editor’s established format and
the initial-weight form shown when starting a new culture.

## Existing farm measurement fields

```text
+--------------------------------------------------------------+
| Add Prawn Weight                                              |
|                                                              |
| DOC (whole days)             [number]                         |
| Measurement date             [date, yyyy-MM-dd]                |
| Minimum weight (g)           [decimal]                         |
| Maximum weight (g)           [decimal]                         |
| Sample count (optional)      [whole number]                    |
| Notes (optional)             [text, up to 500 characters]      |
|                                                              |
|                                      [Cancel]  [Save]         |
+--------------------------------------------------------------+
```

The measurement date picker updates DOC from the active culture start date.
The form rejects invalid date/DOC combinations, non-positive or reversed weight
ranges, invalid sample counts, long notes, and attempts to replace a bundled
verified DOC record. Accepted farm measurements are saved in device-private
storage and are appended without replacing existing entries.

## New culture initial-weight fields

```text
Start New Culture → [Select culture start date]
                              |
                              v
                    Initial Prawn Weight
                    "What is the initial weight of your prawns?"
                    [actual sampled individual range;
                     not total pond biomass]
                              |
          +-------------------+-------------------+
          |                   |                   |
          v                   v                   v
 Minimum Weight       Maximum Weight       Weight Unit
 [decimal]             [decimal]             [g | mg]
          |                   |                   |
          +-------------------+-------------------+
                              |
          Number of Sampled Prawns (optional) [whole number]
          Measurement Notes (optional)        [text]
                              |
                              v
                          [Review]
                              |
                              v
                     Confirmation summary
                     - Culture start date
                     - Initial DOC: 0
                     - Initial weight range and unit
                     - Sample count, if entered
                              |
                   [Cancel] / [Confirm]
```

Validation requires finite numeric weights greater than zero, maximum weight
greater than or equal to minimum weight, and a positive whole-number sample
count when supplied. Units are shown as selected; conversion to grams is not
currently performed by this form.

## Persistence limitation

The current Firebase rules allow only a fixed DOC63 `latest_measurement` record.
They do not allow a general DOC0 initial measurement, and culture metadata is
admin-write-only. The confirmation currently explains that limitation and does
not activate a culture or save the initial measurement. A Firebase rules and
schema update is required before this form can create a shared new culture.
