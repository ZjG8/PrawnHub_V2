package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class GrowthDurationProgressTest {
    @Test public void cultureDurationOverridesSettingsAndSettingsIsFallback() {
        assertEquals(90, GrowthDurationProgress.resolveTargetDays(90, 75));
        assertEquals(75, GrowthDurationProgress.resolveTargetDays(0, 75));
        assertEquals(0, GrowthDurationProgress.resolveTargetDays(366, 0));
    }

    @Test public void configuredTargetDrivesVisibleCultureDurationProgress() {
        GrowthDurationProgress.Result result = GrowthDurationProgress.calculate(25, 75, "active");

        assertTrue(result.available);
        assertEquals(33, result.percent);
    }

    @Test public void missingTargetInvalidDocAndInactiveCultureHideProgress() {
        assertFalse(GrowthDurationProgress.calculate(25, 0, "active").available);
        assertFalse(GrowthDurationProgress.calculate(-1, 75, "active").available);
        assertFalse(GrowthDurationProgress.calculate(25, 75, "harvested").available);
    }

    @Test public void elapsedDurationCapsAtConfiguredTarget() {
        GrowthDurationProgress.Result result = GrowthDurationProgress.calculate(90, 75, "active");

        assertTrue(result.available);
        assertEquals(100, result.percent);
    }
}
