package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;
import static org.junit.Assert.fail;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Collections;

import org.junit.Test;

public class VerifiedEndpointRangeModelTest {
    private static final Path ASSETS = Paths.get("src", "main", "assets", "ml");
    private static final double TOLERANCE_GRAMS = 1e-9;
    private static final int[] DOCS = {0, 1, 7, 14, 21, 30, 37, 45};
    private static final double[][] PYTHON_EXPECTED = {
            {0.002576044400324557, 0.004035119322486828},
            {0.002576044400324557, 0.004035119322486828},
            {0.007267166467175255, 0.011601976268580321},
            {0.056677511300820396, 0.13316434344418487},
            {0.3401909840689894, 0.5623378750438546},
            {0.757342426259698, 0.9720183990339251},
            {0.8422678415748739, 1.0703718542726948},
            {1.0094953319081668, 1.2828880991986913}
    };

    @Test
    public void exportedForestMatchesPythonPredictionsAtFixedDocs() throws Exception {
        VerifiedEndpointRangeModel model = loadModel();
        for (int index = 0; index < DOCS.length; index++) {
            VerifiedEndpointRangeModel.EndpointRange range = model.predict(DOCS[index]);
            assertEquals("min endpoint at DOC " + DOCS[index], PYTHON_EXPECTED[index][0],
                    range.minimumGrams, TOLERANCE_GRAMS);
            assertEquals("max endpoint at DOC " + DOCS[index], PYTHON_EXPECTED[index][1],
                    range.maximumGrams, TOLERANCE_GRAMS);
            assertTrue(range.minimumGrams <= range.maximumGrams);
        }
    }

    @Test
    public void serviceReturnsExperimentalRangeAndWarning() throws Exception {
        GrowthPredictionService service = new ExperimentalRangeGrowthPredictionService(loadModel());
        GrowthPredictionService.PredictionResult result = service.predict(
                new GrowthPredictionService.PredictionInput(21, 48, Collections.emptyList()));
        assertTrue(result.available);
        assertEquals(Float.valueOf((float) PYTHON_EXPECTED[4][0]), result.predictedMinWeightGrams);
        assertEquals(Float.valueOf((float) PYTHON_EXPECTED[4][1]), result.predictedMaxWeightGrams);
        assertEquals(VerifiedEndpointRangeModel.MODEL_VERSION, result.modelVersion);
        assertTrue(result.message.contains(ExperimentalRangeGrowthPredictionService.WARNING));
        assertTrue(result.message.contains("not individual weights"));
    }

    @Test
    public void verificationRejectsMissingCorruptedAndIdentityTamperedAssets() throws Exception {
        byte[] manifest = readAsset("endpoint_range_rf_v1.manifest.properties");
        byte[] artifact = readAsset("endpoint_range_rf_v1.tsv");
        assertRejected(null, artifact);
        assertRejected(manifest, null);
        assertRejected(manifest, new byte[]{'{', '}'});
        assertRejected("{}".getBytes(StandardCharsets.UTF_8), artifact);
        String manifestText = new String(manifest, StandardCharsets.UTF_8);
        assertRejected(manifestText.replace("model_id=" + VerifiedEndpointRangeModel.MODEL_ID, "model_id=other-model")
                .getBytes(StandardCharsets.UTF_8), artifact);
        assertRejected(manifestText.replace("model_version=1", "model_version=2")
                .getBytes(StandardCharsets.UTF_8), artifact);
        String artifactText = new String(artifact, StandardCharsets.UTF_8);
        assertRejected(manifest, artifactText.replace("MODEL\t" + VerifiedEndpointRangeModel.MODEL_ID,
                "MODEL\tother-model")
                .getBytes(StandardCharsets.UTF_8));
        assertRejected(manifest, artifactText.replace("\t1\t" + VerifiedEndpointRangeModel.STATUS,
                "\t2\t" + VerifiedEndpointRangeModel.STATUS)
                .getBytes(StandardCharsets.UTF_8));
    }

    @Test
    public void rejectsUnsupportedDocAndInvalidRangeResults() throws Exception {
        VerifiedEndpointRangeModel model = loadModel();
        GrowthPredictionService service = new ExperimentalRangeGrowthPredictionService(model);
        assertFalse(service.predict(null).available);
        assertPredictRejected(model, -1);
        for (int doc : new int[]{46, 49, 60, 90, Integer.MAX_VALUE}) {
            assertPredictRejected(model, doc);
            GrowthPredictionService.PredictionResult result = service.predict(
                    new GrowthPredictionService.PredictionInput(doc, 0, Collections.emptyList()));
            assertFalse("DOC " + doc + " must not be extrapolated", result.available);
            assertTrue(result.message.contains("DOC"));
        }
        GrowthPredictionService.PredictionResult negative = service.predict(
                new GrowthPredictionService.PredictionInput(-1, 0, Collections.emptyList()));
        assertFalse(negative.available);
        assertTrue(negative.message.contains("non-negative"));
        assertUnavailable(Float.NaN, 1f);
        assertUnavailable(Float.POSITIVE_INFINITY, 1f);
        assertUnavailable(Float.NEGATIVE_INFINITY, 1f);
        assertUnavailable(-0.1f, 1f);
        assertUnavailable(2f, 1f);
    }

    @Test
    public void verificationFailureKeepsServiceUnavailable() {
        GrowthPredictionService service = new ExperimentalRangeGrowthPredictionService(
                (VerifiedEndpointRangeModel) null);
        GrowthPredictionService.PredictionResult result = service.predict(
                new GrowthPredictionService.PredictionInput(21, 48, Collections.emptyList()));
        assertFalse(result.available);
        assertNotNull(result.message);
        assertTrue(result.message.contains("verification failed") || result.message.contains("unavailable"));
    }

    private VerifiedEndpointRangeModel loadModel() throws IOException {
        try (InputStream manifest = Files.newInputStream(ASSETS.resolve("endpoint_range_rf_v1.manifest.properties"));
             InputStream artifact = Files.newInputStream(ASSETS.resolve("endpoint_range_rf_v1.tsv"))) {
            return VerifiedEndpointRangeModel.load(manifest, artifact);
        }
    }

    private byte[] readAsset(String name) throws IOException {
        return Files.readAllBytes(ASSETS.resolve(name));
    }

    private void assertRejected(byte[] manifest, byte[] artifact) throws IOException {
        try {
            VerifiedEndpointRangeModel.load(
                    manifest == null ? null : new ByteArrayInputStream(manifest),
                    artifact == null ? null : new ByteArrayInputStream(artifact));
            fail("Expected model verification to reject the supplied assets.");
        } catch (IOException expected) {
            assertNotNull(expected.getMessage());
        }
    }

    private void assertPredictRejected(VerifiedEndpointRangeModel model, int doc) throws IOException {
        try {
            model.predict(doc);
            fail("Expected unsupported DOC to be rejected.");
        } catch (IOException expected) {
            assertTrue(expected.getMessage().contains("DOC"));
        }
    }

    private void assertUnavailable(float minimum, float maximum) {
        GrowthPredictionService.PredictionResult result = GrowthPredictionService.PredictionResult.availableRange(
                minimum, maximum, 10, VerifiedEndpointRangeModel.MODEL_VERSION,
                ExperimentalRangeGrowthPredictionService.SEMANTICS);
        assertFalse(result.available);
        assertNotNull(result.message);
    }
}
