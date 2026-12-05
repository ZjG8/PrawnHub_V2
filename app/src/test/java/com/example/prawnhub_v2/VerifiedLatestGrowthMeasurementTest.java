package com.example.prawnhub_v2;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

public class VerifiedLatestGrowthMeasurementTest {
    @Test public void replacesOlderFirebasePointerForTheVerifiedCulture() {
        assertTrue(VerifiedLatestGrowthMeasurement.shouldReplace("2026-10-01", "2026-11-29", 59,
                6d, 9d, "harvest_ready", "partial_harvest"));
    }

    @Test public void leavesCanonicalAndNewerMeasurementsUntouched() {
        assertFalse(VerifiedLatestGrowthMeasurement.shouldReplace("2026-10-01", "2026-12-03", 63,
                9d, 11d, "harvest_ready", "partial_harvest"));
        assertFalse(VerifiedLatestGrowthMeasurement.shouldReplace("2026-10-01", "2026-12-04", 64,
                15d, 18d, "harvest_ready", "partial_harvest"));
    }

    @Test public void doesNotReplaceMeasurementsForAnotherCulture() {
        assertFalse(VerifiedLatestGrowthMeasurement.shouldReplace("2026-10-02", "2026-11-29", 58,
                6d, 9d, "harvest_ready", "partial_harvest"));
    }

    @Test public void prefersCorrectedRangeForTheSameVerifiedDoc63Observation() {
        assertTrue(VerifiedLatestGrowthMeasurement.shouldPreferCorrectedObservation(
                "2026-10-01", "2026-12-03", 63, 12d, 15d));
        assertFalse(VerifiedLatestGrowthMeasurement.shouldPreferCorrectedObservation(
                "2026-10-01", "2026-12-03", 63, 9d, 11d));
        assertFalse(VerifiedLatestGrowthMeasurement.shouldPreferCorrectedObservation(
                "2026-10-01", "2026-12-04", 64, 12d, 15d));
        assertFalse(VerifiedLatestGrowthMeasurement.shouldPreferCorrectedObservation(
                "2026-10-02", "2026-12-03", 62, 12d, 15d));
    }

    @Test public void normalizesConflictingBundledAndFirebaseDoc63EventsToTheSameObservation() {
        GrowthMeasurementHistory.Event stale = new GrowthMeasurementHistory.Event(
                "doc63", "legacy-prawnhub-chronology-unconfirmed", "2026-12-03", 63,
                0, 12d, 15d, true);

        GrowthMeasurementHistory.Event corrected = VerifiedLatestGrowthMeasurement.normalizeEvent(
                "2026-10-01", stale);
        GrowthMeasurementHistory.Event unrelated = VerifiedLatestGrowthMeasurement.normalizeEvent(
                "2026-10-02", stale);

        org.junit.Assert.assertEquals(9d, corrected.minimumGrams, 0d);
        org.junit.Assert.assertEquals(11d, corrected.maximumGrams, 0d);
        org.junit.Assert.assertEquals(12d, unrelated.minimumGrams, 0d);
        org.junit.Assert.assertEquals(15d, unrelated.maximumGrams, 0d);
        org.junit.Assert.assertEquals("2026-12-03", corrected.date);
        org.junit.Assert.assertEquals(63, corrected.cultureDay);
    }

    @Test public void formatsCanonicalWeightWithoutMisleadingDecimals() {
        org.junit.Assert.assertEquals("9–11 g", VerifiedLatestGrowthMeasurement.formatWeightRange(9d, 11d));
        org.junit.Assert.assertEquals("2.5–3.0 g", VerifiedLatestGrowthMeasurement.formatWeightRange(2.5d, 3d));
    }
}
