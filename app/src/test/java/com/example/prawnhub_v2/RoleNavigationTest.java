package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertThrows;

import org.junit.Test;

public class RoleNavigationTest {
    @Test public void farmerSelectionOpensDashboardWithoutLogin() {
        assertEquals(RoleNavigation.Destination.FARMER_DASHBOARD,
                RoleNavigation.destinationFor(AuthorizationClaims.FARMER));
    }

    @Test public void adminSelectionStillRoutesThroughLogin() {
        assertEquals(RoleNavigation.Destination.ADMIN_LOGIN,
                RoleNavigation.destinationFor(AuthorizationClaims.ADMIN));
    }

    @Test public void unknownRoleCannotSelectADestination() {
        assertThrows(IllegalArgumentException.class, () -> RoleNavigation.destinationFor("device"));
    }
}
