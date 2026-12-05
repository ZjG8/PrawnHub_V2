package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;
import java.util.Map;
import org.junit.Test;

public class GrowthCultureRecordTest {
    @Test public void createsDocZeroCultureWithIndependentUnitsAndNormalizedGrams() {
        Map<String, Object> record = GrowthCultureRecord.create("culture-unique", "2026-12-04", 0.8d, 1.2d,
                "mg", "g", 9, "initial sample", 1000L);
        assertEquals("culture-unique", record.get("culture_id"));
        assertEquals("active", record.get("status"));
        Map<?, ?> initial = (Map<?, ?>) record.get("initial_measurement");
        assertEquals(0, initial.get("doc"));
        assertEquals(0.8d, (Double) initial.get("min_weight_g"), 0d);
        assertEquals(1.2d, (Double) initial.get("max_weight_g"), 0d);
        assertEquals("mg", initial.get("min_unit"));
        assertEquals("g", initial.get("max_unit"));
        assertEquals(9, initial.get("sample_count"));
        assertEquals("initial sample", initial.get("notes"));
        assertTrue(((Map<?, ?>) record.get("measurements")).isEmpty());
    }

    @Test public void omitsOptionalInitialMeasurementFieldsWhenAbsent() {
        Map<String, Object> record = GrowthCultureRecord.create("culture-2", "2026-12-04", 0.8d, 1.2d,
                "mg", "g", 0, "", 1000L);
        Map<?, ?> initial = (Map<?, ?>) record.get("initial_measurement");
        assertFalse(initial.containsKey("sample_count"));
        assertFalse(initial.containsKey("notes"));
    }

    @Test public void associatesFutureMeasurementWithCultureAndKeepsUnits() {
        Map<String, Object> measurement = GrowthCultureRecord.measurement("culture-unique", 4,
                "2026-12-08", 0.9d, 1.3d, "mg", "g", 0, "", 2000L);
        assertEquals("culture-unique", measurement.get("culture_id"));
        assertEquals(4, measurement.get("doc"));
        assertEquals("mg", measurement.get("min_unit"));
        assertEquals("g", measurement.get("max_unit"));
        assertFalse(measurement.containsKey("sample_count"));
        assertFalse(measurement.containsKey("notes"));
    }

    @Test public void convertsMixedUnitsBeforeComparingWeightEndpoints() {
        double minimum = GrowthCultureRecord.toGrams("800", "mg");
        double maximum = GrowthCultureRecord.toGrams("1.2", "g");
        assertEquals(0.8d, minimum, 0d);
        assertEquals(1.2d, maximum, 0d);
        assertTrue(GrowthCultureRecord.isValidRange(minimum, maximum));
        assertFalse(GrowthCultureRecord.isValidRange(GrowthCultureRecord.toGrams("1.5", "g"),
                GrowthCultureRecord.toGrams("800", "mg")));
        assertFalse(GrowthCultureRecord.isValidRange(GrowthCultureRecord.toGrams("500", "mg"),
                GrowthCultureRecord.toGrams("0.4", "g")));
    }
}
