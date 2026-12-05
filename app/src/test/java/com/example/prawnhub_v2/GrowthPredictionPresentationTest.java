package com.example.prawnhub_v2;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertTrue;

import java.util.Collections;
import org.junit.Test;

public class GrowthPredictionPresentationTest {
    @Test
    public void givesExplicitUnavailableReasonWhenCurrentDocExceedsModelRange() {
        GrowthStageEstimator.Result estimate = GrowthStageEstimator.estimate(
                1L, 46L * 86_400_000L + 1L, "active");
        GrowthPredictionService.PredictionResult result = GrowthPredictionService.PredictionResult
                .unavailable("Experimental prediction unavailable: DOC must be within the supported model range 0-45.");

        String message = GrowthPredictionPresentation.unavailableMessage(estimate, result);

        assertTrue(message.contains("DOC 46"));
        assertTrue(message.contains("trained only on DOC 0-45"));
        assertTrue(message.contains("DOC 46"));
        assertTrue(message.contains("logistic/Gompertz research pipeline"));
        assertEquals("Not available", GrowthPredictionPresentation.rangeText(result));
    }

    @Test
    public void doesNotReplaceMissingOrInactiveCultureReasonWithModelError() {
        GrowthStageEstimator.Result estimate = GrowthStageEstimator.estimate(0L, 100L, "active");
        GrowthPredictionService.PredictionResult result = GrowthPredictionService.PredictionResult
                .unavailable("Model verification failed");

        assertEquals(estimate.status,
                GrowthPredictionPresentation.unavailableMessage(estimate, result));
    }

    @Test
    public void formatsAvailableRangeAndUsesPredictionDoc() {
        GrowthPredictionService service = input -> GrowthPredictionService.PredictionResult.availableRange(
                0.25f, 0.75f, input.cultureDays, "1", "Experimental");
        GrowthPredictionService.PredictionResult result = service.predict(
                new GrowthPredictionService.PredictionInput(21, 48, Collections.emptyList()));

        assertEquals("0.2500–0.7500 g sample range", GrowthPredictionPresentation.rangeText(result));
        assertEquals("DOC 21 — Model prawnhub-growth-sample-range-rf v1 — Experimental",
                GrowthPredictionPresentation.modelText(result));
    }
}
