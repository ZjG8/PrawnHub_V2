package com.example.prawnhub_v2;

/** Progress of a verified measured sample range against a display-only reference weight. */
final class MeasuredWeightProgress {
    static final double REFERENCE_WEIGHT_GRAMS = 20d;

    private MeasuredWeightProgress() { }

    static Result calculate(double minimumGrams, double maximumGrams) {
        if (!Double.isFinite(minimumGrams) || !Double.isFinite(maximumGrams)
                || minimumGrams < 0d || maximumGrams < minimumGrams) {
            return Result.unavailable();
        }
        int minimumPercent = (int) Math.round(minimumGrams / REFERENCE_WEIGHT_GRAMS * 100d);
        int maximumPercent = (int) Math.round(maximumGrams / REFERENCE_WEIGHT_GRAMS * 100d);
        int visualPercent = (int) Math.round((minimumGrams + maximumGrams)
                / (2d * REFERENCE_WEIGHT_GRAMS) * 100d);
        return new Result(true, minimumPercent, maximumPercent, Math.min(100, visualPercent));
    }

    static final class Result {
        final boolean available;
        final int minimumPercent;
        final int maximumPercent;
        final int visualPercent;

        private Result(boolean available, int minimum, int maximum, int visual) {
            this.available = available;
            this.minimumPercent = minimum;
            this.maximumPercent = maximum;
            this.visualPercent = visual;
        }

        private static Result unavailable() { return new Result(false, 0, 0, 0); }
    }
}
