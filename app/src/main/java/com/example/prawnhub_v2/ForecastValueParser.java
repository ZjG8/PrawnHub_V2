package com.example.prawnhub_v2;

/** Converts Firebase scalar values to usable forecast values without fabricating data. */
final class ForecastValueParser {
    private ForecastValueParser() { }

    static Float parse(Object value, Float fallback) {
        if (value == null) return fallback;

        final float parsed;
        if (value instanceof Number) {
            parsed = ((Number) value).floatValue();
        } else {
            try {
                parsed = Float.parseFloat(String.valueOf(value).trim());
            } catch (NumberFormatException ignored) {
                return fallback;
            }
        }
        return Float.isFinite(parsed) ? Float.valueOf(parsed) : fallback;
    }
}
