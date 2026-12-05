package com.example.prawnhub_v2;

import java.util.Locale;

/** Formats only verified experimental endpoint-range results for the Growth screen. */
final class GrowthPredictionPresentation {
    private GrowthPredictionPresentation() { }

    static String unavailableMessage(GrowthStageEstimator.Result estimate,
                                     GrowthPredictionService.PredictionResult prediction) {
        if (estimate == null || !estimate.available) {
            return estimate == null ? "Prediction unavailable: culture DOC could not be calculated."
                    : estimate.status;
        }
        if (estimate.doc < VerifiedEndpointRangeModel.MIN_DOC
                || estimate.doc > VerifiedEndpointRangeModel.MAX_DOC) {
            return "No experimental prediction is available for DOC " + estimate.doc
                    + ". The verified model was trained only on DOC " + VerifiedEndpointRangeModel.MIN_DOC + "-"
                    + VerifiedEndpointRangeModel.MAX_DOC + "; estimates beyond that range are unavailable "
                    + "because this Random Forest cannot provide a supported growth extrapolation. The separate "
                    + "logistic/Gompertz research pipeline also withholds estimates until independent-culture "
                    + "data supports evaluation.";
        }
        if (prediction == null || prediction.message == null || prediction.message.trim().isEmpty()) {
            return "Experimental prediction unavailable; model verification or inference failed.";
        }
        return prediction.message;
    }

    static String rangeText(GrowthPredictionService.PredictionResult prediction) {
        if (prediction == null || !prediction.available
                || prediction.predictedMinWeightGrams == null
                || prediction.predictedMaxWeightGrams == null) {
            return "Not available";
        }
        return String.format(Locale.US, "%.4f–%.4f g sample range",
                prediction.predictedMinWeightGrams, prediction.predictedMaxWeightGrams);
    }

    static String modelText(GrowthPredictionService.PredictionResult prediction) {
        if (prediction == null || !prediction.available
                || prediction.predictedMinWeightGrams == null
                || prediction.predictedMaxWeightGrams == null) {
            return "Prediction unavailable.";
        }
        return "DOC " + prediction.cultureDays + " — Model " + VerifiedEndpointRangeModel.MODEL_ID
                + " v" + prediction.modelVersion + " — Experimental";
    }
}
