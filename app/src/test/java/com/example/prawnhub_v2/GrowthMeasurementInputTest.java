package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import org.junit.Test;
import java.util.Calendar;
import java.util.TimeZone;

public class GrowthMeasurementInputTest {
    private long date(int year, int month, int day) {
        Calendar value = Calendar.getInstance(TimeZone.getTimeZone("Asia/Manila"));
        value.clear(); value.set(year, month - 1, day); return value.getTimeInMillis();
    }
    @Test public void acceptsKnownDoc63RangeWithoutInventingCount() {
        assertEquals("", GrowthMeasurementInput.validate("63", "2026-12-03", "12", "15", "",
                date(2026,10,1), date(2026,12,3)));
    }
    @Test public void rejectsMismatchedDocAndInvalidRanges() {
        assertEquals("DOC does not match the culture start date and measurement date.", GrowthMeasurementInput.validate("62", "2026-12-03", "12", "15", "", date(2026,10,1), date(2026,12,3)));
        assertEquals("Minimum weight must be greater than zero.", GrowthMeasurementInput.validate("63", "2026-12-03", "0", "15", "", date(2026,10,1), date(2026,12,3)));
        assertEquals("Maximum weight must be at least the minimum weight.", GrowthMeasurementInput.validate("63", "2026-12-03", "15", "12", "", date(2026,10,1), date(2026,12,3)));
    }
    @Test public void rejectsFutureAndPreCultureDatesAndInvalidSampleCounts() {
        assertEquals("Measurement date cannot be after today.", GrowthMeasurementInput.validate("64", "2026-12-04", "12", "15", "", date(2026,10,1), date(2026,12,3)));
        assertEquals("Measurement date cannot be before the culture start date.", GrowthMeasurementInput.validate("0", "2026-09-30", "1", "2", "", date(2026,10,1), date(2026,12,3)));
        assertEquals("Sample count must be a positive whole number, or left blank if unknown.", GrowthMeasurementInput.validate("63", "2026-12-03", "12", "15", "0", date(2026,10,1), date(2026,12,3)));
    }
}
