package com.example.prawnhub_v2;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

/** Firebase payload helpers for a single culture lifecycle and its measured ranges. */
final class GrowthCultureRecord {
    private GrowthCultureRecord() { }

    static double toGrams(String value, String unit) {
        try {
            double parsed = Double.parseDouble(value.trim());
            if ("mg".equals(unit)) parsed /= 1000d;
            else if (!"g".equals(unit)) return Double.NaN;
            return Double.isFinite(parsed) ? parsed : Double.NaN;
        } catch (RuntimeException error) {
            return Double.NaN;
        }
    }

    static boolean isValidRange(double minimumGrams, double maximumGrams) {
        return Double.isFinite(minimumGrams) && minimumGrams > 0d
                && Double.isFinite(maximumGrams) && maximumGrams >= minimumGrams;
    }

    static Map<String, Object> create(String cultureId, String startDate, double minimumGrams,
                                      double maximumGrams, String minimumUnit, String maximumUnit,
                                      int sampleCount, String notes, long createdAt) {
        Map<String, Object> initial = measurement(cultureId, 0, startDate, minimumGrams,
                maximumGrams, minimumUnit, maximumUnit, sampleCount, notes, createdAt);
        initial.remove("culture_id");
        initial.remove("created_at");
        Map<String, Object> record = new LinkedHashMap<>();
        record.put("culture_id", cultureId);
        record.put("start_date", startDate);
        record.put("status", "active");
        record.put("created_at", createdAt);
        record.put("initial_measurement", initial);
        record.put("measurements", Collections.emptyMap());
        return record;
    }

    static Map<String, Object> measurement(String cultureId, int doc, String date,
                                           double minimumGrams, double maximumGrams,
                                           String minimumUnit, String maximumUnit,
                                           int sampleCount, String notes, long timestamp) {
        Map<String, Object> value = new LinkedHashMap<>();
        value.put("culture_id", cultureId);
        value.put("doc", doc);
        value.put("measurement_date", date);
        value.put("min_weight_g", minimumGrams);
        value.put("max_weight_g", maximumGrams);
        value.put("min_unit", minimumUnit);
        value.put("max_unit", maximumUnit);
        value.put("created_at", timestamp);
        if (sampleCount > 0) value.put("sample_count", sampleCount);
        if (notes != null && !notes.trim().isEmpty()) value.put("notes", notes.trim());
        return value;
    }
}
