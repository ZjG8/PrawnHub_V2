package com.example.prawnhub_v2;

import java.text.ParsePosition;
import java.text.SimpleDateFormat;
import java.util.Calendar;
import java.util.GregorianCalendar;
import java.util.Locale;
import java.util.TimeZone;

/** Culture-duration calculations use Philippine calendar days and never infer biological growth. */
public final class CultureProgressCalculator {
    private static final long DAY_MILLIS = 86_400_000L;
    private static final TimeZone MANILA = TimeZone.getTimeZone("Asia/Manila");

    private CultureProgressCalculator() { }

    public static long parseStartDate(String value) {
        if (value == null || value.isEmpty()) return 0L;
        SimpleDateFormat format = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
        format.setLenient(false);
        format.setTimeZone(MANILA);
        ParsePosition position = new ParsePosition(0);
        java.util.Date parsed = format.parse(value, position);
        if (parsed == null || position.getIndex() != value.length()
                || !value.equals(format.format(parsed))) return 0L;
        return parsed.getTime();
    }

    /** Returns local calendar-day difference, or -1 for invalid/future/inconsistent dates. */
    public static int daysOfCulture(long startMillis, long nowMillis) {
        if (startMillis <= 0L || nowMillis <= 0L) return -1;
        long startDay = manilaCalendarDay(startMillis);
        long currentDay = manilaCalendarDay(nowMillis);
        if (startDay > currentDay) return -1;
        long days = currentDay - startDay;
        return days > Integer.MAX_VALUE ? -1 : (int) days;
    }

    public static Progress progress(int doc, int targetDays) {
        if (doc < 0 || targetDays <= 0 || targetDays > 365) return Progress.unavailable();
        int percent = (int) Math.round(doc * 100d / targetDays);
        return new Progress(true, Math.min(100, Math.max(0, percent)),
                Math.max(0, targetDays - doc), doc >= targetDays);
    }

    public static int validTargetDays(double value) {
        return Double.isFinite(value) && value == Math.rint(value) && value >= 1d && value <= 365d
                ? (int) value : 0;
    }

    /** Returns 0 when no valid start date or target duration is supplied. */
    public static long targetDate(long startMillis, int targetDays) {
        if (startMillis <= 0L || targetDays <= 0 || targetDays > 365) return 0L;
        Calendar date = new GregorianCalendar(MANILA, Locale.US);
        date.setTimeInMillis(startMillis);
        date.add(Calendar.DAY_OF_YEAR, targetDays);
        return date.getTimeInMillis();
    }

    private static long manilaCalendarDay(long millis) {
        Calendar local = new GregorianCalendar(MANILA, Locale.US);
        local.setTimeInMillis(millis);
        Calendar utcDate = new GregorianCalendar(TimeZone.getTimeZone("UTC"), Locale.US);
        utcDate.clear();
        utcDate.set(local.get(Calendar.YEAR), local.get(Calendar.MONTH), local.get(Calendar.DAY_OF_MONTH));
        return utcDate.getTimeInMillis() / DAY_MILLIS;
    }

    public static final class Progress {
        public final boolean available;
        public final int percent;
        public final int remainingDays;
        public final boolean targetReached;

        private Progress(boolean available, int percent, int remainingDays, boolean targetReached) {
            this.available = available;
            this.percent = percent;
            this.remainingDays = remainingDays;
            this.targetReached = targetReached;
        }

        private static Progress unavailable() { return new Progress(false, 0, 0, false); }
    }
}
