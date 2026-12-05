package com.example.prawnhub_v2;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class HarvestTimingPresentationTest {
    @Test public void clearlySeparatesUnavailableHarvestTimingFromWeightEndpoints() {
        assertTrue(HarvestTimingPresentation.TITLE.contains("unavailable"));
        assertTrue(HarvestTimingPresentation.DATE.contains("Unavailable"));
        assertTrue(HarvestTimingPresentation.REMAINING.contains("Unavailable"));
        assertTrue(HarvestTimingPresentation.EXPLANATION.contains("does not predict harvest date"));
        assertTrue(HarvestTimingPresentation.EXPLANATION.contains("actual verified harvest outcomes"));
        assertTrue(HarvestTimingPresentation.EXPLANATION.contains("Independent-culture validation is also insufficient"));
        assertTrue(HarvestTimingPresentation.EXPLANATION.contains("weight-threshold crossing"));
        assertFalse(HarvestTimingPresentation.EXPLANATION.contains("predicted harvest date:"));
    }
}
