package com.example.prawnhub_v2;

import java.util.Map;

/** Pure claim policy used by the UI; Firebase Rules remain the enforcement boundary. */
public final class AuthorizationClaims {
    public static final String ADMIN = "admin";
    public static final String FARMER = "farmer";

    private AuthorizationClaims() { }

    public static String enabledRole(Map<String, Object> claims) {
        if (claims == null || !Boolean.TRUE.equals(claims.get("enabled"))) return null;
        Object role = claims.get("role");
        if (ADMIN.equals(role) || FARMER.equals(role)) return (String) role;
        return null;
    }

    public static boolean permits(String role, String requiredRole) {
        return ADMIN.equals(role) || requiredRole.equals(role);
    }
}
