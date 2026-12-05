package com.example.prawnhub_v2;

/** Fail-closed Growth inference until an approved culture-disjoint model is supplied. */
public final class UnavailableGrowthPredictionService implements GrowthPredictionService {
    static final String UNAVAILABLE_REASON = "Experimental sample-range prediction unavailable: no trusted culture-disjoint endpoint model is configured; the six available observations represent one culture only.";

    @Override
    public PredictionResult predict(PredictionInput input) {
        return PredictionResult.unavailable(UNAVAILABLE_REASON);
    }
}
