# PrawnHub V2 — Current Application System Flow

This diagram follows the current Android activities, Firebase configuration and rules, Cloud Function, and ESP32 firmware in the repository. It describes source-level wiring; it does not claim that a physical device or deployed Firebase project is currently online.

## 1. App entry and role routing

```text
Android launcher
      |
      v
WelcomeActivity
  [Get Started]
      |
      v
RoleSelectionActivity
      |
      +-- Farmer ---------------------------------------------+
      |   SessionStore.role = farmer                          |
      |   Open DashboardActivity directly                     |
      |                                                       |
      +-- Admin                                                |
          Open LoginActivity                                   |
                |                                              |
                v                                              |
          Firebase Authentication                              |
                |                                              |
          Read /users/{uid}; require role=admin, status=active  |
                |                                              |
                v                                              |
          SessionStore.role = admin                           |
          Open AdminDashboardActivity                          |
                                                               |
                +----------------------------------------------+
```

Admin access also depends on authenticated Firebase credentials and the database's `role` and `enabled` custom claims. The launcher does not open either dashboard directly.

## 2. Screens and navigation

```text
FARMER ROUTE
DashboardActivity <--> HistoryActivity <--> GrowthActivity <--> SettingsActivity
        Bottom navigation: Dashboard | History | Growth | Settings

ADMIN ROUTE
AdminDashboardActivity
  +--> GrowthActivity
  +--> HistoryActivity
  +--> SettingsActivity
  +--> ReportsActivity
  +--> ManageUsersActivity
  +--> Logout --> RoleSelectionActivity

Shared destinations
  SettingsActivity --> AboutActivity
  GrowthActivity and HistoryActivity use the shared bottom navigation; an admin can
  reach DashboardActivity from those screens, where admin-only tools are also available.
```

### Main screen responsibilities

```text
DashboardActivity
  Live pond status and sensor cards
  One-hour environmental forecast from recent sensor history and a bundled offline model
  Pump switches and manual FEED NOW command
  Feed status, schedule, and counts
  Admin-only user summary and shortcuts when this activity is opened as admin

AdminDashboardActivity
  Live sensor summary and feeding schedule summary
  Shortcuts to Growth, History, Reports, Settings, and user management

HistoryActivity
  Date/time and sensor filtering, sensor history rows/charts, partial-harvest entries

GrowthActivity
  Culture lifecycle, observed weight measurements, growth history/trend, sensor and feeder context
  Admin actions include recording measurements and managing partial/full harvests

SettingsActivity
  Thresholds, notification preferences, feeding schedule, and equipment requests
  Settings writes that change system configuration are restricted to admins by database rules

ReportsActivity
  Admin date-range report from grouped sensor history; exports PDF or XLSX
```

The Harvest Recommendation row formerly shown on the Admin dashboard has been removed. Growth and harvest records remain in the Growth and History flows.

## 3. Sensor and monitoring data flow

```text
Pond sensors + RTC
  DS18B20 temperature
  Analog TDS/salinity and turbidity sensors
  Ultrasonic water-level sensor
        |
        v
ESP32 firmware
  Samples sensors on its interval
  Uses RTC timestamps when available
  Applies local alert/relay checks
        |
        | Firebase Realtime Database writes
        +--> /ShrimpHub/temperature
        +--> /ShrimpHub/tds
        +--> /ShrimpHub/turbidity
        +--> /ShrimpHub/waterLevel
        +--> /ShrimpHub/sensors_active and sensors_last_update
        +--> /history/log_{sequence}         individual sensor records
        +--> /ShrimpHub/history/{unixTime}    grouped sensor snapshot
        |
        v
Android Firebase listeners
  DashboardActivity --> live cards, pond status, threshold alerts
  HistoryActivity   --> date-filtered sensor records, charts, harvest rows
  ReportsActivity   --> grouped sensor records for selected date range
  GrowthActivity    --> bounded sensor history used as environmental context
```

