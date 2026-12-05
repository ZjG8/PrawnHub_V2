package com.example.prawnhub_v2;

import java.util.Collections;
import java.util.List;

/** Creates one bounded timestamp query for the active History range. */
final class HistoryRangeQuery {
    private static final String STRING_UPPER_SENTINEL = "\uf8ff";

    enum Kind { NUMBER, STRING }

    static final class Window {
        final String child;
        final Kind kind;
        final Object lower;
        final Object upper;

        Window(String child, Kind kind, Object lower, Object upper) {
            this.child = child;
            this.kind = kind;
            this.lower = lower;
            this.upper = upper;
        }
    }

    private HistoryRangeQuery() { }

    static List<Window> forRange(long fromMillis, long toMillis) {
        if (fromMillis < 0L || toMillis <= fromMillis) return Collections.emptyList();
        String lower = HistoryTime.manilaDatePrefix(fromMillis);
        String upper = HistoryTime.manilaDatePrefix(toMillis) + STRING_UPPER_SENTINEL;
        return Collections.singletonList(new Window("timestamp", Kind.STRING, lower, upper));
    }
}
