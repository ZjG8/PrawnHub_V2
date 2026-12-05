package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class MeasuredWeightProgressTest {
    @Test public void convertsLatestMeasuredRangeToRoundedReferencePercentAndBarFill() {
        MeasuredWeightProgress.Result result = MeasuredWeightProgress.calculate(2.5d, 3.0d);

        assertTrue(result.available);
        assertEquals(13, result.minimumPercent);
        assertEquals(15, result.maximumPercent);
        assertEquals(14, result.visualPercent);
    }

    @Test public void rejectsInvalidRangesAndCapsVisualFillAtOneHundred() {
        assertFalse(MeasuredWeightProgress.calculate(Double.NaN, 3d).available);
        assertFalse(MeasuredWeightProgress.calculate(4d, 3d).available);
        assertEquals(100, MeasuredWeightProgress.calculate(20d, 24d).visualPercent);
    }
}
