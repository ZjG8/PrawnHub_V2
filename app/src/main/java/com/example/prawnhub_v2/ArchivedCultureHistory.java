package com.example.prawnhub_v2;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Read-only, normalized culture archive entry used by Growth Activity history. */
final class ArchivedCultureHistory {
    final String id;
    final String startDate;
    final long harvestedAt;
    final List<GrowthMeasurementHistory.Event> events;

    ArchivedCultureHistory(String id, String startDate, long harvestedAt,
                           List<GrowthMeasurementHistory.Event> events) {
        this.id = id == null ? "" : id;
        this.startDate = startDate == null ? "" : startDate;
        this.harvestedAt = harvestedAt;
        this.events = Collections.unmodifiableList(new ArrayList<>(events == null
                ? Collections.emptyList() : events));
    }

    boolean representsSameHarvest(ArchivedCultureHistory other) {
        if (other == null) return false;
        if (!id.isEmpty() && id.equals(other.id)) return true;
        return harvestedAt > 0L && harvestedAt == other.harvestedAt
                && !startDate.isEmpty() && startDate.equals(other.startDate);
    }

    int verifiedDurationDays(long startMillis, long normalizedHarvestMillis) {
        if (startMillis <= 0L || normalizedHarvestMillis < startMillis) return -1;
        return CultureProgressCalculator.daysOfCulture(startMillis, normalizedHarvestMillis);
    }

    static List<ArchivedCultureHistory> combine(List<ArchivedCultureHistory> culturePath,
                                                 List<ArchivedCultureHistory> completedPath) {
        List<ArchivedCultureHistory> combined = new ArrayList<>();
        if (culturePath != null) combined.addAll(culturePath);
        if (completedPath != null) {
            for (ArchivedCultureHistory legacy : completedPath) {
                int duplicate = -1;
                for (int i = 0; i < combined.size(); i++) {
                    if (combined.get(i).representsSameHarvest(legacy)) {
                        duplicate = i;
                        break;
                    }
                }
                if (duplicate < 0) combined.add(legacy);
            }
        }
        combined.sort((left, right) -> Long.compare(right.harvestedAt, left.harvestedAt));
        return Collections.unmodifiableList(combined);
    }
}
