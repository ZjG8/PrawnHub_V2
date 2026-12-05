package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import org.junit.Test;
import java.util.HashMap;
import java.util.Map;

public class AuthorizationClaimsTest {
    @Test public void acceptsOnlyEnabledSupportedRoles() {
        Map<String, Object> admin = new HashMap<>(); admin.put("role", "admin"); admin.put("enabled", true);
        Map<String, Object> farmer = new HashMap<>(); farmer.put("role", "farmer"); farmer.put("enabled", true);
        assertEquals("admin", AuthorizationClaims.enabledRole(admin));
        assertEquals("farmer", AuthorizationClaims.enabledRole(farmer));
    }
    @Test public void rejectsMissingDisabledAndUnknownClaims() {
        Map<String, Object> disabled = new HashMap<>(); disabled.put("role", "admin"); disabled.put("enabled", false);
        Map<String, Object> unknown = new HashMap<>(); unknown.put("role", "device"); unknown.put("enabled", true);
        assertNull(AuthorizationClaims.enabledRole(null));
        assertNull(AuthorizationClaims.enabledRole(disabled));
        assertNull(AuthorizationClaims.enabledRole(unknown));
    }
    @Test public void adminMayAccessFarmerFeaturesButFarmerMayNotAccessAdminFeatures() {
        assertTrue(AuthorizationClaims.permits("admin", "admin"));
        assertTrue(AuthorizationClaims.permits("admin", "farmer"));
        assertTrue(AuthorizationClaims.permits("farmer", "farmer"));
        assertFalse(AuthorizationClaims.permits("farmer", "admin"));
    }
}
