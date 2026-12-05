package com.example.prawnhub_v2;

/** Resolves role-selection destinations without performing authentication. */
public final class RoleNavigation {
    public enum Destination { ADMIN_LOGIN, FARMER_DASHBOARD }

    private RoleNavigation() { }

    public static Destination destinationFor(String role) {
        if (AuthorizationClaims.ADMIN.equals(role)) return Destination.ADMIN_LOGIN;
        if (AuthorizationClaims.FARMER.equals(role)) return Destination.FARMER_DASHBOARD;
        throw new IllegalArgumentException("Unsupported role");
    }
}
