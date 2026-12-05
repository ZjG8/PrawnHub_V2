# PrawnHub Android App Restart and Role Selection Loop Fix

## Project Context

I am working on my existing **PrawnHub Android application** using:

- Java
- XML layouts
- Android Studio
- Firebase Realtime Database
- Firebase Authentication

The app currently has an unexpected behavior:

**When I open the application, it becomes unresponsive or restarts and returns to the Role Selection page.**

The intended navigation flow is:

`Welcome Screen → Role Selection → Farmer Dashboard / Admin Login`

The app should not unexpectedly restart, return to Role Selection, or lose the current navigation state while the user is using it.

## Main Objectives

### 1. Identify the Actual Cause

Inspect the existing project before modifying anything.

Investigate:

- Activity navigation and Intent handling.
- `WelcomeActivity.java`
- `RoleSelectionActivity.java`
- `FarmerDashboardActivity.java`
- `AdminDashboardActivity.java`
- `LoginActivity.java`
- `SessionStore.java`, if present.
- `AndroidManifest.xml`
- Relevant XML layouts.
- Firebase initialization and listeners.
- Background threads, handlers, timers, and scheduled tasks.
- RecyclerView adapters and dashboard data loading.
- Activity lifecycle methods such as `onCreate()`, `onStart()`, `onResume()`, `onPause()`, and `onDestroy()`.

Check for:

- Activities repeatedly launching each other.
- Incorrect automatic navigation.
- Incorrect session or role validation.
- Session data being cleared unexpectedly.
- Duplicate activity launches.
- Incorrect use of `finish()` or `finishAffinity()`.
- Firebase listeners causing repeated UI updates or navigation.
- Main-thread blocking operations.
- Infinite loops or excessive Firebase requests.
- Exceptions that cause the application to crash.
- Memory leaks and background tasks continuing after an Activity is destroyed.

Do not assume that the Role Selection screen itself is the problem. Find the actual cause.

### 2. Fix the Navigation and Session Management

Preserve the intended application flow.

Requirements:

- Welcome Screen should navigate to Role Selection.
- Role Selection should allow the user to choose Farmer or Admin.
- Farmer should enter the Farmer Dashboard without requiring administrator login.
- Admin should enter the Admin Login screen.
- Successful administrator authentication should open the Admin Dashboard.
- The application must not unexpectedly navigate back to Role Selection.
- Prevent duplicate Activity launches.
- Preserve valid session information according to the existing authentication design.
- Do not automatically clear valid session information.
- Make Back button behavior consistent.
- Prevent navigation loops during configuration changes or Activity recreation.

Do not introduce a new authentication system or change the existing user roles.

### 3. Investigate the Application Freeze or ANR

Determine whether the issue is caused by an Android crash, an Application Not Responding (ANR), or incorrect navigation.

Inspect:

- Main-thread database operations.
- Synchronous Firebase requests.
- Long-running loops.
- Blocking delays.
- Excessive repeated listeners.
- Large history datasets.
- Heavy chart rendering.
- RecyclerView updates.
- Unnecessary repeated database reads.

Requirements:

- Keep heavy operations off the main UI thread where appropriate.
- Use efficient Firebase listeners.
- Avoid attaching duplicate listeners.
- Remove listeners when their owning Activity or Fragment is destroyed.
- Avoid unnecessary database requests.
- Update UI components safely.
- Keep the application responsive while loading dashboard data.
- Provide suitable loading, empty, and error states.

Do not remove working Firebase functionality just to make the application responsive.

### 4. Check Firebase Integration

Inspect Firebase initialization and database access.

The existing Firebase Realtime Database structure must be preserved.

Relevant paths include:

- `/ShrimpHub`
- `/ShrimpHub/history`
- `/ShrimpHub/control`
- `/ShrimpHub/feeder`
- `/users`

Requirements:

- Check whether Firebase is initialized more than once unnecessarily.
- Check for incorrect database references.
- Check whether listeners are registered repeatedly.
- Handle Firebase failures without crashing the application.
- Ensure Firebase callbacks do not trigger unintended navigation.
- Do not change existing database paths or delete Firebase data.
- Do not replace actual Firebase data with hardcoded sample data.

### 5. Preserve Existing Features

Do not redesign or rewrite the entire application.

Preserve:

- Existing Java and XML architecture.
- Existing UI design and colors.
- Farmer Dashboard.
- Admin Dashboard.
- Administrator login.
- Firebase synchronization.
- Sensor monitoring.
- History screen and charts.
- Pump controls.
- Automatic feeding and Feed Now functionality.
- Existing user roles and permissions.

Only modify files that are directly related to the identified problem.

### 6. Implementation and Testing

Follow this sequence:

1. Inspect the existing project structure.
2. Trace the application startup and navigation flow.
3. Identify the actual reason the app returns to Role Selection or becomes unresponsive.
4. Explain the root cause briefly before implementing changes.
5. Fix the relevant Java, XML, manifest, or resource files.
6. Check Activity lifecycle and session handling.
7. Check Firebase listener management and background operations.
8. Build the application.
9. Run available unit tests.
10. Fix compilation errors introduced by your changes.
11. Review the modified files for unintended changes.

Test these scenarios where possible:

| Test | Expected Result |
|---|---|
| Open application | Welcome screen opens normally |
| Continue to Role Selection | Role Selection opens once |
| Select Farmer | Farmer Dashboard opens |
| Select Admin | Admin Login opens |
| Successful Admin Login | Admin Dashboard opens |
| Press Back | Returns to the appropriate previous screen |
| Rotate device or recreate Activity | No navigation loop |
| Firebase temporarily unavailable | App remains responsive |
| Leave dashboard open | No unexpected restart |
| Reopen application | Follows the existing session design |

## Important Restrictions

- Do not migrate the application to Flutter or Kotlin.
- Do not rewrite the entire application.
- Do not remove existing working features.
- Do not delete Firebase records or modify the database schema.
- Do not hardcode login credentials.
- Do not silently bypass authentication.
- Do not hide crashes by simply restarting the application.
- Do not claim the problem is fixed unless the relevant code has been inspected and the available tests support that conclusion.

## Final Report

After implementing the fix, provide:

1. The actual root cause.
2. The files modified.
3. What was changed in each file.
4. How the navigation and session problem was corrected.
5. Whether the application successfully builds.
6. Which tests passed or failed.
7. Any remaining issues that require testing on a physical Android device.

**Primary Goal:** Fix the unexpected restart, Role Selection loop, and application unresponsiveness while preserving the existing PrawnHub functionality and architecture.