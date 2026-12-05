package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import java.util.Collections;
import org.junit.Test;

public class DocGrowthBaselinePredictionServiceTest {
    private final GrowthPredictionService service = new DocGrowthBaselinePredictionService();

    @Test public void predictsClippedDocOnlyWeightsForReferenceObservations() {
        assertPrediction(0, 0.000f); assertPrediction(7, 0.109f); assertPrediction(14, 0.340f);
        assertPrediction(21, 0.571f); assertPrediction(30, 0.868f); assertPrediction(45, 1.362f);
    }
    @Test public void makesPredictionsUnavailableOutsideTheSupportedDocRange() { assertFalse(predict(-1).available); assertFalse(predict(46).available); }
    @Test public void ignoresSensorHistoryAndIdentifiesTheExperimentalModel() {
        GrowthPredictionService.PredictionResult result = service.predict(new GrowthPredictionService.PredictionInput(30, 90, Collections.singletonList(new GrowthPredictionService.HistorySample(1L, 28f, 20f, 5f, 2f))));
        assertTrue(result.available); assertEquals("DOC-only experimental linear regression", result.modelVersion); assertEquals(30, result.cultureDays);
    }
    @Test public void labelsTheBaselineAsSeparateFromMeasurementsMlAndLiterature() {
        GrowthPredictionService.PredictionResult result = predict(30);
        assertTrue(result.message.contains("not an observed sample-weight range"));
        assertTrue(result.message.contains("not an individual-prawn measurement"));
        assertTrue(result.message.contains("not an ML endpoint prediction"));
        assertTrue(result.message.contains("not a literature harvest reference"));
        assertTrue(result.message.contains("not a whole-pond estimate"));
        assertTrue(result.message.contains("not a harvest-readiness recommendation"));
    }
    @Test public void predictionResultRejectsNegativeAndNonFiniteWeights() {
        assertUnavailable(Float.NEGATIVE_INFINITY);
        assertUnavailable(-0.01f);
        assertUnavailable(Float.NaN);
        assertUnavailable(Float.POSITIVE_INFINITY);
    }
    @Test public void predictionResultAcceptsZeroAndPositiveWeights() {
        GrowthPredictionService.PredictionResult zero = GrowthPredictionService.PredictionResult.available(0f, 0, "test");
        GrowthPredictionService.PredictionResult positive = GrowthPredictionService.PredictionResult.available(1.25f, 7, "test");
        assertTrue(zero.available); assertEquals(Float.valueOf(0f), zero.estimatedWeightGrams);
        assertTrue(positive.available); assertEquals(Float.valueOf(1.25f), positive.estimatedWeightGrams);
    }
    @Test public void docSemanticsDistinguishObservedDaysInterpolationAndClipping() {
        assertTrue(DocGrowthBaselinePredictionService.SEMANTICS.contains("0, 7, 14, 21, 30, 45"));
        assertTrue(DocGrowthBaselinePredictionService.SEMANTICS.contains("interpolated"));
        assertTrue(DocGrowthBaselinePredictionService.SEMANTICS.contains("DOC 0"));
        assertTrue(DocGrowthBaselinePredictionService.SEMANTICS.contains("clipped to 0 g"));
    }
    private void assertUnavailable(float weight) {
        GrowthPredictionService.PredictionResult result = GrowthPredictionService.PredictionResult.available(weight, 7, "test");
        assertFalse(result.available); assertEquals(null, result.estimatedWeightGrams); assertNotNull(result.message);
    }
    private void assertPrediction(int doc, float expectedWeight) { GrowthPredictionService.PredictionResult result = predict(doc); assertTrue(result.available); assertEquals(expectedWeight, result.estimatedWeightGrams, 0.0005f); assertEquals(doc, result.cultureDays); }
    private GrowthPredictionService.PredictionResult predict(int doc) { return service.predict(new GrowthPredictionService.PredictionInput(doc, 90, Collections.emptyList())); }
}
