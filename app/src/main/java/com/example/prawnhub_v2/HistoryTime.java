package com.example.prawnhub_v2;

import java.text.ParseException;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Timestamp conversion shared by history parsing and row rendering. */
final class HistoryTime {
    private static final long MILLIS_THRESHOLD = 100_000_000_000L;
    private static final String[] FORMATS = {
            "yyyy-MM-dd HH:mm:ss", "MM/dd/yyyy hh:mm:ss a", "MM/dd/yyyy hh:mm a"
    };

    private HistoryTime() { }

    static long parseMillis(String timestamp) {
        if (timestamp == null || timestamp.trim().isEmpty()) return 0L;
        try {
            long value = Long.parseLong(timestamp.trim());
            return Math.abs(value) < MILLIS_THRESHOLD ? value * 1000L : value;
        } catch (NumberFormatException ignored) {
            for (String pattern : FORMATS) {
                try {
                    Date date = new SimpleDateFormat(pattern, Locale.US).parse(timestamp.trim());
                    if (date != null) return date.getTime();
                } catch (ParseException ignoredAgain) { }
            }
            return 0L;
        }
    }
}
