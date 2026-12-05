package com.example.prawnhub_v2;

/**
 * Experimental DOC-only growth baseline.
 * Based on six reported weight-range midpoints.
 * Not validated for farm operation or harvest decisions.
 */
public final class DocGrowthBaselinePredictionService implements GrowthPredictionService {

    private static final int MIN_DOC = 0;
    private static final int MAX_DOC = 45;
    private static final double INTERCEPT = -0.12168555;
    private static final double SLOPE = 0.03297832;
    static final String SEMANTICS = "Experimental DOC-only baseline derived from legacy sample-range midpoints; "
            + "not an observed sample-weight range, not an individual-prawn measurement, "
            + "not an ML endpoint prediction, not a literature harvest reference, "
            + "not a whole-pond estimate, and not a harvest-readiness recommendation. "
            + "Directly observed DOCs are 0, 7, 14, 21, 30, 45; other supported DOCs "
            + "are interpolated and are not direct observations. At DOC 0, the raw regression "
            + "is negative and is clipped to 0 g.";

    @Override
    public PredictionResult predict(PredictionInput input) {
        if (input == null) {
            return PredictionResult.unavailable("Growth estimate unavailable: missing input.");
        }

        int doc = input.cultureDays;

        if (doc < MIN_DOC || doc > MAX_DOC) {
            return PredictionResult.unavailable(
                    "Growth estimate unavailable: supported range is DOC 0-45."
            );
        }

        double weight = INTERCEPT + (SLOPE * doc);
        weight = Math.max(0.0, weight);

        return PredictionResult.available(
                (float) weight,
                doc,
                "DOC-only experimental linear regression",
                SEMANTICS
        );
    }
}
