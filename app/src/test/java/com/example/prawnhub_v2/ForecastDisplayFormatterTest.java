package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import org.junit.Test;
import java.util.HashMap;
import java.util.Map;

public class ForecastDisplayFormatterTest {
    @Test public void displaysAllDeployableTargetsWhenValid() {
        Map<String, Float> values = new HashMap<>();
        values.put("temperature", 29.4f);
        values.put("tds", 18f);
        values.put("turbidity", 12.3f);

        String display = ForecastDisplayFormatter.format(values);

        assertTrue(display.contains("Temperature 29.4 C"));
        assertTrue(display.contains("TDS 18.0"));
        assertTrue(display.contains("Turbidity 12.3"));
        assertTrue(display.contains("Water level: Prediction unavailable"));
    }

    @Test public void displaysUnavailableStateForMissingTarget() {
        String display = ForecastDisplayFormatter.format(new HashMap<>());
        assertTrue(display.contains("Temperature: Prediction unavailable"));
        assertTrue(display.contains("TDS: Prediction unavailable"));
        assertTrue(display.contains("Turbidity: Prediction unavailable"));
    }
}
