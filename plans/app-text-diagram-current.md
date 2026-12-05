# PrawnHub App — Current Text Diagram

This diagram reflects the Android activities, layouts, and navigation currently wired in the app.

## Entry and Role Routing

```text
+-------------------------------+
| WelcomeActivity               |
| PrawnHub                      |
| Smart Aquaculture Monitoring  |
| [Get Started]                 |
+-------------------------------+
                |
                v
+-------------------------------+
| RoleSelectionActivity         |
| [ADMIN]         [FARMER]      |
+-------------------------------+
       |                 |
       | Admin          | Farmer
       v                 v
+------------------+  SessionStore: farmer
| LoginActivity    |          |
| Firebase Auth    |          v
| active admin?    |  +-----------------------------+
+------------------+  | DashboardActivity           |
       |              | Farmer dashboard            |
       | verified     +-----------------------------+
       v
+-------------------------------+
| AdminDashboardActivity        |
| Quick actions and live summary|
+-------------------------------+
```

Admin login continues only when Firebase authentication succeeds and `/users/{uid}` identifies an active administrator. Otherwise login displays an error. Farmer role selection sets the local role and opens the dashboard.

## Farmer Navigation

The farmer-facing screens share a four-item bottom navigation bar. Selecting the active item keeps the current screen open.

```text
+-------------+   +-------------+   +-------------+   +-------------+
| Dashboard   |   | History     |   | Growth      |   | Settings    |
| Dashboard-  |<->| History-    |<->| Growth-     |<->| Monitoring  |
| Activity    |   | Activity    |   | Activity    |   | Settings    |
+-------------+   +-------------+   +-------------+   +-------------+
```

### Dashboard — `DashboardActivity`

```text
+--------------------------------------------------+
| PrawnHub                                  [Logo] |
| Pond status / connectivity                       |
| One-hour water forecast and availability         |
+--------------------------------------------------+
| Sensor readings                                  |
| Temperature       Salinity                      |
| Turbidity         Water level                   |
+--------------------------------------------------+
| System controls                                  |
| Pump 1 [switch]  Pump 2 [switch]                |
| Pump 3 [switch]  Pump 4 [switch]                |
+--------------------------------------------------+
| Feed control                                     |
| Feed status / last feed / amount / count         |
| [Feed Now]                                       |
+--------------------------------------------------+
| Admin tools (only when local role is admin)      |
| User summary / settings preview                  |
| [Manage Users] [Export Report]                   |
+--------------------------------------------------+
| Dashboard | History | Growth | Settings          |
+--------------------------------------------------+
```

### History — `HistoryActivity`

```text
+--------------------------------------------------+
| History                                         |
| Date and time range                             |
| [Start] [End] [Apply Filter] [Show All History] |
| Sensor filter: all / temperature / salinity /   |
|                turbidity / water level           |
+--------------------------------------------------+
| History list                                    |
| Timestamp · sensor · value · status             |
| [Load Older Records]                            |
+--------------------------------------------------+
| Graph analytics                                 |
| Temperature trend                               |
| Salinity trend                                  |
| Turbidity trend                                 |
| Water level trend                               |
+--------------------------------------------------+
| Dashboard | History | Growth | Settings          |
+--------------------------------------------------+
```

### Growth — `GrowthActivity`

```text
+--------------------------------------------------+
| [Back]                                          |
| Latest measured weight: 2.5–3.0 g               |
| November 15, 2026 · DOC45                       |
+--------------------------------------------------+
| Growth History                                  |
| Observed sample ranges and measured-range chart |
+--------------------------------------------------+
| Growth Estimate                                |
| Growth progressing                             |
| DOC49 estimate unavailable                     |
+--------------------------------------------------+
| Possible Harvest                               |
| December 1 – December 4, 2026                  |
| Latest measured weight and sample date         |
+--------------------------------------------------+
| [Set Start Date] [Harvest] [Reset Culture]      |
+--------------------------------------------------+
| Dashboard | History | Growth | Settings         |
+--------------------------------------------------+
```

The bundled corrected weight history includes seven measured ranges through DOC45. Growth Estimate currently does not show a supported DOC49 numeric result. The Possible Harvest date is a displayed planning date, not an ML forecast. Culture-information and water-diagnostic sections remain hidden in the current layout.

### Settings — `SettingsActivity`

```text
+--------------------------------------------------+
| Settings title depends on role                  |
| Farmer: Monitoring Settings                     |
| Admin:  System Settings                         |
+--------------------------------------------------+
| Role and pond thresholds                        |
| Temperature / salinity / turbidity / overflow   |
| Feeding automation: time / interval / auto-feed|
| Notifications: sound / vibrate / push           |
| Appearance: light / dark / system               |
| [About PrawnHub] [Save Settings] [Logout]        |
+--------------------------------------------------+
```

## Admin Navigation

The admin dashboard uses action cards and a logout control rather than the farmer bottom bar.

```text
+-----------------------------------+
| AdminDashboardActivity            |
| Quick actions                     |
| [Generate Farm Reports]           |----> ReportsActivity
| [System Settings]                 |----> SettingsActivity (admin mode)
| [History]                         |----> HistoryActivity
| [Growth]                          |----> GrowthActivity
| [Manage User Accounts]            |----> ManageUsersActivity
| Live sensor summary               |
| Feeding automation summary        |
| [Logout]                          |----> RoleSelectionActivity
+-----------------------------------+
```

### Reports — `ReportsActivity` (admin only)

```text
+-----------------------------------+
| Farm Reports                      |
| Start date / end date             |
| Report preview                    |
| [Export PDF] [Export Excel]       |
+-----------------------------------+
```

The report preview and exports use sensor records from `/ShrimpHub/history` for the selected date range.

### Manage Users — `ManageUsersActivity` (admin only)

```text
+-----------------------------------+
| Manage User Accounts              |
| [Search users] [Add User]         |
| User records                      |
| Email / role / status / registered|
| [Edit] [Toggle status] [Delete]   |
+-----------------------------------+
```

Non-admin users are returned from this screen. User changes are made under `/users`.

## About — `AboutActivity`

Opened from Settings. Shows app/version information, team/school details, technologies, and a Contact Team action.

## Main Data Connections

```text
Firebase Realtime Database
  /ShrimpHub/{temperature,tds,turbidity,waterLevel}
  /ShrimpHub/history
  /ShrimpHub/control
  /ShrimpHub/feeder
  /ShrimpHub/feedLogs
  /settings
  /growth
  /users

ESP32
  reads equipment control / feeder commands
  publishes sensor and feeder status/history

Growth measured-range history
  bundled local CSV inputs copied from tools/data at build time
```

## Activity and Layout Index

| App area | Activity | Layout |
|---|---|---|
| Entry | `WelcomeActivity` | `activity_welcome.xml` |
| Role routing | `RoleSelectionActivity` | `activity_role_selection.xml` |
| Admin sign-in | `LoginActivity` | `activity_login.xml` |
| Farmer dashboard | `DashboardActivity` | `activity_dashboard.xml` |
| History | `HistoryActivity` | `activity_history.xml` |
| Growth | `GrowthActivity` | `activity_growth.xml` |
| Settings | `SettingsActivity` | `activity_settings.xml` |
| Admin dashboard | `AdminDashboardActivity` | `activity_admin_dashboard.xml` |
| User administration | `ManageUsersActivity` | `activity_manage_users.xml` |
| Reports | `ReportsActivity` | `activity_reports.xml` |
| About | `AboutActivity` | `activity_about.xml` |
