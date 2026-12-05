# PrawnHub V2 — Restore Previous App Behavior and Add Only Growth Weight Entry

Act as a senior Android Java developer.

Project:
`C:\Users\sijey\AndroidStudioProjects\PrawnHub_V2`

## MAIN OBJECTIVE

Restore the application's previous working behavior before the recently implemented Growth Measurement Entry prompt.

The only feature to retain/add is:

**Allow the farmer/admin to add a prawn weight measurement based on DOC.**

Do not redesign or modify any other part of the application.

## 1. Restore Previous Application Behavior

First inspect Git history, recent commits, and Android Studio Local History to identify the working version before the latest Growth Measurement Entry implementation.

If a safe previous version is available:
- Restore only the files affected by the unwanted implementation.
- Preserve unrelated changes made after that version.
- Do not reset the entire project.
- Do not discard uncommitted user work.
- Do not overwrite Firebase configuration or existing data.

If Git history is unavailable, inspect the current code and reverse only the changes introduced by the unwanted prompt.

## 2. Restore Farmer Access — NO LOGIN

This is a strict requirement.

The original farmer access flow must remain:

`WelcomeActivity → RoleSelectionActivity → Select FARMER → DashboardActivity`

Requirements:
- Farmer must NOT be asked to log in.
- Do not introduce Firebase Authentication for farmer access.
- Do not redirect farmers to LoginActivity.
- Do not change the existing admin login and authorization flow.
- Preserve the existing SessionStore farmer role behavior.

Test the farmer entry flow to ensure it opens DashboardActivity directly.

## 3. Add Only the Growth Weight Entry Feature

Add a simple action to the existing GrowthActivity:

**[Add Prawn Weight]**

Allow the existing farmer and admin sessions to enter:

- DOC
- Measurement date
- Minimum weight (g)
- Maximum weight (g)
- Sample count (optional)
- Notes (optional)

Example:

DOC: 63  
Date: December 3, 2026  
Minimum Weight: 12 g  
Maximum Weight: 15 g

Display the saved measurement in Growth History.

## 4. Preserve Existing Growth Data

Keep all existing verified measurements:

- DOC0: 0.7–1 mg
- DOC7: 10–15 mg
- DOC14: 80–250 mg
- DOC21: 0.6–0.8 g
- DOC30: 0.8–1.0 g
- DOC37: 1.2–1.5 g
- DOC45: 2.5–3.0 g
- DOC52: 3.5–5.5 g
- DOC59: 6.0–9.0 g
- DOC63: 12–15 g

Do not duplicate or overwrite existing records.

Do not change the current Latest Weight display or harvest-readiness logic except where necessary to make newly saved measurements appear correctly.

## 5. Keep Everything Else Unchanged

Do not modify:
- WelcomeActivity
- RoleSelectionActivity behavior
- Farmer login/access flow
- Admin login and authorization
- DashboardActivity
- AdminDashboardActivity
- HistoryActivity
- SettingsActivity
- ReportsActivity
- ManageUsersActivity
- ESP32 firmware
- Sensor collection
- Feeder operation
- Firebase security rules
- Existing notifications
- Existing navigation
- Existing UI designs outside the Growth measurement-entry feature

Do not perform broad refactoring.

## 6. Firebase and Permissions

Inspect the existing Firebase architecture before implementing measurement storage.

Use the simplest compatible storage approach that preserves existing farmer access without requiring Firebase Authentication.

Do not weaken existing Firebase security rules or introduce unrestricted writes.

If the existing Firebase rules prevent unauthenticated farmer measurement submission, stop and report the exact limitation before changing security rules. Do not add a login requirement as a workaround.

## 7. Verification

Before finishing, verify:

1. Farmer can enter the app without logging in.
2. Admin login still works as before.
3. Existing dashboards and navigation are unchanged.
4. Growth page still displays DOC63 and 12–15 g.
5. Harvest readiness remains 95%.
6. Add Prawn Weight works for the existing farmer and admin sessions.
7. Saved measurements appear in Growth History.
8. Previous measurements remain unchanged.
9. App builds successfully and existing tests pass.

## FINAL REQUIREMENT

The only intended new functionality is adding prawn weight measurements based on DOC.

Restore the previous app behavior first. Do not implement additional login, authentication, role-routing, dashboard, or UI changes.

Before editing, list the files you intend to restore and the files you intend to modify. Explain any Firebase permission limitation before changing it.