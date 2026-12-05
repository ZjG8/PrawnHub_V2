package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;

import java.util.Arrays;
import java.util.Collections;
import java.util.List;

import org.junit.Test;

public class ArchivedCultureHistoryTest {
    @Test public void combinesMatchingCultureAndLegacyHarvestWithoutDuplicate() {
        ArchivedCultureHistory culture = new ArchivedCultureHistory("culture-id", "2026-10-01",
                1796267199991L, Collections.emptyList());
        ArchivedCultureHistory legacy = new ArchivedCultureHistory("legacy-key", "2026-10-01",
                1796267199991L, Collections.emptyList());

        List<ArchivedCultureHistory> combined = ArchivedCultureHistory.combine(
                Collections.singletonList(culture), Collections.singletonList(legacy));

        assertEquals(1, combined.size());
        assertEquals("culture-id", combined.get(0).id);
    }

    @Test public void doesNotMergeSameStartDateWithDifferentHarvestTimestamp() {
        ArchivedCultureHistory first = new ArchivedCultureHistory("first", "2026-10-01",
                1796267199991L, Collections.emptyList());
        ArchivedCultureHistory second = new ArchivedCultureHistory("second", "2026-10-01",
                1796353599991L, Collections.emptyList());

        assertEquals(2, ArchivedCultureHistory.combine(Arrays.asList(first), Arrays.asList(second)).size());
    }

    @Test public void computesDurationFromVerifiedDatesAndRejectsInconsistentOrder() {
        long start = CultureProgressCalculator.parseStartDate("2026-10-01");
        long harvest = CultureProgressCalculator.parseStartDate("2026-12-03");
        ArchivedCultureHistory culture = new ArchivedCultureHistory("legacy", "2026-10-01",
                1796267199991L, Collections.emptyList());

        assertEquals(63, culture.verifiedDurationDays(start, harvest));
        assertEquals(-1, culture.verifiedDurationDays(harvest, start));
        assertFalse(culture.representsSameHarvest(null));
    }
}
