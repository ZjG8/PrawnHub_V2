package com.example.prawnhub_v2;

/** Transparent duration-only harvest planning seam; a validated model may replace it later. */
public final class HarvestPredictionService {
    private HarvestPredictionService() { }
    public static Estimate baseline(long startMillis, long nowMillis, int configuredDays) {
        if (startMillis <= 0L) return Estimate.missingStart();
        if (configuredDays <= 0) return Estimate.missingTarget();
        int days = configuredDays;
        long elapsed = Math.max(0L, (nowMillis - startMillis) / 86_400_000L);
        int elapsedDays = (int) Math.min(Integer.MAX_VALUE, elapsed);
        int progress = Math.min(100, Math.max(0, Math.round(elapsedDays * 100f / days)));
        return new Estimate(true, days, elapsedDays, Math.max(0, days - elapsedDays), progress, elapsedDays >= days);
    }
    public static final class Estimate {
        public final boolean hasStartDate, targetReached; public final int durationDays, elapsedDays, remainingDays, progressPercent;
        private Estimate(boolean hasStartDate, int durationDays, int elapsedDays, int remainingDays, int progressPercent, boolean targetReached) { this.hasStartDate=hasStartDate; this.durationDays=durationDays; this.elapsedDays=elapsedDays; this.remainingDays=remainingDays; this.progressPercent=progressPercent; this.targetReached=targetReached; }
        private static Estimate missingStart() { return new Estimate(false,0,0,0,0,false); }
        private static Estimate missingTarget() { return new Estimate(true,0,0,0,0,false); }
    }
}
