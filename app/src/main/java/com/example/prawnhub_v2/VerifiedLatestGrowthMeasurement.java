package com.example.prawnhub_v2;

import java.util.HashMap;
import java.util.Map;
import java.util.Locale;

/** User-supplied farm measurement used to supersede older cached latest-measurement pointers. */
final class VerifiedLatestGrowthMeasurement {
    static final String CULTURE_START_DATE = "2026-10-01";
    static final String MEASUREMENT_DATE = "2026-12-03";
    static final int CULTURE_DAY = 63;
    static final double MINIMUM_GRAMS = 9d;
    static final double MAXIMUM_GRAMS = 11d;
    static final String SEMANTICS = "individual_prawn_weight_range";
    static final String STATUS = "harvest_ready";
    static final String CLASSIFICATION = "partial_harvest";

    private VerifiedLatestGrowthMeasurement() { }

    static boolean shouldReplace(String cultureStartDate, String currentDate, int currentDoc,
                                 double minimumGrams, double maximumGrams,
                                 String status, String classification) {
        if (!CULTURE_START_DATE.equals(cultureStartDate)) return false;
        if (isNewer(currentDate, currentDoc)) return false;
        return !isCurrent(currentDate, currentDoc, minimumGrams, maximumGrams, status, classification);
    }

    static boolean isCurrent(String date, int doc, double minimumGrams, double maximumGrams,
                             String status, String classification) {
        return MEASUREMENT_DATE.equals(date) && doc == CULTURE_DAY
                && Double.compare(minimumGrams, MINIMUM_GRAMS) == 0
                && Double.compare(maximumGrams, MAXIMUM_GRAMS) == 0
                && STATUS.equalsIgnoreCase(status)
                && CLASSIFICATION.equalsIgnoreCase(classification);
    }

    static boolean isNewer(String date, int doc) {
        return doc > CULTURE_DAY || (date != null && date.compareTo(MEASUREMENT_DATE) > 0);
    }

    static boolean shouldPreferCorrectedObservation(String cultureStartDate, String candidateDate,
                                                    int candidateDoc, double candidateMinimum,
                                                    double candidateMaximum) {
        return CULTURE_START_DATE.equals(cultureStartDate)
                && MEASUREMENT_DATE.equals(candidateDate)
                && candidateDoc == CULTURE_DAY
                && (Double.compare(candidateMinimum, MINIMUM_GRAMS) != 0
                || Double.compare(candidateMaximum, MAXIMUM_GRAMS) != 0);
    }

    static GrowthMeasurementHistory.Event normalizeEvent(String cultureStartDate,
                                                         GrowthMeasurementHistory.Event event) {
        if (event == null || !CULTURE_START_DATE.equals(cultureStartDate)
                || !MEASUREMENT_DATE.equals(event.date) || event.cultureDay != CULTURE_DAY) {
            return event;
        }
        return new GrowthMeasurementHistory.Event(event.samplingEventId, event.cultureId, event.date,
                event.cultureDay, event.sampleSize, MINIMUM_GRAMS, MAXIMUM_GRAMS,
                event.legacyChronology);
    }

    static String formatWeightRange(double minimumGrams, double maximumGrams) {
        if (!Double.isFinite(minimumGrams) || !Double.isFinite(maximumGrams)
                || minimumGrams < 0d || minimumGrams > maximumGrams) return "Weight unavailable";
        if (maximumGrams < 0.5d) {
            return String.format(Locale.US, "%.0f–%.0f mg", minimumGrams * 1000d, maximumGrams * 1000d);
        }
        if (minimumGrams == Math.rint(minimumGrams) && maximumGrams == Math.rint(maximumGrams)) {
            return String.format(Locale.US, "%.0f–%.0f g", minimumGrams, maximumGrams);
        }
        return String.format(Locale.US, "%.1f–%.1f g", minimumGrams, maximumGrams);
    }

    static Map<String, Object> toFirebaseValue(long timestamp) {
        Map<String, Object> value = new HashMap<>();
        value.put("minimum_grams", MINIMUM_GRAMS);
        value.put("maximum_grams", MAXIMUM_GRAMS);
        value.put("measurement_date", MEASUREMENT_DATE);
        value.put("culture_day", CULTURE_DAY);
        value.put("timestamp", timestamp);
        value.put("semantics", SEMANTICS);
        value.put("status", STATUS);
        value.put("classification", CLASSIFICATION);
        return value;
    }
}
