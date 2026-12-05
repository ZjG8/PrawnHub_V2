package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import java.util.Calendar;
import java.util.TimeZone;
import org.junit.Test;

public class CultureProgressCalculatorTest {
    @Test public void parsesOnlyStrictManilaCalendarDates() {
        long parsed = CultureProgressCalculator.parseStartDate("2026-02-28");
        Calendar value = Calendar.getInstance(TimeZone.getTimeZone("Asia/Manila"));
        value.setTimeInMillis(parsed);
        assertEquals(2026, value.get(Calendar.YEAR));
        assertEquals(Calendar.FEBRUARY, value.get(Calendar.MONTH));
        assertEquals(28, value.get(Calendar.DAY_OF_MONTH));
        assertEquals(0L, CultureProgressCalculator.parseStartDate("2026-02-30"));
        assertEquals(0L, CultureProgressCalculator.parseStartDate("2026-02-28junk"));
    }

    @Test public void docUsesLocalCalendarDayRatherThanElapsedHours() {
        Calendar start = Calendar.getInstance(TimeZone.getTimeZone("Asia/Manila"));
        start.clear();
        start.set(2026, Calendar.MAY, 1, 23, 30);
        Calendar now = (Calendar) start.clone();
        now.set(2026, Calendar.MAY, 2, 0, 10);

        assertEquals(1, CultureProgressCalculator.daysOfCulture(start.getTimeInMillis(), now.getTimeInMillis()));
        assertEquals(-1, CultureProgressCalculator.daysOfCulture(now.getTimeInMillis(), start.getTimeInMillis()));
    }

    @Test public void elapsedDocSupportsLaterCultureDaysWithoutClamping() {
        long start = CultureProgressCalculator.parseStartDate("2026-01-01");
        for (int doc : new int[]{0, 45, 46, 49, 60, 90}) {
            long now = CultureProgressCalculator.parseStartDate(
                    java.time.LocalDate.of(2026, 1, 1).plusDays(doc).toString());
            assertEquals("DOC must remain the actual elapsed calendar-day count", doc,
                    CultureProgressCalculator.daysOfCulture(start, now));
        }
    }

    @Test public void progressClampsAndReportsTargetState() {
        CultureProgressCalculator.Progress progress = CultureProgressCalculator.progress(45, 30);
        assertTrue(progress.available);
        assertEquals(100, progress.percent);
        assertEquals(0, progress.remainingDays);
        assertTrue(progress.targetReached);
        assertFalse(CultureProgressCalculator.progress(10, 0).available);
        assertFalse(CultureProgressCalculator.progress(-1, 30).available);
    }

    @Test public void configuredDurationProgressTracksCultureDaysAndCapsAtTarget() {
        assertEquals(0, CultureProgressCalculator.progress(0, 75).percent);
        assertEquals(33, CultureProgressCalculator.progress(25, 75).percent);
        assertEquals(100, CultureProgressCalculator.progress(75, 75).percent);
        assertEquals(100, CultureProgressCalculator.progress(90, 75).percent);
        assertFalse(CultureProgressCalculator.progress(25, 0).available);
    }

    @Test public void rejectsMissingFractionalAndOutOfRangeTargets() {
        assertEquals(75, CultureProgressCalculator.validTargetDays(75d));
        assertEquals(0, CultureProgressCalculator.validTargetDays(0d));
        assertEquals(0, CultureProgressCalculator.validTargetDays(45.5d));
        assertEquals(0, CultureProgressCalculator.validTargetDays(Double.NaN));
        assertEquals(0, CultureProgressCalculator.validTargetDays(366d));
    }

    @Test public void targetDateAddsConfiguredCalendarDays() {
        long start = CultureProgressCalculator.parseStartDate("2026-12-20");
        Calendar target = Calendar.getInstance(TimeZone.getTimeZone("Asia/Manila"));
        target.setTimeInMillis(CultureProgressCalculator.targetDate(start, 20));
        assertEquals(2027, target.get(Calendar.YEAR));
        assertEquals(Calendar.JANUARY, target.get(Calendar.MONTH));
        assertEquals(9, target.get(Calendar.DAY_OF_MONTH));
        assertEquals(0L, CultureProgressCalculator.targetDate(start, 0));
    }
}
