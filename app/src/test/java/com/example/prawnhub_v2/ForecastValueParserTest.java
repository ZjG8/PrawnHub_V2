package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

import org.junit.Test;

public class ForecastValueParserTest {
    @Test public void nullAndMissingValuesRemainUnavailable() {
        assertNull(ForecastValueParser.parse(null, null));
        assertEquals(19f, ForecastValueParser.parse(null, 19f), 0f);
    }

    @Test public void invalidAndNonFiniteValuesRemainUnavailable() {
        assertNull(ForecastValueParser.parse("not-a-number", null));
        assertNull(ForecastValueParser.parse("NaN", null));
        assertNull(ForecastValueParser.parse(Double.POSITIVE_INFINITY, null));
    }

    @Test public void validNumericValuesAreParsed() {
        assertEquals(28.5f, ForecastValueParser.parse("28.5", null), 0f);
        assertEquals(17f, ForecastValueParser.parse(17L, null), 0f);
    }
}
