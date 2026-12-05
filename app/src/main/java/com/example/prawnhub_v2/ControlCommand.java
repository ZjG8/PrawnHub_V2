package com.example.prawnhub_v2;

import java.util.Arrays;
import java.util.HashSet;
import java.util.Set;

/** Defines the only relay command keys accepted by the Android client. */
public final class ControlCommand {
    private static final Set<String> KEYS = new HashSet<>(Arrays.asList("pump1", "pump2", "pump3", "pump4"));

    private ControlCommand() { }

    public static String keyForControl(int controlNumber) {
        switch (controlNumber) {
            case 1: return "pump1";
            case 2: return "pump2";
            case 3: return "pump3";
            case 4: return "pump4";
            default: throw new IllegalArgumentException("Unsupported control number: " + controlNumber);
        }
    }

    public static boolean isAllowedKey(String key) { return KEYS.contains(key); }
}
