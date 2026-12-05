Investigate and fix the unexpected Farmer login screen in PrawnHub V2.

**Expected behavior:**
- Farmer: Welcome → Role Selection → Farmer Dashboard, without login or authentication.
- Admin: Login → Admin Dashboard, with authentication.

Tasks:
1. Inspect the current navigation flow, activities, intents, authentication checks, and recent changes related to Farmer login.
2. Identify exactly why the Farmer role is being redirected to a login screen.
3. Restore the original Farmer flow without authentication.
4. Preserve Admin authentication and authorization.
5. Do not redesign the UI or modify Growth ML, Firebase data, ESP32 firmware, or unrelated features.
6. Add or update regression tests for both Farmer and Admin navigation.
7. Run relevant Android unit tests and `git diff --check`.

Do not revert unrelated changes. Report the root cause, exact files changed, and actual test results.