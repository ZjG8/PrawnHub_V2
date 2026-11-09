package com.example.prawnhub_v2;

import static org.junit.Assert.*;
import org.junit.Test;

public class HarvestPredictionServiceTest {
    private static final long DAY = 86_400_000L;

    @Test public void missingStartDateHasNoPrediction() {
        assertFalse(HarvestPredictionService.baseline(0, 10 * DAY, 0).hasStartDate);
    }
    @Test public void missingTargetDoesNotInventADuration() {
        HarvestPredictionService.Estimate result = HarvestPredictionService.baseline(DAY, DAY, 0);
        assertTrue(result.hasStartDate);
        assertEquals(0, result.durationDays); assertEquals(0, result.remainingDays);
        assertFalse(result.targetReached);
    }
    @Test public void progressIsClampedBeforeDuringAndAfterTarget() {
        assertEquals(0, HarvestPredictionService.baseline(10 * DAY, 5 * DAY, 30).progressPercent);
        assertEquals(50, HarvestPredictionService.baseline(DAY, 16 * DAY, 30).progressPercent);
        HarvestPredictionService.Estimate after = HarvestPredictionService.baseline(DAY, 32 * DAY, 30);
        assertEquals(100, after.progressPercent); assertTrue(after.targetReached);
    }
    @Test public void timestampParserAcceptsSecondsAndMilliseconds() {
        assertEquals(1_700_000_000_000L, HistoryTime.parseMillis("1700000000"));
        assertEquals(1_700_000_000_000L, HistoryTime.parseMillis("1700000000000"));
        assertEquals(0L, HistoryTime.parseMillis("invalid"));
    }
}
