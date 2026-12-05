package com.example.prawnhub_v2;

import java.text.ParseException;
import java.text.SimpleDateFormat;
import java.time.Instant;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.util.Date;
import java.util.Calendar;
import java.util.Locale;
import java.util.TimeZone;

/** Timestamp conversion shared by History queries, filters, and row rendering. */
final class HistoryTime {
    static final ZoneId MANILA = ZoneId.of("Asia/Manila");
    private static final long MILLIS_THRESHOLD = 100_000_000_000L;
    private static final DateTimeFormatter DISPLAY = DateTimeFormatter.ofPattern("MMM d, uuuu · hh:mm a", Locale.US);
    private static final String[] LOCAL_FORMATS = {
            "yyyy-MM-dd HH:mm:ss", "MM/dd/yyyy hh:mm:ss a", "MM/dd/yyyy hh:mm a"
    };

    private HistoryTime() { }

    static long parseMillis(String timestamp) {
        if (timestamp == null || timestamp.trim().isEmpty()) return 0L;
        String value = timestamp.trim();
        try {
            long numeric = Long.parseLong(value);
            return Math.abs(numeric) < MILLIS_THRESHOLD ? numeric * 1000L : numeric;
        } catch (NumberFormatException ignored) { }

        try {
            return Instant.parse(value).toEpochMilli();
        } catch (DateTimeParseException ignored) { }
        try {
            return java.time.OffsetDateTime.parse(value).toInstant().toEpochMilli();
        } catch (DateTimeParseException ignored) { }

        for (String pattern : LOCAL_FORMATS) {
            try {
                SimpleDateFormat parser = new SimpleDateFormat(pattern, Locale.US);
                parser.setLenient(false);
                parser.setTimeZone(TimeZone.getTimeZone(MANILA));
                Date date = parser.parse(value);
                if (date != null) return date.getTime();
            } catch (ParseException ignored) { }
        }
        return 0L;
    }

    static String format(String timestamp) {
        long millis = parseMillis(timestamp);
        return millis == 0L ? (timestamp == null ? "Unavailable" : timestamp)
                : formatMillis(millis);
    }

    static String formatMillis(long millis) {
        return millis == 0L ? "Unavailable" : DISPLAY.format(Instant.ofEpochMilli(millis).atZone(MANILA));
    }

    static long filterBoundaryMillis(long millis, boolean isStart) {
        LocalDateTime local = LocalDateTime.ofInstant(Instant.ofEpochMilli(millis), MANILA);
        if (isStart) local = local.withHour(0).withMinute(0).withSecond(0).withNano(0);
        else local = local.withHour(23).withMinute(59).withSecond(59).withNano(999_000_000);
        return local.atZone(MANILA).toInstant().toEpochMilli();
    }

    static long pickerDateStartMillis(long pickerSelectionMillis) {
        Calendar utc = Calendar.getInstance(TimeZone.getTimeZone("UTC"));
        utc.setTimeInMillis(pickerSelectionMillis);
        Calendar manila = Calendar.getInstance(TimeZone.getTimeZone(MANILA));
        manila.clear();
        manila.set(utc.get(Calendar.YEAR), utc.get(Calendar.MONTH), utc.get(Calendar.DAY_OF_MONTH), 0, 0, 0);
        return manila.getTimeInMillis();
    }

    static long pickerSelectionMillis(long manilaDateMillis) {
        Calendar local = Calendar.getInstance(TimeZone.getTimeZone(MANILA));
        local.setTimeInMillis(manilaDateMillis);
        Calendar utc = Calendar.getInstance(TimeZone.getTimeZone("UTC"));
        utc.clear();
        utc.set(local.get(Calendar.YEAR), local.get(Calendar.MONTH), local.get(Calendar.DAY_OF_MONTH));
        return utc.getTimeInMillis();
    }

    static String manilaDatePrefix(long millis) {
        SimpleDateFormat formatter = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
        formatter.setTimeZone(TimeZone.getTimeZone(MANILA));
        return formatter.format(new Date(millis));
    }

    static String manilaDatePrefix(long millis, int dayOffset) {
        Calendar local = Calendar.getInstance(TimeZone.getTimeZone(MANILA));
        local.setTimeInMillis(millis);
        local.add(Calendar.DAY_OF_MONTH, dayOffset);
        return manilaDatePrefix(local.getTimeInMillis());
    }

    static double firebaseSeconds(long millis) { return millis / 1000d; }

    static boolean isWithinRange(long timestampMillis, long startMillis, long endMillis) {
        return timestampMillis >= startMillis && timestampMillis <= endMillis;
    }

    static String formatFilter(long millis) {
        SimpleDateFormat formatter = new SimpleDateFormat("MM/dd/yyyy hh:mm a", Locale.US);
        formatter.setTimeZone(TimeZone.getTimeZone(MANILA));
        return formatter.format(new Date(millis));
    }
}