The Dashboard's one-hour forecast is an environmental forecast, not a prawn-weight or harvest-date prediction. It reads a bounded recent window from `/ShrimpHub/history` and evaluates the bundled sensor model off the UI thread.

## 4. Controls and feeding

```text
Dashboard FEED NOW
  Android writes true to /ShrimpHub/feeder/feedNow
        |
        v
  ESP32 polls the command, acknowledges it, drives the stepper feeder,
  then records command status, feeding state, feed count/time/amount,
  and feed logs in Realtime Database
        |
        v
  Dashboard listener updates status and disables FEED NOW while feeding

Settings equipment request
  Android writes /ShrimpHub/control/requests/{key}
        |
        v
  ESP32 reads pump1, pump2, filter, and aerator request keys,
  drives relays, and writes /ShrimpHub/control/status/{key}

Admin feeding settings
  Android writes /settings and, for some schedule values,
  /ShrimpHub/feeder configuration
        |
        v
  ESP32 polls settings and runs configured automatic-feed scheduling
```

### Control path discrepancy in current source

The Dashboard pump switches currently read and write `/ShrimpHub/control/pump1` through `pump4`. The ESP32 relay loop polls `/ShrimpHub/control/requests/pump1`, `pump2`, `filter`, and `aerator`, and publishes results under `/ShrimpHub/control/status`. These paths are not the same. Settings equipment requests use the `/requests` branch, so the Dashboard switches should not be assumed to actuate the ESP32 until these mappings are aligned.

## 5. Growth and harvest data

```text
GrowthActivity
  +-- Reads /growth culture state and latest_measurement
  +-- Reads /growth/cultures, completed_cultures, harvest_records
  +-- Reads /ShrimpHub/history and /ShrimpHub/feedLogs for context
  +-- Loads bundled, verified growth measurement/history assets
  +-- Admin actions write culture changes and harvest records to /growth
  +-- HistoryActivity displays partial-harvest entries from /growth/harvest_records

AdminDashboardActivity
  +-- Reads /growth to check whether the bundled verified latest measurement
      should replace an older latest_measurement value
  +-- If needed, writes the verified value to /growth/latest_measurement
  +-- Does not display a harvest recommendation
```

Sensor forecast assets and growth measurement assets are separate. The app does not infer prawn growth from water-sensor forecasts.

## 6. Firebase services and access boundaries

```text
Android app -- Firebase Authentication + Realtime Database --> Realtime Database
ESP32       -- Firebase device credentials + Realtime Database --> Realtime Database
Manage users -- authenticated callable --> Cloud Function: provisionAccount
                                         | verifies enabled admin claim
                                         +--> Firebase Auth account/claims
                                         +--> /users/{uid} profile
```

Realtime Database rules deny access by default. App reads require an authenticated, enabled user with an `admin` or `farmer` role; writes are limited by path and role. Admin-only operations include user provisioning, settings changes, and growth/harvest writes. The ESP32 reads and writes device paths using its configured Firebase credentials.

## 7. Primary data paths

| Path | Main purpose |
|---|---|
| `/users/{uid}` | User role, status, and account profile |
| `/settings` | Pond limits, feed time/interval, notification preferences |
| `/ShrimpHub/{temperature,tds,turbidity,waterLevel}` | Current sensor readings |
| `/ShrimpHub/history/{timestamp}` | Grouped sensor snapshots for dashboard forecast, history, growth context, and reports |
| `/history/log_{sequence}` | Legacy individual sensor history records |
| `/ShrimpHub/control/requests` | Equipment requests polled by the ESP32 |
| `/ShrimpHub/control/status` | Relay state reported by the ESP32 |
| `/ShrimpHub/feeder` | Manual feed command, feeder status, schedule, and counters |
| `/ShrimpHub/feedLogs` | Feeder events used as Growth context |
| `/growth` | Culture state, measurements, harvest records, and completed cultures |

