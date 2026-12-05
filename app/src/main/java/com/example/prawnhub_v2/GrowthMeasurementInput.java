package com.example.prawnhub_v2;

import java.util.TimeZone;

/** Validation and serialization for farm-entered sample range measurements. */
final class GrowthMeasurementInput {
    private GrowthMeasurementInput() { }

    static String validate(String docText, String date, String minimumText, String maximumText,
                           String sampleCountText, long cultureStartMillis, long todayMillis) {
        int doc;
        try { doc = Integer.parseInt(docText.trim()); }
        catch (RuntimeException error) { return "DOC must be a non-negative whole number."; }
        if (doc < 0) return "DOC must be a non-negative whole number.";
        long sampled = parseDate(date);
        if (sampled < 0L) return "Enter a valid measurement date.";
        if (cultureStartMillis <= 0L || sampled < localMidnight(cultureStartMillis)) return "Measurement date cannot be before the culture start date.";
        if (sampled > localMidnight(todayMillis)) return "Measurement date cannot be after today.";
        if (CultureProgressCalculator.daysOfCulture(localMidnight(cultureStartMillis), sampled) != doc) return "DOC does not match the culture start date and measurement date.";
        double minimum = parsePositive(minimumText);
        double maximum = parsePositive(maximumText);
        if (!Double.isFinite(minimum) || minimum <= 0d) return "Minimum weight must be greater than zero.";
        if (!Double.isFinite(maximum) || maximum < minimum) return "Maximum weight must be at least the minimum weight.";
        if (sampleCountText != null && !sampleCountText.trim().isEmpty()) {
            try { if (Integer.parseInt(sampleCountText.trim()) < 1) return "Sample count must be a positive whole number, or left blank if unknown."; }
            catch (NumberFormatException error) { return "Sample count must be a positive whole number, or left blank if unknown."; }
        }
        return "";
    }

    static long parseDate(String value) {
        if (value == null) return -1L;
        String trimmed = value.trim();
        long parsed = CultureProgressCalculator.parseStartDate(trimmed);
        return parsed > 0L ? parsed : -1L;
    }

    private static long localMidnight(long millis) { java.util.Calendar calendar=java.util.Calendar.getInstance(TimeZone.getTimeZone("Asia/Manila"));calendar.setTimeInMillis(millis);calendar.set(java.util.Calendar.HOUR_OF_DAY,0);calendar.set(java.util.Calendar.MINUTE,0);calendar.set(java.util.Calendar.SECOND,0);calendar.set(java.util.Calendar.MILLISECOND,0);return calendar.getTimeInMillis(); }
    private static double parsePositive(String value) {
        try { double parsed = Double.parseDouble(value.trim()); return Double.isFinite(parsed) ? parsed : Double.NaN; }
        catch (RuntimeException error) { return Double.NaN; }
    }
}
