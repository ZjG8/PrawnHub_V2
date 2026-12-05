package com.example.prawnhub_v2;

/** Converts configured culture duration into a time-based progress state, never a biological prediction. */
final class GrowthDurationProgress {
    private GrowthDurationProgress() { }

    static int resolveTargetDays(int cultureTargetDays, int settingsTargetDays) {
        int cultureTarget = CultureProgressCalculator.validTargetDays(cultureTargetDays);
        return cultureTarget > 0 ? cultureTarget
                : CultureProgressCalculator.validTargetDays(settingsTargetDays);
    }

    static Result calculate(int cultureDays, int targetDays, String cultureStatus) {
        if (!"active".equalsIgnoreCase(cultureStatus)) return Result.unavailable();
        CultureProgressCalculator.Progress progress = CultureProgressCalculator.progress(cultureDays, targetDays);
        return progress.available ? new Result(true, progress.percent) : Result.unavailable();
    }

    static final class Result {
        final boolean available;
        final int percent;

        private Result(boolean available, int percent) {
            this.available = available;
            this.percent = percent;
        }

        private static Result unavailable() { return new Result(false, 0); }
    }
}
