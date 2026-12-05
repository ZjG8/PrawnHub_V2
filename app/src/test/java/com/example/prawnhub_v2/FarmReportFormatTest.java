package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import org.junit.Test;

public class FarmReportFormatTest {
    @Test public void formatsEpochAsPhilippineWallTimeWithoutDoubleOffset() {
        assertEquals("2026-11-20 00:00", FarmReportFormat.timestamp(1_795_104_000_000L));
    }

    @Test public void formatsNumericCellsAndMissingValues() {
        assertEquals("28.1250", FarmReportFormat.numericCell(28.125f));
        assertEquals("", FarmReportFormat.numericCell(null));
    }

    @Test public void escapesXmlMarkupAndQuotes() {
        assertEquals("A&amp;B &lt;farm&gt; &quot;x&quot; &apos;y&apos;", FarmReportFormat.escapeXml("A&B <farm> \"x\" 'y'"));
    }
}
