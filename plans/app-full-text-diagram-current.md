# PrawnHub V2 — App Text-Based Diagram

This diagram summarizes the Android app's current entry flow, role-specific navigation, primary screens, and Firebase/ESP32 data paths based on the activity wiring and layouts.

## App Entry and Role Routing

```text
+-----------------------------------+
| WelcomeActivity                   |
| PrawnHub · Smart Aquaculture     |
| [Get Started]                     |
+-----------------------------------+
                  |
                  v
+-----------------------------------+
| RoleSelectionActivity             |
| Choose ADMIN or FARMER            |
+-----------------------------------+
       |                        |
       | ADMIN                  | FARMER
       v                        v
+----------------------+  +--------------------------+
| LoginActivity        |  | Save farmer role         |
| Firebase email/login |  | in SessionStore          |
+----------------------+  +--------------------------+
       |                        |
       | Firebase Auth +        |
       | active admin record    |
       v                        v
+----------------------+  +--------------------------+
| AdminDashboard       |  | DashboardActivity        |
| Activity             |  | Farmer dashboard         |
+----------------------+  +--------------------------+
```

Admin access is granted after Firebase authentication and active-admin authorization. Farmer role selection opens the dashboard directly.

## Farmer Screens and Navigation

```text
+------------------+  +------------------+  +------------------+  +------------------+
| Dashboard        |  | History          |  | Growth           |  | Settings         |
| DashboardActivity|<->| HistoryActivity |<->| GrowthActivity   |<->| SettingsActivity |
+------------------+  +------------------+  +------------------+  +------------------+
                           Bottom navigation on farmer screens:
                     [Dashboard] [History] [Growth] [Settings]
```

### DashboardActivity

```text
+------------------------------------------------------+
| PrawnHub · pond status · connection state           |
+------------------------------------------------------+
| Harvest recommendation (when current culture ready)  |
| One-hour water forecast                              |
| Temperature · salinity · turbidity · water level     |
| Filter · salt water · fresh water · drain controls   |
| Feeder status and feed controls                      |
| Alerts and recent history preview                   |
| Admin-only tools when launched in admin role         |
+------------------------------------------------------+
| Dashboard | History | Growth | Settings              |
+------------------------------------------------------+
```

### HistoryActivity

```text
+------------------------------------------------------+
| Date/time range · sensor filter · show all           |
| Sensor history list · load older / more rows         |
| Temperature · salinity · turbidity · water charts    |
| Partial harvest entries                              |
+------------------------------------------------------+
| Dashboard | History | Growth | Settings              |
+------------------------------------------------------+
```

### GrowthActivity

```text
+------------------------------------------------------+
| Culture start date · DOC · growth stage/status       |
| Latest actual measured weight and date               |
| Observed sample-range history and weight chart       |
| Growth estimate / readiness indicator                |
| Water and feeding context                            |
| [Set Start Date] [Manage Harvest] [Reset Culture]    |
| Admin only: [Record Latest Weight]                   |
+------------------------------------------------------+
| Dashboard | History | Growth | Settings              |
+------------------------------------------------------+
```

When the active culture matches the verified record, it displays DOC63, 12–15 g, Dec 3 2026, and Ready for Partial Harvest. Partial harvest adds a harvest record while the culture remains active. Full harvest is a separate admin-confirmed action.

### SettingsActivity

```text
+------------------------------------------------------+
| Farmer: Monitoring Settings   | Admin: System Settings|
| Pond thresholds: temperature, salinity, turbidity,    |
| overflow                                              |
| Feeding schedule and automation                      |
| Sound, vibration, push-notification preferences      |
| Theme · About · emergency equipment request          |
| Admin only: edit/save system settings                |
| Farmer only: Dashboard | History | Growth | Settings |
| [Back to Roles / Logout]                             |
+------------------------------------------------------+
```

## Admin Screens

```text
+-----------------------------------+
| AdminDashboardActivity            |
| Live sensor summary               |
| Feeding automation summary        |
| Partial-harvest recommendation    |
|                                   |
| [Generate Farm Reports] ---------> ReportsActivity   |
| [System Settings] ---------------> SettingsActivity  |
| [History] ------------------------> HistoryActivity   |
| [Growth] -------------------------> GrowthActivity    |
| [Manage User Accounts] -----------> ManageUsersActivity|
| [Logout] ------------------------> RoleSelection      |
+-----------------------------------+
```

```text
ReportsActivity                 ManageUsersActivity
+-------------------------+     +--------------------------+
| Date range              |     | Search / add users       |
| Report preview          |     | User role and status     |
| [Export PDF] [Excel]    |     | Edit / enable / delete   |
+-------------------------+     +--------------------------+
```

Admin screens use dashboard cards and back buttons. Admin-only actions are protected by role checks and Firebase rules.

## Shared About Screen

```text
SettingsActivity -> [About PrawnHub] -> AboutActivity
                                      App details · team · contact
```

## Data and Device Connections

```text
                         +-------------------------+
                         | Android app             |
                         | Farmer + admin screens  |
                         +------------+------------+
                                      |
                                      | authenticated reads/writes
                                      v
+----------------------+     +-----------------------------+
| ESP32 pond system    |<--->| Firebase Realtime Database  |
| Sensors and relays   |     | /ShrimpHub sensor values    |
| Automatic feeder     |     | /ShrimpHub/history          |
+----------------------+     | /ShrimpHub/control          |
                             | /ShrimpHub/feeder, feedLogs  |
                             | /settings, /thresholds      |
                             | /growth, harvest_records    |
                             | /users                      |
                             +-----------------------------+

Growth measurement history also loads from verified bundled app assets.
The DOC63 latest actual measurement is stored at /growth/latest_measurement.
```

## Screen and Layout Index

| Area | Activity | Layout |
|---|---|---|
| Entry | `WelcomeActivity` | `activity_welcome.xml` |
| Role routing | `RoleSelectionActivity` | `activity_role_selection.xml` |
| Admin sign-in | `LoginActivity` | `activity_login.xml` |
| Farmer dashboard | `DashboardActivity` | `activity_dashboard.xml` |
| Admin dashboard | `AdminDashboardActivity` | `activity_admin_dashboard.xml` |
| History | `HistoryActivity` | `activity_history.xml` |
| Growth | `GrowthActivity` | `activity_growth.xml` |
| Settings | `SettingsActivity` | `activity_settings.xml` |
| Reports | `ReportsActivity` | `activity_reports.xml` |
| User management | `ManageUsersActivity` | `activity_manage_users.xml` |
| About | `AboutActivity` | `activity_about.xml` |
