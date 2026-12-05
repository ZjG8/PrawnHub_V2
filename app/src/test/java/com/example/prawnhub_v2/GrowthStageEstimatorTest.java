package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;
import org.junit.Test;

public class GrowthStageEstimatorTest {
    private static final long DAY = 86_400_000L;
    @Test public void classifiesDocBoundaries() {
        long start = DAY;
        assertEquals("Early Culture", GrowthStageEstimator.estimate(start, start + 14 * DAY, "active").stage);
        assertEquals("Developing Culture", GrowthStageEstimator.estimate(start, start + 15 * DAY, "active").stage);
        assertEquals("Developing Culture", GrowthStageEstimator.estimate(start, start + 30 * DAY, "active").stage);
        assertEquals("Late Culture", GrowthStageEstimator.estimate(start, start + 31 * DAY, "active").stage);
        assertEquals("Late Culture", GrowthStageEstimator.estimate(start, start + 45 * DAY, "active").stage);
        assertEquals("Beyond Experimental Model Range", GrowthStageEstimator.estimate(start, start + 46 * DAY, "active").stage);
    }
    @Test public void rejectsFutureAndInactiveCulture() {
        assertFalse(GrowthStageEstimator.estimate(101 * DAY, 100 * DAY, "active").available);
        assertFalse(GrowthStageEstimator.estimate(1, 2 * DAY, "harvested").available);
    }
}
