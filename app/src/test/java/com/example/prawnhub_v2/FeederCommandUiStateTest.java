package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import org.junit.Test;

public class FeederCommandUiStateTest {
    @Test public void pendingCommandWaitsForEsp32Acknowledgement() {
        assertEquals("Status: Waiting for ESP32", FeederCommandUiState.message("pending", true, false));
    }

    @Test public void acknowledgedStatesAreDisplayedWithoutFabrication() {
        assertEquals("Status: Request accepted", FeederCommandUiState.message("accepted", true, false));
        assertEquals("Status: Feeding", FeederCommandUiState.message("feeding", true, true));
        assertEquals("Status: Completed", FeederCommandUiState.message("completed", false, false));
        assertEquals("Status: Request failed", FeederCommandUiState.message("failed", true, false));
    }
}
