package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import org.junit.Test;
import java.util.Collections;

public class SensorForecastModelTest {
    @Test public void readingKeepsTheTimestampAndSensorValues() {
        SensorForecastModel.Reading reading = new SensorForecastModel.Reading(1_700_000_000_000L, 28f, 18f, 12f, 5f);
        assertEquals(1_700_000_000_000L, reading.timestamp);
        assertEquals(28f, reading.temperature, 0f);
        assertEquals(18f, reading.tds, 0f);
    }
}
