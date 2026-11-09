package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;
import org.junit.Test;

public class GrowthStageEstimatorTest {
    private static final long DAY = 86_400_000L;
    @Test public void classifiesDocBoundaries() {
        long start = DAY;
        assertEquals("Nursery / Early Development", GrowthStageEstimator.estimate(start, start + 30 * DAY, "active").stage);
        assertEquals("Juvenile / Early Grow-out", GrowthStageEstimator.estimate(start, start + 31 * DAY, "active").stage);
        assertEquals("Grow-out / Subadult", GrowthStageEstimator.estimate(start, start + 61 * DAY, "active").stage);
        assertEquals("Harvest Evaluation", GrowthStageEstimator.estimate(start, start + 91 * DAY, "active").stage);
    }
    @Test public void rejectsFutureAndInactiveCulture() {
        assertFalse(GrowthStageEstimator.estimate(101 * DAY, 100 * DAY, "active").available);
        assertFalse(GrowthStageEstimator.estimate(1, 2 * DAY, "harvested").available);
    }
}
