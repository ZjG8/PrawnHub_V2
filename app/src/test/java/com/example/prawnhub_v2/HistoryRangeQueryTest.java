package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import java.time.Instant;
import java.util.List;
import org.junit.Test;

public class HistoryRangeQueryTest {
    @Test public void createsOnlyBoundedSequentialWindowsOnTimestampField() {
        long from = Instant.parse("2026-11-19T16:00:00Z").toEpochMilli();
        long to = Instant.parse("2026-11-20T15:59:59.999Z").toEpochMilli();

        List<HistoryRangeQuery.Window> windows = HistoryRangeQuery.forRange(from, to);

        assertEquals(1, windows.size());
        assertWindow(windows.get(0), "timestamp", HistoryRangeQuery.Kind.STRING,
                "2026-11-20", "2026-11-20\uf8ff");
    }

    @Test public void rejectsInvertedOrEmptyRanges() {
        assertTrue(HistoryRangeQuery.forRange(10, 9).isEmpty());
        assertTrue(HistoryRangeQuery.forRange(10, 10).isEmpty());
    }

    @Test public void rangeSpanningMonthsStillUsesOneStringWindow() {
        long from = Instant.parse("2026-11-30T16:00:00Z").toEpochMilli();
        long to = Instant.parse("2027-01-01T15:59:59.999Z").toEpochMilli();

        List<HistoryRangeQuery.Window> windows = HistoryRangeQuery.forRange(from, to);

        assertEquals(1, windows.size());
        assertEquals("2026-12-01", windows.get(0).lower);
        assertEquals("2027-01-01\uf8ff", windows.get(0).upper);
    }

    private static void assertWindow(HistoryRangeQuery.Window actual, String child,
            HistoryRangeQuery.Kind kind, Object lower, Object upper) {
        assertEquals(child, actual.child);
        assertEquals(kind, actual.kind);
        assertEquals(lower, actual.lower);
        assertEquals(upper, actual.upper);
    }
}
