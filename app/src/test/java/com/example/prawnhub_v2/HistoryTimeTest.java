package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import java.time.Instant;
import org.junit.Test;

public class HistoryTimeTest {
    @Test public void parsesUnixSecondsAndMillisecondsToSameInstant() {
        long expected = 1_700_000_000_000L;
        assertEquals(expected, HistoryTime.parseMillis("1700000000"));
        assertEquals(expected, HistoryTime.parseMillis("1700000000000"));
    }

    @Test public void preservesNumericEpochInsteadOfApplyingSpeculativeLegacyOffset() {
        long expected = Instant.parse("2026-11-20T00:44:16Z").toEpochMilli();
        assertEquals(expected, HistoryTime.parseMillis("1795135456"));
    }

    @Test public void parsesLegacyLocalStringAsManilaWithoutExtraOffset() {
        long expected = Instant.parse("2026-11-19T12:30:00Z").toEpochMilli();
        assertEquals(expected, HistoryTime.parseMillis("2026-11-19 20:30:00"));
        assertEquals("Nov 19, 2026 · 08:30 PM", HistoryTime.format("2026-11-19 20:30:00"));
    }

    @Test public void parsesExplicitUtcAndOffsetTimestamps() {
        long expected = Instant.parse("2026-11-19T12:30:00Z").toEpochMilli();
        assertEquals(expected, HistoryTime.parseMillis("2026-11-19T12:30:00Z"));
        assertEquals(expected, HistoryTime.parseMillis("2026-11-19T20:30:00+08:00"));
    }

    @Test public void formatsNewUnixTimestampInManilaWithoutApplyingAnotherOffset() {
        String firebaseUnixSeconds = String.valueOf(Instant.parse("2026-11-19T18:03:00Z").getEpochSecond());
        assertTrue(HistoryTime.format(firebaseUnixSeconds).startsWith("Nov 20, 2026"));
        assertTrue(HistoryTime.format(firebaseUnixSeconds).endsWith("02:03 AM"));
    }

    @Test public void dateRangeAcrossManilaMidnightUsesAdjacentLocalDates() {
        long firstDay = Instant.parse("2026-11-19T12:00:00Z").toEpochMilli();
        long secondDay = Instant.parse("2026-11-20T12:00:00Z").toEpochMilli();
        long from = HistoryTime.filterBoundaryMillis(firstDay, true);
        long to = HistoryTime.filterBoundaryMillis(secondDay, false);

        assertEquals(Instant.parse("2026-11-18T16:00:00Z").toEpochMilli(), from);
        assertEquals(Instant.parse("2026-11-20T15:59:59.999Z").toEpochMilli(), to);
        assertTrue(HistoryTime.format("1795104000").startsWith("Nov 20, 2026"));
        assertTrue(HistoryTime.format("1795104000").endsWith("12:00 AM"));
    }

    @Test public void exactDateTimeRangeUsesInclusiveMillisecondBoundariesAndManilaAmPm() {
        long start = Instant.parse("2026-11-09T06:51:00Z").toEpochMilli();
        long end = Instant.parse("2026-11-19T18:51:59.999Z").toEpochMilli();

        assertEquals("11/09/2026 02:51 PM", HistoryTime.formatFilter(start));
        assertEquals("11/20/2026 02:51 AM", HistoryTime.formatFilter(end));
        assertEquals(Instant.parse("2026-11-09T14:51:00+08:00").toEpochMilli(), start);
        assertEquals(Instant.parse("2026-11-20T02:51:59.999+08:00").toEpochMilli(), end);
        assertFalse(HistoryTime.isWithinRange(start - 1, start, end));
        assertTrue(HistoryTime.isWithinRange(start, start, end));
        assertTrue(HistoryTime.isWithinRange(start + 1, start, end));
        assertTrue(HistoryTime.isWithinRange(end, start, end));
        assertFalse(HistoryTime.isWithinRange(end + 1, start, end));
    }

    @Test public void dateBoundariesCoverOneManilaCalendarDayAcrossUtcMidnight() {
        long pickerDate = Instant.parse("2026-11-20T00:00:00Z").toEpochMilli();
        assertEquals(Instant.parse("2026-11-19T16:00:00Z").toEpochMilli(),
                HistoryTime.pickerDateStartMillis(pickerDate));
        assertEquals(Instant.parse("2026-11-20T00:00:00Z").toEpochMilli(),
                HistoryTime.pickerSelectionMillis(HistoryTime.pickerDateStartMillis(pickerDate)));
        assertEquals(Instant.parse("2026-11-20T15:59:59.999Z").toEpochMilli(),
                HistoryTime.filterBoundaryMillis(HistoryTime.pickerDateStartMillis(pickerDate), false));
    }

    @Test public void queryDatePrefixUsesManilaDate() {
        long instant = Instant.parse("2026-11-19T16:30:00Z").toEpochMilli();
        assertEquals("2026-11-20", HistoryTime.manilaDatePrefix(instant));
    }
}
