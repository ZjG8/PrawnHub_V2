package com.example.prawnhub_v2;

/** Provisional culture-duration estimator; it does not measure biological growth or harvest readiness. */
public final class GrowthStageEstimator {
    public static final String METHOD = "Stage is based on elapsed culture days only; it is not a biological maturity assessment.";

    private GrowthStageEstimator() { }

    public static Result estimate(long startMillis, long nowMillis, String cultureStatus) {
        if (startMillis <= 0L) return Result.unavailable("Prediction Status: Start date is missing or invalid.");
        if (!"active".equalsIgnoreCase(cultureStatus)) {
            return Result.unavailable("Prediction Status: Culture is " + (cultureStatus == null || cultureStatus.isEmpty() ? "not active" : cultureStatus) + ".");
        }
        int doc = CultureProgressCalculator.daysOfCulture(startMillis, nowMillis);
        if (doc < 0) return Result.unavailable(startMillis > nowMillis
                ? "Prediction Status: Start date cannot be in the future."
                : "Prediction Status: DOC value is invalid.");
        String stage = doc <= 14 ? "Early Culture"
                : doc <= 30 ? "Developing Culture"
                : doc <= 45 ? "Late Culture" : "Beyond Experimental Model Range";
        return new Result(true, doc, stage, "Prediction Status: Provisional DOC category only.");
    }

    public static final class Result {
        public final boolean available;
        public final int doc;
        public final String stage;
        public final String status;
        private Result(boolean available, int doc, String stage, String status) { this.available=available; this.doc=doc; this.stage=stage; this.status=status; }
        private static Result unavailable(String status) { return new Result(false, 0, "Growth Stage: Not available", status); }
    }
}
