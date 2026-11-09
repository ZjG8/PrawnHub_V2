package com.example.prawnhub_v2;

/** Maps ESP32-owned feeder acknowledgements to dashboard copy. */
final class FeederCommandUiState {
    private FeederCommandUiState() { }

    static String message(String commandStatus, boolean feedNow, boolean feeding) {
        if ("feeding".equals(commandStatus) || feeding) return "Status: Feeding";
        if ("completed".equals(commandStatus) && !feedNow) return "Status: Completed";
        if ("accepted".equals(commandStatus)) return "Status: Request accepted";
        if ("failed".equals(commandStatus)) return "Status: Request failed";
        if ("pending".equals(commandStatus) || feedNow) return "Status: Waiting for ESP32";
        return "Status: Ready";
    }
}
