package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.security.MessageDigest;
import java.util.List;
import java.util.Locale;

import org.junit.Test;

public class GrowthMeasurementHistoryTest {
    @Test public void canonicalLegacyDatasetRendersAllSevenRangesAndNeverCallsThemMeans() throws Exception {
        byte[] bytes = Files.readAllBytes(Paths.get("..", "tools", "data", "prawnhub_ml_training_dataset.csv"));
        assertEquals(GrowthMeasurementHistory.TRUSTED_LEGACY_DATASET_SHA256, sha256(bytes));
        List<GrowthMeasurementHistory.Event> events = GrowthMeasurementHistory.parseLegacy(
                new String(bytes, StandardCharsets.UTF_8));

        assertEquals(7, events.size());
        assertEquals(0, events.get(0).cultureDay);
        assertEquals(37, events.get(5).cultureDay);
        assertEquals(45, events.get(6).cultureDay);
        assertEquals(5, events.get(0).sampleSize);
        assertTrue(events.get(0).legacyChronology);
        String rendered = GrowthMeasurementHistory.formatEvents(events);
        String[] expectedRows = {
                "DOC 0 · 2026-10-01 · n=5 · 0.7–1 mg",
                "DOC 7 · 2026-10-08 · n=5 · 10–15 mg",
                "DOC 14 · 2026-10-15 · n=5 · 80–250 mg",
                "DOC 21 · 2026-10-22 · n=5 · 0.6–0.8 g",
                "DOC 30 · 2026-10-31 · n=5 · 0.8–1 g",
                "DOC 37 · 2026-11-07 · n=5 · 1.2–1.5 g",
                "DOC 45 · 2026-11-15 · n=5 · 2.5–3 g",
        };
        for (String expected : expectedRows) assertTrue("Missing observed range: " + expected, rendered.contains(expected));
        assertTrue(rendered.contains("not means, confidence intervals, or individual records"));
        assertFalse(rendered.toLowerCase(Locale.US).contains("mean weight"));
        assertEquals("2.5–3 g", GrowthMeasurementHistory.formatRange(events.get(6)));
        assertEquals("2.75 g", GrowthMeasurementHistory.formatMidpoint(events.get(6)));
    }

    @Test public void verifiedRowsRequireExplicitCultureDateDocAndRangeSemantics() throws Exception {
        String header = "sampling_event_id,culture_id,culture_start_date_ph,sampling_date_ph,culture_day,sample_size_prawns,min_weight_g,max_weight_g,mean_weight_g,weight_target_semantics,weight_target_provenance,source_reference,verified_by\n";
        String valid = "event_001,cycle_001,2026-10-01,2026-10-08,7,4,0.1,0.2,,sample_range_endpoints,farm_manual_scale,record-1,operator_b\n";
        assertEquals(1, GrowthMeasurementHistory.parseVerified(header + valid).size());
        assertRejected(header + valid.replace(",7,4,", ",6,4,"));
        assertRejected(header + valid.replace(",sample_range_endpoints,", ",future_sensor_estimate,"));
        assertRejected(header + valid.replace(",0.1,0.2,", ",0.2,0.1,"));
        assertRejected(header + valid.replace(",,sample_range_endpoints,", ",0.15,sample_range_endpoints,"));
    }

    @Test public void generatedAndroidAssetsStayByteIdenticalToCanonicalDatasetsAndContract() throws Exception {
        for (String name : new String[]{"prawnhub_ml_training_dataset.csv",
                "prawnhub_verified_growth_dataset_v1.csv", "farm_harvest_outcome_ledger_v1.csv",
                "prawnhub_harvest_research_contract_v1.json"}) {
            byte[] source = Files.readAllBytes(Paths.get("..", "tools", "data", name));
            byte[] packaged = Files.readAllBytes(Paths.get("build", "generated", "growth-history-assets", "ml", name));
            assertTrue("Generated asset differs from canonical file: " + name,
                    MessageDigest.isEqual(source, packaged));
        }
    }

    @Test public void versionedBundleChecksBothDatasetFingerprintsAndKeepsHarvestUnavailable() throws Exception {
        byte[] legacy = Files.readAllBytes(Paths.get("..", "tools", "data", "prawnhub_ml_training_dataset.csv"));
        byte[] growth = Files.readAllBytes(Paths.get("..", "tools", "data", "prawnhub_verified_growth_dataset_v1.csv"));
        byte[] harvest = Files.readAllBytes(Paths.get("..", "tools", "data", "farm_harvest_outcome_ledger_v1.csv"));
        byte[] contract = Files.readAllBytes(Paths.get("..", "tools", "data", "prawnhub_harvest_research_contract_v1.json"));

        GrowthMeasurementHistory history = GrowthMeasurementHistory.fromVerifiedBundle(legacy, growth, harvest, contract);
        assertEquals(10, history.events.size());
        assertEquals(52, history.events.get(7).cultureDay);
        assertEquals(59, history.events.get(8).cultureDay);
        assertEquals(63, history.events.get(9).cultureDay);
        assertEquals(0, history.events.get(9).sampleSize);
        assertEquals("12–15 g", GrowthMeasurementHistory.formatRange(history.events.get(9)));
        assertEquals("4.5 g", GrowthMeasurementHistory.formatMidpoint(history.events.get(7)));
        assertEquals("7.5 g", GrowthMeasurementHistory.formatMidpoint(history.events.get(8)));
        assertEquals(1, history.legacyChronologyCount);
        assertEquals(0, history.confirmedIndependentCultureCount);
        assertEquals(0, history.verifiedHarvestOutcomeCount);
        assertTrue(history.summary.contains("1 legacy chronology (culture ID unconfirmed), 0 confirmed independent culture IDs"));
        assertTrue(history.formatHistory().contains("range midpoint 4.5 g (derived, not an individual measurement)"));
        assertTrue(history.harvestUnavailableReason.contains("no actual verified harvest outcomes"));

        byte[] tamperedGrowth = growth.clone();
        tamperedGrowth[0] ^= 1;
        assertBundleRejected(legacy, tamperedGrowth, harvest, contract, "fingerprint mismatch");
        byte[] tamperedHarvest = harvest.clone();
        tamperedHarvest[0] ^= 1;
        assertBundleRejected(legacy, growth, tamperedHarvest, contract, "fingerprint mismatch");
    }

    private static void assertBundleRejected(byte[] legacy, byte[] growth, byte[] harvest,
                                             byte[] contract, String expectedMessage) throws Exception {
        try {
            GrowthMeasurementHistory.fromVerifiedBundle(legacy, growth, harvest, contract);
            fail("Expected source fingerprint mismatch to fail closed.");
        } catch (IOException expected) {
            assertTrue(expected.getMessage().contains(expectedMessage));
        }
    }

    private static void assertRejected(String csv) throws Exception {
        try {
            GrowthMeasurementHistory.parseVerified(csv);
            fail("Expected invalid measurement event to be rejected.");
        } catch (IOException expected) {
            assertTrue(expected.getMessage() != null);
        }
    }

    private static String sha256(byte[] bytes) throws Exception {
        byte[] value = MessageDigest.getInstance("SHA-256").digest(bytes);
        StringBuilder result = new StringBuilder();
        for (byte item : value) result.append(String.format(Locale.ROOT, "%02x", item & 0xff));
        return result.toString();
    }
}
