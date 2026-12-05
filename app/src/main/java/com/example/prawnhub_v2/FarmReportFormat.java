package com.example.prawnhub_v2;

import java.time.Instant;
import java.time.format.DateTimeFormatter;
import java.util.Locale;

/** Pure formatting helpers used by farm report exports. */
final class FarmReportFormat {
    private FarmReportFormat() { }

    static String timestamp(long epochMillis) {
        return DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm", Locale.US)
                .withZone(HistoryTime.MANILA).format(Instant.ofEpochMilli(epochMillis));
    }

    static String numericCell(Float value) {
        return value == null ? "" : String.format(Locale.US, "%.4f", value);
    }

    static String escapeXml(String value) {
        return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                .replace("\"", "&quot;").replace("'", "&apos;");
    }
}
