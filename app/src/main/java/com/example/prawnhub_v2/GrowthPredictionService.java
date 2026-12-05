package com.example.prawnhub_v2;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Boundary for experimental or validated biological-growth prediction models. */
public interface GrowthPredictionService {
    PredictionResult predict(PredictionInput input);

    final class PredictionInput {
        public final int cultureDays;
        public final int targetDays;
        public final List<HistorySample> history;

        public PredictionInput(int cultureDays, int targetDays, List<HistorySample> history) {
            this.cultureDays = cultureDays;
            this.targetDays = targetDays;
            this.history = history == null
                    ? Collections.emptyList()
                    : Collections.unmodifiableList(new ArrayList<>(history));
        }
    }

    final class HistorySample {
        public final long timestampMillis;
        public final float temperature;
        public final float tds;
        public final float turbidity;
        public final float waterLevel;

        public HistorySample(long timestampMillis, float temperature, float tds,
                             float turbidity, float waterLevel) {
            this.timestampMillis = timestampMillis;
            this.temperature = temperature;
            this.tds = tds;
            this.turbidity = turbidity;
            this.waterLevel = waterLevel;
        }
    }

    final class PredictionResult {
        public final boolean available;
        public final String message;
        public final String modelVersion;
        public final Float estimatedWeightGrams;
        public final Float predictedMinWeightGrams;
        public final Float predictedMaxWeightGrams;
        public final int cultureDays;

        private PredictionResult(boolean available, String message, String modelVersion,
                                 Float estimatedWeightGrams, Float predictedMinWeightGrams,
                                 Float predictedMaxWeightGrams, int cultureDays) {
            this.available = available;
            this.message = message;
            this.modelVersion = modelVersion;
            this.estimatedWeightGrams = estimatedWeightGrams;
            this.predictedMinWeightGrams = predictedMinWeightGrams;
            this.predictedMaxWeightGrams = predictedMaxWeightGrams;
            this.cultureDays = cultureDays;
        }

        public static PredictionResult unavailable(String message) {
            return new PredictionResult(false, message, "", null, null, null, -1);
        }

        public static PredictionResult available(float weightGrams, int cultureDays,
                                                 String modelVersion) {
            return available(
                    weightGrams,
                    cultureDays,
                    modelVersion,
                    "Experimental estimate based on culture duration only."
            );
        }

        public static PredictionResult available(float weightGrams, int cultureDays,
                                                 String modelVersion, String message) {
            if (Float.isNaN(weightGrams) || Float.isInfinite(weightGrams) || weightGrams < 0f) {
                return unavailable("Growth estimate unavailable: predicted weight must be finite and non-negative.");
            }
            return new PredictionResult(
                    true,
                    message,
                    modelVersion,
                    weightGrams,
                    null,
                    null,
                    cultureDays
            );
        }

        public static PredictionResult availableRange(float minimumGrams, float maximumGrams,
                                                      int cultureDays, String modelVersion,
                                                      String message) {
            if (!isValidWeight(minimumGrams) || !isValidWeight(maximumGrams)
                    || minimumGrams > maximumGrams) {
                return unavailable("Sample-range prediction unavailable: endpoint values are invalid or reversed.");
            }
            return new PredictionResult(true, message, modelVersion, null, minimumGrams,
                    maximumGrams, cultureDays);
        }

        private static boolean isValidWeight(float value) {
            return !Float.isNaN(value) && !Float.isInfinite(value) && value >= 0f;
        }
    }
}
