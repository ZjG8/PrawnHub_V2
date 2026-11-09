package com.example.prawnhub_v2;

/** Provisional culture-duration estimator; it does not measure biological growth or harvest readiness. */
public final class GrowthStageEstimator {
    private static final long DAY_MILLIS = 86_400_000L;
    public static final String METHOD = "Method: provisional DOC rule-based estimate (not a biological or ML prediction)";

    private GrowthStageEstimator() { }

    public static Result estimate(long startMillis, long nowMillis, String cultureStatus) {
        if (startMillis <= 0L) return Result.unavailable("Prediction Status: Start date is missing or invalid.");
        if (startMillis > nowMillis) return Result.unavailable("Prediction Status: Start date cannot be in the future.");
        if (!"active".equalsIgnoreCase(cultureStatus)) {
            return Result.unavailable("Prediction Status: Culture is " + (cultureStatus == null || cultureStatus.isEmpty() ? "not active" : cultureStatus) + ".");
        }
        long elapsed = (nowMillis - startMillis) / DAY_MILLIS;
        if (elapsed > Integer.MAX_VALUE) return Result.unavailable("Prediction Status: DOC value is inconsistent.");
        int doc = (int) elapsed;
        String stage = doc <= 30 ? "Nursery / Early Development"
                : doc <= 60 ? "Juvenile / Early Grow-out"
                : doc <= 90 ? "Grow-out / Subadult" : "Harvest Evaluation";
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
