package com.example.prawnhub_v2;

import java.util.Locale;
import java.util.Map;

/** Presentation-only formatter that explicitly distinguishes unavailable model targets. */
final class ForecastDisplayFormatter {
    private ForecastDisplayFormatter() { }

    static String format(Map<String, Float> values) {
        return "Predicted one hour ahead: "
                + target("Temperature", values.get("temperature"), " C") + " | "
                + target("TDS", values.get("tds"), "") + " | "
                + target("Turbidity", values.get("turbidity"), "") + " | "
                + "Water level: Prediction unavailable (model did not beat the persistence baseline)";
    }

    private static String target(String label, Float value, String unit) {
        if (value == null || !Float.isFinite(value)) return label + ": Prediction unavailable";
        return String.format(Locale.US, "%s %.1f%s", label, value, unit);
    }
}
